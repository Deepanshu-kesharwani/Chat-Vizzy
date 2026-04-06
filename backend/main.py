

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.models.request_models import GenerateRequest
from backend.services.core_engine import process_request

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/generate")
async def generate(req: GenerateRequest):

    result = process_request(
        req.prompt,
        req.history,
        req.image_base64
    )

    return {
        "prompt": req.prompt,
        "result": result
    }