import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="FitCheck",
    page_icon=":material/checkroom:",
    layout="wide"
)

# -----------------------------
# PAGE FUNCTIONS
# -----------------------------

def home():

    WARDROBE_FILE = "data/wardrobe.csv"

    wardrobe_count = 0

    if (
        os.path.exists(WARDROBE_FILE)
        and os.path.getsize(WARDROBE_FILE) > 0
    ):
        try:
            wardrobe = pd.read_csv(WARDROBE_FILE)
            wardrobe_count = len(wardrobe)
        except pd.errors.EmptyDataError:
            wardrobe_count = 0

    SAVED_OUTFITS_FILE = "data/saved_outfits.csv"

    saved_outfits_count = 0

    if (
        os.path.exists(SAVED_OUTFITS_FILE)
        and os.path.getsize(SAVED_OUTFITS_FILE) > 0
    ):

        try:

            saved_outfits = pd.read_csv(
                SAVED_OUTFITS_FILE
            )

            saved_outfits_count = len(
                saved_outfits
            )

        except pd.errors.EmptyDataError:

            saved_outfits_count = 0

    st.title(":material/checkroom: FitCheck")

    st.subheader(
        "Your wardrobe. Your wishlist. "
        "Your perfect look — powered by AI."
    )

    st.write(
        "An AI-powered virtual wardrobe for smarter styling and shopping."
    )

    st.divider()

    st.header(":material/dashboard: Your Fashion Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            ":material/checkroom: Wardrobe Items",
            wardrobe_count
        )

    with col2:
        st.metric(
            ":material/auto_awesome: Saved Outfits",
            saved_outfits_count
        )

    with col3:
        st.metric(
            ":material/favorite: Wishlist Items",
            0
        )

    st.divider()

    st.header("Explore FitCheck")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader(":material/checkroom: Digital Wardrobe")
        st.write(
            "Upload, classify and organize all your clothing items."
        )

        st.subheader(":material/auto_awesome: AI Outfit Generator")
        st.write(
            "Get intelligent outfit recommendations "
            "using items from your wardrobe."
        )

    with col2:

        st.subheader(":material/favorite: Wishlist")
        st.write(
            "Save clothing items you're considering purchasing."
        )

        st.subheader(":material/auto_fix_high: Virtual Try-On")
        st.write(
            "Visualize how selected clothing items could look on you."
        )


# -----------------------------
# NAVIGATION
# -----------------------------

home_page = st.Page(
    home,
    title="Home",
    icon=":material/home:",
    default=True
)

wardrobe_page = st.Page(
    "pages/wardrobe.py",
    title="My Wardrobe",
    icon=":material/checkroom:"
)

outfit_page = st.Page(
    "pages/outfit_generator.py",
    title="Outfit Generator",
    icon=":material/auto_awesome:"
)

wishlist_page = st.Page(
    "pages/wishlist.py",
    title="Wishlist",
    icon=":material/shopping_bag:"
)

favourites_page = st.Page(
    "pages/favourites.py",
    title="Favourites",
    icon=":material/favorite:"
)

saved_outfits_page = st.Page(
    "pages/saved_outfits.py",
    title="Saved Outfits",
    icon=":material/bookmarks:"
)

virtual_tryon_page = st.Page(
    "pages/virtual_try_on.py",
    title="Virtual Try-On",
    icon=":material/auto_fix_high:"
)

pg = st.navigation(
    {
        "FitCheck": [
            home_page,
            wardrobe_page,
            outfit_page,
            wishlist_page,
            favourites_page,
            saved_outfits_page,
            virtual_tryon_page
        ]
    }
)

pg.run()