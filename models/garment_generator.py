from PIL import Image
from rembg import remove
import io

from models.image_processor import get_rembg_session


CANVAS_SIZE = 768
GARMENT_SIZE = 620


def normalize_garment(garment):

    garment = garment.convert("RGBA")

    alpha = garment.getchannel("A")

    bbox = alpha.getbbox()

    if bbox:
        garment = garment.crop(bbox)

    garment.thumbnail(
        (GARMENT_SIZE, GARMENT_SIZE),
        Image.Resampling.LANCZOS
    )

    canvas = Image.new(
        "RGBA",
        (CANVAS_SIZE, CANVAS_SIZE),
        (245, 245, 245, 255)
    )

    x = (
        CANVAS_SIZE - garment.width
    ) // 2

    y = (
        CANVAS_SIZE - garment.height
    ) // 2

    canvas.alpha_composite(
        garment,
        (x, y)
    )

    return canvas.convert("RGB")


def create_catalogue_image(crop):

    crop = crop.convert("RGB")

    buffer = io.BytesIO()

    crop.save(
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

    return normalize_garment(
        garment
    )