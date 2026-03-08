import streamlit as st
import requests
import fitz

st.set_page_config(page_title="IA Laboratoire", page_icon="🔬", layout="centered")

st.markdown("""
    <style>
    .stApp { background-color: #1a1a1a; }
    h1 { color: #ff2020; font-size: 2.5em; font-weight: 800; letter-spacing: 2px; }
    .subtitle { color: #cccccc; font-size: 1em; margin-top: -10px; margin-bottom: 20px; }
    .stButton>button {
        background-color: #ff2020;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.6em 2.5em;
        font-size: 1em;
        font-weight: 600;
        width: 100%;
    }
    .stButton>button:hover { background-color: #cc0000; }
    .stTextInput>div>input {
        background-color: #2a2a2a;
        color: #ffffff !important;
        border: 1px solid #ff2020;
        border-radius: 6px;
    }
    label, .stFileUploader label, p, .stMarkdown p {
        color: #ffffff !important;
    }
    .message-user {
        background-color: #ff2020;
        color: white;
        padding: 0.8em 1.2em;
        border-radius: 8px;
        margin: 0.5em 0;
        text-align: right;
    }
    .message-ia {
        background-color: #2a2a2a;
        border-left: 4px solid #ff2020;
        color: #ffffff;
        padding: 0.8em 1.2em;
        border-radius: 8px;
        margin: 0.5em 0;
    }
    hr { border-color: #444444; }
    </style>
""", unsafe_allow_html=True)

st.title("🔬 IA Laboratoire")
st.markdown('<p class="subtitle">Votre assistant intelligent en laboratoire scientifique</p>', unsafe_allow_html=True)
st.divider()

uploaded_file = st.file_uploader("📄 Charger un PDF (optionnel)", type="pdf")

pdf_text = ""
if uploaded_file:
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    for page in doc:
        pdf_text += page.get_text()
    st.success("✅ Document chargé avec succès !")

st.divider()

if "historique" not in st.session_state:
    st.session_state.historique = []

for role, message in st.session_state.historique:
    if role == "user":
        st.markdown(f'<div class="message-user">👤 {message}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="message-ia">🤖 {message}</div>', unsafe_allow_html=True)

question = st.text_input("💬 Posez votre question ici...")

if st.button("Envoyer ➤") and question:
    st.session_state.historique.append(("user", question))

    if pdf_text:
        prompt = f"Tu es un expert en laboratoire scientifique. Réponds toujours en français, de manière claire et professionnelle. Voici un document : {pdf_text[:3000]}\n\nQuestion : {question}"
    else:
        prompt = f"Tu es un expert en laboratoire scientifique. Réponds toujours en français, de manière claire et professionnelle. Question : {question}"

    with st.spinner("⏳ Analyse en cours..."):
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3", "prompt": prompt, "stream": False},
            timeout=120
        )
        data = response.json()
        reponse = data["response"]

    st.session_state.historique.append(("ia", reponse))
    st.rerun()

if st.button("🗑️ Effacer la conversation"):
    st.session_state.historique = []
    st.rerun()
