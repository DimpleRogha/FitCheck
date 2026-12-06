import streamlit as st
from ultralytics import YOLO
from huggingface_hub import hf_hub_download
from PIL import Image


MODEL_REPO = "dumbtintin/yolov8n-deepfashion2"
MODEL_FILE = "yolov8n-deepfashion2.onnx"


# DeepFashion2 categories
DEEPFASHION_CLASSES = {
    0: "Short Sleeve Top",
    1: "Long Sleeve Top",
    2: "Short Sleeve Outwear",
    3: "Long Sleeve Outwear",
    4: "Vest",
    5: "Sling",
    6: "Shorts",
    7: "Trousers",
    8: "Skirt",
    9: "Short Sleeve Dress",
    10: "Long Sleeve Dress",
    11: "Vest Dress",
    12: "Sling Dress"
}


FITCHECK_CATEGORY_MAP = {
    "Short Sleeve Top": "Top",
    "Long Sleeve Top": "Top",

    "Short Sleeve Outwear": "Jacket",
    "Long Sleeve Outwear": "Jacket",

    "Vest": "Top",
    "Sling": "Top",

    "Shorts": "Bottom",
    "Trousers": "Bottom",
    "Skirt": "Bottom",

    "Short Sleeve Dress": "Dress",
    "Long Sleeve Dress": "Dress",
    "Vest Dress": "Dress",
    "Sling Dress": "Dress"
}


@st.cache_resource
def load_garment_detector():

    model_path = hf_hub_download(
        repo_id=MODEL_REPO,
        filename=MODEL_FILE
    )

    return YOLO(
        model_path,
        task="detect"
    )


def detect_garments(image, confidence=0.30):

    image = image.convert("RGB")

    model = load_garment_detector()

    results = model.predict(
        image,
        conf=confidence,
        verbose=False
    )

    detected_items = []

    if not results:
        return detected_items

    result = results[0]

    if result.boxes is None:
        return detected_items

    for box in result.boxes:

        class_id = int(box.cls[0])
        score = float(box.conf[0])

        x1, y1, x2, y2 = [
            int(value)
            for value in box.xyxy[0].tolist()
        ]

        fashion_label = DEEPFASHION_CLASSES.get(
            class_id,
            "Unknown"
        )

        category = FITCHECK_CATEGORY_MAP.get(
            fashion_label,
            "Other"
        )

        # Add some padding around garment
        width, height = image.size

        box_width = x2 - x1
        box_height = y2 - y1

        pad_x = int(box_width * 0.08)
        pad_y = int(box_height * 0.08)

        crop_x1 = max(0, x1 - pad_x)
        crop_y1 = max(0, y1 - pad_y)

        crop_x2 = min(width, x2 + pad_x)
        crop_y2 = min(height, y2 + pad_y)

        garment_crop = image.crop(
            (
                crop_x1,
                crop_y1,
                crop_x2,
                crop_y2
            )
        )

        detected_items.append(
            {
                "label": fashion_label,
                "category": category,
                "confidence": score,

                "bbox": (
                    x1,
                    y1,
                    x2,
                    y2
                ),

                "crop": garment_crop
            }
        )

    # Highest confidence first
    detected_items.sort(
        key=lambda item: item["confidence"],
        reverse=True
    )

    return detected_items