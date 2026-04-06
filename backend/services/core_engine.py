

from backend.services.router_llm import classify_prompt
from backend.services.gemini_service import enhance_prompt
from backend.services.image_router import generate_images
from backend.services.manim_service import generate_video
from backend.services.edit_service import generate_edited_image


# 🔥 SIMPLE MEMORY (GLOBAL)
user_memory = {
    "style": None
}


def generate_story(prompt: str):
    return f"A creative story about: {prompt}. The journey unfolds with dramatic scenes and emotional moments. The ending is powerful and inspiring."


def extract_style(prompt: str):
    styles = ["anime", "cinematic", "sketch", "realistic", "3d", "watercolor"]

    for style in styles:
        if style in prompt.lower():
            return style

    return None


def split_story_into_scenes(story: str):
    sentences = story.split(".")
    return [s.strip() for s in sentences if len(s.strip()) > 20][:3]


def is_product_prompt(prompt: str):
    keywords = ["product", "mockup", "advertisement", "branding"]
    return any(k in prompt.lower() for k in keywords)


def build_context_prompt(prompt: str, history):
    if not history:
        return prompt

    context = " ".join(history[-3:])  # last 3 messages
    return context + " " + prompt


def process_request(prompt: str, history=None, image_base64=None):

    # 🔥 IMAGE EDIT MODE
    if image_base64:
        enhanced_prompt = enhance_prompt(prompt, "image")

        return {
            "type": "edit",
            "output": generate_edited_image(enhanced_prompt, image_base64)
        }

    # 🔥 STORE USER STYLE MEMORY
    if "always use" in prompt.lower():
        user_memory["style"] = prompt
        return {
            "type": "message",
            "message": "✅ Style preference saved!"
        }

    # 🔥 BUILD CONTEXT (PHASE 4 CORE)
    final_prompt = build_context_prompt(prompt, history)

    # 🔥 FORCE VIDEO
    if any(word in final_prompt.lower() for word in ["video", "animate", "animation", "motion","draw", "drawing", "sketch", "illustrate"]):
        intent = "video"
    else:
        intent = classify_prompt(final_prompt)

    print(f"🎯 Intent detected: {intent}")

    enhanced_prompt = enhance_prompt(final_prompt, intent)

    # 🔥 APPLY STYLE FROM PROMPT
    style = extract_style(final_prompt)
    if style:
        enhanced_prompt += f", {style} style"

    # 🔥 APPLY MEMORY STYLE
    if user_memory["style"]:
        enhanced_prompt += f", {user_memory['style']}"

    print(f"✨ Enhanced Prompt: {enhanced_prompt}")

    # ---------------- PRODUCT ----------------
    if is_product_prompt(final_prompt):
        return {
            "type": "product",
            "output": generate_images(f"professional product mockup, {enhanced_prompt}", num_images=3)
        }

    # ---------------- IMAGE ----------------
    if intent == "image":
        return {
            "type": "image",
            "output": generate_images(enhanced_prompt, num_images=3)
        }

    # ---------------- VIDEO ----------------
    elif intent == "video":
        return generate_video(final_prompt)


    # ---------------- STORY ----------------
    elif intent == "story":
        story = generate_story(final_prompt)

        scenes = split_story_into_scenes(story)

        scene_images = []

        for scene in scenes:
            imgs = generate_images(scene, num_images=1)
            if imgs:
                scene_images.append({
                    "scene": scene,
                    "image": imgs[0]
                })

        return {
            "type": "story",
            "story": story,
            "scenes": scene_images
        }

    # ---------------- POSTER ----------------
    elif intent == "poster":
        return {
            "type": "poster",
            "output": generate_images("poster design " + enhanced_prompt, num_images=3)
        }

    return {"type": "error", "message": "Unknown intent"}