


import subprocess
import base64
import os
from backend.services.gemini_service import enhance_prompt


def detect_shape_from_prompt(prompt):
    p = prompt.lower()

    if "circle" in p:
        return "Circle()"
    elif "square" in p:
        return "Square()"
    elif "rectangle" in p:
        return "Rectangle()"
    elif "line" in p:
        return "Line(LEFT, RIGHT)"
    elif "triangle" in p:
        return "Triangle()"
    else:
        return "Circle()"


def generate_video(prompt):
    try:
        code = enhance_prompt(prompt, intent="video")

        os.makedirs("temp", exist_ok=True)

        with open("temp/scene.py", "w") as f:
            f.write(code)

        subprocess.run(
            ["manim", "temp/scene.py", "GeneratedScene", "-ql"],
            check=True
        )

        # video_path = None
        # for root, _, files in os.walk("media"):
        #     for file in files:
        #         if file.endswith(".mp4"):
        #             video_path = os.path.join(root, file)

        video_path = "media/videos/scene/480p15/GeneratedScene.mp4"

        if not os.path.exists(video_path):
            raise Exception("Video not found")

        # if not video_path:
        #     raise Exception("No video found")

        with open(video_path, "rb") as f:
            video_base64 = base64.b64encode(f.read()).decode()

        return {
            "type": "video",
            "output": video_base64
        }

    except Exception as e:
        print("Manim Error:", e)

        return {
            "type": "message",
            "message": "Video generation failed"
        }