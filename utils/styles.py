import streamlit as st


def apply_global_styles():

    st.markdown(
        """
        <style>

        /* =========================================
           FITCHECK DESIGN SYSTEM
           ========================================= */


        /* -----------------------------------------
           MAIN APP
           ----------------------------------------- */

        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

        html,
        body,
        [class*="css"],
        .stApp,
        button,
        input,
        textarea,
        select {
            font-family: 'DM Sans', sans-serif !important;
        }

        h1 {
            font-family: 'Playfair Display', serif !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em !important;
        }

        h2, h3, h4, h5, h6 {
            font-family: 'DM Sans', sans-serif !important;
        } 


        .stApp {
            background-color: #F7F6F2;
            color: #171717;
        }


        .block-container {
            max-width: 1250px;

            padding-top: 2.5rem;
            padding-bottom: 4rem;

            padding-left: 3rem;
            padding-right: 3rem;
        }


        /* -----------------------------------------
           TYPOGRAPHY
           ----------------------------------------- */ 

        h1 {
            font-size: 3rem !important;
            font-weight: 700 !important;

            letter-spacing: -0.045em;

            color: #171717;

            margin-bottom: 0.6rem !important;
        }


        h2 {
            font-size: 2rem !important;

            font-weight: 650 !important;

            letter-spacing: -0.025em;

            color: #171717;
        }


        h3 {
            font-weight: 600 !important;

            color: #171717;
        }


        p {
            color: #525252;

            line-height: 1.65;
        }


        /* -----------------------------------------
           SIDEBAR
           ----------------------------------------- */

        section[data-testid="stSidebar"] {

            background-color: #F0EEE9;

            border-right:
                1px solid #E1DED8;
        }


        section[data-testid="stSidebar"]
        > div {

            padding-top: 1.5rem;
        }


        section[data-testid="stSidebar"]
        a {

            border-radius: 9px;

            margin-bottom: 4px;
        }


        section[data-testid="stSidebar"]
        a:hover {

            background-color:
                rgba(139, 41, 66, 0.08);
        }


        /* -----------------------------------------
           BUTTONS
           ----------------------------------------- */

        .stButton > button {

            min-height: 44px;

            border-radius: 9px;

            border:
                1px solid #D9D5CF;

            font-weight: 600;

            transition:
                all 0.18s ease;

            box-shadow: none;
        }


        .stButton > button:hover {

            border-color: #171717;

            transform:
                translateY(-1px);
        }


        /* Primary button */

        button[kind="primary"] {

            background-color:
                #171717 !important;

            color:
                white !important;

            border:
                1px solid #171717 !important;
        }


        button[kind="primary"]:hover {

            background-color:
                #8B2942 !important;

            border-color:
                #8B2942 !important;
        }


        /* -----------------------------------------
           INPUTS
           ----------------------------------------- */

        div[data-baseweb="input"] {

            border-radius: 9px;
        }


        div[data-baseweb="select"] > div {

            border-radius: 9px;
        }


        textarea {

            border-radius:
                9px !important;
        }


        /* -----------------------------------------
           FILE UPLOADER
           ----------------------------------------- */

        section[data-testid="stFileUploaderDropzone"] {

            background-color:
                #FFFFFF;

            border:
                1px dashed #CFCBC5;

            border-radius:
                14px;

            padding:
                1.2rem;
        }


        section[data-testid="stFileUploaderDropzone"]:hover {

            border-color:
                #8B2942;
        }


        /* -----------------------------------------
           METRIC CARDS
           ----------------------------------------- */

        div[data-testid="stMetric"] {

            background-color:
                #FFFFFF;

            border:
                1px solid #E7E4DF;

            border-radius:
                14px;

            padding:
                1.4rem;

            box-shadow:
                0 3px 14px
                rgba(0, 0, 0, 0.035);
        }


        div[data-testid="stMetricLabel"] {

            color:
                #77716B;
        }


        div[data-testid="stMetricValue"] {

            color:
                #171717;

            font-weight:
                700;
        }


        /* -----------------------------------------
           TABS
           ----------------------------------------- */

        button[data-baseweb="tab"] {

            font-weight:
                600;

            color:
                #716C67;
        }


        button[data-baseweb="tab"][aria-selected="true"] {

            color:
                #171717;
        }


        div[data-baseweb="tab-highlight"] {

            background-color:
                #8B2942;
        }


        /* -----------------------------------------
           EXPANDERS
           ----------------------------------------- */

        div[data-testid="stExpander"] {

            background:
                #FFFFFF;

            border:
                1px solid #E7E4DF;

            border-radius:
                12px;
        }


        /* -----------------------------------------
           ALERTS
           ----------------------------------------- */

        div[data-testid="stAlert"] {

            border-radius:
                12px;
        }


        /* -----------------------------------------
           CONTAINERS
           ----------------------------------------- */

        div[data-testid="stVerticalBlockBorderWrapper"] {

            border-color:
                #E7E4DF !important;

            border-radius:
                14px !important;

            background-color:
                #FFFFFF;
        }


        /* -----------------------------------------
           IMAGES
           ----------------------------------------- */

        img {

            border-radius:
                10px;
        }


        /* -----------------------------------------
           DIVIDERS
           ----------------------------------------- */

        hr {

            border-color:
                #E1DED8 !important;

            margin-top:
                2rem !important;

            margin-bottom:
                2rem !important;
        }


        /* -----------------------------------------
           CAPTIONS
           ----------------------------------------- */

        div[data-testid="stCaptionContainer"] {

            color:
                #77716B;
        }


        /* -----------------------------------------
           LINKS
           ----------------------------------------- */

        a {

            color:
                #8B2942;
        }


        /* -----------------------------------------
           SCROLLBAR
           ----------------------------------------- */

        ::-webkit-scrollbar {

            width:
                8px;

            height:
                8px;
        }


        ::-webkit-scrollbar-track {

            background:
                transparent;
        }


        ::-webkit-scrollbar-thumb {

            background:
                #C9C5BF;

            border-radius:
                10px;
        }


        ::-webkit-scrollbar-thumb:hover {

            background:
                #A7A19A;
        }


        /* -----------------------------------------
           FITCHECK CUSTOM CLASSES
           ----------------------------------------- */

        .fitcheck-eyebrow {

            color:
                #8B2942;

            font-size:
                0.76rem;

            font-weight:
                700;

            letter-spacing:
                0.14em;

            text-transform:
                uppercase;

            margin-bottom:
                0.6rem;
        }


        .fitcheck-subtitle {

            color:
                #66615C;

            font-size:
                1.05rem;

            max-width:
                680px;

            line-height:
                1.7;

            margin-bottom:
                1.5rem;
        }


        .fitcheck-section-label {

            color:
                #8B2942;

            font-size:
                0.75rem;

            font-weight:
                700;

            letter-spacing:
                0.12em;

            text-transform:
                uppercase;
        }


        .fitcheck-card {

            background:
                #FFFFFF;

            border:
                1px solid #E7E4DF;

            border-radius:
                14px;

            padding:
                1.5rem;

            height:
                100%;

            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease;
        }


        .fitcheck-card:hover {

            transform:
                translateY(-3px);

            box-shadow:
                0 8px 25px
                rgba(0, 0, 0, 0.06);
        }


        .fitcheck-card-title {

            color:
                #171717;

            font-size:
                1.05rem;

            font-weight:
                650;

            margin-bottom:
                0.5rem;
        }


        .fitcheck-card-text {

            color:
                #716C67;

            font-size:
                0.9rem;

            line-height:
                1.6;
        }


        /* -----------------------------------------
           MOBILE
           ----------------------------------------- */

        @media (
            max-width: 768px
        ) {

            .block-container {

                padding-left:
                    1.2rem;

                padding-right:
                    1.2rem;

                padding-top:
                    1.5rem;
            }


            h1 {

                font-size:
                    2.3rem !important;
            }

        }

        </style>
        """,

        unsafe_allow_html=True
    )


def page_header(
    eyebrow,
    title,
    description
):

    st.markdown(
        f"""
        <div class="fitcheck-eyebrow">
            {eyebrow}
        </div>

        <h1>
            {title}
        </h1>

        <div class="fitcheck-subtitle">
            {description}
        </div>
        """,

        unsafe_allow_html=True
    )