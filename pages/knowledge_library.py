"""
AyurVision AI+ - Knowledge Library Page
MULTILINGUAL - Tabs translate when language changes
"""

import streamlit as st
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.translations import get_text

# Translation Helper - CRITICAL
def t(key):
    """Get text in current language"""
    lang = st.session_state.get("language", "English")
    return get_text(key, lang)


# Plant Database
PLANTS_DATA = {
    "Amla": {
        "english": "Amla",
        "hindi": "आंवला",
        "telugu": "ఆంవల",
        "scientific": "Phyllanthus emblica",
        "sanskrit": "Amalaki",
        "best_season": "October - February",
        "region": "Uttar Pradesh, Himachal Pradesh, Gujarat, Rajasthan",
        "medicinal_uses": "Richest source of Vitamin C • Boosts immunity • Improves hair and skin • Aids digestion • Anti-aging properties",
        "preparation": "Powder with water, juice, pickled, dried fruit",
        "dosage": "1-2 teaspoons twice daily",
        "rasa": "Sour, astringent",
        "guna": "Light, dry",
        "veerya": "Cooling",
        "vipaka": "Sweet",
        "prabhava": "Strengthens all tissues",
        "pregnancy": "✅ Safe during pregnancy",
        "interactions": "May interact with blood thinners",
        "side_effects": "Mild constipation in excessive use"
    },
    "Neem": {
        "english": "Neem",
        "hindi": "नीम",
        "telugu": "నీమ",
        "scientific": "Azadirachta indica",
        "sanskrit": "Nimba",
        "best_season": "Year-round",
        "region": "India-wide",
        "medicinal_uses": "Antibacterial and antifungal • Purifies blood • Treats skin disorders • Anti-parasitic • Reduces inflammation",
        "preparation": "Leaf tea, powder, oil, paste",
        "dosage": "1-2 teaspoons of powder daily",
        "rasa": "Bitter",
        "guna": "Light, dry",
        "veerya": "Cooling",
        "vipaka": "Pungent",
        "prabhava": "Deep tissue purification",
        "pregnancy": "⚠️ Use with caution during pregnancy",
        "interactions": "May interact with immunosuppressants",
        "side_effects": "May cause mild nausea in sensitive individuals"
    },
    "Tulsi": {
        "english": "Tulsi (Holy Basil)",
        "hindi": "तुलसी",
        "telugu": "తులసి",
        "scientific": "Ocimum sanctum",
        "sanskrit": "Tulsi",
        "best_season": "May - October",
        "region": "India-wide, widely cultivated",
        "medicinal_uses": "Immune system booster • Relieves stress and anxiety • Cough and cold remedy • Anti-inflammatory • Promotes respiratory health",
        "preparation": "Fresh leaf tea, dried leaf decoction, supplements",
        "dosage": "2-3 cups of leaf tea daily",
        "rasa": "Pungent, bitter",
        "guna": "Light, dry",
        "veerya": "Warming",
        "vipaka": "Pungent",
        "prabhava": "Adaptogenic, reduces stress",
        "pregnancy": "✅ Safe in moderate amounts",
        "interactions": "May enhance blood thinning effects",
        "side_effects": "Generally well tolerated"
    }
}


def render():
    """Main Knowledge Library Page"""
    
    # 🔥 FORCE LANGUAGE DETECTION - THIS IS KEY!
    if "_lib_lang_key" not in st.session_state:
        st.session_state._lib_lang_key = st.session_state.get("language", "English")
    
    current_lang = st.session_state.get("language", "English")
    if st.session_state._lib_lang_key != current_lang:
        st.session_state._lib_lang_key = current_lang
        st.rerun()  # Force page refresh when language changes
    
    # Page title
    st.markdown(f"# {t('library_title')}")
    st.markdown("---")
    
    # Search
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input(
            t('search_plants'),
            placeholder=t('search_plants'),
            label_visibility="collapsed",
            key="lib_search"
        )
    
    # Get plants list
    plants_list = list(PLANTS_DATA.keys())
    
    if search_term:
        plants_list = [p for p in plants_list if search_term.lower() in p.lower()]
    
    if not plants_list:
        st.warning(t('no_results'))
        return
    
    # Select plant
    selected_plant = st.selectbox(
        t('all_plants'),
        plants_list,
        label_visibility="collapsed",
        key="plant_selector"
    )
    
    st.markdown("---")
    
    if selected_plant:
        show_plant_detail(selected_plant)


def show_plant_detail(plant_name):
    """Show detailed information about a plant"""
    
    plant_data = PLANTS_DATA[plant_name]
    language = st.session_state.get("language", "English")
    
    # Get plant names in different languages
    plant_display = plant_name
    if language == "Hindi":
        plant_display = plant_data.get("hindi", plant_name)
    elif language == "Telugu":
        plant_display = plant_data.get("telugu", plant_name)
    
    # Display plant name
    st.markdown(f"## 🌿 {plant_display}")
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.button(t('bookmark'), use_container_width=True, key=f"bm_{plant_name}")
    with col2:
        st.button(t('export_info'), use_container_width=True, key=f"exp_{plant_name}")
    with col3:
        st.button(t('qr_code'), use_container_width=True, key=f"qr_{plant_name}")
    with col4:
        st.button(t('speak_info'), use_container_width=True, key=f"sp_{plant_name}")
    
    st.markdown("---")
    
    # 🔥 CREATE TAB NAMES DYNAMICALLY EVERY TIME (THIS IS THE FIX!)
    # Don't hardcode tab names - call t() function each time
    tab_names = [
        f"📖 {t('info_tab')}",           # These will be English/Hindi/Telugu based on current language
        f"⚠️ {t('safety_tab')}",
        f"🧪 {t('prep_tab')}",
        f"🌍 {t('region_tab')}",
        f"💊 {t('dosage_tab')}",
        f"🌿 {t('similar_tab')}",
        f"🔗 {t('interactions_tab')}",
        f"📄 {t('pdf_tab')}"
    ]
    
    # Create tabs with translated names
    tabs = st.tabs(tab_names)
    
    # TAB 1: INFO
    with tabs[0]:
        st.subheader(f"📋 {t('info_tab')}")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**{t('english_name')}:** {plant_data['english']}")
            st.write(f"**{t('hindi_name')}:** {plant_data['hindi']}")
            st.write(f"**{t('telugu_name')}:** {plant_data['telugu']}")
        
        with col2:
            st.write(f"**{t('scientific_name')}:** {plant_data['scientific']}")
            st.write(f"**{t('sanskrit_name')}:** {plant_data['sanskrit']}")
        
        st.write(f"**{t('best_season')}:** {plant_data['best_season']}")
        st.write(f"**{t('region')}:** {plant_data['region']}")
        
        st.subheader(f"🧴 {t('medicinal_uses')}")
        st.write(plant_data['medicinal_uses'])
    
    # TAB 2: SAFETY
    with tabs[1]:
        st.subheader(f"⚠️ {t('safety_tab')}")
        
        st.warning(f"**{t('pregnancy_caution')}:** {plant_data['pregnancy']}")
        
        st.info(f"**{t('drug_interaction')}:** {plant_data['interactions']}")
        
        st.error(f"**{t('side_effects')}:** {plant_data['side_effects']}")
    
    # TAB 3: PREPARATION
    with tabs[2]:
        st.subheader(f"🧪 {t('prep_tab')}")
        st.write(f"**{t('preparation')}:**")
        st.write(plant_data['preparation'])
    
    # TAB 4: REGION
    with tabs[3]:
        st.subheader(f"📍 {t('region_tab')}")
        st.write(plant_data['region'])
        st.write(f"**{t('best_season')}:** {plant_data['best_season']}")
    
    # TAB 5: DOSAGE
    with tabs[4]:
        st.subheader(f"📏 {t('dosage_tab')}")
        st.write(f"**{t('dosage')}:** {plant_data['dosage']}")
    
    # TAB 6: SIMILAR PLANTS
    with tabs[5]:
        st.subheader(f"🌾 {t('similar_tab')}")
        st.info("Similar medicinal plants with comparable properties will be shown here")
    
    # TAB 7: INTERACTIONS
    with tabs[6]:
        st.subheader(f"⚠️ {t('interactions_tab')}")
        st.warning(f"**{t('drug_interaction')}:** {plant_data['interactions']}")
        st.error(f"**{t('side_effects')}:** {plant_data['side_effects']}")
    
    # TAB 8: AYURVEDIC PROPERTIES
    with tabs[7]:
        st.subheader(f"⚕️ {t('ayurvedic_properties')}")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**{t('rasa')}:** {plant_data['rasa']}")
            st.write(f"**{t('guna')}:** {plant_data['guna']}")
            st.write(f"**{t('veerya')}:** {plant_data['veerya']}")
        
        with col2:
            st.write(f"**{t('vipaka')}:** {plant_data['vipaka']}")
            st.write(f"**{t('prabhava')}:** {plant_data['prabhava']}")
    
    # Download PDF
    st.markdown("---")
    st.subheader(f"📄 {t('download_pdf')}")
    st.button(f"⬇️ {t('download_pdf')}", use_container_width=True, key=f"pdf_{plant_name}")


if __name__ == "__main__":
    render()