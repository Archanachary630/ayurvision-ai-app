"""
AyurVision AI+ — Herbal Chatbot Page
Retrieval-based chatbot powered by the Ayurvedic knowledge database
"""

import streamlit as st
from datetime import datetime
from utils.herbal_knowledge import chatbot_answer, get_labels, get_all_plants
from utils.database import save_chat
from utils.translations import get_text

def t(key):
    return get_text(key, st.session_state.get("language", "English"))


QUICK_QUESTIONS = [
    "Benefits of Tulsi",
    "How to use Ashwagandha",
    "Herbs for cold and cough",
    "Is Neem safe during pregnancy?",
    "Dosage of Giloy",
    "Best herbs for stress",
    "How to prepare Turmeric milk",
    "Herbs for diabetes",
    "Benefits of Amla",
    "How to use Brahmi for memory",
]


def render():
    L = get_labels(st.session_state.language)
    st.title("💬 Herbal AI Chatbot")
    st.markdown("*Ask anything about Ayurvedic herbs and medicinal plants*")

    # ── Chatbot intro ─────────────────────────────────────────────────────────
    st.markdown("""
    <div class="info-box">
        <b>🌿 About this Chatbot:</b> I am AyurVision's Herbal Knowledge Assistant, trained on classical
        Ayurvedic texts including the <b>Charaka Samhita</b> and <b>Sushruta Samhita</b>. I can answer
        questions about the benefits, preparation, dosage, and safety of 30+ Indian medicinal plants.
        <br><br>
        <i>⚕️ For medical emergencies, please contact a qualified healthcare professional.</i>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")

    col_chat, col_sidebar = st.columns([3, 1])

    with col_sidebar:
        st.markdown("### 💡 Quick Questions")
        for q in QUICK_QUESTIONS:
            if st.button(q, use_container_width=True, key=f"quick_{q}"):
                st.session_state.chat_msgs.append({"role": "user", "content": q})
                with st.spinner("Thinking..."):
                    answer = chatbot_answer(q)
                st.session_state.chat_msgs.append({"role": "bot", "content": answer})
                if st.session_state.logged_in:
                    save_chat(st.session_state.username, q, answer)
                st.rerun()

        st.markdown("---")
        st.markdown("### 🌿 Plants I Know")
        plants = get_all_plants()
        st.markdown(", ".join(plants))

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_msgs = []
            st.rerun()

    with col_chat:
        # ── Chat history ──────────────────────────────────────────────────────
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_msgs:
                st.markdown("""
                <div style="text-align:center;padding:2rem;color:#888;">
                    <div style="font-size:3rem;">💬</div>
                    <h4>Start a conversation!</h4>
                    <p>Ask me about any medicinal plant or symptom.</p>
                    <p><i>Try: "Benefits of Neem" or "Herbs for fever"</i></p>
                </div>""", unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_msgs:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div class="chat-user">
                            <b>You:</b> {msg['content']}
                        </div>""", unsafe_allow_html=True)
                    else:
                        content = msg["content"].replace("\n", "<br>")
                        st.markdown(f"""
                        <div class="chat-bot">
                            <b>🌿 AyurVision:</b><br>{content}
                        </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # ── Input ─────────────────────────────────────────────────────────────
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input(
                "Ask a question about Ayurvedic herbs...",
                placeholder="e.g. Benefits of Tulsi, How to use Giloy, Herbs for diabetes",
                label_visibility="collapsed"
            )
            submitted = st.form_submit_button("Send 📤", use_container_width=True, type="primary")

        if submitted and user_input.strip():
            st.session_state.chat_msgs.append({"role": "user", "content": user_input})
            with st.spinner("🌿 Searching Ayurvedic knowledge base..."):
                answer = chatbot_answer(user_input)
            st.session_state.chat_msgs.append({"role": "bot", "content": answer})
            if st.session_state.logged_in:
                save_chat(st.session_state.username, user_input, answer)
            st.rerun()

        # ── Example questions ─────────────────────────────────────────────────
        with st.expander("📖 Example questions you can ask"):
            examples = [
                "What are the benefits of Neem?",
                "How to prepare Ashwagandha milk?",
                "Is Vasaka safe during pregnancy?",
                "What is the dosage of Triphala?",
                "Which herbs help with memory?",
                "Herbs for digestive problems",
                "Tell me about Shatavari",
                "What is Brahmi used for?",
            ]
            for ex in examples:
                st.markdown(f"• {ex}")
