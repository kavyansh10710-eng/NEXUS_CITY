import streamlit as st

"""
NEXUS City AI — Crystal Glass Theme
Display modes: Light + Dark
Usage:
    st.set_page_config(page_title="NEXUS City AI", layout="wide")
    from theme import apply_theme, render_header, render_card, render_footer
    apply_theme()  # Shows Light/Dark selector in sidebar
"""

# ----------------------------------------------------------
# CENTRAL THEME TOKENS
# ----------------------------------------------------------

THEMES = {
    "Light": {
        "bg": "#F1F5F9",
        "surface": "rgba(255, 255, 255, 0.88)",
        "surface_solid": "#FFFFFF",
        "surface_soft": "#EAF2F8",
        "text": "#102033",
        "muted": "#64748B",
        "primary": "#0EA5E9",
        "primary_dark": "#0369A1",
        "accent": "#67E8F9",
        "border": "rgba(148, 163, 184, 0.28)",
        "sidebar": "#E8F1F8",
        "sidebar_text": "#102033",
        "shadow": "rgba(15, 23, 42, 0.08)",
        "hero_start": "#075985",
        "hero_end": "#0EA5E9",
        "input": "#FFFFFF",
    },
    "Dark": {
        "bg": "#07111F",
        "surface": "rgba(17,  thirty, 48, 0.82)",
        "surface_solid": "#111E30",
        "surface_soft": "#17283D",
        "text": "#E6F3FF",
        "muted": "#9FB3C8",
        "primary": "#38BDF8",
        "primary_dark": "#0284C7",
        "accent": "#67E8F9",
        "border": "rgba(125, 211, 252, 0.18)",
        "sidebar": "#0B1929",
        "sidebar_text": "#E6F3FF",
        "shadow": "rgba(0, 0, 0, 0.25)",
        "hero_start": "#082F49",
        "hero_end": "#0369A1",
        "input": "#122238",
    },
}

# Corrected CSS-safe dark surface value.
THEMES["Dark"]["surface"] = "rgba(17, 30, 48, 0.88)"


def _get_mode(mode=None):
    """Resolve the active theme mode from argument or session state."""
    if mode in ("Light", "Dark"):
        st.session_state["nexus_theme_mode"] = mode
    elif "nexus_theme_mode" not in st.session_state:
        st.session_state["nexus_theme_mode"] = "Light"

    return st.session_state["nexus_theme_mode"]


def apply_theme(mode="Both", show_switch=True):
    """
    Apply the Crystal Glass theme.

    mode:
        "Both"  -> show a Light/Dark selector in the sidebar
        "Light" -> force Light mode
        "Dark"  -> force Dark mode

    Call this after st.set_page_config().
    """
    if mode == "Both" and show_switch:
        # Keep the selector in the sidebar so the user can switch modes.
        current = st.session_state.get("nexus_theme_mode", "Light")
        st.sidebar.markdown("### Appearance")
        st.sidebar.radio(
            "Theme mode",
            options=["Light", "Dark"],
            index=0 if current == "Light" else 1,
            key="nexus_theme_mode",
            horizontal=True,
        )
        active_mode = st.session_state["nexus_theme_mode"]
    else:
        active_mode = _get_mode(mode if mode in ("Light", "Dark") else None)

    c = THEMES[active_mode]

    st.markdown(
        f"""
        <style>
        :root {{
            --nx-bg: {c["bg"]};
            --nx-surface: {c["surface"]};
            --nx-surface-solid: {c["surface_solid"]};
            --nx-surface-soft: {c["surface_soft"]};
            --nx-text: {c["text"]};
            --nx-muted: {c["muted"]};
            --nx-primary: {c["primary"]};
            --nx-primary-dark: {c["primary_dark"]};
            --nx-accent: {c["accent"]};
            --nx-border: {c["border"]};
            --nx-shadow: {c["shadow"]};
            --nx-input: {c["input"]};
        }}

        /* APP CANVAS */
        .stApp {{
            background:
                radial-gradient(circle at 8% 5%, {c["accent"]}22, transparent 28%),
                radial-gradient(circle at 92% 12%, {c["primary"]}18, transparent 30%),
                {c["bg"]} !important;
            color: {c["text"]} !important;
            font-family: Inter, "Segoe UI", sans-serif;
        }}

        .block-container {{
            max-width: 1380px;
            padding-top: 1.8rem;
            padding-bottom: 3rem;
        }}

        /* SIDEBAR */
        section[data-testid="stSidebar"] {{
            background: {c["sidebar"]} !important;
            border-right: 1px solid {c["border"]};
        }}
        section[data-testid="stSidebar"] * {{
            color: {c["sidebar_text"]};
        }}

        /* TEXT */
        h1, h2, h3, h4, h5, h6 {{
            color: {c["text"]} !important;
            font-weight: 750 !important;
            letter-spacing: -0.02em;
        }}
        p, label, .stMarkdown, [data-testid="stCaptionContainer"] {{
            color: {c["text"]};
        }}
        [data-testid="stCaptionContainer"] p {{
            color: {c["muted"]} !important;
        }}

        /* GLASS PANELS / METRICS */
        div[data-testid="stMetric"],
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 20px;
            box-shadow: 0 10px 28px {c["shadow"]};
            backdrop-filter: blur(16px);
        }}
        div[data-testid="stMetric"] {{
            padding: 18px 20px;
        }}
        div[data-testid="stMetricLabel"] {{
            color: {c["muted"]} !important;
            font-weight: 600;
        }}
        div[data-testid="stMetricValue"] {{
            color: {c["primary"]} !important;
            font-weight: 800;
        }}

        /* BUTTONS */
        .stButton > button,
        .stDownloadButton > button {{
            background: linear-gradient(135deg, {c["primary"]}, {c["primary_dark"]});
            color: #FFFFFF !important;
            border: 1px solid transparent;
            border-radius: 12px;
            padding: 0.62rem 1.15rem;
            font-weight: 700;
            transition: all 0.22s ease;
            box-shadow: 0 5px 16px {c["primary"]}30;
        }}
        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            transform: translateY(-2px);
            filter: brightness(1.06);
            box-shadow: 0 9px 22px {c["primary"]}40;
        }}

        /* INPUTS */
        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input {{
            background: {c["input"]} !important;
            color: {c["text"]} !important;
            border: 1px solid {c["border"]} !important;
            border-radius: 12px !important;
        }}
        .stTextInput input:focus,
        .stTextArea textarea:focus,
        .stNumberInput input:focus {{
            border-color: {c["primary"]} !important;
            box-shadow: 0 0 0 2px {c["accent"]}55 !important;
        }}

        /* SELECTS */
        div[data-baseweb="select"] > div {{
            background: {c["input"]} !important;
            color: {c["text"]} !important;
            border-color: {c["border"]} !important;
            border-radius: 11px !important;
        }}

        /* TABS */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            border-bottom: 1px solid {c["border"]};
        }}
        .stTabs [data-baseweb="tab"] {{
            color: {c["muted"]} !important;
            border-radius: 10px 10px 0 0;
            padding: 10px 16px;
        }}
        .stTabs [aria-selected="true"] {{
            color: {c["primary"]} !important;
            border-bottom: 3px solid {c["primary"]} !important;
        }}

        /* PROGRESS */
        .stProgress > div > div > div {{
            background: linear-gradient(90deg, {c["primary"]}, {c["accent"]});
            border-radius: 20px;
        }}

        /* EXPANDERS */
        details[data-testid="stExpander"] {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
        }}

        /* DATAFRAME */
        div[data-testid="stDataFrame"] {{
            border: 1px solid {c["border"]};
            border-radius: 14px;
            overflow: hidden;
        }}

        /* CUSTOM NEXUS COMPONENTS */
        .nexus-hero {{
            background: linear-gradient(120deg, {c["hero_start"]}, {c["hero_end"]});
            border: 1px solid {c["accent"]}55;
            border-radius: 24px;
            padding: 30px 32px;
            margin-bottom: 24px;
            color: #FFFFFF;
            box-shadow: 0 14px 35px {c["primary"]}25;
        }}
        .nexus-hero h1 {{
            color: #FFFFFF !important;
            margin: 0 0 8px 0;
            font-size: clamp(1.7rem, 3vw, 2.5rem);
        }}
        .nexus-hero p {{
            color: #E0F7FF !important;
            margin: 0;
        }}

        .nexus-card {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 18px;
            padding: 21px;
            box-shadow: 0 8px 24px {c["shadow"]};
            backdrop-filter: blur(14px);
            transition: transform 0.22s ease, box-shadow 0.22s ease;
            margin-bottom: 14px;
        }}
        .nexus-card:hover {{
            transform: translateY(-4px);
            border-color: {c["primary"]}80;
            box-shadow: 0 14px 30px {c["primary"]}20;
        }}
        .nexus-card h3 {{
            color: {c["primary"]} !important;
            margin: 0 0 8px 0;
        }}
        .nexus-card p {{
            color: {c["muted"]} !important;
            margin: 0;
            line-height: 1.55;
        }}

        .nexus-pill {{
            display: inline-block;
            padding: 5px 11px;
            border-radius: 999px;
            color: {c["primary_dark"]};
            background: {c["accent"]}35;
            border: 1px solid {c["accent"]}80;
            font-size: 0.78rem;
            font-weight: 700;
        }}

        .nexus-footer {{
            text-align: center;
            color: {c["muted"]};
            padding: 22px 10px;
            font-size: 0.85rem;
        }}

        hr {{
            border-color: {c["border"]};
        }}
        ::-webkit-scrollbar {{ width: 7px; }}
        ::-webkit-scrollbar-thumb {{
            background: {c["primary"]}80;
            border-radius: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(
    title="NEXUS City AI",
    subtitle="Intelligent City • Connected Future",
    badge="SMART CITY COMMAND CENTER",
):
    """Render a reusable Crystal Glass hero header."""
    st.markdown(
        f"""
        <div class="nexus-hero">
            <span class="nexus-pill">{badge}</span>
            <h1>🌐 {title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card(title, description, icon="✨"):
    """Render a reusable glass-style dashboard card."""
    st.markdown(
        f"""
        <div class="nexus-card">
            <h3>{icon} {title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    """Render the NEXUS City AI footer."""
    st.markdown(
        """
        <div class="nexus-footer">
            🌐 NEXUS City AI · Intelligent City, Connected Future
        </div>
        """,
        unsafe_allow_html=True,
    )
