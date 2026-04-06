



import requests
import os
import re
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


def enhance_prompt(prompt: str, intent: str = "image") -> str:
    try:
        # ---------------- IMAGE ----------------
        if intent == "image":
            system_prompt = (
                "Convert into a short detailed image prompt (max 20 words). "
                "Focus on visuals, lighting, style. No explanation."
            )

        # ---------------- VIDEO ----------------
        elif intent == "video":
            system_prompt = (
                "Generate ONLY valid Python Manim code.\n"
                "STRICT RULES:\n"
                "- Only one class: GeneratedScene\n"
                "- DO NOT call render()\n"
                "- DO NOT include explanations\n"
                "- ONLY Python code\n"
                "- Use self.play(Create(...), run_time=3)\n"
                "- Include self.wait(1)\n"
                "- Must start with: from manim import *\n"
            )

        else:
            system_prompt = "Refine the prompt."

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "mistralai/mixtral-8x7b-instruct",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3
            }
        )

        # result = response.json()["choices"][0]["message"]["content"]
        result = response.json()["choices"][0]["message"]["content"]

        # ---------------- IMAGE MODE ----------------
        if intent == "image":
            result = result.strip()
            words = result.split()
            return " ".join(words[:20])  # short clean prompt

        # ---------------- VIDEO MODE ----------------
        if intent == "video":
            result = clean_code(result)
            result = extract_valid_code(result)
            result = remove_invalid_lines(result)

            result = enforce_shape(prompt, result)
            result = enforce_animation_rules(result)
            result = ensure_runtime(result)

            if "from manim import" not in result:
                result = "from manim import *\n\n" + result

            if "class GeneratedScene" not in result:
                return fallback_code(prompt)

            return fix_indentation(result)

        return result

        # ---------------- CLEAN PIPELINE ----------------
        result = clean_code(result)
        result = extract_valid_code(result)
        result = remove_invalid_lines(result)

        # 🔥 FIX SHAPE BASED ON USER PROMPT
        result = enforce_shape(prompt, result)

        result = enforce_animation_rules(result)
        result = ensure_runtime(result)

        # ---------------- SAFETY ----------------
        if "from manim import" not in result:
            result = "from manim import *\n\n" + result

        if "class GeneratedScene" not in result:
            return fallback_code(prompt)

        return fix_indentation(result)

    except Exception as e:
        print("Enhancer Error:", e)
        return fallback_code(prompt)


# ---------------- CLEAN ----------------
def clean_code(code: str):
    code = code.strip()
    code = re.sub(r"```.*?```", "", code, flags=re.DOTALL)
    code = code.replace("```", "")
    code = code.replace("\\", "")
    return code


# ---------------- EXTRACT VALID CODE ----------------
def extract_valid_code(text: str):
    lines = text.split("\n")
    valid = []

    for line in lines:
        if any(line.strip().startswith(x) for x in [
            "from", "class", "def", "self.", "circle", "square",
            "rectangle", "line", "triangle"
        ]):
            valid.append(line)

    return "\n".join(valid)


# ---------------- REMOVE BAD LINES ----------------
def remove_invalid_lines(code: str):
    lines = code.split("\n")
    cleaned = []

    for line in lines:
        if any(x in line for x in ["render()", "GeneratedScene()"]):
            continue
        cleaned.append(line)

    return "\n".join(cleaned)


# ---------------- 🔥 SHAPE ENFORCER ----------------
def enforce_shape(prompt, code):
    p = prompt.lower()

    if "rectangle" in p:
        return code.replace("Circle()", "Rectangle(width=4, height=2)")
    elif "square" in p:
        return code.replace("Circle()", "Square()")
    elif "line" in p:
        return code.replace("Circle()", "Line(LEFT, RIGHT)")
    elif "triangle" in p:
        return code.replace("Circle()", "Triangle()")

    return code


# ---------------- FIX ANIMATION ----------------
def enforce_animation_rules(code: str):
    code = code.replace("self.add(", "self.play(Create(")
    code = code.replace("FadeIn(", "Create(")
    return code


# ---------------- 🔥 SAFE RUNTIME FIX ----------------
def ensure_runtime(code: str):
    lines = code.split("\n")
    updated = []

    for line in lines:
        if "self.play(Create(" in line and "run_time" not in line:
            line = line.replace("))", "), run_time=3)")
        updated.append(line)

    code = "\n".join(updated)

    if "self.wait" not in code:
        code += "\n        self.wait(1)"

    return code


# ---------------- INDENTATION ----------------
def fix_indentation(code: str):
    lines = code.split("\n")
    fixed = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("from") or stripped.startswith("class"):
            fixed.append(stripped)
        elif stripped.startswith("def"):
            fixed.append("    " + stripped)
        else:
            fixed.append("        " + stripped)

    return "\n".join(fixed)


# ---------------- 🔥 DYNAMIC FALLBACK ----------------
def fallback_code(prompt=""):
    p = prompt.lower()

    if "rectangle" in p:
        shape = "Rectangle(width=4, height=2)"
    elif "square" in p:
        shape = "Square()"
    elif "line" in p:
        shape = "Line(LEFT, RIGHT)"
    elif "triangle" in p:
        shape = "Triangle()"
    else:
        shape = "Circle()"

    return f"""from manim import *

class GeneratedScene(Scene):
    def construct(self):
        shape = {shape}
        self.play(Create(shape), run_time=3)
        self.wait(1)
"""