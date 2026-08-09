import streamlit as st
import requests
import json
import base64

st.set_page_config(page_title="OpenAI Chatbot", page_icon="💬")
st.title("💬 OpenAI Chatbot")

BACKEND_URL = "http://localhost:8000/chat"
STREAM_URL = "http://localhost:8000/chat/stream"

with open("config.json", 'r', encoding='utf-8') as file:
    config = json.load(file)
MODEL_OPTIONS = config["openai_models"]

# Sidebar model picker
with st.sidebar:
    st.header("Settings")
    system_input = st.text_area("System Prompt", value = "You are a helpful, general-purpose assistant.", height=120)
    selected_model = st.selectbox("Choose a model", MODEL_OPTIONS, index=1)
    max_tokens = st.number_input("Max tokens", min_value=32, max_value=8192, value=2048, step=32)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.uploader_key += 1
        st.rerun()

# Keep chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display past messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("image_base64"):
            st.image(base64.b64decode(msg["image_base64"]), width=200)
        st.markdown(msg["content"])

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

uploaded_image = st.file_uploader(
    "Attach an image (optional)",
    type=["png", "jpg", "jpeg", "webp"],
    key=f"image_uploader_{st.session_state.uploader_key}",
)
if uploaded_image:
    st.image(uploaded_image, caption="Attached image", width=200)

# Chat input
user_input = st.chat_input("Type your message...")

def stream_response(payload):
    with requests.post(STREAM_URL, json=payload, stream=True, timeout=120) as r:
        r.raise_for_status()
        r.encoding = "utf-8"
        for chunk in r.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                yield chunk

if user_input:
    image_base64 = None
    image_mime_type = None
    if uploaded_image:
        image_base64 = base64.b64encode(uploaded_image.getvalue()).decode("utf-8")
        image_mime_type = uploaded_image.type

    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "image_base64": image_base64,
        "image_mime_type": image_mime_type,
    })

    with st.chat_message("user"):
        if image_base64:
            st.image(base64.b64decode(image_base64), width=200)
        st.markdown(user_input)

    payload = {
        "system": system_input,
        "message": user_input,
        "history": st.session_state.messages[:-1],
        "model": selected_model,
        "max_tokens": max_tokens,
        "image_base64": image_base64,
        "image_mime_type": image_mime_type,
    }

    with st.chat_message("assistant"):
        with st.spinner(f"Responding with {selected_model}..."):
            try:
                reply = st.write_stream(stream_response(payload))
                st.session_state.messages.append({"role": "assistant", "content": reply})
                st.session_state.uploader_key += 1   # reset the uploader
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")