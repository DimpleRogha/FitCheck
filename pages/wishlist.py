import streamlit as st
import pandas as pd
from PIL import Image
import requests
import io
import os
import uuid

from models.product_importer import import_product
from utils.styles import (
    apply_global_styles,
    page_header
)

apply_global_styles()

page_header(
    "SHOP SMARTER",
    "Wishlist",
    "Bring products from different fashion stores together in one place."
)

# =========================================================
# PATHS
# =========================================================

DATA_FOLDER = "data"
UPLOAD_FOLDER = "uploads/wishlist"

WISHLIST_FILE = os.path.join(
    DATA_FOLDER,
    "wishlist.csv"
)

os.makedirs(
    DATA_FOLDER,
    exist_ok=True
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# =========================================================
# LOAD WISHLIST
# =========================================================

def load_wishlist():

    columns = [
        "id",
        "name",
        "price",
        "store",
        "url",
        "image"
    ]

    if (
        os.path.exists(WISHLIST_FILE)
        and os.path.getsize(WISHLIST_FILE) > 0
    ):

        try:

            return pd.read_csv(
                WISHLIST_FILE
            )

        except pd.errors.EmptyDataError:
            pass


    return pd.DataFrame(
        columns=columns
    )


# =========================================================
# DOWNLOAD PRODUCT IMAGE
# =========================================================

def download_image(
    image_url,
    item_id
):

    if not image_url:
        return ""


    try:

        headers = {
            "User-Agent":
                "Mozilla/5.0"
        }


        response = requests.get(
            image_url,
            headers=headers,
            timeout=15
        )


        if not response.ok:
            return ""


        image = Image.open(
            io.BytesIO(
                response.content
            )
        ).convert("RGB")


        path = os.path.join(
            UPLOAD_FOLDER,
            f"{item_id}.jpg"
        )


        image.save(
            path,
            "JPEG",
            quality=95
        )


        return path


    except Exception:

        return ""


# =========================================================
# SAVE PRODUCT
# =========================================================

def save_product(
    name,
    price,
    store,
    url,
    image_url
):

    wishlist = load_wishlist()

    item_id = str(
        uuid.uuid4()
    )


    image_path = download_image(
        image_url,
        item_id
    )


    new_item = {

        "id":
            item_id,

        "name":
            name,

        "price":
            price,

        "store":
            store,

        "url":
            url,

        "image":
            image_path
    }


    wishlist = pd.concat(
        [
            wishlist,
            pd.DataFrame(
                [new_item]
            )
        ],
        ignore_index=True
    )


    wishlist.to_csv(
        WISHLIST_FILE,
        index=False
    )


# =========================================================
# DELETE PRODUCT
# =========================================================

def delete_product(
    item_id
):

    wishlist = load_wishlist()


    item = wishlist[
        wishlist["id"].astype(str)
        == str(item_id)
    ]


    if not item.empty:

        image_path = str(
            item.iloc[0]["image"]
        )


        if (
            image_path
            and
            image_path != "nan"
            and
            os.path.exists(image_path)
        ):

            try:

                os.remove(
                    image_path
                )

            except OSError:

                pass


    wishlist = wishlist[
        wishlist["id"].astype(str)
        != str(item_id)
    ]


    wishlist.to_csv(
        WISHLIST_FILE,
        index=False
    )



import_tab, wishlist_tab = st.tabs(
    [
        "🔗 Import Product",
        ":material/favorite: My Wishlist"
    ]
)


# =========================================================
# IMPORT PRODUCT
# =========================================================

with import_tab:

    st.subheader(
        "Import from an online store"
    )


    product_url = st.text_input(
        "Paste product link",
        placeholder=(
            "https://www.myntra.com/..."
        )
    )


    if st.button(
        ":material/search: Import Product",
        type="primary"
    ):

        if not product_url.strip():

            st.warning(
                "Paste a product link first."
            )


        elif not product_url.startswith(
            (
                "http://",
                "https://"
            )
        ):

            st.warning(
                "Please enter a valid URL."
            )


        else:

            with st.spinner(
                "FitCheck is reading the product..."
            ):

                product = import_product(
                    product_url
                )


            st.session_state[
                "imported_product"
            ] = product


    # =====================================================
    # PRODUCT REVIEW
    # =====================================================

    product = st.session_state.get(
        "imported_product"
    )


    if product:

        st.divider()


        if not product["success"]:

            st.warning(
                "FitCheck couldn't read all "
                "the product information automatically."
            )

            if product.get("error"):
                st.error(
                    f"Import details: {product['error']}"
                )

            st.caption(
                "You can enter the missing details manually."
            )


        image_url = product.get(
            "image",
            ""
        )


        image_column, info_column = (
            st.columns(
                [1, 2]
            )
        )


        with image_column:

            if image_url:

                st.image(
                    image_url,
                    use_container_width=True
                )

            else:

                st.info(
                    "Product image unavailable"
                )


        with info_column:

            name = st.text_input(
                "Product Name",
                value=product.get(
                    "name",
                    ""
                )
            )


            price = st.text_input(
                "Price",
                value=product.get(
                    "price",
                    ""
                )
            )


            store = st.text_input(
                "Store",
                value=product.get(
                    "store",
                    ""
                )
            )


            st.caption(
                "Original product link will "
                "be saved automatically."
            )


            if st.button(
                ":material/favorite: Add to Wishlist",
                use_container_width=True,
                type="primary"
            ):

                if not name.strip():

                    st.warning(
                        "Please enter a product name."
                    )

                else:

                    save_product(
                        name=name,
                        price=price,
                        store=store,
                        url=product_url,
                        image_url=image_url
                    )


                    st.success(
                        ":material/favorite: Product added to your Wishlist!"
                    )


                    if (
                        "imported_product"
                        in st.session_state
                    ):

                        del st.session_state[
                            "imported_product"
                        ]


# =========================================================
# DISPLAY WISHLIST
# =========================================================

with wishlist_tab:

    wishlist = load_wishlist()


    if wishlist.empty:

        st.info(
            "Your shopping wishlist is empty."
        )


    else:

        st.caption(
            f"{len(wishlist)} product(s)"
        )


        ITEMS_PER_ROW = 3


        for start in range(
            0,
            len(wishlist),
            ITEMS_PER_ROW
        ):

            row = wishlist.iloc[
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

                    with st.container(
                        border=True
                    ):


                        image_path = str(
                            item["image"]
                        )


                        if (
                            image_path
                            and
                            image_path != "nan"
                            and
                            os.path.exists(
                                image_path
                            )
                        ):

                            st.image(
                                image_path,
                                use_container_width=True
                            )


                        st.markdown(
                            f"### {item['name']}"
                        )


                        if (
                            str(item["store"])
                            != "nan"
                        ):

                            st.caption(
                                item["store"]
                            )


                        if (
                            str(item["price"])
                            != "nan"
                            and
                            str(item["price"])
                        ):

                            st.markdown(
                                f"**₹ {item['price']}**"
                            )


                        url = str(
                            item["url"]
                        )


                        if (
                            url
                            and
                            url != "nan"
                        ):

                            st.link_button(
                                ":material/shopping_bag: View Product",
                                url,
                                use_container_width=True
                            )


                        if st.button(
                            ":material/delete: Remove",
                            key=(
                                f"delete_product_"
                                f"{item['id']}"
                            ),
                            use_container_width=True
                        ):

                            delete_product(
                                item["id"]
                            )

                            st.rerun()