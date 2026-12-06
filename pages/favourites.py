import streamlit as st
import pandas as pd
import os
import base64
import html

from utils.styles import (
    apply_global_styles,
    page_header
)

apply_global_styles()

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

            wardrobe = pd.read_csv(
                WARDROBE_FILE
            )

            # Support wardrobes created before favourites existed
            if "wishlist" not in wardrobe.columns:
                wardrobe["wishlist"] = False

            return wardrobe

        except pd.errors.EmptyDataError:
            pass

    return pd.DataFrame()


# =========================================================
# REMOVE FROM FAVOURITES
# =========================================================

def remove_from_favourites(item_id):

    wardrobe = load_wardrobe()

    mask = (
        wardrobe["id"].astype(str)
        == str(item_id)
    )

    wardrobe.loc[
        mask,
        "wishlist"
    ] = False

    wardrobe.to_csv(
        WARDROBE_FILE,
        index=False
    )


# =========================================================
# IMAGE TO BASE64
# =========================================================

def image_to_base64(path):

    with open(path, "rb") as file:

        return base64.b64encode(
            file.read()
        ).decode()


# =========================================================
# PAGE
# =========================================================

page_header(
    "YOUR PICKS",
    "Favourites",
    "The pieces from your wardrobe you keep coming back to."
)


wardrobe = load_wardrobe()


# =========================================================
# EMPTY WARDROBE
# =========================================================

if wardrobe.empty:

    st.info(
        "Your wardrobe is empty. "
        "Add clothes to your wardrobe first."
    )

    st.stop()


# =========================================================
# FIND FAVOURITES
# =========================================================

favourite_mask = (
    wardrobe["wishlist"]
    .astype(str)
    .str.lower()
    == "true"
)


favourites = wardrobe[
    favourite_mask
].copy()


# =========================================================
# EMPTY FAVOURITES
# =========================================================

if favourites.empty:

    st.info(
        "You haven't added any favourites yet. "
        "Click :material/favorite_border: on an item in My Wardrobe "
        "to add it here."
    )

    st.stop()


# =========================================================
# HEADER
# =========================================================

st.caption(
    f"{len(favourites)} favourite item(s)"
)


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
    <style>

    .favourite-card {
        position: relative;

        width: 100%;
        height: 240px;

        border-radius: 15px;
        overflow: hidden;

        background: #f5f5f5;

        margin-bottom: 8px;

        box-shadow:
            0 3px 10px
            rgba(0,0,0,0.12);
    }


    .favourite-card img {
        width: 100%;
        height: 100%;

        object-fit: contain;

        display: block;

        transition:
            transform 0.3s ease;
    }


    .favourite-card:hover img {
        transform:
            scale(1.04);
    }


    .favourite-overlay {
        position: absolute;

        inset: 0;

        display: flex;

        flex-direction: column;

        justify-content: flex-end;

        padding: 18px;

        box-sizing: border-box;

        background:
            linear-gradient(
                to top,
                rgba(0,0,0,0.90),
                rgba(0,0,0,0.02)
            );

        opacity: 0;

        transition:
            opacity 0.3s ease;
    }


    .favourite-card:hover
    .favourite-overlay {
        opacity: 1;
    }


    .favourite-name {
        color: white;

        font-size: 18px;

        font-weight: 700;

        margin-bottom: 6px;
    }


    .favourite-info {
        color: #eeeeee;

        font-size: 14px;

        line-height: 1.7;
    }

    </style>
    """,

    unsafe_allow_html=True
)


# =========================================================
# FAVOURITES GRID
# =========================================================

ITEMS_PER_ROW = 4


for start in range(
    0,
    len(favourites),
    ITEMS_PER_ROW
):

    row = favourites.iloc[
        start:
        start + ITEMS_PER_ROW
    ]


    columns = st.columns(
        ITEMS_PER_ROW
    )


    for column, (_, item) in zip(
        columns,
        row.iterrows()
    ):

        with column:

            image_path = str(
                item["image"]
            )


            # =================================================
            # IMAGE CARD
            # =================================================

            if os.path.exists(
                image_path
            ):

                encoded = image_to_base64(
                    image_path
                )


                name = html.escape(
                    str(item["name"])
                )

                category = html.escape(
                    str(item["category"])
                )

                color = html.escape(
                    str(item["color"])
                )

                occasion = html.escape(
                    str(item["occasion"])
                )


                card = (
                    '<div class="favourite-card">'

                    f'<img '
                    f'src="data:image/jpeg;base64,{encoded}">'

                    '<div class="favourite-overlay">'

                    f'<div class="favourite-name">'
                    f'{name}'
                    f'</div>'

                    '<div class="favourite-info">'

                    f':material/checkroom: {category}<br>'

                    f'🎨 {color}<br>'

                    f'📍 {occasion}'

                    '</div>'

                    '</div>'

                    '</div>'
                )


                st.markdown(
                    card,
                    unsafe_allow_html=True
                )


            # =================================================
            # UNFAVOURITE
            # =================================================

            if st.button(
                ":material/favorite:",
                key=(
                    f"unfavourite_"
                    f"{item['id']}"
                ),
                help="Remove from Favourites",
                use_container_width=True
            ):

                remove_from_favourites(
                    item["id"]
                )

                st.rerun()