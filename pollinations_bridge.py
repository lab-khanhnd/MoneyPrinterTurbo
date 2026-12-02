"""Local OpenAI-compatible /images/generations bridge backed by a free
Hugging Face Inference API text-to-image model.

MoneyPrinterTurbo's "openai_image" material source expects a strict
OpenAI-style POST /images/generations JSON contract
({"data": [{"b64_json": ...}]}). This bridge translates that into a call
to the Hugging Face router so a free serverless model can be used as an
"openai_image" endpoint.

Requires a free Hugging Face account + read token
(https://huggingface.co/settings/tokens), stored in .env as HF_TOKEN=...

Run: uv run python pollinations_bridge.py
Then in config.toml:
    video_source = "openai_image"
    openai_image_base_url = "http://127.0.0.1:8189/v1"
    openai_image_model = "stabilityai/stable-diffusion-3-medium-diffusers"
"""

import base64
import os

import requests
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

HF_ROUTER_URL = "https://router.huggingface.co/hf-inference/models/{model}"


def _load_hf_token() -> str:
    token = os.environ.get("HF_TOKEN", "")
    if token:
        return token
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.strip().startswith("HF_TOKEN="):
                    return line.strip().split("=", 1)[1].strip()
    return ""


HF_TOKEN = _load_hf_token()

# Anchors the output in a photorealistic documentary look; the base prompt
# from config.toml's openai_image_prompt_template is appended to this.
STYLE_PREFIX = (
    "photorealistic, hyper-detailed digital painting, cinematic lighting, "
    "natural history documentary style, realistic textures and anatomy, "
    "no cartoon, no illustration, no flat colors, "
)


@app.post("/v1/images/generations")
async def generate_image(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "")
    model = body.get("model") or "stabilityai/stable-diffusion-3-medium-diffusers"

    url = HF_ROUTER_URL.format(model=model)
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {HF_TOKEN}"},
        json={"inputs": STYLE_PREFIX + prompt},
        timeout=120,
    )
    if resp.status_code != 200 or not resp.content:
        return JSONResponse(
            status_code=502,
            content={"error": {"message": f"hf-inference returned HTTP {resp.status_code}: {resp.text[:300]}"}},
        )

    b64 = base64.b64encode(resp.content).decode("ascii")
    return {"data": [{"b64_json": b64}]}


if __name__ == "__main__":
    if not HF_TOKEN:
        raise SystemExit("HF_TOKEN not found. Set it in .env as HF_TOKEN=hf_...")
    uvicorn.run(app, host="127.0.0.1", port=8189, log_level="info")
