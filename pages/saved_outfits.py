import streamlit as st
import pandas as pd
import os
import json

from models.outfit_storage import (
    load_saved_outfits,
    delete_outfit
)
from utils.styles import (
    apply_global_styles,
    page_header
)

apply_global_styles()

page_header(
    "YOUR LOOKBOOK",
    "Saved Outfits",
    "Keep your favourite FitCheck combinations ready for whenever you need them."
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

            return pd.read_csv(
                WARDROBE_FILE
            )

        except pd.errors.EmptyDataError:
            pass

    return pd.DataFrame()


saved_outfits = load_saved_outfits()
wardrobe = load_wardrobe()


# =========================================================
# EMPTY
# =========================================================

if saved_outfits.empty:

    st.info(
        "You haven't saved any outfits yet."
    )

    st.caption(
        "Generate an outfit and tap "
        ":material/favorite_border: Save Outfit to see it here."
    )

    st.stop()


# =========================================================
# SAVED OUTFITS
# =========================================================

st.caption(
    f"{len(saved_outfits)} saved look(s)"
)


for _, outfit in saved_outfits.iterrows():

    with st.container(
        border=True
    ):

        # -----------------------------------------
        # Header
        # -----------------------------------------

        header1, header2 = st.columns(
            [4, 1]
        )


        with header1:

            st.markdown(
                f"### {outfit['name']}"
            )

            st.caption(
                f"{outfit['occasion']} • "
                f"Saved {outfit['created_at']}"
            )


        with header2:

            st.metric(
                "Match",
                f"{int(outfit['score'])}%"
            )


        # -----------------------------------------
        # Find wardrobe items
        # -----------------------------------------

        try:

            item_ids = json.loads(
                outfit["item_ids"]
            )

        except Exception:

            item_ids = []


        items = []


        for item_id in item_ids:

            match = wardrobe[
                wardrobe["id"].astype(str)
                == str(item_id)
            ]


            if not match.empty:

                items.append(
                    match.iloc[0]
                )


        # -----------------------------------------
        # Display items
        # -----------------------------------------

        if items:

            columns = st.columns(
                len(items)
            )


            for column, item in zip(
                columns,
                items
            ):

                with column:

                    image_path = str(
                        item["image"]
                    )


                    if os.path.exists(
                        image_path
                    ):

                        st.image(
                            image_path,
                            use_container_width=True
                        )


                    st.markdown(
                        f"**{item['name']}**"
                    )


                    st.caption(
                        f"{item['category']} • "
                        f"{item['color']}"
                    )


        else:

            st.warning(
                "The clothing items used in "
                "this outfit are no longer "
                "available in your wardrobe."
            )


        st.divider()


        # -----------------------------------------
        # Delete outfit
        # -----------------------------------------

        if st.button(
            ":material/delete: Remove Saved Outfit",
            key=f"delete_outfit_{outfit['id']}",
            use_container_width=True
        ):

            delete_outfit(
                outfit["id"]
            )

            st.rerun()