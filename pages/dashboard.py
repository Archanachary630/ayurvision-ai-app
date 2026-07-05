"""
AyurVision AI+ — User Dashboard Page
Personal scan history, feedback tracking, chat history, and settings
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from utils.database         import get_scan_history, get_chat_history, get_all_feedback, update_language
from utils.herbal_knowledge import get_labels
from utils.translations import get_text

def t(key):
    return get_text(key, st.session_state.get("language", "English"))


def render():
    L = get_labels(st.session_state.language)

    st.title("👤 User Dashboard")

    # ── Not logged in guard ───────────────────────────────────────────────────
    if not st.session_state.logged_in:
        st.warning("⚠️ Please log in from the sidebar to access your dashboard.")
        st.markdown("""
        <div class="info-box">
            <b>🔐 Why create an account?</b><br><br>
            • 📋 Save your plant scan history<br>
            • 💬 Keep your chatbot conversation history<br>
            • 🌐 Save your language preference<br>
            • 📊 Track your herbal research progress<br>
            • 📄 Access all your generated PDF reports
        </div>""", unsafe_allow_html=True)
        return

    username = st.session_state.username
    st.markdown(f"### 👋 Welcome, **{username}**!")
    st.markdown("---")

    # ── Summary metrics ───────────────────────────────────────────────────────
    scan_history = get_scan_history(username)
    chat_history = get_chat_history(username)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔬 Total Scans",    len(scan_history))
    m2.metric("💬 Chat Messages",  len(chat_history))
    m3.metric("🌐 Language",       st.session_state.language)
    m4.metric("📅 Member Since",   "2024")

    st.markdown("---")

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔬 Scan History",
        "💬 Chat History",
        "⚙️ Settings",
        "📊 Stats",
    ])

    # ═══ Tab 1: Scan History ══════════════════════════════════════════════════
    with tab1:
        st.markdown("### 🔬 Your Plant Scan History")
        if not scan_history:
            st.info("No scans yet. Go to the **Plant Scanner** to identify your first plant! 🌿")
        else:
            st.success(f"You have scanned **{len(scan_history)}** plants.")

            # Convert to DataFrame for display
            history_df = pd.DataFrame(scan_history)
            history_df["confidence"] = (history_df["confidence"] * 100).round(1).astype(str) + "%"
            history_df.columns = ["Plant Name", "Confidence", "Image", "Date & Time"]
            history_df = history_df.drop(columns=["Image"])

            st.dataframe(history_df, use_container_width=True, hide_index=True)

            # Most scanned plant
            from collections import Counter
            plant_counts = Counter([s["plant_name"] for s in scan_history])
            most_common  = plant_counts.most_common(3)

            if most_common:
                st.markdown("#### 🏆 Your Most Scanned Plants")
                rank_cols = st.columns(len(most_common))
                medals = ["🥇", "🥈", "🥉"]
                for i, (plant, count) in enumerate(most_common):
                    rank_cols[i].markdown(f"""
                    <div class="metric-card">
                        <div style="font-size:1.5rem;">{medals[i]}</div>
                        <div class="metric-val" style="font-size:1.3rem;">{plant}</div>
                        <div class="metric-lbl">{count} scan(s)</div>
                    </div>""", unsafe_allow_html=True)

    # ═══ Tab 2: Chat History ══════════════════════════════════════════════════
    with tab2:
        st.markdown("### 💬 Your Chatbot Conversation History")
        if not chat_history:
            st.info("No chat history yet. Ask the **Herbal Chatbot** a question! 💬")
        else:
            st.success(f"You have asked **{len(chat_history)}** questions.")
            for chat in chat_history[:20]:
                with st.expander(f"🗨️ {chat['question'][:60]}... — {chat['date'][:16]}"):
                    st.markdown(f"**You asked:** {chat['question']}")
                    st.markdown(f"**Answer:** {chat['answer'][:500]}...")
                    st.markdown(f"*{chat['date']}*")

    # ═══ Tab 3: Settings ══════════════════════════════════════════════════════
    with tab3:
        st.markdown("### ⚙️ Account Settings")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 🌐 Language Preference")
            new_lang = st.selectbox(
                "Preferred Language",
                ["English", "Hindi", "Telugu"],
                index=["English", "Hindi", "Telugu"].index(st.session_state.language)
            )
            if st.button("💾 Save Language", type="primary"):
                update_language(username, new_lang)
                st.session_state.language = new_lang
                st.success(f"Language updated to **{new_lang}**!")
                st.rerun()

        with col2:
            st.markdown("#### 📋 Account Information")
            st.markdown(f"**Username:** {username}")
            st.markdown(f"**Language:** {st.session_state.language}")
            st.markdown(f"**Total Scans:** {len(scan_history)}")
            st.markdown(f"**Total Chats:** {len(chat_history)}")

        st.markdown("---")
        st.markdown("#### ❓ Help & About")
        with st.expander("About AyurVision AI+"):
            st.markdown("""
            **AyurVision AI+** is an MCA Final Year Project developed at **St Ann's College for Women, Hyderabad**.

            - **Version:** 1.0.0
            - **Model:** MobileNetV2 (Transfer Learning)
            - **Knowledge Base:** 30+ Indian Medicinal Plants
            - **Sources:** Charaka Samhita, Sushruta Samhita, Ashtanga Hridayam
            - **Languages:** English, Hindi, Telugu
            - **Developer:** D. Archana, MCA 2024–2026

            *This project is for educational purposes only.*
            """)

        with st.expander("How to use the Plant Scanner?"):
            st.markdown("""
            1. Go to **🔬 Plant Scanner** from the sidebar
            2. Upload a clear photo of a medicinal plant leaf or flower
            3. Click **Identify Plant**
            4. View the AI prediction with confidence score
            5. Explore Ayurvedic info, safety, preparation tabs
            6. Download a PDF report if needed
            7. Rate the prediction with 👍 or 👎
            """)

    # ═══ Tab 4: Stats ═════════════════════════════════════════════════════════
    with tab4:
        st.markdown("### 📊 Your Activity Statistics")

        if not scan_history:
            st.info("Scan some plants to see your statistics!")
        else:
            # Confidence distribution
            confidences = [s["confidence"] * 100 for s in scan_history]
            avg_conf    = sum(confidences) / len(confidences)

            c1, c2, c3 = st.columns(3)
            c1.metric("Average Confidence", f"{avg_conf:.1f}%")
            c2.metric("Highest Confidence", f"{max(confidences):.1f}%")
            c3.metric("Total Plants Found",  len(set(s["plant_name"] for s in scan_history)))

            # Plant frequency chart
            from collections import Counter
            plant_counts = Counter([s["plant_name"] for s in scan_history])
            chart_df     = pd.DataFrame(
                {"Plant": list(plant_counts.keys()), "Scans": list(plant_counts.values())}
            ).sort_values("Scans", ascending=False)

            st.markdown("#### 🌿 Plants You've Scanned")
            st.bar_chart(chart_df.set_index("Plant"))
