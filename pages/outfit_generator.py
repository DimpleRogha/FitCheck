import streamlit as st
import pandas as pd
import os

from models.recommender import generate_outfits
from utils.styles import (
    apply_global_styles,
    page_header
)

apply_global_styles()
from models.outfit_storage import (
    save_outfit,
    outfit_is_saved
)

# =========================================================
# PATHS
# =========================================================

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


    return pd.DataFrame(
        columns=[
            "id",
            "name",
            "category",
            "color",
            "occasion",
            "image"
        ]
    )


# =========================================================
# HEADER
# =========================================================

page_header(
    "AI STYLIST",
    "Outfit Generator",
    "Discover new combinations using pieces you already own."
)


wardrobe = load_wardrobe()


# =========================================================
# EMPTY WARDROBE
# =========================================================

if wardrobe.empty:

    st.warning(
        "Your wardrobe is empty."
    )

    st.info(
        "Add some clothes to My Wardrobe first."
    )

    st.stop()


# =========================================================
# OUTFIT SETTINGS
# =========================================================

st.subheader(
    "What are you dressing for?"
)


occasion = st.selectbox(
    "Occasion",
    [
        "Casual",
        "College",
        "Formal",
        "Party",
        "Sports"
    ]
)


# =========================================================
# CHECK WARDROBE
# =========================================================

top_count = len(
    wardrobe[
        wardrobe["category"]
        == "Top"
    ]
)

bottom_count = len(
    wardrobe[
        wardrobe["category"]
        == "Bottom"
    ]
)

dress_count = len(
    wardrobe[
        wardrobe["category"]
        == "Dress"
    ]
)


if (
    top_count == 0
    or bottom_count == 0
) and dress_count == 0:

    st.warning(
        "FitCheck needs either a Top + Bottom "
        "or a Dress to generate an outfit."
    )

    st.stop()


# =========================================================
# GENERATE BUTTON
# =========================================================

if st.button(
    ":material/auto_awesome: Generate My Outfit",
    type="primary",
    use_container_width=True
):

    with st.spinner(
        "FitCheck is styling your wardrobe..."
    ):

        outfits = generate_outfits(
            wardrobe,
            occasion,
            max_results=6
        )

        st.session_state[
            "generated_outfits"
        ] = outfits


# =========================================================
# DISPLAY RESULTS
# =========================================================

outfits = st.session_state.get(
    "generated_outfits",
    []
)


if outfits:

    st.divider()

    st.subheader(
        "Your Outfit Recommendations"
    )


    for outfit_number, outfit in enumerate(
        outfits,
        start=1
    ):

        with st.container(
            border=True
        ):

            header_col1, header_col2 = (
                st.columns(
                    [4, 1]
                )
            )


            with header_col1:

                st.markdown(
                    f"### Look {outfit_number}"
                )


            with header_col2:

                st.metric(
                    "Match",
                    f"{outfit['score']}%"
                )


            # =============================================
            # OUTFIT IMAGES
            # =============================================

            items = outfit["items"]

            image_columns = st.columns(
                len(items)
            )


            for column, item in zip(
                image_columns,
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


            # =============================================
            # WHY IT WORKS
            # =============================================

            st.markdown(
                "**Why this works**"
            )


            for reason in outfit[
                "reasons"
            ]:

                st.write(
                    f"✓ {reason}"
                )

            # =============================================
            # SAVE OUTFIT
            # =============================================

            already_saved = outfit_is_saved(
                outfit["items"]
            )


            if already_saved:

                st.success(
                    ":material/favorite: Saved"
                )


            else:

                if st.button(
                    ":material/favorite_border: Save Outfit",
                    key=f"save_outfit_{outfit_number}",
                    use_container_width=True
                ):

                    save_outfit(
                        name=f"{occasion} Look",
                        occasion=occasion,
                        score=outfit["score"],
                        items=outfit["items"]
                    )

                    st.success(
                        ":material/favorite: Outfit saved!"
                    )

                    st.rerun()