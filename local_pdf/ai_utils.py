import base64
import os
from io import BytesIO
from typing import Optional, Tuple

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

load_dotenv()


def get_client() -> OpenAI:
    api_key = os.getenv("LOCAL_PDF_API_KEY")
    if not api_key:
        raise ValueError("LOCAL_PDF_API_KEY not found in environment variables")

    base_url = os.getenv("LOCAL_PDF_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
    return OpenAI(base_url=base_url, api_key=api_key)


def _extract_image_b64(images_response) -> str:
    if not getattr(images_response, "data", None):
        raise RuntimeError("Image API returned empty data")

    item = images_response.data[0]
    b64 = getattr(item, "b64_json", None)
    if not b64:
        raise RuntimeError("Image API did not return b64_json. Please set response_format='b64_json'.")
    return b64


def _decode_b64_to_image(image_b64: str) -> Image.Image:
    raw = base64.b64decode(image_b64)
    return Image.open(BytesIO(raw)).convert("RGB")


def generate_new_slide(
    user_prompt: str,
    resolution: str = "2K",
    add_watermark: bool = True,
) -> Tuple[Image.Image, Optional[str]]:
    """
    Generate a new image from text prompt using an OpenAI-compatible Images API.
    Returns (generated_image, optional_response_text).
    """
    client = get_client()

    model = os.getenv("LOCAL_PDF_MODEL", "ep-20251215154327-c8bzf")
    try:
        response = client.images.generate(
            model=model,
            prompt=user_prompt,
            size=resolution,
            response_format="b64_json",
            extra_body={"watermark": add_watermark},
        )
    except Exception as e:
        raise RuntimeError(f"Image API Error: {e}")

    image_b64 = _extract_image_b64(response)
    image = _decode_b64_to_image(image_b64)
    return image, None
