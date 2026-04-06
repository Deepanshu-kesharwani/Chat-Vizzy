


import streamlit as st
import requests
import base64
from datetime import datetime

st.set_page_config(page_title="Vizzy Chat", layout="wide")

st.title("🎨 Vizzy Chat")
st.markdown("Conversational AI Creative Platform")

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "chat" not in st.session_state:
    st.session_state.chat = []

# ---------------- CHAT DISPLAY ----------------
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        if msg["type"] == "text":
            st.write(msg["content"])

        elif msg["type"] == "image":
            st.image(msg["content"], use_container_width=True)

        elif msg["type"] == "video":
            st.video(msg["content"])

# ---------------- INPUT ----------------
prompt = st.chat_input("Type your idea...")

uploaded_file = st.file_uploader("Upload Image (optional)", type=["png", "jpg", "jpeg"])

image_base64 = None

if uploaded_file:
    image_bytes = uploaded_file.read()
    image_base64 = base64.b64encode(image_bytes).decode()

# ---------------- PROCESS ----------------
if prompt:

    # Save user message
    st.session_state.chat.append({
        "role": "user",
        "type": "text",
        "content": prompt
    })

    st.session_state.history.append(prompt)

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Generating..."):

            response = requests.post(
                "http://localhost:8000/generate",
                json={
                    "prompt": prompt,
                    "history": st.session_state.history,
                    "image_base64": image_base64
                }
            )

            data = response.json()
            result = data.get("result", {})

            # ---------------- IMAGE ----------------
            if result.get("type") in ["image", "poster", "product", "edit"]:
                for img in result.get("output", []):
                    image_bytes = base64.b64decode(img["image_base64"])
                    st.image(image_bytes, width=400)

                    st.download_button(
                        "⬇ Download",
                        data=image_bytes,
                        file_name=f"vizzy_{datetime.now().timestamp()}.png"
                    )

                    st.session_state.chat.append({
                        "role": "assistant",
                        "type": "image",
                        "content": image_bytes
                    })

            # ---------------- STORY ----------------
            elif result.get("type") == "story":
                story_text = result.get("story", "")
                st.write(story_text)

                st.session_state.chat.append({
                    "role": "assistant",
                    "type": "text",
                    "content": story_text
                })

                for scene in result.get("scenes", []):
                    st.write(f"🎬 {scene['scene']}")

                    image_bytes = base64.b64decode(scene["image"]["image_base64"])
                    st.image(image_bytes, width=400)



            elif result.get("type") == "video":

                video_base64 = result.get("output")

                if video_base64 and isinstance(video_base64, str):
                    video_bytes = base64.b64decode(video_base64)
                    st.video(video_bytes)

                    st.session_state.chat.append({
                        "role": "assistant",
                        "type": "video",
                        "content": video_bytes
                    })
                else:
                    st.error("Invalid video data received")
                    st.write(result)

            # ---------------- MESSAGE ----------------
            elif result.get("type") == "message":
                message = result.get("message", "")
                st.write(message)

                st.session_state.chat.append({
                    "role": "assistant",
                    "type": "text",
                    "content": message
                })

            else:
                st.error("Something went wrong")