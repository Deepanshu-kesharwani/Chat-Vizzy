

import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")

API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"

headers = {
    "Authorization": f"Bearer {HF_API_KEY}",
    "Content-Type": "application/json",
    "Accept": "image/png"
}


def generate_image(prompt: str):
    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json={
                "inputs": prompt,
                "parameters": {
                    "num_inference_steps": 20,
                    "guidance_scale": 7.5
                }
            }
        )

        if response.status_code != 200:
            print("HF ERROR:", response.text)
            return None

        return base64.b64encode(response.content).decode()

    except Exception as e:
        print("HF ERROR:", str(e))
        return None


# 🔥 NEW: MULTI IMAGE SUPPORT
def generate_images_batch(prompt: str, num_images: int = 3):
    images = []

    for _ in range(num_images):
        img = generate_image(prompt)
        if img:
            images.append(img)

    return images