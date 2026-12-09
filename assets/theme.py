"""
NEXUS Crystal Weather Theme
A clean, professional Streamlit theme with white + sky-blue glass styling
and a distinctive NEXUS infinity mark in the sidebar.

Save this file as: theme.py
"""

import streamlit as st
import base64

THEMES = {
    "Light": {
        "page": "#F4FAFF",
        "surface": "rgba(255, 255, 255, 0.78)",
        "surface_solid": "#FFFFFF",
        "text": "#15324B",
        "muted": "#668198",
        "primary": "#269FE8",
        "primary_dark": "#137FC4",
        "border": "rgba(92, 174, 224, 0.22)",
        "shadow": "0 12px 35px rgba(49, 132, 181, 0.10)",
        "sidebar": "#EAF6FF",
        "sidebar_text": "#15324B",
        "input": "#FFFFFF",
    },
    "Dark": {
        "page": "#0B1724",
        "surface": "rgba(21, 43, 62, 0.78)",
        "surface_solid": "#152B3E",
        "text": "#EAF6FF",
        "muted": "#A7C0D3",
        "primary": "#55BFFF",
        "primary_dark": "#2C9FEA",
        "border": "rgba(117, 199, 246, 0.20)",
        "shadow": "0 12px 35px rgba(0, 0, 0, 0.20)",
        "sidebar": "#102438",
        "sidebar_text": "#EAF6FF",
        "input": "#173149",
    },
}


def render_sidebar_brand():
    """Render the NEXUS infinity logo and brand in the Streamlit sidebar."""
    st.sidebar.markdown(
        """
        <div class="nexus-brand">
            <div class="nexus-mark"><span>∞</span></div>
            <div class="nexus-brand-copy">
                <div class="nexus-name">NEXUS</div>
                <div class="nexus-tagline">INFINITY • SMART WORLD</div>
            </div>
        </div>
        <div class="nexus-sidebar-line"></div>
        """,
        unsafe_allow_html=True,
    )


def apply_theme(mode="Both", show_switch=True, show_logo=True):
    """
    Apply the Crystal Weather theme.

    Args:
        mode: "Light", "Dark", or "Both".
        show_switch: Show the Light/Dark selector when mode="Both".
        show_logo: Show the NEXUS infinity logo in the sidebar.
    """
    if mode not in ("Light", "Dark", "Both"):
        mode = "Both"

    if mode == "Both" and show_switch:
        selected = st.sidebar.radio(
            "Appearance",
            ["Light", "Dark"],
            horizontal=True,
            key="nexus_crystal_weather_mode",
            label_visibility="collapsed",
        )
    elif mode == "Both":
        selected = "Light"
    else:
        selected = mode

    theme = THEMES[selected]

        try:
            with open("background.png", "rb") as image_file:
                bg_image = base64.b64encode(
                    image_file.read()
                ).decode()
    except:
        bg_image = ""
        
    css = """
    <style>
    :root {
        color-scheme: __COLOR_SCHEME__;
    }

   .stApp {
    background:
        linear-gradient(
            rgba(5, 8, 22, 0.75),
            rgba(5, 8, 22, 0.75)
        ),
        url("data:image/png;base64,__BG_IMAGE__");

    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;

    color: __TEXT__;
}

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: __SIDEBAR__ !important;
        border-right: 1px solid __BORDER__;
    }

    [data-testid="stSidebar"] * {
        color: __SIDEBAR_TEXT__;
    }

    .nexus-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 18px 10px 12px 8px;
    }

    .nexus-mark {
        width: 48px;
        height: 48px;
        flex: 0 0 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 16px;
        background: linear-gradient(145deg, #FFFFFF 0%, #DDF3FF 48%, #A8DFFF 100%);
        border: 1px solid rgba(67, 166, 225, 0.35);
        box-shadow: 0 7px 20px rgba(44, 153, 213, 0.20), inset 0 1px 0 #FFFFFF;
    }

    .nexus-mark span {
        font-family: Georgia, serif;
        font-size: 39px;
        line-height: 1;
        font-weight: 700;
        color: #168FD3 !important;
        transform: translateY(-2px);
        text-shadow: 0 2px 8px rgba(22, 143, 211, 0.16);
    }

    .nexus-brand-copy { min-width: 0; }
    .nexus-name {
        font-size: 21px;
        font-weight: 850;
        letter-spacing: 2.4px;
        line-height: 1.15;
        color: __SIDEBAR_TEXT__ !important;
    }
    .nexus-tagline {
        margin-top: 4px;
        font-size: 8px;
        font-weight: 750;
        letter-spacing: 1.35px;
        color: __MUTED__ !important;
        white-space: nowrap;
    }
    .nexus-sidebar-line {
        height: 1px;
        margin: 3px 4px 18px;
        background: linear-gradient(90deg, transparent, __PRIMARY__, transparent);
        opacity: .48;
    }

    .nexus-hero {
        padding: 24px 26px;
        margin: 8px 0 22px;
        border-radius: 24px;
        border: 1px solid __BORDER__;
        background: linear-gradient(120deg, rgba(255,255,255,.92), rgba(220,243,255,.72));
        box-shadow: __SHADOW__;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
    }
    .nexus-hero-kicker {
        color: __PRIMARY_DARK__;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    .nexus-hero-title {
        color: #15324B;
        font-size: clamp(26px, 4vw, 38px);
        font-weight: 850;
        letter-spacing: -1.1px;
        margin: 7px 0 5px;
    }
    .nexus-hero-subtitle {
        color: #668198;
        font-size: 14px;
        margin: 0;
    }

    .nexus-glass-card {
        padding: 20px;
        border-radius: 20px;
        border: 1px solid __BORDER__;
        background: __SURFACE__;
        box-shadow: __SHADOW__;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        margin-bottom: 14px;
    }

    [data-testid="stMetric"] {
        background: __SURFACE__;
        border: 1px solid __BORDER__;
        border-radius: 18px;
        padding: 16px 18px;
        box-shadow: __SHADOW__;
        backdrop-filter: blur(14px);
    }

    .stButton > button, .stDownloadButton > button {
        border: 0;
        border-radius: 12px;
        padding: 0.58rem 1.15rem;
        color: white !important;
        font-weight: 750;
        background: linear-gradient(110deg, __PRIMARY__, __PRIMARY_DARK__);
        box-shadow: 0 7px 18px rgba(38, 159, 232, .20);
        transition: transform .18s ease, box-shadow .18s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(38, 159, 232, .27);
    }

    .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"],
    .stNumberInput input, .stDateInput input {
        border-radius: 11px !important;
        background: __INPUT__ !important;
    }

    [data-testid="stTabs"] button {
        border-radius: 10px 10px 0 0;
        font-weight: 700;
    }

    [data-testid="stProgressBar"] > div > div {
        background: linear-gradient(90deg, __PRIMARY__, #8AD8FF);
    }

    .nexus-footer {
        text-align: center;
        color: __MUTED__;
        font-size: 11px;
        padding: 22px 8px 8px;
        letter-spacing: .3px;
    }

    @media (max-width: 640px) {
        .nexus-hero { padding: 19px; border-radius: 18px; }
        .nexus-glass-card { padding: 15px; border-radius: 16px; }
        .nexus-mark { width: 42px; height: 42px; flex-basis: 42px; }
        .nexus-mark span { font-size: 34px; }
    }
    </style>
    """

    replacements = {
        "__BG_IMAGE__": bg_image,
        "__COLOR_SCHEME__": "light" if selected == "Light" else "dark",
        "__PAGE__": theme["page"],
        "__TEXT__": theme["text"],
        "__SIDEBAR__": theme["sidebar"],
        "__BORDER__": theme["border"],
        "__SIDEBAR_TEXT__": theme["sidebar_text"],
        "__MUTED__": theme["muted"],
        "__PRIMARY__": theme["primary"],
        "__PRIMARY_DARK__": theme["primary_dark"],
        "__SHADOW__": theme["shadow"],
        "__SURFACE__": theme["surface"],
        "__INPUT__": theme["input"],
    }
    for key, value in replacements.items():
        css = css.replace(key, value)

    st.markdown(css, unsafe_allow_html=True)

    if show_logo:
        render_sidebar_brand()

    return selected


def render_header(title="NEXUS Crystal Weather", subtitle="A smarter view of your world", kicker="NEXUS INFINITY"):
    """Render a polished page header."""
    st.markdown(
        f"""
        <div class="nexus-hero">
            <div class="nexus-hero-kicker">{kicker}</div>
            <div class="nexus-hero-title">{title}</div>
            <p class="nexus-hero-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card(content):
    """Render HTML content inside a glass-style card."""
    st.markdown(
        f'<div class="nexus-glass-card">{content}</div>',
        unsafe_allow_html=True,
    )


def render_footer(text="Powered by NEXUS ∞ • Crystal Weather Interface"):
    """Render a small footer."""
    st.markdown(f'<div class="nexus-footer">{text}</div>', unsafe_allow_html=True)
