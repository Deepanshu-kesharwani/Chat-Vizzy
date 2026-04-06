
import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")

API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"


def generate_edited_image(prompt: str, image_base64: str):
    try:
        # 🔥 Just use prompt (ignore image for now)
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {HF_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "inputs": f"{prompt}, inspired by uploaded image"
            }
        )

        if response.status_code != 200:
            print("Edit Error:", response.text)
            return []

        return [{
            "image_base64": base64.b64encode(response.content).decode(),
            "source": "edit"
        }]

    except Exception as e:
        print("Edit Error:", str(e))
        return []