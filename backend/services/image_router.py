

from backend.services.hf_service import generate_images_batch


def generate_images(prompt: str, num_images: int = 3):
    imgs = generate_images_batch(prompt, num_images)

    return [
        {
            "image_base64": img,
            "source": "hf"
        }
        for img in imgs
    ]