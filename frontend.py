import streamlit as st
import requests
import json
import base64
import io
from PIL import Image, ImageOps

st.set_page_config(page_title="OpenAI Chatbot", page_icon="💬")
st.title("💬 OpenAI Chatbot")

BACKEND_URL = "http://localhost:8000/chat"
STREAM_URL = "http://localhost:8000/chat/stream"

MAX_EDGE = 1920  # long edge, i.e. 1080p-class

with open("config.json", 'r', encoding='utf-8') as file:
    config = json.load(file)
MODEL_OPTIONS = config["openai_models"]
DEFAULT_MODEL = config.get("default_model", MODEL_OPTIONS[0])
default_index = MODEL_OPTIONS.index(DEFAULT_MODEL) if DEFAULT_MODEL in MODEL_OPTIONS else 0

# Keep chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

# Sidebar model picker
with st.sidebar:
    st.header("Settings")
    system_input = st.text_area("System Prompt", value = "You are a helpful, general-purpose assistant.", height=120)
    selected_model = st.selectbox("Choose a model", MODEL_OPTIONS, index=default_index)
    max_tokens = st.number_input("Max tokens", min_value=32, max_value=8192, value=2048, step=32)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.uploader_key += 1
        st.rerun()

# Display past messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("image_base64"):
            st.image(base64.b64decode(msg["image_base64"]), width=200)
        st.markdown(msg["content"])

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

def encode_image(file) -> tuple[str, str]:
    """Downscale if needed, return (base64, mime_type)."""
    img = Image.open(io.BytesIO(file.getvalue()))
    img = ImageOps.exif_transpose(img)          # honour phone rotation

    if max(img.size) > MAX_EDGE:
        img.thumbnail((MAX_EDGE, MAX_EDGE), Image.LANCZOS)

    buf = io.BytesIO()
    if (file.type or "").endswith("png"):
        img.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    else:
        if img.mode != "RGB":
            img = img.convert("RGB")            # JPEG can't hold alpha
        img.save(buf, format="JPEG", quality=85, optimize=True)
        mime = "image/jpeg"

    return base64.b64encode(buf.getvalue()).decode("utf-8"), mime

if user_input:
    image_base64 = None
    image_mime_type = None
    if uploaded_image:
        image_base64, image_mime_type = encode_image(uploaded_image)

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
            except Exception as e:
                st.session_state.messages.pop()   # drop the orphaned user turn
                st.error(f"Error: {e}")
                st.stop()

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.uploader_key += 1
    st.rerun()