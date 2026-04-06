

import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

URL = "https://openrouter.ai/api/v1/chat/completions"


def classify_prompt(prompt: str) -> str:
    try:
        response = requests.post(
            URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "mistralai/mixtral-8x7b-instruct",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Classify the user prompt into ONE category:\n\n"
                            "image → static visuals\n"
                            "video → animation, motion, moving objects\n"
                            "story → storytelling\n"
                            "poster → design, poster\n"
                            "edit → modify existing image\n\n"
                            "IMPORTANT:\n"
                            "If prompt mentions animation, motion, or video → return 'video'\n\n"
                            "Reply ONLY with one word."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0
            }
        )

        result = response.json()["choices"][0]["message"]["content"].strip().lower()

        if result not in ["image", "video", "story", "poster", "edit"]:
            return "image"

        return result

    except Exception as e:
        print("Router Error:", e)
        return "image"