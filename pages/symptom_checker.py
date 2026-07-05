"""
AyurVision AI+ — Symptom Checker Page
Select symptoms → Get personalised Ayurvedic herb recommendations
"""

import streamlit as st
from utils.herbal_knowledge import get_herbs_for_symptoms, get_safety_info, get_labels
from utils.translations import get_text

def t(key):
    return get_text(key, st.session_state.get("language", "English"))

SYMPTOM_LIST = [
    "cough", "cold", "fever", "digestion", "stress", "anxiety", "insomnia",
    "diabetes", "skin problems", "hair loss", "immunity", "arthritis",
    "liver", "constipation", "kidney", "cholesterol", "blood pressure",
    "memory", "weight loss", "menstruation", "respiratory", "wound healing",
    "nausea", "headache", "dental health",
]

SYMPTOM_ICONS = {
    "cough": "🤧", "cold": "🤒", "fever": "🌡️", "digestion": "🫃",
    "stress": "😰", "anxiety": "😟", "insomnia": "😴", "diabetes": "💉",
    "skin problems": "🧴", "hair loss": "💇", "immunity": "🛡️",
    "arthritis": "🦴", "liver": "🫁", "constipation": "🚽",
    "kidney": "🫘", "cholesterol": "❤️", "blood pressure": "💓",
    "memory": "🧠", "weight loss": "⚖️", "menstruation": "🌸",
    "respiratory": "🫁", "wound healing": "🩹", "nausea": "🤢",
    "headache": "🤕", "dental health": "🦷",
}


def render():
    L = get_labels(st.session_state.language)
    st.title("🩺 Symptom Checker")
    st.markdown("*Select your symptoms and get personalised Ayurvedic herb recommendations*")
    st.markdown("---")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### Select Your Symptoms")
        st.markdown("*Choose all that apply:*")

        selected = []
        # Group symptoms in categories
        categories = {
            "🌡️ Infection & Fever":  ["cough", "cold", "fever", "respiratory"],
            "🫃 Digestive Health":    ["digestion", "constipation", "nausea"],
            "🧠 Mind & Nervous":      ["stress", "anxiety", "insomnia", "memory", "headache"],
            "💉 Metabolic":           ["diabetes", "cholesterol", "blood pressure", "weight loss"],
            "🧴 Skin & Hair":         ["skin problems", "hair loss", "wound healing"],
            "🦴 Joints & Organs":     ["arthritis", "liver", "kidney", "immunity"],
            "🌸 Women's Health":      ["menstruation"],
            "🦷 Dental":              ["dental health"],
        }

        for category, symptoms in categories.items():
            with st.expander(category, expanded=True):
                for s in symptoms:
                    icon = SYMPTOM_ICONS.get(s, "•")
                    if st.checkbox(f"{icon} {s.title()}", key=f"sym_{s}"):
                        selected.append(s)

    with col2:
        if selected:
            st.markdown(f"### 🌿 Herb Recommendations for: {', '.join([s.title() for s in selected])}")

            with st.spinner("Finding best herbs..."):
                recommendations = get_herbs_for_symptoms(selected)

            if not recommendations:
                st.warning("No specific herb recommendations found for the selected symptoms. Please consult an Ayurvedic practitioner.")
            else:
                st.success(f"Found **{len(recommendations)}** herb recommendations based on your symptoms!")

                for i, rec in enumerate(recommendations):
                    herb        = rec["herb_name"]
                    plant_info  = rec["plant_info"]
                    relevance   = rec["relevance"]
                    safety      = get_safety_info(herb)

                    # Relevance score badge
                    rel_stars = "⭐" * min(relevance, 5)

                    preg_risk  = safety.get("pregnancy_risk", "UNKNOWN")
                    preg_emoji = safety.get("pregnancy_emoji", "❓")

                    with st.expander(
                        f"{'🥇' if i==0 else '🌿'} {herb}  {rel_stars}  — Relevance: {relevance} symptom(s)",
                        expanded=(i < 3)
                    ):
                        ta, tb = st.columns([2, 1])
                        with ta:
                            if plant_info:
                                st.markdown(f"**Scientific Name:** *{plant_info.get('scientific_name','')}*")
                                st.markdown(f"**Sanskrit:** {plant_info.get('sanskrit_name','')}")
                                st.markdown("**Why recommended:**")
                                st.markdown(f"> {rec['reason']}")
                                st.markdown("**How to use:**")
                                prep = plant_info.get("preparation_method", "")
                                st.markdown(prep[:300] + ("..." if len(prep) > 300 else ""))
                                st.markdown(f"**Dosage:** {plant_info.get('dosage','')}")
                        with tb:
                            # Safety badge
                            badge_color = {"SAFE":"#27AE60","CAUTION":"#E67E22","AVOID":"#C0392B"}.get(preg_risk,"#7F8C8D")
                            st.markdown(f"""
                            <div style="background:{badge_color}22;border:2px solid {badge_color};
                                        border-radius:10px;padding:12px;text-align:center;margin:4px 0;">
                                <div style="font-size:1.8rem;">{preg_emoji}</div>
                                <div style="font-weight:700;color:{badge_color};">Pregnancy</div>
                                <div style="color:{badge_color};font-weight:600;">{preg_risk}</div>
                            </div>""", unsafe_allow_html=True)

                            if plant_info:
                                st.markdown(f"**Source:** {plant_info.get('source','')}")
                                st.markdown(f"**Season:** {plant_info.get('season','')}")

                # Doctor consultation
                st.markdown("---")
                st.markdown("""
                <div class="warn-box">
                    <b>⚕️ Important Note:</b> These recommendations are based on classical Ayurvedic texts
                    and are for <b>educational purposes only</b>. Please consult a certified Ayurvedic
                    practitioner for personalised treatment. If symptoms are severe or persistent,
                    seek immediate medical attention.
                </div>""", unsafe_allow_html=True)

                if st.button("🩺 Consult an Ayurvedic Doctor", type="primary"):
                    st.info("🔗 Visit [nhp.gov.in/ayush](https://www.nhp.gov.in/ayush) or [Practo](https://www.practo.com/ayurveda) to find certified Ayurvedic practitioners.")

        else:
            # Empty state
            st.markdown("""
            <div style="text-align:center;padding:3rem;color:#888;">
                <div style="font-size:4rem;">🌿</div>
                <h3>Select Symptoms on the Left</h3>
                <p>Choose one or more symptoms and we'll recommend the most suitable Ayurvedic herbs for you.</p>
            </div>""", unsafe_allow_html=True)

            # Show popular symptoms as quick-select
            st.markdown("### 🔥 Common Symptom Combinations")
            combos = [
                ("🤧 Cold & Cough", ["cough", "cold"]),
                ("😰 Stress & Sleep", ["stress", "insomnia"]),
                ("💉 Diabetes Care", ["diabetes"]),
                ("🛡️ Boost Immunity", ["immunity"]),
            ]
            cc1, cc2 = st.columns(2)
            for i, (label, syms) in enumerate(combos):
                col = cc1 if i % 2 == 0 else cc2
                with col:
                    st.markdown(f"""
                    <div class="feature-card" style="cursor:pointer;">
                        <b>{label}</b><br>
                        <span style="font-size:0.85rem;color:#555;">
                            {', '.join([s.title() for s in syms])}
                        </span>
                    </div>""", unsafe_allow_html=True)
