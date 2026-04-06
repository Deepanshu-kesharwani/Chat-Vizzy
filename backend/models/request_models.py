from pydantic import BaseModel
from typing import List, Optional


class GenerateRequest(BaseModel):
    prompt: str
    history: List[str] = []
    image_base64: Optional[str] = None  # 🔥 NEW (for editing)