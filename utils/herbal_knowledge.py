"""
AyurVision AI+ - Herbal Knowledge Module
COPY THIS ENTIRE FILE TO: utils/herbal_knowledge.py
"""

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


# ─────────────────────────────────────────
# Load Databases
# ─────────────────────────────────────────

def load_herbal_db() -> pd.DataFrame:
    """Load herbal knowledge database"""
    path = os.path.join(DATA_DIR, "herbal_knowledge.csv")
    return pd.read_csv(path)


def load_symptom_db() -> pd.DataFrame:
    """Load symptom-to-herb mapping database"""
    path = os.path.join(DATA_DIR, "symptom_herbs.csv")
    return pd.read_csv(path)


# ─────────────────────────────────────────
# Plant Information Functions
# ─────────────────────────────────────────

def get_plant_info(plant_name: str) -> dict:
    """Get detailed info about a plant"""
    df = load_herbal_db()
    
    clean_name = plant_name.lower().replace("_plant", "").replace("_", " ").strip()
    df["plant_name_clean"] = df["plant_name"].str.lower().str.strip()
    
    row = df[df["plant_name_clean"] == clean_name]
    
    if row.empty:
        row = df[df["plant_name_clean"].str.contains(clean_name, na=False)]
    
    if row.empty:
        return {}
    
    return row.iloc[0].to_dict()


def get_all_plants() -> list:
    """Get list of all plants in database"""
    df = load_herbal_db()
    return df["plant_name"].tolist()


def search_plants(query: str) -> pd.DataFrame:
    """Search plants by name, uses, or symptoms"""
    df = load_herbal_db()
    q = query.lower()
    
    mask = (
        df["plant_name"].str.lower().str.contains(q, na=False) |
        df["medicinal_uses"].str.lower().str.contains(q, na=False) |
        df["symptoms"].str.lower().str.contains(q, na=False) |
        df["scientific_name"].str.lower().str.contains(q, na=False)
    )
    
    return df[mask]


# ─────────────────────────────────────────
# Safety Information
# ─────────────────────────────────────────

def get_safety_info(plant_name: str) -> dict:
    """Get safety information for a plant"""
    info = get_plant_info(plant_name)
    
    if not info:
        return {}
    
    pregnancy_risk = info.get("pregnancy_risk", "UNKNOWN")
    warnings = info.get("warnings", "")
    
    risk_map = {
        "SAFE": {"level": "SAFE", "color": "green", "emoji": "✅"},
        "CAUTION": {"level": "CAUTION", "color": "orange", "emoji": "⚠️"},
        "AVOID": {"level": "AVOID", "color": "red", "emoji": "🚫"},
    }
    
    risk_info = risk_map.get(
        pregnancy_risk,
        {"level": "UNKNOWN", "color": "gray", "emoji": "❓"},
    )
    
    return {
        "pregnancy_risk": pregnancy_risk,
        "pregnancy_color": risk_info["color"],
        "pregnancy_emoji": risk_info["emoji"],
        "warnings": warnings,
        "overall_level": risk_info["level"],
    }


# ─────────────────────────────────────────
# Symptom Checker
# ─────────────────────────────────────────

def get_herbs_for_symptoms(selected_symptoms: list) -> list:
    """Get herbs that match selected symptoms"""
    df = load_symptom_db()
    herb_scores = {}
    
    for symptom in selected_symptoms:
        row = df[df["symptom"].str.lower() == symptom.lower()]
        
        if not row.empty:
            herbs = row.iloc[0]["herbs"]
            description = row.iloc[0]["description"]
            
            for herb in herbs.split(","):
                herb = herb.strip()
                
                if herb not in herb_scores:
                    herb_scores[herb] = {"count": 0, "reasons": []}
                
                herb_scores[herb]["count"] += 1
                herb_scores[herb]["reasons"].append(f"{symptom}: {description}")
    
    sorted_herbs = sorted(
        herb_scores.items(),
        key=lambda x: x[1]["count"],
        reverse=True,
    )
    
    results = []
    for herb_name, data in sorted_herbs[:8]:
        plant_info = get_plant_info(herb_name)
        results.append({
            "herb_name": herb_name,
            "relevance": data["count"],
            "reason": data["reasons"][0] if data["reasons"] else "",
            "plant_info": plant_info,
        })
    
    return results


# ─────────────────────────────────────────
# 🔥 COMPLETE MULTILINGUAL LABELS DICTIONARY
# ─────────────────────────────────────────

# ─────────────────────────────────────────
# 🔥 COMPLETE MULTILINGUAL LABELS (FIXED)
# ─────────────────────────────────────────

LABELS = {
    "English": {
        # Scanner page (🔥 FIX)
        "scan_heading": "Plant Scanner",
        "upload_prompt": "Upload a plant image",
        "identify_btn": "Identify Plant",
        "confidence": "Confidence Score",

        # Library
        "info": "Info",
        "prep": "Preparation",
        "safety": "Safety",
        "dosage": "Dosage",
        "uses": "Medicinal Uses",
        "symptoms": "Symptoms",
        "source": "Source",
        "pdf": "Download PDF",
        "pregnancy": "Pregnancy Safety",
        "warnings": "Warnings",

        # UI
        "library_title": "📚 Ayurvedic Knowledge Library",
        "search_placeholder": "🔍 Search plants by name, uses, or symptoms...",
        "showing_plants": "Showing",
        "medicinal_plants": "medicinal plants",
        "no_results": "❌ No plants found. Try a different search term.",
        "view_details": "View Details",
    },

    "Hindi": {
        # Scanner page
        "scan_heading": "पौधा स्कैनर",
        "upload_prompt": "पौधे की तस्वीर अपलोड करें",
        "identify_btn": "पौधा पहचानें",
        "confidence": "विश्वास स्कोर",

        # Library
        "info": "जानकारी",
        "prep": "तैयारी",
        "safety": "सुरक्षा",
        "dosage": "खुराक",
        "uses": "औषधीय उपयोग",
        "symptoms": "लक्षण",
        "source": "स्रोत",
        "pdf": "पीडीएफ डाउनलोड करें",
        "pregnancy": "गर्भावस्था सुरक्षा",
        "warnings": "चेतावनी",

        # UI
        "library_title": "📚 आयुर्वेदिक ज्ञान पुस्तकालय",
        "search_placeholder": "🔍 नाम, उपयोग या लक्षण से पौधे खोजें...",
        "showing_plants": "दिखा रहे हैं",
        "medicinal_plants": "औषधीय पौधे",
        "no_results": "❌ कोई पौधे नहीं मिला।",
        "view_details": "विवरण देखें",
    },

    "Telugu": {
        # Scanner page
        "scan_heading": "మొక్క స్కానర్",
        "upload_prompt": "మొక్క చిత్రాన్ని అప్‌లోడ్ చేయండి",
        "identify_btn": "మొక్కను గుర్తించండి",
        "confidence": "విశ్వాస స్కోరు",

        # Library
        "info": "సమాచారం",
        "prep": "తయారీ",
        "safety": "భద్రత",
        "dosage": "మోతాదు",
        "uses": "ఔషధ ప్రయోజనాలు",
        "symptoms": "లక్షణాలు",
        "source": "మూలం",
        "pdf": "PDF డౌన్‌లోడ్",
        "pregnancy": "గర్భధారణ భద్రత",
        "warnings": "హెచ్చరికలు",

        # UI
        "library_title": "📚 ఆయుర్వేద జ్ఞాన లైబ్రరీ",
        "search_placeholder": "🔍 పేరు, ఉపయోగం లేదా లక్షణాల ద్వారా మొక్కలను వెతకండి...",
        "showing_plants": "చూపిస్తున్నారు",
        "medicinal_plants": "ఔషధ మొక్కలు",
        "no_results": "❌ మొక్కలు కనుగొనబడలేదు",
        "view_details": "వివరాలు చూడండి",
    }
}


def get_labels(language: str = "English") -> dict:
    return LABELS.get(language, LABELS["English"])


    """
    🔥 GET TRANSLATED LABELS FOR YOUR PAGE
    
    Usage:
        labels = get_labels("Hindi")
        st.write(labels["pregnancy"])  # Output: "गर्भावस्था सुरक्षा"
    
    Use this in your tabs:
        labels = get_labels(lang)
        tab_labels = [
            f"📖 {labels['info']}",
            f"⚠️ {labels['safety']}",
            f"🧪 {labels['prep']}"
        ]
        tab1, tab2, tab3 = st.tabs(tab_labels)
    """
    return LABELS.get(language, LABELS["English"])


# ─────────────────────────────────────────
# Chatbot (Optional)
# ─────────────────────────────────────────

def chatbot_answer(question: str) -> str:
    """Get chatbot answer for a question about plants"""
    q = question.lower()
    df = load_herbal_db()
    
    for _, row in df.iterrows():
        name = row["plant_name"].lower()
        
        if name in q:
            return (
                f"🌿 {row['plant_name']} ({row['scientific_name']})\n\n"
                f"Uses:\n{row['medicinal_uses']}\n\n"
                f"Symptoms: {row['symptoms']}\n\n"
                f"Dosage: {row['dosage']}\n\n"
                f"Warnings: {row['warnings']}"
            )
    
    return "No information found."