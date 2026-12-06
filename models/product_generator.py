import streamlit as st
import requests
import base64
import io
from PIL import Image
from rembg import remove

from models.image_processor import get_rembg_session


CANVAS_SIZE = 768
GARMENT_MAX_SIZE = 650

OPENROUTER_URL = "https://openrouter.ai/api/v1/images"
MODEL = "google/gemini-3.1-flash-image"


# =========================================================
# STANDARDIZE IMAGE
# =========================================================

def standardize_image(image):

    image = image.convert("RGBA")

    # Crop transparent empty space
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()

    if bbox:
        image = image.crop(bbox)

    # Preserve aspect ratio
    image.thumbnail(
        (GARMENT_MAX_SIZE, GARMENT_MAX_SIZE),
        Image.Resampling.LANCZOS
    )

    # Standard FitCheck canvas
    canvas = Image.new(
        "RGBA",
        (CANVAS_SIZE, CANVAS_SIZE),
        (245, 245, 245, 255)
    )

    x = (CANVAS_SIZE - image.width) // 2
    y = (CANVAS_SIZE - image.height) // 2

    canvas.alpha_composite(
        image,
        (x, y)
    )

    return canvas.convert("RGB")


# =========================================================
# LOCAL FALLBACK
# =========================================================

def local_product_image(garment_crop):

    garment_crop = garment_crop.convert("RGB")

    buffer = io.BytesIO()

    garment_crop.save(
        buffer,
        format="PNG"
    )

    session = get_rembg_session()

    result = remove(
        buffer.getvalue(),
        session=session
    )

    garment = Image.open(
        io.BytesIO(result)
    ).convert("RGBA")

    return standardize_image(garment)


# =========================================================
# IMAGE → DATA URL
# =========================================================

def image_to_data_url(image):

    image = image.convert("RGB")

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="JPEG",
        quality=90
    )

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return (
        "data:image/jpeg;base64,"
        + encoded
    )


# =========================================================
# OPENROUTER GENERATION
# =========================================================

def openrouter_product_image(
    garment_crop,
    category
):

    api_key = st.secrets.get(
        "OPENROUTER_API_KEY",
        None
    )

    if not api_key:
        raise RuntimeError(
            "No OpenRouter API key."
        )

    reference = image_to_data_url(
        garment_crop
    )

    prompt = f"""
Create a clean ecommerce catalogue photograph of ONLY
the {category.lower()} garment shown in the reference image.

Remove the wearer completely.

Preserve the garment's:
- exact color
- design
- graphics
- patterns
- texture
- sleeve length
- neckline
- proportions

Reconstruct garment areas hidden by the person naturally.

Show only ONE garment.

Front-facing ghost mannequin style.

No visible person.
No skin.
No face.
No hands.
No legs.
No hanger.
No accessories.
No additional clothes.
No watermark.

Place the complete garment in the center of a plain
light-grey square studio background.
"""

    headers = {
        "Authorization":
            f"Bearer {api_key}",

        "Content-Type":
            "application/json",

        "X-Title":
            "FitCheck"
    }

    payload = {
        "model": MODEL,

        "prompt": prompt,

        "aspect_ratio": "1:1",

        "input_references": [
            {
                "type": "image_url",

                "image_url": {
                    "url": reference
                }
            }
        ]
    }

    response = requests.post(
        OPENROUTER_URL,
        headers=headers,
        json=payload,
        timeout=180
    )

    if not response.ok:

        raise RuntimeError(
            f"OpenRouter error "
            f"{response.status_code}: "
            f"{response.text}"
        )

    result = response.json()

    images = result.get("data") or []

    if not images:
        raise RuntimeError(
            "OpenRouter returned no image."
        )

    encoded = images[0].get(
        "b64_json"
    )

    if not encoded:
        raise RuntimeError(
            "No generated image data returned."
        )

    image_bytes = base64.b64decode(
        encoded
    )

    generated = Image.open(
        io.BytesIO(image_bytes)
    ).convert("RGB")

    return standardize_image(
        generated
    )


# =========================================================
# MAIN FUNCTION USED BY FITCHECK
# =========================================================

def generate_product_image(
    garment_crop,
    category
):

    """
    Try generative garment reconstruction first.

    If OpenRouter is unavailable, has no credits,
    or generation fails, automatically use the
    local processing pipeline instead.
    """

    try:

        image = openrouter_product_image(
            garment_crop,
            category
        )

        return image

    except Exception as error:

        # Don't crash FitCheck.
        print(
            "OpenRouter unavailable. "
            "Using local garment processing."
        )

        print(error)

        return local_product_image(
            garment_crop
        )