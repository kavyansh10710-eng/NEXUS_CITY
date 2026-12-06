import streamlit as st
from pathlib import Path

# AB SCHOOL LOOP AI - Emerald + White Central Theme

COLORS = {
    "background": "#F8FAFC",
    "primary": "#059669",
    "primary_dark": "#047857",
    "accent": "#A7F3D0",
    "white": "#FFFFFF",
    "text": "#0F172A",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "success": "#10B981",
}


def apply_theme():
    """Apply the Emerald + White theme to the Streamlit app."""

    # Retain your existing assets/style.css, if present.
    # Emerald styles below override the old dark/gold theme.
    css_path = Path("assets/style.css")
    old_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

    st.markdown(
        f"""
        <style>
        {old_css}

        .stApp {{
            background: #F8FAFC !important;
            color: #0F172A !important;
            font-family: 'Segoe UI', sans-serif;
        }}
        .block-container {{
            max-width: 1250px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }}

        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #064E3B 0%, #047857 100%);
            border-right: 1px solid #A7F3D0;
        }}
        section[data-testid="stSidebar"] *,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label {{
            color: #FFFFFF !important;
        }}

        h1, h2, h3, h4, h5, h6 {{
            color: #0F172A !important;
            font-weight: 750 !important;
        }}
        p, label, .stMarkdown, [data-testid="stCaptionContainer"] {{
            color: #334155;
        }}

        .stButton > button, .stDownloadButton > button {{
            background: linear-gradient(135deg, #059669, #047857);
            color: #FFFFFF !important;
            border: none;
            border-radius: 12px;
            padding: 0.65rem 1.3rem;
            font-weight: 700;
            transition: all 0.25s ease;
            box-shadow: 0 4px 12px rgba(5,150,105,0.18);
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            background: #065F46;
            color: #FFFFFF !important;
            transform: translateY(-2px);
            box-shadow: 0 7px 18px rgba(5,150,105,0.25);
        }}

        .stTextInput input, .stTextArea textarea, .stNumberInput input {{
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 11px !important;
        }}
        .stTextInput input:focus, .stTextArea textarea:focus,
        .stNumberInput input:focus {{
            border-color: #059669 !important;
            box-shadow: 0 0 0 2px #A7F3D0 !important;
        }}
        .stSelectbox div[data-baseweb="select"] > div {{
            background: #FFFFFF;
            border-radius: 10px;
            border-color: #CBD5E1;
        }}

        div[data-testid="stMetric"] {{
            background: #FFFFFF;
            padding: 20px;
            border-radius: 16px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 4px 15px rgba(15,23,42,0.05);
        }}
        div[data-testid="stMetricLabel"] {{
            color: #64748B !important;
            font-weight: 600;
        }}
        div[data-testid="stMetricValue"] {{
            color: #047857 !important;
            font-weight: 800;
        }}

        .ai-card {{
            background: #FFFFFF;
            padding: 22px;
            border-radius: 18px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 5px 20px rgba(15,23,42,0.05);
            transition: all 0.25s ease;
            margin-bottom: 15px;
        }}
        .ai-card:hover {{
            transform: translateY(-4px);
            border-color: #6EE7B7;
            box-shadow: 0 10px 25px rgba(5,150,105,0.12);
        }}
        .ai-card h3 {{ color: #047857 !important; margin-bottom: 8px; }}
        .ai-card p {{ color: #64748B !important; font-size: 14px; }}

        .hero-header {{
            background: linear-gradient(120deg, #064E3B, #059669, #34D399);
            padding: 30px;
            border-radius: 22px;
            color: #FFFFFF;
            margin-bottom: 25px;
            box-shadow: 0 10px 30px rgba(5,150,105,0.18);
        }}
        .hero-header h1 {{
            color: #FFFFFF !important;
            font-size: 30px;
            margin-bottom: 5px;
        }}
        .hero-header p {{ color: #D1FAE5 !important; margin: 0; }}

        .stTabs [data-baseweb="tab-list"] {{ gap: 12px; }}
        .stTabs [data-baseweb="tab"] {{
            background: #FFFFFF;
            border-radius: 10px 10px 0 0;
            padding: 10px 18px;
        }}
        .stTabs [aria-selected="true"] {{
            color: #059669 !important;
            border-bottom: 3px solid #059669;
        }}

        .stProgress > div > div > div {{
            background: linear-gradient(90deg, #059669, #6EE7B7);
            border-radius: 20px;
        }}
        .streamlit-expanderHeader {{
            background: #FFFFFF;
            border-radius: 12px;
            font-weight: 650;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            overflow: hidden;
        }}
        hr {{ border-color: #E2E8F0; }}
        ::-webkit-scrollbar {{ width: 7px; }}
        ::-webkit-scrollbar-thumb {{ background: #6EE7B7; border-radius: 10px; }}

        .app-footer {{
            text-align: center;
            padding: 20px;
            color: #64748B;
            font-size: 13px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(
    title="AB SCHOOL LOOP AI",
    subtitle="Powered by AI • Learning Made Smart",
):
    """Render the Emerald gradient hero header."""
    st.markdown(
        f"""
        <div class="hero-header">
            <h1>🌿 {title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card(title, description, icon="✨"):
    """Render a reusable white dashboard card."""
    st.markdown(
        f"""
        <div class="ai-card">
            <h3>{icon} {title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    """Render the AB SCHOOL LOOP AI footer."""
    st.markdown(
        """
        <div class="app-footer">
            🌿 AB SCHOOL LOOP AI<br>
            Intelligent Learning Ecosystem<br>
            Powered by AI
        </div>
        """,
        unsafe_allow_html=True,
    )
