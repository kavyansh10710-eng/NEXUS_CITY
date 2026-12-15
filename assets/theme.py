import streamlit as st
import base64
from pathlib import Path


def apply_theme():

    # Load the shared background image when it exists. If it is absent,
    # keep the theme active with a matching premium dark gradient.
    here = Path(__file__).resolve().parent
    candidates = [
        Path.cwd() / "background.png",
        here / "background.png",
        here.parent / "background.png",
    ]
    background_path = next((item for item in candidates if item.is_file()), None)

    if background_path:
        bg_image = base64.b64encode(background_path.read_bytes()).decode("utf-8")
        background_value = f'url("data:image/png;base64,{bg_image}")'
    else:
        background_value = (
            "radial-gradient(circle at 15% 10%, rgba(0,132,255,0.20), transparent 35%), "
            "linear-gradient(135deg, #061326 0%, #071B35 55%, #081426 100%)"
        )

    st.markdown(
        f"""
        <style>

        /* ===========================
           MAIN BACKGROUND
        =========================== */

        .stApp {{
            background-image: {background_value};
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            color: white !important;
        }}

        [data-testid="stAppViewContainer"] {{
            background: transparent !important;
        }}

        [data-testid="stHeader"] {{
            background: transparent !important;
        }}

        [data-testid="stToolbar"] {{
            background: transparent !important;
        }}

        /* ===========================
           SIDEBAR
        =========================== */

        [data-testid="stSidebar"] {{
            background: rgba(5,15,30,0.90) !important;
            border-right: 1px solid rgba(0,229,255,0.20);
        }}

        /* ===========================
           TITLES
        =========================== */

        h1 {{
            color: white !important;
            font-weight: 700 !important;
        }}

        h2, h3, h4 {{
            color: #D4AF37 !important;
        }}

        /* ===========================
           METRIC CARDS
        =========================== */

        div[data-testid="metric-container"] {{
            background: rgba(10,20,40,0.75);
            border: 1px solid rgba(0,229,255,0.25);
            border-radius: 15px;
            backdrop-filter: blur(15px);
            box-shadow: 0 0 15px rgba(0,229,255,0.20);
            padding: 10px;
        }}

        /* ===========================
           SELECT BOX
        =========================== */

        .stSelectbox > div > div {{
            background: rgba(20,20,20,0.85) !important;
            border: 1px solid rgba(255,215,0,0.15);
            border-radius: 12px;
            color: white !important;
        }}

        /* ===========================
           TEXT INPUTS
        =========================== */

        .stTextInput input,
        .stTextArea textarea {{
            background: rgba(10,20,40,0.80) !important;
            color: white !important;
            border: 1px solid rgba(0,229,255,0.20);
            border-radius: 10px !important;
        }}

        /* ===========================
           BUTTONS
        =========================== */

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
            transition: 0.3s;
        }}

        .stButton button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 0 25px rgba(0,229,255,0.55);
        }}

        /* ===========================
           CUSTOM CARDS
        =========================== */

        .ai-card {{
            background: rgba(10,20,40,0.75);
            border: 1px solid rgba(0,229,255,0.25);
            border-radius: 20px;
            padding: 20px;
            backdrop-filter: blur(15px);
            color: white;
        }}

        /* ===========================
           ALERTS
        =========================== */

        .stAlert {{
            background: rgba(10,20,40,0.85) !important;
            border: 1px solid rgba(0,229,255,0.25) !important;
            color: white !important;
        }}

        /* ===========================
           DATAFRAME
        =========================== */

        [data-testid="stDataFrame"] {{
            background: rgba(10,20,40,0.80);
            border-radius: 15px;
        }}

        /* ===========================
           EXPANDER
        =========================== */

        .streamlit-expanderHeader {{
            background: rgba(10,20,40,0.75);
            color: white !important;
            border-radius: 10px;
        }}

        /* ===========================
           TABS
        =========================== */

        .stTabs [data-baseweb="tab"] {{
            color: white !important;
        }}

        /* ===========================
           SCROLLBAR
        =========================== */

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
        unsafe_allow_html=True,
    )
