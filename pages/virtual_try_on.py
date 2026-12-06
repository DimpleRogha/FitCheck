import streamlit as st
import pandas as pd
from PIL import Image
import os

from utils.styles import (
    apply_global_styles,
    page_header
)

apply_global_styles()

page_header(
    "EXPERIMENTAL",
    "Virtual Try-On",
    "Preview how selected wardrobe pieces could look on you."
)

st.info(
    "Virtual Try-On is currently an experimental FitCheck feature."
)
WARDROBE_FILE = "data/wardrobe.csv"


# =========================================================
# LOAD WARDROBE
# =========================================================

def load_wardrobe():

    if (
        os.path.exists(WARDROBE_FILE)
        and os.path.getsize(WARDROBE_FILE) > 0
    ):

        try:
            return pd.read_csv(WARDROBE_FILE)

        except pd.errors.EmptyDataError:
            pass

    return pd.DataFrame()



# =========================================================
# LOAD CLOTHES
# =========================================================

wardrobe = load_wardrobe()


if wardrobe.empty:

    st.warning(
        "Your wardrobe is empty."
    )

    st.info(
        "Add clothing to My Wardrobe before "
        "using Virtual Try-On."
    )

    st.stop()


# Only garments suitable for VTON
supported_categories = [
    "Top",
    "Jacket",
    "Dress"
]


available = wardrobe[
    wardrobe["category"].isin(
        supported_categories
    )
].copy()


if available.empty:

    st.warning(
        "You currently don't have any Tops, "
        "Jackets or Dresses available for try-on."
    )

    st.stop()


# =========================================================
# STEP 1
# =========================================================

st.subheader(
    "1. Upload your photo"
)


person_file = st.file_uploader(
    "Upload a clear full-body or upper-body photo",
    type=[
        "jpg",
        "jpeg",
        "png"
    ],
    key="tryon_person"
)


if person_file:

    person_image = Image.open(
        person_file
    ).convert("RGB")


    st.image(
        person_image,
        width=300,
        caption="Your photo"
    )


# =========================================================
# STEP 2
# =========================================================

st.divider()

st.subheader(
    "2. Choose what you want to try on"
)


# Select using ID instead of name
# because two garments may have the same name.

item_options = available[
    "id"
].astype(str).tolist()


def garment_label(item_id):

    item = available[
        available["id"].astype(str)
        == str(item_id)
    ].iloc[0]

    return (
        f"{item['name']} "
        f"• {item['category']} "
        f"• {item['color']}"
    )


selected_id = st.selectbox(
    "Select garment",
    item_options,
    format_func=garment_label
)


selected = available[
    available["id"].astype(str)
    == str(selected_id)
].iloc[0]


garment_path = str(
    selected["image"]
)


if os.path.exists(
    garment_path
):

    st.image(
        garment_path,
        width=300,
        caption=selected["name"]
    )


# =========================================================
# STEP 3
# =========================================================

st.divider()

st.subheader(
    "3. Generate your look"
)


if not person_file:

    st.info(
        "Upload your photo to continue."
    )


else:

    if st.button(
        ":material/auto_fix_high: Try It On",
        type="primary",
        use_container_width=True
    ):

        st.session_state[
            "tryon_requested"
        ] = True


# =========================================================
# RESULT PLACEHOLDER
# =========================================================

if st.session_state.get(
    "tryon_requested",
    False
):

    st.warning(
        "Virtual try-on model connection "
        "has not been configured yet."
    )

    st.caption(
        "Your person image and selected garment "
        "are ready to be sent to the VTON model."
    )