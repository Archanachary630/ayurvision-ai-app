import io
import base64
import qrcode
import json
from datetime import datetime

import streamlit as st
from PIL import Image
from gtts import gTTS
from deep_translator import GoogleTranslator

from utils.model_utils import identify_plant, get_confidence_color, get_confidence_label
from utils.herbal_knowledge import get_plant_info, get_safety_info, get_labels
from utils.database import save_scan, save_feedback
from utils.pdf_generator import generate_plant_pdf
from utils.translations import get_text

def t(key):
    return get_text(key, st.session_state.get("language", "English"))


SIMILAR_PLANTS = {
    "tulsi":       ["Mint","Holy Basil var.","Lemon Basil"],
    "neem":        ["Moringa","Curry Leaf","Chinaberry"],
    "turmeric":    ["Ginger","Galangal","Cardamom"],
    "ashwagandha": ["Shatavari","Brahmi","Shankhpushpi"],
    "amla":        ["Haritaki","Bibhitaki","Rose Hip"],
    "brahmi":      ["Mandukaparni","Shankhpushpi","Jatamansi"],
    "giloy":       ["Guduchi","Shallaki","Punarnava"],
    "aloe vera":   ["Aloe ferox","Kalanchoe","Agave"],
    "ginger":      ["Turmeric","Galangal","Alpinia"],
    "moringa":     ["Drumstick Leaf","Horseradish Tree","Neem"],
}

DRUG_INTERACTIONS = {
    "tulsi":       [("Anticoagulants","⚠️ May enhance blood-thinning effect"),
                    ("Diabetes meds","⚠️ May lower blood sugar further")],
    "neem":        [("Immunosuppressants","🚫 Counteracts immune suppression"),
                    ("Antidiabetics","⚠️ Combined effect may cause hypoglycemia")],
    "turmeric":    [("Blood thinners","⚠️ Curcumin has anticoagulant properties"),
                    ("Chemotherapy","⚠️ May interfere — consult oncologist")],
    "ashwagandha": [("Thyroid meds","⚠️ May alter thyroid hormone levels"),
                    ("Sedatives","⚠️ Additive sedative effect possible")],
    "brahmi":      [("Alzheimer's meds","⚠️ Combined cholinergic effect"),
                    ("Thyroid meds","⚠️ May reduce T4 levels")],
    "giloy":       [("Immunosuppressants","🚫 Directly opposes these drugs"),
                    ("Diabetes meds","⚠️ Monitor blood glucose closely")],
    "amla":        [("Iron supplements","✅ Actually enhances iron absorption"),
                    ("Antacids","⚠️ May reduce antacid effectiveness")],
}

SEASONS = {
    "tulsi":       {"best":"Jul–Oct (Monsoon)","good":"Nov–Mar","scarce":"Apr–Jun"},
    "neem":        {"best":"Mar–May (Summer)","good":"Jun–Aug","scarce":"Dec–Feb"},
    "turmeric":    {"best":"Oct–Jan (Harvest)","good":"Feb–Apr","scarce":"Jun–Sep"},
    "ashwagandha": {"best":"Oct–Feb (Winter)","good":"Mar–Apr","scarce":"Jun–Sep"},
    "amla":        {"best":"Oct–Feb (Winter)","good":"Mar–Apr","scarce":"Jun–Sep"},
    "brahmi":      {"best":"Jul–Sep (Monsoon)","good":"Oct–Dec","scarce":"Mar–May"},
    "giloy":       {"best":"Jun–Sep (Monsoon)","good":"Oct–Jan","scarce":"Feb–May"},
}

REMEDIES = {
    "Immunity Boost":      ["Tulsi","Giloy","Amla"],
    "Stress & Anxiety":    ["Ashwagandha","Brahmi","Tulsi"],
    "Skin Purification":   ["Neem","Turmeric","Aloe Vera"],
    "Memory & Focus":      ["Brahmi","Ashwagandha","Shankhpushpi"],
    "Digestion Support":   ["Ginger","Triphala","Aloe Vera"],
    "Joint & Inflammation":["Turmeric","Ginger","Boswellia"],
    "Diabetes Management": ["Giloy","Neem","Bitter Melon"],
    "Hair & Skin Health":  ["Amla","Brahmi","Bhringraj"],
}


# ════════════════════════════════════════════════════════
# ✅  SAFE IMAGE HELPER — converts RGBA/P/LA → RGB
#     Use this everywhere you save a PIL image as JPEG.
# ════════════════════════════════════════════════════════

def image_to_jpeg_bytes(pil_image: Image.Image) -> bytes:
    """Convert any PIL image to JPEG bytes, safely handling alpha channels."""
    img = pil_image
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    buf.seek(0)
    return buf.getvalue()


def play_voice(text, lang="English"):
    try:
        lang_map = {"English": "en", "Hindi": "hi", "Telugu": "te"}
        tts = gTTS(text=text, lang=lang_map.get(lang, "en"))
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        b64 = base64.b64encode(buf.read()).decode()
        st.markdown(f"""<audio autoplay>
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
        </audio>""", unsafe_allow_html=True)
    except Exception as e:
        st.warning(f"Voice playback failed: {e}")


def translate_text(text, lang):
    if not text or lang == "English":
        return text
    try:
        target = "hi" if lang == "Hindi" else "te"
        return GoogleTranslator(source="auto", target=target).translate(text)
    except:
        return text


def clean_name(name: str):
    return name.replace("_plant", "").replace("_", " ").strip()


def generate_qr(content: str) -> bytes:
    qr = qrcode.QRCode(box_size=6, border=2)
    qr.add_data(content)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#145A32", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


def get_similar(plant_name: str):
    return SIMILAR_PLANTS.get(plant_name.lower(), ["Tulsi", "Neem", "Turmeric"])


def get_interactions(plant_name: str):
    return DRUG_INTERACTIONS.get(plant_name.lower(), [])


def get_season(plant_name: str):
    return SEASONS.get(plant_name.lower(), {
        "best": "Check local availability",
        "good": "Year-round",
        "scarce": "Varies by region"
    })


def render():
    lang = st.session_state.language
    L    = get_labels(lang)

    st.markdown(f"""
    <h1 style="font-family:'Playfair Display',serif; color:#145A32; margin-bottom:4px;">
        🔬 {L['scan_heading']}
    </h1>
    <p style="color:#6B7A6D; font-size:14px; margin-bottom:4px;">
        {L['upload_prompt']}
    </p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    if st.session_state.get("session_scans"):
        with st.expander(f"🕘 Session History  ({len(st.session_state.session_scans)} scans)", expanded=False):
            cols = st.columns(min(len(st.session_state.session_scans), 5))
            for i, name in enumerate(reversed(st.session_state.session_scans[-5:])):
                cols[i % 5].markdown(f"""
                <div style="background:#F0FFF4;border-radius:8px;padding:8px 10px;
                            text-align:center;border:1px solid #C8E6C9;
                            font-size:13px;font-weight:600;color:#145A32;">
                    🌿 {name}
                </div>""", unsafe_allow_html=True)

    uploaded = st.file_uploader(
        translate_text("Upload plant image", lang),
        type=["jpg", "jpeg", "png", "webp"],
        key="upload_img"
    )

    if "use_camera" not in st.session_state:
        st.session_state.use_camera = False

    _, c2, _ = st.columns([1, 1, 1])
    with c2:
        if not st.session_state.use_camera:
            if st.button("📸 " + translate_text("Open Camera", lang), key="open_cam"):
                st.session_state.use_camera = True
                st.rerun()
        else:
            if st.button("❌ " + translate_text("Close Camera", lang), key="close_cam"):
                st.session_state.use_camera = False
                st.rerun()

    camera_img = None
    if st.session_state.use_camera:
        camera_img = st.camera_input(translate_text("Take a photo", lang), key="camera_img")

    new_image = None
    if uploaded:
        new_image = Image.open(uploaded)
        st.session_state.image_source = "upload"
    elif camera_img:
        new_image = Image.open(camera_img)
        st.session_state.image_source = "camera"

    if new_image:
        if "last_image_id" not in st.session_state:
            st.session_state.last_image_id = None
        image_id = id(new_image)
        if image_id != st.session_state.last_image_id:
            st.session_state.uploaded_image = new_image
            st.session_state.last_image_id  = image_id
            with st.spinner(translate_text("Analyzing plant...", lang)):
                result = identify_plant(new_image)
            st.session_state.scan_result = result

    image = st.session_state.get("uploaded_image")
    if image:
        _, col2, _ = st.columns([1, 2, 1])
        with col2:
            st.image(image, width=300)
        src = st.session_state.get("image_source", "upload")
        st.caption("📂 Uploaded Image" if src == "upload" else "📸 Captured from Camera")

    vcol1, vcol2, _ = st.columns([1, 1, 2])
    with vcol1:
        if st.button("🔊 Enable Voice", key="enable_voice"):
            st.session_state.voice_enabled = True
            st.success("Voice enabled!")
    with vcol2:
        if st.session_state.get("voice_enabled") and st.button("🔇 Disable Voice", key="dis_voice"):
            st.session_state.voice_enabled = False
            st.info("Voice disabled.")

    result = st.session_state.get("scan_result")
    if result:
        show_results(result)


def show_results(result):
    lang       = st.session_state.language
    plant_name = clean_name(result["plant_name"])
    confidence = float(result["confidence"])
    top5       = result["top5"]

    if "session_scans" not in st.session_state:
        st.session_state.session_scans = []
    if plant_name not in st.session_state.session_scans:
        st.session_state.session_scans.append(plant_name)
    st.session_state.total_scans = st.session_state.get("total_scans", 0) + 1

    st.markdown(f"""
    <h2 style="font-family:'Playfair Display',serif; color:#145A32;
               margin-top:10px; text-align:center;">
        🌿 {plant_name}
    </h2>
    """, unsafe_allow_html=True)

    pct = max(0, min(confidence, 1)) * 100

    if   pct > 90: color = "#00ff9c"; bar_color = "#27AE60"; conf_label = "🟢 Very High Confidence"
    elif pct > 75: color = "#f1c40f"; bar_color = "#F39C12"; conf_label = "🟡 High Confidence"
    elif pct > 60: color = "#e67e22"; bar_color = "#E67E22"; conf_label = "🟠 Moderate Confidence"
    else:          color = "#ff4d4d"; bar_color = "#E74C3C"; conf_label = "🔴 Low Confidence"

    st.markdown(f"""
    <div style="background:#111;border-radius:14px;padding:24px;text-align:center;
                box-shadow:0 6px 20px rgba(0,0,0,0.35);">
        <h3 style="color:white;margin:0 0 6px;">🤖 AI Confidence</h3>
        <h1 style="color:{color};font-size:46px;margin:0;font-weight:800;">{pct:.1f}%</h1>
        <p style="color:#bbb;margin:4px 0 0;">confidence score</p>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div style="height:10px;background:#eee;border-radius:10px;overflow:hidden;margin-top:10px;">
        <div style="width:{pct}%;height:100%;background:{bar_color};transition:width 0.5s;"></div>
    </div>
    <center style="font-weight:600;font-size:15px;margin-top:6px;">{conf_label}</center>
    """, unsafe_allow_html=True)

    with st.expander("📊 " + translate_text("AI Top Predictions", lang)):
        for i, (name, conf) in enumerate(top5):
            name   = clean_name(name)
            pct_i  = conf * 100
            plabel = f"{i+1}. {name} — {pct_i:.1f}%"
            if i == 0:   plabel = "🥇 " + plabel
            elif i == 1: plabel = "🥈 " + plabel
            elif i == 2: plabel = "🥉 " + plabel
            st.write(plabel)
            st.progress(float(conf))

    if st.session_state.logged_in:
        save_scan(st.session_state.username, plant_name, confidence)

    plant_info  = get_plant_info(plant_name)
    safety_info = get_safety_info(plant_name)

    if not plant_info:
        st.warning("Plant info not found in database.")
        return

    if st.session_state.get("voice_enabled", False):
        if plant_name != st.session_state.get("last_spoken_plant", ""):
            play_voice(f"{plant_name}. {plant_info.get('medicinal_uses', '')}", lang)
            st.session_state.last_spoken_plant = plant_name

    ac1, ac2, ac3, ac4 = st.columns(4)
    bookmarks     = st.session_state.get("bookmarks", [])
    is_bookmarked = plant_name in bookmarks

    with ac1:
        bm_label = "⭐ Bookmarked" if is_bookmarked else "☆ Bookmark"
        if st.button(bm_label, use_container_width=True, key=f"bm_{plant_name}"):
            if is_bookmarked:
                st.session_state.bookmarks.remove(plant_name)
                st.info("Removed from bookmarks.")
            else:
                st.session_state.bookmarks.append(plant_name)
                st.success(f"Bookmarked {plant_name}!")

    with ac2:
        share_text = (
            f"🌿 {plant_name} | AI Confidence: {pct:.1f}%\n"
            f"Scientific: {plant_info.get('scientific_name', '')}\n"
            f"Uses: {plant_info.get('medicinal_uses', '')}\n"
            f"-- AyurVision AI+"
        )
        st.download_button("📤 Export Info", share_text,
                           file_name=f"{plant_name.replace(' ', '_')}_info.txt",
                           mime="text/plain", use_container_width=True,
                           key=f"share_{plant_name}")

    with ac3:
        qr_bytes = generate_qr(f"AyurVision AI+ | {plant_name} | Uses: {plant_info.get('medicinal_uses', '')}")
        st.download_button("🔗 QR Code", qr_bytes,
                           file_name=f"{plant_name.replace(' ', '_')}_qr.png",
                           mime="image/png", use_container_width=True,
                           key=f"qr_{plant_name}")

    with ac4:
        if st.button("🔊 Speak Info", use_container_width=True, key=f"speak_{plant_name}"):
            play_voice(
                f"{plant_name}. Scientific name: {plant_info.get('scientific_name', '')}. "
                f"Uses: {plant_info.get('medicinal_uses', '')}",
                lang
            )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "📖 Info", "⚠️ Safety", "🧪 Prep",
        "🌍 Region", "💊 Dosage", "🌿 Similar",
        "🔗 Interactions", "📄 PDF"
    ])

    with tab1:
        st.subheader(plant_info["plant_name"])
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**🔬 Scientific:** {plant_info.get('scientific_name', 'N/A')}")
            st.markdown(f"**🕉️ Sanskrit:** {plant_info.get('sanskrit_name', 'N/A')}")
        with c2:
            st.markdown(f"**🗓️ Best Season:** {get_season(plant_name).get('best', 'N/A')}")
            region = plant_info.get('region', 'N/A')
            st.markdown(f"**📍 Region:** {region[:60]}{'…' if len(region) > 60 else ''}")
        st.markdown("**💊 Medicinal Uses:**")
        uses = plant_info.get("medicinal_uses", "")
        for u in uses.split(";"):
            if u.strip():
                st.markdown(f"• {u.strip()}")

    with tab2:
        risk = safety_info.get("pregnancy_risk", "UNKNOWN") if safety_info else "UNKNOWN"
        risk_map = {
            "SAFE":    ("✅ Safe during pregnancy",             "success"),
            "CAUTION": ("⚠️ Use with caution during pregnancy", "warning"),
            "AVOID":   ("🚫 Avoid during pregnancy",            "error"),
        }
        label, kind = risk_map.get(risk, ("ℹ️ Safety info not available", "info"))
        getattr(st, kind)(label)
        warnings = plant_info.get("warnings", "")
        if warnings:
            st.markdown("**⚠️ Warnings & Contraindications:**")
            for w in warnings.split(";"):
                if w.strip():
                    st.markdown(f"🔸 {w.strip()}")
        st.info("🩺 Always consult a qualified Ayurvedic practitioner before use.")

    with tab3:
        prep = plant_info.get("preparation_method", "")
        if prep:
            st.markdown("**📋 Step-by-Step Preparation:**")
            for i, step in enumerate(prep.split("."), 1):
                if step.strip():
                    st.markdown(f"""
                    <div style="background:white;border-radius:10px;padding:12px 16px;
                                margin-bottom:8px;border-left:3px solid #1E8449;
                                box-shadow:0 2px 6px rgba(0,0,0,0.05);">
                        <strong style="color:#145A32;">Step {i}</strong><br>
                        <span style="font-size:14px;">{step.strip()}</span>
                    </div>""", unsafe_allow_html=True)
        else:
            st.info("Preparation info not available for this plant.")

    with tab4:
        r1, r2 = st.columns(2)
        with r1:
            st.markdown("**🌍 Growing Region:**")
            st.write(plant_info.get("region", "N/A"))
            st.markdown("**☀️ Climate:**")
            st.write(plant_info.get("season", "N/A"))
        with r2:
            season = get_season(plant_name)
            st.markdown("**📅 Seasonal Availability:**")
            st.markdown(f"""
            <div style="background:#E8F5E9;border-radius:12px;padding:16px;">
                <div style="margin-bottom:8px;"><span style="color:#27AE60;font-weight:700;">🌟 Best:</span> {season['best']}</div>
                <div style="margin-bottom:8px;"><span style="color:#F39C12;font-weight:700;">✅ Good:</span> {season['good']}</div>
                <div><span style="color:#E74C3C;font-weight:700;">⚠️ Scarce:</span> {season['scarce']}</div>
            </div>""", unsafe_allow_html=True)

    with tab5:
        st.markdown("**💊 Personalised Dosage Calculator**")
        st.caption("Based on traditional Ayurvedic guidelines. Always consult a practitioner.")
        d1, d2 = st.columns(2)
        with d1:
            weight_kg = st.number_input("Your body weight (kg)", 30, 150, 65, key=f"wt_{plant_name}")
            age_group = st.selectbox("Age group",
                                     ["Child (5–12)","Teen (13–17)","Adult (18–60)","Senior (60+)"],
                                     index=2, key=f"ag_{plant_name}")
            form      = st.selectbox("Preparation form",
                                     ["Powder (Churna)","Decoction (Kashayam)",
                                      "Fresh juice (Swarasa)","Tablet/Capsule","Oil (Tailam)"],
                                     key=f"form_{plant_name}")
        with d2:
            base       = {"Child (5–12)":0.5,"Teen (13–17)":0.75,"Adult (18–60)":1.0,"Senior (60+)":0.7}
            multiplier = base.get(age_group, 1.0)
            doses = {
                "Powder (Churna)":       f"{3*multiplier:.1f}–{5*multiplier:.1f} g",
                "Decoction (Kashayam)":  f"{30*multiplier:.0f}–{60*multiplier:.0f} ml",
                "Fresh juice (Swarasa)": f"{10*multiplier:.0f}–{20*multiplier:.0f} ml",
                "Tablet/Capsule":        f"{1 if multiplier<0.7 else 2}–{2 if multiplier<0.7 else 3} tablets",
                "Oil (Tailam)":          f"{5*multiplier:.0f}–{10*multiplier:.0f} ml (external)",
            }
            recommended = doses.get(form, "Consult practitioner")
            freq        = "Twice daily" if age_group != "Child (5–12)" else "Once daily"
            st.markdown(f"""
            <div style="background:linear-gradient(135deg,#0D2B1A,#1A5A32);border-radius:14px;
                        padding:22px;color:white;margin-top:8px;">
                <div style="font-size:12px;opacity:0.7;margin-bottom:4px;">RECOMMENDED DOSE</div>
                <div style="font-size:28px;font-weight:800;color:#00ff9c;">{recommended}</div>
                <hr style="border-color:rgba(255,255,255,0.15);margin:12px 0;">
                <div style="font-size:13px;">⏰ <strong>Frequency:</strong> {freq}</div>
                <div style="font-size:13px;margin-top:6px;">🕐 <strong>Best time:</strong> Before meals</div>
                <div style="font-size:13px;margin-top:6px;">⚖️ <strong>Based on:</strong> {weight_kg} kg body weight</div>
            </div>""", unsafe_allow_html=True)
        st.warning("⚠️ These are general guidelines. Always verify with a qualified Vaidya.")

    with tab6:
        st.markdown("**🌿 Plants with Similar Properties:**")
        similar = get_similar(plant_name)
        s_cols  = st.columns(3)
        for i, sp in enumerate(similar):
            s_cols[i % 3].markdown(f"""
            <div style="background:linear-gradient(135deg,#F0FFF4,#E8F5E9);
                        border-radius:12px;padding:14px;text-align:center;
                        border:1px solid #C8E6C9;margin-bottom:8px;">
                <div style="font-size:24px;">🌱</div>
                <div style="font-weight:700;color:#145A32;margin-top:4px;">{sp}</div>
            </div>""", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("**🧪 Remedy Combinations:**")
        matching_remedies = {k: v for k, v in REMEDIES.items() if plant_name in v}
        if matching_remedies:
            for condition, herbs in matching_remedies.items():
                st.markdown(f"""
                <div style="background:white;border-radius:10px;padding:12px 16px;
                            margin-bottom:8px;border-left:3px solid #D4A017;">
                    <strong style="color:#145A32;">{condition}</strong><br>
                    <span style="font-size:13px;color:#555;">{' + '.join(herbs)}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("Browse the Remedy Builder below for combination suggestions.")
        st.markdown("---")
        st.markdown("**⚗️ Quick Remedy Builder:**")
        selected_condition = st.selectbox("Choose a health concern:", list(REMEDIES.keys()), key=f"remedy_{plant_name}")
        if selected_condition:
            herbs = REMEDIES[selected_condition]
            st.markdown(f"""
            <div style="background:linear-gradient(135deg,#E8F5E9,#F0FFF4);
                        border-radius:14px;padding:18px;border:1px solid #A9DFBF;">
                <div style="font-size:13px;font-weight:700;color:#145A32;margin-bottom:10px;">
                    Recommended herbs for <em>{selected_condition}</em>:
                </div>
                {''.join(f'<span style="background:#145A32;color:white;border-radius:16px;padding:4px 12px;margin:3px;display:inline-block;font-size:13px;font-weight:600;">{h}</span>' for h in herbs)}
                <div style="font-size:12px;color:#6B7A6D;margin-top:12px;">
                    🌿 Consult an Ayurvedic practitioner for dosage and preparation.
                </div>
            </div>""", unsafe_allow_html=True)

    with tab7:
        st.markdown("**⚠️ Potential Drug Interactions**")
        st.caption("Always inform your doctor about herbal supplements you take.")
        interactions = get_interactions(plant_name)
        if interactions:
            for drug, note in interactions:
                bg     = "#FFF0F0" if "🚫" in note else "#FFFBEA"
                border = "#E74C3C" if "🚫" in note else "#F39C12"
                icon   = "🚫"     if "🚫" in note else "⚠️"
                clean  = note.replace("⚠️", "").replace("🚫", "").strip()
                st.markdown(f"""
                <div style="background:{bg};border-radius:10px;padding:13px 16px;
                            margin-bottom:8px;border-left:3px solid {border};">
                    <strong>{icon} {drug}</strong><br>
                    <span style="font-size:13px;color:#555;">{clean}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.success("✅ No major drug interactions documented for this plant.")
        st.markdown("""
        <div style="background:#E3F2FD;border-radius:10px;padding:12px 16px;
                    border-left:3px solid #2196F3;margin-top:8px;font-size:13px;">
            🩺 <strong>Medical Disclaimer:</strong> For educational purposes only.
            Always consult your physician before combining herbal remedies with prescription medications.
        </div>""", unsafe_allow_html=True)

    with tab8:
        # ✅ FIX: image_to_jpeg_bytes() handles RGBA/P/LA → RGB safely
        img_bytes = None
        if st.session_state.get("uploaded_image"):
            img_bytes = image_to_jpeg_bytes(st.session_state.uploaded_image)

        pdf = generate_plant_pdf(
            plant_info, confidence, st.session_state.language, image=img_bytes
        )
        filename = plant_name.lower().replace(" ", "_")
        st.markdown("**📄 Download Plant Profile PDF:**")
        st.download_button(
            "⬇️ Download Full PDF Report", pdf,
            file_name=f"{filename}_ayurvision.pdf",
            mime="application/pdf", key=f"pdf_{plant_name}",
            use_container_width=True
        )
        st.markdown("**🔗 Share via QR Code:**")
        qr_bytes = generate_qr(
            f"AyurVision AI+ | Plant: {plant_name} | "
            f"Scientific: {plant_info.get('scientific_name', '')} | "
            f"Uses: {plant_info.get('medicinal_uses', '')[:100]}"
        )
        _, qcol, _ = st.columns([1, 1, 1])
        with qcol:
            st.image(qr_bytes, width=180, caption="Scan to share plant info")

    st.markdown("---")
    st.subheader("Was this identification correct?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👍 Correct", key=f"correct_{plant_name}", use_container_width=True):
            if st.session_state.logged_in:
                save_feedback(st.session_state.username, plant_name, plant_name, "Correct")
            st.success("Thanks for your feedback! 🌿")
    with col2:
        if st.button("👎 Incorrect", key=f"incorrect_{plant_name}", use_container_width=True):
            st.session_state.show_input = True
    if st.session_state.get("show_input", False):
        correct = st.text_input("What is the correct plant name?", key=f"correct_name_{plant_name}")
        if st.button("Submit Correction", key=f"submit_{plant_name}", type="primary"):
            if st.session_state.logged_in:
                save_feedback(st.session_state.username, correct, plant_name, "Incorrect", correct)
            st.success("Correction submitted! This helps improve our AI. 🙏")
            st.session_state.show_input = False