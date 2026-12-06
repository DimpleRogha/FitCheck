import streamlit as st
import pandas as pd
from PIL import Image
import os
import uuid
import base64
import hashlib
import html

from models.garment_detector import detect_garments
from models.product_generator import generate_product_image
from utils.styles import (
    apply_global_styles,
    page_header
)

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="My Wardrobe | FitCheck",
    page_icon=":material/checkroom:",
    layout="wide"
)

apply_global_styles()


# =========================================================
# PATHS
# =========================================================

DATA_FOLDER = "data"
UPLOAD_FOLDER = "uploads/wardrobe"
CSV_FILE = os.path.join(DATA_FOLDER, "wardrobe.csv")

os.makedirs(DATA_FOLDER, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================================================
# CONSTANTS
# =========================================================

CATEGORIES = [
    "Top",
    "Bottom",
    "Dress",
    "Jacket",
    "Shoes",
    "Accessory"
]

COLORS = [
    "Black",
    "White",
    "Blue",
    "Red",
    "Green",
    "Brown",
    "Grey",
    "Pink",
    "Yellow",
    "Purple",
    "Orange",
    "Beige",
    "Other"
]

OCCASIONS = [
    "Casual",
    "College",
    "Formal",
    "Party",
    "Sports"
]


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_file_hash(uploaded_file):
    """
    Creates a unique hash for an uploaded image.

    This prevents the AI models from running again
    every time the user changes a dropdown.
    """

    file_bytes = uploaded_file.getvalue()

    return hashlib.md5(
        file_bytes
    ).hexdigest()


def load_wardrobe():

    columns = [
        "id",
        "name",
        "category",
        "color",
        "occasion",
        "image",
        "wishlist"
    ]

    if (
        os.path.exists(CSV_FILE)
        and os.path.getsize(CSV_FILE) > 0
    ):
        try:
            wardrobe = pd.read_csv(CSV_FILE)

            # Upgrade old wardrobe automatically
            if "wishlist" not in wardrobe.columns:
                wardrobe["wishlist"] = False
                wardrobe.to_csv(CSV_FILE, index=False)

            return wardrobe

        except pd.errors.EmptyDataError:
            pass

    return pd.DataFrame(columns=columns)

def save_item(
    name,
    category,
    color,
    occasion,
    processed_image
):

    wardrobe = load_wardrobe()

    # Every stored wardrobe image gets a unique filename
    filename = f"{uuid.uuid4()}.jpg"

    image_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    # Save processed catalogue image
    processed_image.convert("RGB").save(
        image_path,
        format="JPEG",
        quality=95
    )

    new_item = {
        "id": str(uuid.uuid4()),
        "name": name,
        "category": category,
        "color": color,
        "occasion": occasion,
        "image": image_path,
        "wishlist": False
    }

    wardrobe = pd.concat(
        [
            wardrobe,
            pd.DataFrame([new_item])
        ],
        ignore_index=True
    )

    wardrobe.to_csv(
        CSV_FILE,
        index=False
    )


def delete_item(item_id):

    wardrobe = load_wardrobe()

    item = wardrobe[
        wardrobe["id"].astype(str)
        == str(item_id)
    ]

    if item.empty:
        return

    # Delete saved image
    image_path = str(
        item.iloc[0]["image"]
    )

    if os.path.exists(image_path):

        try:
            os.remove(image_path)

        except OSError:
            pass

    # Delete CSV record
    wardrobe = wardrobe[
        wardrobe["id"].astype(str)
        != str(item_id)
    ]

    wardrobe.to_csv(
        CSV_FILE,
        index=False
    )

def toggle_wishlist(item_id):

    wardrobe = load_wardrobe()

    mask = (
        wardrobe["id"].astype(str)
        == str(item_id)
    )

    if not mask.any():
        return

    current_value = wardrobe.loc[
        mask,
        "wishlist"
    ].iloc[0]

    # Handle values read from CSV
    if isinstance(current_value, str):
        current_value = (
            current_value.lower() == "true"
        )

    wardrobe.loc[
        mask,
        "wishlist"
    ] = not bool(current_value)

    wardrobe.to_csv(
        CSV_FILE,
        index=False
    )


def image_to_base64(image_path):

    with open(
        image_path,
        "rb"
    ) as image_file:

        encoded = base64.b64encode(
            image_file.read()
        ).decode()

    return encoded


def clear_detection():

    keys = [
        "detected_file_hash",
        "detected_items"
    ]

    for key in keys:

        if key in st.session_state:
            del st.session_state[key]


# =========================================================
# PAGE HEADER
# =========================================================

page_header(
    "YOUR COLLECTION",
    "My Wardrobe",
    "Upload, organize and manage your clothing collection with AI-powered garment detection."
)


tab1, tab2 = st.tabs(
    [
        ":material/add: Add Clothing",
        ":material/checkroom: My Clothes"
    ]
)


# =========================================================
# TAB 1 — ADD CLOTHING
# =========================================================

with tab1:

    st.subheader(
        "Add Clothing"
    )

    st.write(
        "Upload a garment image or a photo of an outfit. "
        "FitCheck will try to detect each clothing item separately."
    )

    uploaded_file = st.file_uploader(
        "Upload clothing or outfit image",
        type=[
            "jpg",
            "jpeg",
            "png"
        ],
        key="wardrobe_uploader"
    )


    # =====================================================
    # IMAGE UPLOADED
    # =====================================================

    if uploaded_file is not None:

        current_hash = get_file_hash(
            uploaded_file
        )


        # =================================================
        # NEW IMAGE → RUN AI
        # =================================================

        if (
            st.session_state.get(
                "detected_file_hash"
            )
            != current_hash
        ):

            original_image = Image.open(
                uploaded_file
            ).convert("RGB")


            # ---------------------------------------------
            # Show uploaded image
            # ---------------------------------------------

            st.markdown(
                "#### Uploaded Image"
            )

            st.image(
                original_image,
                width=300
            )


            # ---------------------------------------------
            # Detect garments
            # ---------------------------------------------

            with st.spinner(
                ":material/search: FitCheck is detecting clothing items..."
            ):

                try:

                    detected = detect_garments(
                        original_image
                    )

                except Exception as error:

                    st.error(
                        "Garment detection failed."
                    )

                    st.exception(error)

                    detected = []


            processed_items = []


            # ---------------------------------------------
            # Process each detected garment
            # ---------------------------------------------

            if detected:

                progress = st.progress(0)

                for index, item in enumerate(
                    detected
                ):

                    try:

                        with st.spinner(
                            f":material/auto_awesome: Preparing {item['label']}..."
                        ):

                            product_image = (
                                generate_product_image(
                                    item["crop"],
                                    item["category"]
                                )
                            )


                        processed_items.append(
                            {
                                "id": str(
                                    uuid.uuid4()
                                ),

                                "image":
                                    product_image,

                                "category":
                                    item["category"],

                                "label":
                                    item["label"],

                                "confidence":
                                    item["confidence"]
                            }
                        )


                    except Exception as error:

                        st.warning(
                            f"Could not prepare "
                            f"{item.get('label', 'an item')}."
                        )

                        print(error)


                    progress.progress(
                        (index + 1)
                        / len(detected)
                    )


                progress.empty()


            # ---------------------------------------------
            # Store results
            # ---------------------------------------------

            st.session_state[
                "detected_file_hash"
            ] = current_hash

            st.session_state[
                "detected_items"
            ] = processed_items


        # =================================================
        # GET CACHED RESULTS
        # =================================================

        detected_items = (
            st.session_state.get(
                "detected_items",
                []
            )
        )


        # =================================================
        # NOTHING FOUND
        # =================================================

        if not detected_items:

            st.warning(
                "FitCheck couldn't confidently detect "
                "a supported garment in this image."
            )

            st.info(
                "Try a clearer image where the clothing "
                "items are fully visible."
            )


        # =================================================
        # ITEMS FOUND
        # =================================================

        else:

            st.success(
                f":material/auto_awesome: FitCheck found "
                f"{len(detected_items)} "
                f"clothing item(s)."
            )

            st.caption(
                "Review the detected garments. "
                "You can correct their details or remove "
                "anything you don't want to save."
            )

            st.divider()


            # =================================================
            # DISPLAY EACH DETECTED ITEM
            # =================================================

            for index, item in enumerate(
                list(
                    st.session_state[
                        "detected_items"
                    ]
                )
            ):

                item_id = item["id"]

                image_column, details_column = (
                    st.columns(
                        [1, 2],
                        gap="large"
                    )
                )


                # =============================================
                # GARMENT IMAGE
                # =============================================

                with image_column:

                    st.image(
                        item["image"],
                        use_container_width=True
                    )

                    confidence = (
                        item["confidence"]
                        * 100
                    )

                    st.caption(
                        f"AI confidence: "
                        f"{confidence:.0f}%"
                    )


                    # -----------------------------------------
                    # Remove before saving
                    # -----------------------------------------

                    if st.button(
                        ":material/close: Remove item",
                        key=(
                            f"remove_detected_"
                            f"{item_id}"
                        ),
                        use_container_width=True
                    ):

                        st.session_state[
                            "detected_items"
                        ] = [

                            detected_item

                            for detected_item
                            in st.session_state[
                                "detected_items"
                            ]

                            if detected_item[
                                "id"
                            ] != item_id

                        ]

                        st.rerun()


                # =============================================
                # GARMENT DETAILS
                # =============================================

                with details_column:

                    st.markdown(
                        f"### {item['label']}"
                    )


                    # -----------------------------------------
                    # Name
                    # -----------------------------------------

                    name = st.text_input(
                        "Item Name",
                        value=item.get(
                            "edited_name",
                            item["label"]
                        ),
                        key=f"name_{item_id}"
                    )


                    # -----------------------------------------
                    # Category
                    # -----------------------------------------

                    predicted_category = (
                        item.get(
                            "edited_category",
                            item["category"]
                        )
                    )

                    if (
                        predicted_category
                        not in CATEGORIES
                    ):

                        predicted_category = (
                            "Top"
                        )


                    category = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=CATEGORIES.index(
                            predicted_category
                        ),
                        key=f"category_{item_id}",
                        help=(
                            "FitCheck predicts this "
                            "automatically. Correct it "
                            "if necessary."
                        )
                    )


                    # -----------------------------------------
                    # Color
                    # -----------------------------------------

                    previous_color = (
                        item.get(
                            "edited_color",
                            "Other"
                        )
                    )

                    if previous_color not in COLORS:
                        previous_color = "Other"


                    color = st.selectbox(
                        "Color",
                        COLORS,
                        index=COLORS.index(
                            previous_color
                        ),
                        key=f"color_{item_id}"
                    )


                    # -----------------------------------------
                    # Occasion
                    # -----------------------------------------

                    previous_occasion = (
                        item.get(
                            "edited_occasion",
                            "Casual"
                        )
                    )

                    if (
                        previous_occasion
                        not in OCCASIONS
                    ):

                        previous_occasion = (
                            "Casual"
                        )


                    occasion = st.selectbox(
                        "Occasion",
                        OCCASIONS,
                        index=OCCASIONS.index(
                            previous_occasion
                        ),
                        key=f"occasion_{item_id}"
                    )


                    # -----------------------------------------
                    # Remember edited details
                    # -----------------------------------------

                    item[
                        "edited_name"
                    ] = name

                    item[
                        "edited_category"
                    ] = category

                    item[
                        "edited_color"
                    ] = color

                    item[
                        "edited_occasion"
                    ] = occasion


                st.divider()


            # =================================================
            # SAVE ALL DETECTED ITEMS
            # =================================================

            detected_items = (
                st.session_state.get(
                    "detected_items",
                    []
                )
            )


            if detected_items:

                number_of_items = len(
                    detected_items
                )


                if st.button(
                    (
                        f":material/checkroom: Add "
                        f"{number_of_items} "
                        f"item(s) to Wardrobe"
                    ),
                    type="primary",
                    use_container_width=True
                ):

                    saved_count = 0


                    for item in detected_items:

                        name = item.get(
                            "edited_name",
                            item["label"]
                        ).strip()


                        if not name:

                            name = item[
                                "label"
                            ]


                        save_item(
                            name=name,

                            category=item.get(
                                "edited_category",
                                item["category"]
                            ),

                            color=item.get(
                                "edited_color",
                                "Other"
                            ),

                            occasion=item.get(
                                "edited_occasion",
                                "Casual"
                            ),

                            processed_image=item[
                                "image"
                            ]
                        )

                        saved_count += 1


                    st.success(
                        f":material/auto_awesome: {saved_count} item(s) "
                        f"successfully added "
                        f"to your wardrobe!"
                    )


                    clear_detection()

                    st.rerun()


# =========================================================
# TAB 2 — MY CLOTHES
# =========================================================

with tab2:

    wardrobe = load_wardrobe()

    st.subheader(
        "My Clothes"
    )


    # =====================================================
    # EMPTY WARDROBE
    # =====================================================

    if wardrobe.empty:

        st.info(
            "Your wardrobe is empty. "
            "Add your first clothing item!"
        )


    # =====================================================
    # WARDROBE HAS ITEMS
    # =====================================================

    else:

        st.caption(
            f"{len(wardrobe)} "
            f"items in your wardrobe"
        )


        # =================================================
        # CARD CSS
        # =================================================

        st.markdown(
            """
            <style>

            .clothing-card {

                position: relative;

                width: 100%;

                height: 220px;

                border-radius: 15px;

                overflow: hidden;

                cursor: pointer;

                background-color: #f5f5f5;

                margin-bottom: 8px;

                box-shadow:
                    0 3px 10px
                    rgba(0,0,0,0.12);

            }


            .clothing-card img {

                width: 100%;

                height: 100%;

                object-fit: contain;

                display: block;

                transition:
                    transform 0.3s ease;

            }


            .clothing-card:hover img {

                transform:
                    scale(1.04);

            }


            .clothing-overlay {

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
                        rgba(0,0,0,0.05)
                    );

                opacity: 0;

                transition:
                    opacity 0.3s ease;

            }


            .clothing-card:hover
            .clothing-overlay {

                opacity: 1;

            }


            .clothing-name {

                color: white;

                font-size: 18px;

                font-weight: 700;

                margin-bottom: 8px;

            }


            .clothing-info {

                color: #eeeeee;

                font-size: 14px;

                line-height: 1.7;

            }

            </style>
            """,

            unsafe_allow_html=True
        )


        # =================================================
        # CLOTHING GRID
        # =================================================

        items_per_row = 4


        for start in range(
            0,
            len(wardrobe),
            items_per_row
        ):

            row_items = wardrobe.iloc[
                start:
                start + items_per_row
            ]


            columns = st.columns(
                items_per_row
            )


            for column, (_, item) in zip(
                columns,
                row_items.iterrows()
            ):

                with column:

                    image_path = str(
                        item["image"]
                    )


                    # =========================================
                    # IMAGE EXISTS
                    # =========================================

                    if os.path.exists(
                        image_path
                    ):

                        encoded = (
                            image_to_base64(
                                image_path
                            )
                        )


                        extension = (
                            os.path.splitext(
                                image_path
                            )[1]
                            .lower()
                            .replace(".", "")
                        )


                        if extension == "jpg":
                            extension = "jpeg"


                        # Escape user-controlled text
                        safe_name = html.escape(
                            str(item["name"])
                        )

                        safe_category = html.escape(
                            str(item["category"])
                        )

                        safe_color = html.escape(
                            str(item["color"])
                        )

                        safe_occasion = html.escape(
                            str(item["occasion"])
                        )


                        card_html = (
                            '<div class="clothing-card">'

                            f'<img '
                            f'src="data:image/'
                            f'{extension};base64,'
                            f'{encoded}">'

                            '<div '
                            'class="clothing-overlay">'

                            '<div '
                            'class="clothing-name">'

                            f'{safe_name}'

                            '</div>'

                            '<div '
                            'class="clothing-info">'

                            f':material/checkroom: {safe_category}'
                            '<br>'

                            f'🎨 {safe_color}'
                            '<br>'

                            f'📍 {safe_occasion}'

                            '</div>'

                            '</div>'

                            '</div>'
                        )


                        st.markdown(
                            card_html,
                            unsafe_allow_html=True
                        )


                    # =========================================
                    # IMAGE MISSING
                    # =========================================

                    else:

                        st.warning(
                            "Image unavailable"
                        )

                        st.caption(
                            str(item["name"])
                        )


                    wishlist_value = item.get(
                    "wishlist",
                    False
                    )

                    if isinstance(wishlist_value, str):
                        wishlist_value = (
                            wishlist_value.lower() == "true"
                        )

                    heart = ":material/favorite:" if wishlist_value else ":material/favorite_border:"

                    if st.button(
                        heart,
                        key=f"wishlist_{item['id']}",
                        help=(
                            "Remove from Wishlist"
                            if wishlist_value
                            else "Add to Wishlist"
                        ),
                        use_container_width=True
                    ):

                        toggle_wishlist(
                            item["id"]
                        )

                        st.rerun()

                    # =========================================
                    # DELETE BUTTON
                    # =========================================

                    if st.button(
                        ":material/delete: Delete",
                        key=(
                            f"delete_"
                            f"{item['id']}"
                        ),
                        use_container_width=True
                    ):

                        delete_item(
                            item["id"]
                        )

                        st.rerun()