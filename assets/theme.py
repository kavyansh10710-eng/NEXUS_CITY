import streamlit as st
import base64


def apply_theme():

    with open("assets/background.png", "rb") as f:
        bg_image = base64.b64encode(f.read()).decode()

    st.markdown(
        f"""
        <style>

        /* =========================
           HIDE STREAMLIT UI
        ========================= */

        header[data-testid="stHeader"] {{
            display: none !important;
        }}

        [data-testid="stToolbar"] {{
            display: none !important;
        }}

        [data-testid="stToolbarActions"] {{
            display: none !important;
        }}

        .stAppDeployButton {{
            display: none !important;
        }}

        #MainMenu {{
            visibility: hidden !important;
        }}

        footer {{
            visibility: hidden !important;
        }}

        /* =========================
           MAIN BACKGROUND
        ========================= */

        .stApp {{
            background-image: url("data:image/png;base64,{bg_image}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            color: white !important;
        }}

        [data-testid="stAppViewContainer"] {{
            background: transparent !important;
        }}

        /* =========================
           SIDEBAR
        ========================= */

        [data-testid="stSidebar"] {{
            background: rgba(5,15,30,0.90) !important;
            border-right: 1px solid rgba(0,229,255,0.20);
            backdrop-filter: blur(15px);
        }}

        /* =========================
           TITLES
        ========================= */

        h1 {{
            color: white !important;
            font-weight: 700 !important;
        }}

        h2, h3, h4 {{
            color: #D4AF37 !important;
        }}

        p, span, label {{
            color: #E5F0FF !important;
        }}

        /* =========================
           METRIC CARDS
        ========================= */

        div[data-testid="metric-container"] {{
            background: rgba(10,20,40,0.75);
            border: 1px solid rgba(0,229,255,0.25);
            border-radius: 15px;
            backdrop-filter: blur(15px);
            box-shadow: 0 0 15px rgba(0,229,255,0.20);
            padding: 10px;
        }}

        /* =========================
           INPUTS
        ========================= */

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input {{
            background: rgba(10,20,40,0.80) !important;
            color: white !important;
            border: 1px solid rgba(0,229,255,0.20) !important;
            border-radius: 10px !important;
        }}

        .stSelectbox > div > div {{
            background: rgba(10,20,40,0.80) !important;
            color: white !important;
            border-radius: 10px;
        }}

        /* =========================
           BUTTONS
        ========================= */

        .stButton button {{
            background: linear-gradient(
                90deg,
                #0B84FF,
                #00C8FF
            ) !important;

            color: white !important;
            border: none !important;
            border-radius: 14px !important;
            font-weight: 600 !important;
            box-shadow: 0 0 20px rgba(0,229,255,0.35);
        }}

        .stButton button:hover {{
            box-shadow: 0 0 25px rgba(0,229,255,0.55);
        }}

        /* =========================
           CARDS
        ========================= */

        .ai-card {{
            background: rgba(10,20,40,0.75);
            border: 1px solid rgba(0,229,255,0.25);
            border-radius: 20px;
            padding: 20px;
            backdrop-filter: blur(15px);
            color: white;
        }}

        /* =========================
           ALERTS
        ========================= */

        .stAlert {{
            background: rgba(10,20,40,0.85) !important;
            border: 1px solid rgba(0,229,255,0.25) !important;
            color: white !important;
        }}

        /* =========================
           DATAFRAME
        ========================= */

        [data-testid="stDataFrame"] {{
            background: rgba(10,20,40,0.80);
            border-radius: 15px;
        }}

        /* =========================
           TABS
        ========================= */

        .stTabs [data-baseweb="tab"] {{
            color: white !important;
        }}

        /* =========================
           SCROLLBAR
        ========================= */

        ::-webkit-scrollbar {{
            width: 8px;
        }}

        ::-webkit-scrollbar-track {{
            background: rgba(10,20,40,0.3);
        }}

        ::-webkit-scrollbar-thumb {{
            background: #00e5ff;
            border-radius: 10px;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )
