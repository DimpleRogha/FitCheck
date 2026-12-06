from PIL import Image
from rembg import remove, new_session
import streamlit as st
import io


CANVAS_SIZE = 768
GARMENT_MAX_SIZE = 650

@st.cache_resource
def get_rembg_session():
    return new_session("u2netp")

def process_garment_image(image):
    """
    Removes the background and places the garment
    on a standardized 768x768 light background.
    """

    # Make sure image is RGB
    image = image.convert("RGB")

    # -----------------------------
    # Remove background
    # -----------------------------
    buffer = io.BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    session = get_rembg_session()

    removed_bytes = remove(
        buffer.getvalue(),
        session=session
    )
    garment = Image.open(
        io.BytesIO(removed_bytes)
    ).convert("RGBA")

    # -----------------------------
    # Crop empty transparent area
    # -----------------------------
    alpha = garment.getchannel("A")

    bbox = alpha.getbbox()

    if bbox:
        garment = garment.crop(bbox)

    # -----------------------------
    # Resize while preserving ratio
    # -----------------------------
    garment.thumbnail(
        (GARMENT_MAX_SIZE, GARMENT_MAX_SIZE),
        Image.Resampling.LANCZOS
    )

    # -----------------------------
    # Standard canvas
    # -----------------------------
    canvas = Image.new(
        "RGBA",
        (CANVAS_SIZE, CANVAS_SIZE),
        (242, 242, 242, 255)
    )

    # Center garment
    x = (CANVAS_SIZE - garment.width) // 2
    y = (CANVAS_SIZE - garment.height) // 2

    canvas.alpha_composite(
        garment,
        (x, y)
    )

    return canvas.convert("RGB")