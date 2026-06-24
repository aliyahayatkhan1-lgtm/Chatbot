import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
from PyPDF2 import PdfReader
from gtts import gTTS
import tempfile
import os

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="Advanced AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

# -------------------------
# CUSTOM CSS
# -------------------------
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}

.chat-user {
    background:#1E88E5;
    padding:10px;
    border-radius:10px;
    margin:5px;
    color:white;
}

.chat-bot {
    background:#2E7D32;
    padding:10px;
    border-radius:10px;
    margin:5px;
    color:white;
}

.stButton button{
    width:100%;
    border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# SIDEBAR
# -------------------------
st.sidebar.title("⚙️ Settings")

api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password"
)

personality = st.sidebar.selectbox(
    "Choose Personality",
    [
        "Professional",
        "Teacher",
        "Programmer",
        "Friendly",
        "Motivational"
    ]
)

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF/TXT",
    type=["pdf", "txt"]
)

if st.sidebar.button("🗑 Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# -------------------------
# SESSION STATE
# -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------
# FILE READING
# -------------------------
file_content = ""

if uploaded_file:

    if uploaded_file.type == "application/pdf":
        pdf = PdfReader(uploaded_file)
        for page in pdf.pages:
            file_content += page.extract_text()

    else:
        file_content = uploaded_file.read().decode()

# -------------------------
# GEMINI CONFIG
# -------------------------
if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

# -------------------------
# TITLE
# -------------------------
st.title("🤖 Advanced AI Chatbot")
st.caption("Powered by Gemini AI")

# -------------------------
# DISPLAY CHAT
# -------------------------
for msg in st.session_state.messages:

    if msg["role"] == "user":
        st.markdown(
            f'<div class="chat-user">👤 {msg["content"]}</div>',
            unsafe_allow_html=True
        )

    else:
        st.markdown(
            f'<div class="chat-bot">🤖 {msg["content"]}</div>',
            unsafe_allow_html=True
        )

# -------------------------
# USER INPUT
# -------------------------
prompt = st.chat_input("Ask anything...")

# -------------------------
# VOICE INPUT
# -------------------------
if st.button("🎤 Voice Input"):

    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            st.info("Listening...")
            audio = r.listen(source)

        prompt = r.recognize_google(audio)
        st.success(prompt)

    except:
        st.error("Voice input failed.")

# -------------------------
# CHATBOT RESPONSE
# -------------------------
if prompt:

    st.session_state.messages.append({
        "role":"user",
        "content":prompt
    })

    if api_key:

        context = f"""
        Personality: {personality}

        Uploaded File Content:
        {file_content}

        User Question:
        {prompt}
        """

        with st.spinner("Thinking..."):

            response = model.generate_content(context)

            answer = response.text

        st.session_state.messages.append({
            "role":"assistant",
            "content":answer
        })

        st.rerun()

    else:
        st.error("Enter Gemini API Key.")

# -------------------------
# DOWNLOAD CHAT
# -------------------------
chat_text = ""

for msg in st.session_state.messages:
    chat_text += f"{msg['role']}: {msg['content']}\n\n"

st.download_button(
    "📥 Download Chat",
    chat_text,
    file_name="chat_history.txt"
)