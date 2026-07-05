"""
AyurVision AI+
Real-Time Medicinal Plant Scanner and Ayurvedic Knowledge System
MCA Final Year Project — St Ann's College for Women, Hyderabad
"""

import streamlit as st
import os, sys, time, random
from datetime import date, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.database import init_db, login_user, register_user, update_language
from utils.herbal_knowledge import get_labels 
from utils.translations import get_text

# ─────────────────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AyurVision AI+",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────
# Session State Defaults
# ─────────────────────────────────────────────────────────
def t(key):
    """Get text in current language"""
    return get_text(key, st.session_state.language)
defaults = {
    "logged_in":        False,
    "username":         "",
    "language":         "English",
    "page":             "Home",
    "chat_msgs":        [],
    "guest_mode":       False,
    "login_tab":        "Login",
    "show_login":       True,
    "dark_mode":        False,
    "voice_enabled":    False,
    "notif_enabled":    True,
    "scan_streak":      0,
    "total_scans":      0,
    "bookmarks":        [],
    "session_scans":    [],   # list of plant names scanned this session
    "achievements":     [],
    "last_scan_date":   None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────────────────
# Theme Variables
# ─────────────────────────────────────────────────────────

DARK  = st.session_state.dark_mode
BG    = "#0F1C14"        if DARK else "#EAF4EC"
BG2   = "#162310"        if DARK else "#FDF8F0"
CARD  = "#1E2D1E"        if DARK else "#FFFFFF"
TEXT  = "#E8F5E0"        if DARK else "#1A1A1A"
MUTED = "#7AAF85"        if DARK else "#6B7A6D"
BORDER= "#2D5A3D"        if DARK else "#D5E8D4"

# ─────────────────────────────────────────────────────────
# Global CSS
# ─────────────────────────────────────────────────────────

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {{
    --green-deep:   #0D2B1A;
    --green-dark:   #145A32;
    --green-mid:    #1E8449;
    --green-light:  #27AE60;
    --green-soft:   #A9DFBF;
    --gold:         #D4A017;
    --gold-light:   #F0C040;
    --bg:           {BG};
    --bg2:          {BG2};
    --card:         {CARD};
    --text:         {TEXT};
    --muted:        {MUTED};
    --border:       {BORDER};
    --shadow:       0 8px 32px rgba(13,43,26,0.18);
    --shadow-lg:    0 20px 60px rgba(13,43,26,0.25);
}}

html, body, [data-testid="stAppViewContainer"] {{
    font-family: 'DM Sans', sans-serif;
    background: var(--bg) !important;
    color: var(--text) !important;
}}

[data-testid="stSidebarNav"] {{ display: none; }}
#MainMenu {{ visibility: hidden; }}
footer    {{ visibility: hidden; }}
header    {{ visibility: hidden; }}

.stApp {{
    background: {'linear-gradient(160deg,#0F1C14,#162310,#0D1A10)' if DARK else 'linear-gradient(160deg,#EAF4EC,#FDF8F0,#E8F5E9)'} !important;
    min-height: 100vh;
}}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg,#0A1A0F 0%,#122A1C 100%) !important;
    border-right: 1px solid #1E3D28 !important;
}}
[data-testid="stSidebar"] * {{ color: #C8E6C9 !important; }}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {{ color: #F0C040 !important; }}
[data-testid="stSidebar"] hr {{ border-color: #1E3D28 !important; }}
[data-testid="stSidebar"] .stButton > button {{
    background: linear-gradient(135deg,#1E8449,#145A32) !important;
    color: white !important; border: 1px solid #2D8A50 !important;
    border-radius: 8px !important; font-weight: 600 !important;
    transition: all 0.2s !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
    background: linear-gradient(135deg,#27AE60,#1E8449) !important;
    transform: translateY(-1px) !important;
}}

/* Inputs */
.stTextInput > div > div > input {{
    background: var(--card) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
    border: 1px solid var(--border) !important;
}}
.stSelectbox > div > div {{
    background: var(--card) !important;
    border-radius: 10px !important;
}}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{
    background: var(--card);
    border-radius: 12px; padding: 4px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    gap: 4px;
}}
.stTabs [data-baseweb="tab"] {{
    border-radius: 8px !important; font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important; color: var(--muted) !important;
    padding: 8px 14px !important;
}}
.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg,#1E8449,#145A32) !important;
    color: white !important;
}}

/* ── Cards ── */
.metric-card {{
    background: var(--card); border-radius: 16px; padding: 22px 18px;
    text-align: center; box-shadow: 0 4px 16px rgba(0,0,0,0.1);
    border-top: 3px solid var(--green-mid);
    transition: transform 0.2s, box-shadow 0.2s; height: 100%;
}}
.metric-card:hover {{ transform: translateY(-4px); box-shadow: var(--shadow); }}
.metric-value {{
    font-family: 'Playfair Display', serif;
    font-size: 34px; font-weight: 900; color: var(--green-dark); line-height:1;
}}
.metric-label {{
    font-size: 12px; font-weight: 600; color: var(--muted);
    text-transform: uppercase; letter-spacing: 0.07em; margin-top:4px;
}}

.feature-card {{
    background: var(--card); border-radius: 14px; padding: 16px 18px;
    border-left: 4px solid var(--green-mid); margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    display: flex; align-items: center; gap: 12px; transition: all 0.2s;
}}
.feature-card:hover {{ border-left-color: var(--gold); transform: translateX(4px); }}
.feature-title {{ font-weight: 600; color: var(--green-deep); font-size:14px; }}
.feature-desc  {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}

.quick-card {{
    background: var(--card); border-radius: 16px; padding: 24px 18px;
    text-align: center; box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    cursor: pointer; transition: all 0.25s; border: 2px solid transparent; height: 100%;
}}
.quick-card:hover {{ border-color: var(--green-mid); transform: translateY(-6px); box-shadow: var(--shadow-lg); }}
.qc-icon  {{ font-size: 36px; margin-bottom: 10px; }}
.qc-title {{ font-weight: 700; color: var(--green-deep); font-size: 15px; }}
.qc-desc  {{ font-size: 11px; color: var(--muted); margin-top: 3px; }}

.plant-spotlight {{
    background: {'rgba(39,174,96,0.1)' if DARK else 'linear-gradient(135deg,#F0FFF4,#E8F5E9)'};
    border-radius: 12px; padding: 14px 16px; border: 1px solid {'#2D5A3D' if DARK else '#C8E6C9'};
    margin-bottom: 9px; transition: all 0.2s;
}}
.plant-spotlight:hover {{ transform: scale(1.01); box-shadow: var(--shadow); }}

.hero-banner {{
    background: linear-gradient(135deg,#0D2B1A 0%,#145A32 60%,#1A6B3A 100%);
    border-radius: 20px; padding: 50px 46px; color: white;
    position: relative; overflow: hidden; box-shadow: var(--shadow-lg);
}}
.hero-banner::before {{
    content:''; position:absolute; top:-60px; right:-60px;
    width:260px; height:260px; border-radius:50%;
    background:rgba(39,174,96,0.13);
}}
.hero-banner h1 {{
    font-family:'Playfair Display',serif; font-size:40px; font-weight:900;
    margin:0 0 10px; line-height:1.15;
}}
.hero-sub {{ font-size:15px; opacity:0.85; max-width:520px; line-height:1.65; font-weight:300; }}
.hero-badge {{
    display:inline-block; background:rgba(212,160,23,0.22);
    border:1px solid #D4A017; color:#F0C040; border-radius:20px;
    padding:3px 13px; font-size:11px; font-weight:600;
    letter-spacing:0.05em; margin-bottom:14px;
}}

.section-heading {{ font-family:'Playfair Display',serif; font-size:21px; font-weight:700; color:var(--green-deep); margin-bottom:2px; }}
.section-sub {{ font-size:12px; color:var(--muted); margin-bottom:18px; }}

.tip-card {{
    background: linear-gradient(135deg,{'#1A2D1A' if DARK else '#F0FFF4'},{'#162310' if DARK else '#E8F5E9'});
    border-radius:14px; padding:20px 22px;
    border:1px solid {'#2D5A3D' if DARK else '#C8E6C9'};
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
}}
.tip-card .tip-label {{
    font-size:10px; font-weight:700; letter-spacing:0.1em;
    color:var(--green-mid); text-transform:uppercase; margin-bottom:6px;
}}
.tip-card .tip-text {{
    font-size:15px; line-height:1.65; color:var(--text); font-style:italic;
}}

.achievement-badge {{
    display:inline-flex; align-items:center; gap:6px;
    background:{'rgba(212,160,23,0.15)' if DARK else 'rgba(212,160,23,0.1)'};
    border:1px solid #D4A017; border-radius:20px;
    padding:5px 14px; font-size:12px; font-weight:600; color:#D4A017;
    margin:3px;
}}

.search-result-item {{
    background:var(--card); border-radius:10px; padding:12px 16px;
    border:1px solid var(--border); margin-bottom:7px;
    display:flex; align-items:center; gap:12px;
    transition:all 0.2s; cursor:pointer;
}}
.search-result-item:hover {{ border-color:var(--green-mid); transform:translateX(4px); }}

.stat-ring {{
    background:var(--card); border-radius:14px; padding:18px;
    text-align:center; border:1px solid var(--border);
    box-shadow:0 2px 10px rgba(0,0,0,0.06);
}}

.potd-card {{
    background: linear-gradient(135deg,#0D2B1A,#1A6B3A);
    border-radius:18px; padding:28px 26px; color:white;
    box-shadow: var(--shadow-lg); position:relative; overflow:hidden;
}}
.potd-card::after {{
    content:''; position:absolute; bottom:-30px; right:-30px;
    width:150px; height:150px; border-radius:50%;
    background:rgba(240,192,64,0.12);
}}

.info-box {{
    background:{'rgba(39,174,96,0.08)' if DARK else 'linear-gradient(135deg,#E8F5E9,#F1F8E9)'};
    border-radius:12px; padding:13px 17px;
    border-left:4px solid var(--green-light);
    font-size:13px; color:var(--green-deep); margin:8px 0;
}}

.sidebar-profile {{
    background:rgba(255,255,255,0.07); border-radius:12px;
    padding:13px 14px; text-align:center;
    border:1px solid rgba(255,255,255,0.1); margin-bottom:8px;
}}
.sidebar-avatar {{
    width:48px; height:48px; border-radius:50%;
    background:linear-gradient(135deg,#27AE60,#D4A017);
    display:flex; align-items:center; justify-content:center;
    font-size:20px; margin:0 auto 7px;
    box-shadow:0 4px 12px rgba(0,0,0,0.3);
}}

.app-footer {{
    text-align:center; padding:26px 0 14px;
    font-size:12px; color:var(--muted);
    border-top:1px solid var(--border); margin-top:40px;
}}
</style>
""", unsafe_allow_html=True)

init_db()

# ─────────────────────────────────────────────────────────
# Plant of the Day Data
# ─────────────────────────────────────────────────────────

POTD_LIST = [
    {"name":"Tulsi",       "latin":"Ocimum sanctum",      "emoji":"🌱",
     "uses":"Immunity, respiratory relief, stress reduction",
     "tip":"Chew 5 fresh leaves on an empty stomach every morning."},
    {"name":"Neem",        "latin":"Azadirachta indica",  "emoji":"🍃",
     "uses":"Skin purification, antibacterial, blood detox",
     "tip":"Apply neem paste on skin or brew neem tea for internal cleansing."},
    {"name":"Turmeric",    "latin":"Curcuma longa",        "emoji":"🌼",
     "uses":"Anti-inflammatory, joint health, wound healing",
     "tip":"Mix ½ tsp in warm milk with black pepper to boost absorption."},
    {"name":"Ashwagandha", "latin":"Withania somnifera",   "emoji":"🌿",
     "uses":"Adaptogen, energy, thyroid support, anxiety relief",
     "tip":"Take ½ tsp ashwagandha powder in warm milk before bed."},
    {"name":"Amla",        "latin":"Phyllanthus emblica",  "emoji":"🍀",
     "uses":"Vitamin C powerhouse, digestion, hair & skin health",
     "tip":"Drink fresh amla juice in the morning for maximum benefits."},
    {"name":"Brahmi",      "latin":"Bacopa monnieri",      "emoji":"🌾",
     "uses":"Memory boost, brain health, anxiety, ADHD",
     "tip":"Mix brahmi powder in coconut oil for scalp massage."},
    {"name":"Giloy",       "latin":"Tinospora cordifolia", "emoji":"🌀",
     "uses":"Immunity, fever, diabetes management, digestion",
     "tip":"Boil giloy stem in water and drink on an empty stomach."},
]

def get_plant_of_day():
    idx = date.today().toordinal() % len(POTD_LIST)
    return POTD_LIST[idx]

# ─────────────────────────────────────────────────────────
# Daily Ayurvedic Tips
# ─────────────────────────────────────────────────────────

DAILY_TIPS = [
    ("🌅", "Morning Ritual",     "Drink a glass of warm water with lemon and a pinch of turmeric to kickstart digestion and detoxify your system."),
    ("🍵", "Herbal Tea",         "Replace your morning tea with tulsi-ginger decoction. It clears respiratory passages and boosts immunity naturally."),
    ("🌙", "Sleep Hygiene",      "Massage your feet with warm sesame oil (Padabhyanga) before bed. It calms Vata and promotes deep restful sleep."),
    ("🧘", "Yoga & Pranayama",   "Practice Anulom Vilom (alternate nostril breathing) for 10 minutes daily to balance your doshas and reduce stress."),
    ("🥗", "Seasonal Eating",    "Ayurveda recommends eating fresh seasonal produce. Avoid refrigerated and processed foods as they diminish Agni (digestive fire)."),
    ("💧", "Copper Vessel Water","Store drinking water overnight in a copper vessel. Copper has natural antimicrobial properties and balances all three doshas."),
    ("🌿", "Oil Pulling",        "Swish 1 tablespoon of sesame or coconut oil in your mouth for 15–20 minutes every morning to remove oral toxins."),
]

def get_tip_of_day():
    idx = date.today().toordinal() % len(DAILY_TIPS)
    return DAILY_TIPS[idx]

# ─────────────────────────────────────────────────────────
# Achievement System
# ─────────────────────────────────────────────────────────

ALL_ACHIEVEMENTS = [
    ("🌱", "First Scan",       "Scanned your first plant"),
    ("🔬", "Plant Explorer",   "Scanned 5 different plants"),
    ("📚", "Herb Scholar",     "Scanned 10 different plants"),
    ("⭐", "Bookmarker",       "Saved your first bookmark"),
    ("🏆", "Ayur Champion",    "Reached a 7-day scan streak"),
    ("💬", "Chat Master",      "Asked 10 chatbot questions"),
    ("📄", "Report Builder",   "Downloaded your first PDF"),
    ("🌙", "Night Healer",     "Used the app after 9 PM"),
]

def check_achievements():
    earned = []
    ns = st.session_state
    if ns.total_scans >= 1:   earned.append(ALL_ACHIEVEMENTS[0])
    if ns.total_scans >= 5:   earned.append(ALL_ACHIEVEMENTS[1])
    if ns.total_scans >= 10:  earned.append(ALL_ACHIEVEMENTS[2])
    if len(ns.bookmarks) >= 1: earned.append(ALL_ACHIEVEMENTS[3])
    if ns.scan_streak >= 7:   earned.append(ALL_ACHIEVEMENTS[4])
    if datetime.now().hour >= 21: earned.append(ALL_ACHIEVEMENTS[7])
    st.session_state.achievements = earned
    return earned

# ─────────────────────────────────────────────────────────
# Plant Search Data
# ─────────────────────────────────────────────────────────

PLANT_SEARCH_DB = [
    ("Tulsi",       "Holy Basil",    "Immunity, Respiratory, Stress"),
    ("Neem",        "Azadirachta",   "Skin, Antibacterial, Fever"),
    ("Turmeric",    "Curcuma longa", "Inflammation, Joints, Wounds"),
    ("Ashwagandha", "Withania",      "Adaptogen, Energy, Anxiety"),
    ("Amla",        "Gooseberry",    "Vitamin C, Hair, Digestion"),
    ("Brahmi",      "Bacopa",        "Memory, Brain, Anxiety"),
    ("Giloy",       "Tinospora",     "Immunity, Fever, Diabetes"),
    ("Aloe Vera",   "Aloe barbadensis","Skin, Digestion, Burns"),
    ("Ginger",      "Zingiber",      "Digestion, Nausea, Cold"),
    ("Moringa",     "Moringa oleifera","Nutrition, Diabetes, Energy"),
    ("Shatavari",   "Asparagus",     "Women's health, Hormones"),
    ("Triphala",    "Three fruits",  "Digestion, Detox, Eye health"),
]


# ════════════════════════════════════════════════════════
# LOGIN PAGE
# ════════════════════════════════════════════════════════

def page_login():
    st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg,#061209 0%,#0D2B1A 50%,#061209 100%) !important; }
    [data-testid="stSidebar"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.35, 1])

    with mid:
        st.markdown("""
        <div style="text-align:center; padding:24px 0 12px;">
            <div style="font-size:58px; display:inline-block; animation:sway 3s ease-in-out infinite;">🌿</div>
            <h1 style="font-family:'Playfair Display',serif; font-size:30px; font-weight:900;
                       color:#FDF8F0; margin:10px 0 4px;">AyurVision AI+</h1>
            <p style="color:#A9DFBF; font-size:13px; margin:0 0 12px;">
                Real-Time Medicinal Plant Scanner &amp; Ayurvedic Intelligence
            </p>
            <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:4px;">
                <span style="background:rgba(39,174,96,0.2);border:1px solid #27AE60;color:#A9DFBF;
                             border-radius:20px;padding:3px 11px;font-size:11px;font-weight:600;">🔬 AI Scanner</span>
                <span style="background:rgba(212,160,23,0.2);border:1px solid #D4A017;color:#F0C040;
                             border-radius:20px;padding:3px 11px;font-size:11px;font-weight:600;">⚡ 87% Accuracy</span>
                <span style="background:rgba(39,174,96,0.2);border:1px solid #27AE60;color:#A9DFBF;
                             border-radius:20px;padding:3px 11px;font-size:11px;font-weight:600;">🌐 3 Languages</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Card wrapper
        st.markdown("""<div style="background:rgba(255,255,255,0.97);border-radius:22px;
                    padding:36px 38px 28px;box-shadow:0 30px 80px rgba(0,0,0,0.55);margin-top:12px;">
        """, unsafe_allow_html=True)

        t1, t2 = st.columns(2)
        with t1:
            if st.button("🔑  Login", use_container_width=True,
                         type="primary" if st.session_state.login_tab=="Login" else "secondary"):
                st.session_state.login_tab = "Login"; st.rerun()
        with t2:
            if st.button("📝  Register", use_container_width=True,
                         type="primary" if st.session_state.login_tab=="Register" else "secondary"):
                st.session_state.login_tab = "Register"; st.rerun()

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        if st.session_state.login_tab == "Login":
            st.markdown("<h3 style='font-family:Playfair Display,serif;color:#0D2B1A;margin:0 0 16px;'>Welcome back 👋</h3>", unsafe_allow_html=True)
            username = st.text_input("👤 Username", placeholder="Enter username", key="li_user")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter password", key="li_pass")
            st.checkbox("Remember me", key="remember_me")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

            if st.button("🚀 Login to AyurVision", use_container_width=True, type="primary", key="do_login"):
                if not username or not password:
                    st.error("Please fill in all fields.")
                else:
                    with st.spinner("Authenticating..."):
                        time.sleep(0.35)
                        result = login_user(username, password)
                    if result["success"]:
                        st.session_state.logged_in  = True
                        st.session_state.username   = result["username"]
                        st.session_state.show_login = False
                        st.session_state.guest_mode = False
                        st.balloons()
                        st.success(f"Welcome back, {result['username']}! 🌿")
                        time.sleep(0.7); st.rerun()
                    else:
                        st.error(f"❌ {result['message']}")

            st.markdown("""<div style="background:#E8F5E9;border-radius:9px;padding:9px 13px;
                        font-size:12px;color:#2D6A4F;margin-top:10px;border-left:3px solid #27AE60;">
                🧪 <strong>Demo:</strong> username <code>demo</code> · password <code>demo123</code>
            </div>""", unsafe_allow_html=True)

        else:
            st.markdown("<h3 style='font-family:Playfair Display,serif;color:#0D2B1A;margin:0 0 16px;'>Create account ✨</h3>", unsafe_allow_html=True)
            new_user  = st.text_input("👤 Username",         placeholder="Choose a username",  key="reg_user")
            new_email = st.text_input("📧 Email",            placeholder="your@email.com",     key="reg_email")
            new_pass  = st.text_input("🔒 Password",         type="password", placeholder="Min 6 chars", key="reg_pass")
            new_pass2 = st.text_input("🔒 Confirm Password", type="password", placeholder="Repeat",      key="reg_pass2")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

            if st.button("🌱 Create My Account", use_container_width=True, type="primary", key="do_reg"):
                if not all([new_user, new_email, new_pass, new_pass2]):
                    st.error("Please fill in all fields.")
                elif new_pass != new_pass2:
                    st.error("Passwords do not match.")
                elif len(new_pass) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    with st.spinner("Creating account..."):
                        time.sleep(0.35)
                        result = register_user(new_user, new_pass, new_email)
                    if result["success"]:
                        st.success("🎉 Account created! Please login.")
                        st.session_state.login_tab = "Login"
                        time.sleep(1); st.rerun()
                    else:
                        st.error(f"❌ {result['message']}")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        if st.button("👁️  Continue as Guest  →", use_container_width=True, key="guest_btn"):
            st.session_state.guest_mode = True
            st.session_state.show_login = False
            st.rerun()

        st.markdown("""<div style="text-align:center;font-size:11px;color:#A9DFBF;margin-top:14px;padding-bottom:18px;">
            🔒 Secure · 🌿 Herbal Knowledge · 🏛️ St Ann's College for Women, Hyderabad
        </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:14px 0 8px;">
            <span style="font-size:34px;">🌿</span>
            <h2 style="font-family:'Playfair Display',serif;margin:4px 0 2px;color:#F0C040 !important;font-size:19px;">
                AyurVision AI+
            </h2>
            <p style="font-size:11px;color:#A9DFBF !important;margin:0;">Ayurvedic Intelligence System</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Dark mode toggle
        dm_label = "☀️ Light Mode" if st.session_state.dark_mode else "🌙 Dark Mode"
        if st.button(dm_label, use_container_width=True, key="toggle_dark"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

        # Language
        lang = st.selectbox(
            t("language"),
            ["English", "Hindi", "Telugu"],
            index=["English", "Hindi", "Telugu"].index(st.session_state.language),
            key="lang_selector"
        )

        if lang != st.session_state.language:
            st.session_state.language = lang
            if st.session_state.logged_in:
                update_language(st.session_state.username, lang)
            st.rerun()

        st.markdown("---")
        st.markdown("<p style='font-size:10px;font-weight:700;letter-spacing:0.1em;color:#6BAF8A !important;margin-bottom:7px;'>NAVIGATION</p>", unsafe_allow_html=True)

        nav_items = [
            ("🏠", "Home", t("home")),
            ("🔬", "Scanner", t("scanner")),
            ("🩺", "Symptoms", t("symptoms")),
            ("💬", "Chatbot", t("chatbot")),
            ("📚", "Library", t("library")),
            ("👤", "Dashboard", t("dashboard")),
            ("⚙️", "Settings", t("settings")),
        ]

        for icon, key, label in nav_items:
            if st.button(f"{icon}  {label}", key=f"nav_{key}", use_container_width=True):
                st.session_state.page = key
                st.rerun()

        st.markdown("---")

        if st.session_state.logged_in:
            initial = st.session_state.username[0].upper()
            st.markdown(f"""
            <div class="sidebar-profile">
                <div class="sidebar-avatar">{initial}</div>
                <div style="font-weight:600;font-size:13px;color:white !important;">{st.session_state.username}</div>
                <div style="font-size:11px;color:#A9DFBF !important;margin-top:2px;">✅ Logged In</div>
                <div style="font-size:11px;color:#F0C040 !important;margin-top:3px;">
                    🔥 {st.session_state.scan_streak} day streak &nbsp;·&nbsp; 📊 {st.session_state.total_scans} scans
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
                for k in ["logged_in","username","scan_result","uploaded_image",
                          "last_image_id","voice_enabled","last_spoken_plant"]:
                    st.session_state.pop(k, None)
                st.session_state.logged_in  = False
                st.session_state.show_login = True
                st.rerun()

        elif st.session_state.guest_mode:
            st.markdown("""
            <div style="background:rgba(255,255,255,0.05);border-radius:10px;padding:11px;
                        text-align:center;border:1px dashed rgba(255,255,255,0.13);">
                <div style="font-size:18px;">👁️</div>
                <div style="font-size:12px;color:white !important;font-weight:600;">Guest Mode</div>
                <div style="font-size:10px;color:#A9DFBF !important;">Limited features</div>
            </div>""", unsafe_allow_html=True)
            st.markdown("<div style='height:7px'></div>", unsafe_allow_html=True)
            if st.button("🔑 Login / Register", use_container_width=True, key="guest_login"):
                st.session_state.show_login = True
                st.session_state.guest_mode = False
                st.rerun()

        st.markdown("---")
        st.markdown("""<div style="text-align:center;font-size:10px;color:#6BAF8A !important;line-height:1.8;">
            AyurVision AI+ v2.0<br>MCA Project 2024–26<br>
            <strong style="color:#A9DFBF !important;">St Ann's College for Women</strong><br>Hyderabad
        </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
# SETTINGS PAGE  (new)
# ════════════════════════════════════════════════════════

def page_settings():
    st.markdown(f"<div class='section-heading'>⚙️ {t('settings_title')}</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Customise your AyurVision experience</div>", unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎨 Display")
        dm = st.toggle("Dark Mode", value=st.session_state.dark_mode, key="s_dm")
        if dm != st.session_state.dark_mode:
            st.session_state.dark_mode = dm; st.rerun()

        st.subheader("🔊 Audio")
        ve = st.toggle("Enable Voice Narration", value=st.session_state.voice_enabled, key="s_voice")
        st.session_state.voice_enabled = ve

        st.subheader("🌐 Language")
        lang = st.selectbox("Preferred Language", ["English","Hindi","Telugu"],
                            index=["English","Hindi","Telugu"].index(st.session_state.language), key="s_lang")
        if lang != st.session_state.language:
            st.session_state.language = lang

            if st.session_state.logged_in:
                update_language(st.session_state.username, lang)

            st.rerun()    

    with col2:
        st.subheader("🔔 Notifications")
        st.toggle("Enable Notifications", value=st.session_state.notif_enabled, key="s_notif")

        st.subheader("📊 Privacy")
        st.toggle("Save Scan History",    value=True,  key="s_hist")
        st.toggle("Share Anonymous Data", value=False, key="s_anon")

        st.subheader("🗂️ Data")
        if st.button("🗑️ Clear Session Scans", use_container_width=True):
            st.session_state.session_scans = []
            st.success("Session scan history cleared.")
        if st.button("⭐ Clear Bookmarks", use_container_width=True):
            st.session_state.bookmarks = []
            st.success("Bookmarks cleared.")

    st.markdown("---")
    st.subheader("📱 About AyurVision AI+")
    st.markdown("""
    <div class="info-box">
        <strong>Version:</strong> 2.0 &nbsp;|&nbsp;
        <strong>Build:</strong> 2025 &nbsp;|&nbsp;
        <strong>Model:</strong> MobileNetV2 Transfer Learning<br>
        <strong>Plants:</strong> 30+ medicinal species &nbsp;|&nbsp;
        <strong>Knowledge Base:</strong> 5000+ years of Ayurvedic texts<br><br>
        Developed by MCA Final Year Students at St Ann's College for Women, Hyderabad.
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
# HOME PAGE
# ════════════════════════════════════════════════════════

def page_home():
    username = st.session_state.username
    is_guest = st.session_state.guest_mode

    # Hero
    greeting = f"Welcome back, {username}! 🌿" if username else "Discover the Power of Ayurveda 🌿"
    st.markdown(f"""
    <div class="hero-banner">
        <div class="hero-badge">✦ AI-POWERED AYURVEDIC INTELLIGENCE · v2.0</div>
        <h1>{greeting}</h1>
        <p class="hero-sub">Identify medicinal plants instantly, explore 5000+ years of Ayurvedic wisdom,
        and get personalised herbal health insights — all in one powerful platform.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

    # Metrics
    m1,m2,m3,m4 = st.columns(4)
    for col,(val,lab,icon) in zip([m1,m2,m3,m4],[
        ("30+","Medicinal Plants","🌿"),("87%","AI Accuracy","🎯"),
        ("5000+","Years of Ayurveda","📜"),("3","Languages","🌐")]):
        col.markdown(f"""<div class="metric-card">
            <div style="font-size:26px;margin-bottom:5px;">{icon}</div>
            <div class="metric-value">{val}</div>
            <div class="metric-label">{lab}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # Guest warning
    if is_guest:
        st.markdown("""<div class="info-box">
            ℹ️ <strong>Guest Mode:</strong> Scan history, bookmarks & PDF downloads require an account.
        </div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── GLOBAL PLANT SEARCH (new) ──
    st.markdown("<div class='section-heading'>🔍 Search Medicinal Plants</div>", unsafe_allow_html=True)
    search_q = st.text_input("", placeholder="Type a plant name, condition or Sanskrit term…", key="home_search",
                             label_visibility="collapsed")

    if search_q.strip():
        results = [p for p in PLANT_SEARCH_DB
                   if search_q.lower() in p[0].lower()
                   or search_q.lower() in p[1].lower()
                   or search_q.lower() in p[2].lower()]
        if results:
            for name, latin, uses in results:
                st.markdown(f"""<div class="search-result-item">
                    <span style="font-size:22px;">🌿</span>
                    <div>
                        <strong style="color:var(--green-dark);">{name}</strong>
                        <span style="color:var(--muted);font-size:12px;margin-left:8px;">({latin})</span>
                        <div style="font-size:12px;color:var(--muted);margin-top:2px;">{uses}</div>
                    </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No plants found. Try 'tulsi', 'fever', or 'immunity'.")
    else:
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # ── Quick Actions ──
    st.markdown("<div class='section-heading'>🚀 Quick Actions</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Jump straight into what you need</div>", unsafe_allow_html=True)

    qa_cols = st.columns(4)
    for col,(icon,title,pg,desc) in zip(qa_cols,[
       ("🔬", t("scan_plant"), "Scanner", t("scan_desc")),
       ("🩺", t("check_symptoms"), "Symptoms", t("symptoms_desc")),
       ("💬", t("ask_chatbot"), "Chatbot", t("chatbot_desc")),
       ("📚", t("browse_library"), "Library", t("library_desc")),]):
        with col:
            st.markdown(f"""<div class="quick-card">
                <div class="qc-icon">{icon}</div>
                <div class="qc-title">{title}</div>
                <div class="qc-desc">{desc}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Go →", key=f"qa_{pg}", use_container_width=True):
                st.session_state.page = pg; st.rerun()

    st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)

    # ── Three-column middle section ──
    left, mid, right = st.columns([1.1, 0.85, 1.05])

    with left:
        # Daily tip
        emoji, title, tip = get_tip_of_day()
        st.markdown("<div class='section-heading' style='font-size:18px;'>💡 Ayurvedic Tip of the Day</div>", unsafe_allow_html=True)
        st.markdown(f"""<div class="tip-card">
            <div class="tip-label">{emoji} {title}</div>
            <div class="tip-text">"{tip}"</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

        # Features list
        st.markdown("<div class='section-heading' style='font-size:18px;'>✨ Features</div>", unsafe_allow_html=True)
        for icon,title,desc in [
            ("🔬","AI Plant Scanner",    "87%+ accuracy on 30+ species"),
            ("⚠️","Safety Engine",       "Pregnancy & dosage warnings"),
            ("🩺","Symptom Checker",     "Match symptoms to herbs"),
            ("🔊","Voice Narration",     "Listen in 3 languages"),
            ("📄","PDF Reports",         "Download plant profiles"),
            ("⭐","Bookmarks",           "Save your favourite plants"),
            ("📊","Dosage Calculator",   "Weight-based herb dosing"),
            ("🔗","QR Code Sharing",     "Share plant info instantly"),
        ]:
            st.markdown(f"""<div class="feature-card">
                <span style="font-size:19px;">{icon}</span>
                <div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-desc">{desc}</div>
                </div>
            </div>""", unsafe_allow_html=True)

    with mid:
        # Plant of the Day
        potd = get_plant_of_day()
        st.markdown("<div class='section-heading' style='font-size:18px;'>🌿 Plant of the Day</div>", unsafe_allow_html=True)
        st.markdown(f"""<div class="potd-card">
            <div style="font-size:40px;margin-bottom:8px;">{potd['emoji']}</div>
            <div style="font-family:'Playfair Display',serif;font-size:22px;font-weight:800;margin-bottom:2px;">{potd['name']}</div>
            <div style="font-size:12px;opacity:0.7;font-style:italic;margin-bottom:12px;">{potd['latin']}</div>
            <div style="font-size:13px;opacity:0.9;margin-bottom:10px;">💊 {potd['uses']}</div>
            <div style="background:rgba(255,255,255,0.1);border-radius:10px;padding:10px 12px;font-size:12px;opacity:0.85;">
                💡 <em>{potd['tip']}</em>
            </div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

        # User stats (if logged in)
        if st.session_state.logged_in:
            st.markdown("<div class='section-heading' style='font-size:18px;'>📊 Your Stats</div>", unsafe_allow_html=True)
            s1,s2 = st.columns(2)
            s1.markdown(f"""<div class="stat-ring">
                <div style="font-size:26px;font-weight:800;color:var(--green-dark);">{st.session_state.total_scans}</div>
                <div style="font-size:11px;color:var(--muted);">Total Scans</div>
            </div>""", unsafe_allow_html=True)
            s2.markdown(f"""<div class="stat-ring">
                <div style="font-size:26px;font-weight:800;color:#D4A017;">🔥{st.session_state.scan_streak}</div>
                <div style="font-size:11px;color:var(--muted);">Day Streak</div>
            </div>""", unsafe_allow_html=True)
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            s3,s4 = st.columns(2)
            s3.markdown(f"""<div class="stat-ring">
                <div style="font-size:26px;font-weight:800;color:var(--green-dark);">{len(st.session_state.bookmarks)}</div>
                <div style="font-size:11px;color:var(--muted);">Bookmarks</div>
            </div>""", unsafe_allow_html=True)
            s4.markdown(f"""<div class="stat-ring">
                <div style="font-size:26px;font-weight:800;color:var(--green-dark);">{len(st.session_state.session_scans)}</div>
                <div style="font-size:11px;color:var(--muted);">This Session</div>
            </div>""", unsafe_allow_html=True)

    with right:
        # Plant spotlight
        st.markdown("<div class='section-heading' style='font-size:18px;'>🌱 Plant Spotlight</div>", unsafe_allow_html=True)
        for icon,name,desc in [
            ("🌱","Tulsi",       "Holy Basil · Immunity, Stress, Respiratory"),
            ("🍃","Neem",        "Azadirachta · Skin, Antibacterial, Fever"),
            ("🌼","Turmeric",    "Curcuma longa · Inflammation, Joints"),
            ("🌿","Ashwagandha", "Withania somnifera · Adaptogen, Energy"),
            ("🍀","Amla",        "Indian Gooseberry · Vitamin C, Digestion"),
            ("🌾","Brahmi",      "Bacopa monnieri · Memory, Brain"),
        ]:
            st.markdown(f"""<div class="plant-spotlight">
                <span style="font-size:18px;">{icon}</span>
                <strong style="color:#145A32;margin-left:8px;">{name}</strong>
                <div style="font-size:11px;color:var(--muted);margin-top:2px;padding-left:28px;">{desc}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # Achievements
        st.markdown("<div class='section-heading' style='font-size:18px;'>🏆 Achievements</div>", unsafe_allow_html=True)
        earned = check_achievements()
        if earned:
            for icon,name,_ in earned:
                st.markdown(f"<span class='achievement-badge'>{icon} {name}</span>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='font-size:13px;color:var(--muted);'>Start scanning to earn badges! 🌿</div>", unsafe_allow_html=True)

    st.markdown("""<div class="app-footer">
        Made with 💚 by <strong>MCA Final Year Students</strong> ·
        St Ann's College for Women, Hyderabad · 2024–26<br>
        <span style="font-size:11px;">AyurVision AI+ v2.0 · Powered by Deep Learning & Ayurvedic Knowledge</span>
    </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
# MAIN ROUTER
# ════════════════════════════════════════════════════════

def main():
    if st.session_state.show_login and not st.session_state.logged_in and not st.session_state.guest_mode:
        page_login()
        return

    render_sidebar()
    page = st.session_state.page

    if   page == "Home":      page_home()
    elif page == "Settings":  page_settings()
    elif page == "Scanner":
        from pages.plant_scanner import render; render()
    elif page == "Symptoms":
        from pages.symptom_checker import render; render()
    elif page == "Chatbot":
        from pages.chatbot import render; render()
    elif page == "Library":
        from pages.knowledge_library import render; render()
    elif page == "Dashboard":
        if not st.session_state.logged_in:
            st.warning("⚠️ Please login to view your Dashboard.")
            st.markdown("""<div class="info-box">
                🔐 Your dashboard tracks scan history, bookmarks, feedback and preferences.
            </div>""", unsafe_allow_html=True)
            if st.button("🔑 Go to Login", type="primary"):
                st.session_state.show_login = True
                st.session_state.guest_mode = False
                st.rerun()
        else:
            from pages.dashboard import render; render()


if __name__ == "__main__":
    from utils.database import register_user
    register_user("demo", "demo123", "demo@ayurvision.in")
    main()