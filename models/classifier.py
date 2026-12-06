import streamlit as st
from transformers import pipeline


CATEGORIES = [
    "a photo of a top or t-shirt",
    "a photo of pants, jeans or trousers",
    "a photo of a dress",
    "a photo of a jacket or coat",
    "a photo of shoes or footwear",
    "a photo of a fashion accessory"
]

CATEGORY_MAP = {
    "a photo of a top or t-shirt": "Top",
    "a photo of pants, jeans or trousers": "Bottom",
    "a photo of a dress": "Dress",
    "a photo of a jacket or coat": "Jacket",
    "a photo of shoes or footwear": "Shoes",
    "a photo of a fashion accessory": "Accessory"
}


@st.cache_resource
def load_classifier():
    return pipeline(
        task="zero-shot-image-classification",
        model="openai/clip-vit-base-patch32"
    )


def classify_clothing(image):

    classifier = load_classifier()

    results = classifier(
        image,
        candidate_labels=CATEGORIES
    )

    best_result = results[0]

    category = CATEGORY_MAP[best_result["label"]]
    confidence = best_result["score"]

    return category, confidence