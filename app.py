import streamlit as st
from assets.theme import apply_theme
from nexus_innovation_center import CITY_COORDS, geocode_city, render_innovation_center
from assets.chatbot import load_chatbot
import base64
from PIL import Image

favicon = Image.open("assets/favicon.png")

st.set_page_config(
    page_title="NEXUS CITY AI | Smart City Intelligence",
    page_icon=favicon,
    layout="wide"
)

import base64

def set_background():

    with open("assets/background.png", "rb") as f:
        data = base64.b64encode(
            f.read()
        ).decode()

    st.markdown(
        f"""
        <style>

        .stApp {{
            background-image:
            linear-gradient(
                rgba(5, 8, 22, 0.55),
                rgba(5, 8, 22, 0.55)
            ),
            url("data:image/png;base64,{data}");

            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )

set_background()


# Keep the existing theme engine; add the NEXUS weather-dashboard styling.
try:
    apply_theme()
except Exception:
    pass

st.markdown("""
<style>
.block-container {max-width: 1440px; padding-top: 1rem; padding-bottom: 2rem;}
[data-testid="stSidebar"] {border-right: 1px solid rgba(56,189,248,.22);}
.nexus-hero {
    background: linear-gradient(120deg, rgba(4,20,49,.96), rgba(8,47,83,.82));
    border: 1px solid rgba(56,189,248,.28); border-radius: 20px;
    padding: 24px 28px; margin: 8px 0 20px;
}
.nexus-kicker {color:#67e8f9; font-size:12px; letter-spacing:2px; font-weight:700;}
.nexus-heading {color:#eff8ff; font-size:clamp(27px,4vw,42px); font-weight:800; margin:5px 0;}
.nexus-subheading {color:#b9d8ee; font-size:14px;}
.nexus-temperature {font-size:clamp(58px,8vw,90px); line-height:1.05; font-weight:750; color:#eaf7ff;}
[data-testid="stMetric"] {
    background:rgba(5,24,49,.72); border:1px solid rgba(56,189,248,.18);
    border-radius:15px; padding:13px 15px;
}
.stButton button {border-radius:11px; font-weight:600;}
</style>
""", unsafe_allow_html=True)

# -------------------- SINGLE SIDEBAR --------------------


pages = [
    "🌤️ Live Weather Dashboard",
    "🛰️ City Digital Twin AI",
    "🚦 Traffic + Weather Intelligence",
    "🔮 What-If City Simulator",
    "💡 AI Innovation Studio",
]

active_page = st.sidebar.radio(
    "NEXUS NAVIGATION",
    pages,
    key="nexus_single_navigation",
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("LIVE DATA PROVIDERS")
st.sidebar.caption("🌦️ Open-Meteo Weather + Forecast")
st.sidebar.caption("🍃 Open-Meteo Air Quality")
st.sidebar.caption("📍 Open-Meteo Geocoding")
st.sidebar.caption("🚦 TomTom Traffic — optional API key")
st.sidebar.caption("🤖 Groq AI — optional API key")
st.sidebar.markdown("---")
st.sidebar.caption("DETECT → PREDICT → DECIDE")

# -------------------- SHARED CITY PICKER --------------------
city_options = list(CITY_COORDS.keys())
if "nexus_active_city" not in st.session_state:
    st.session_state.nexus_active_city = "Surat"
    st.session_state.nexus_active_coords = CITY_COORDS["Surat"]

selected_popular = st.sidebar.selectbox(
    "OR SELECT A CITY",
    city_options,
    index=city_options.index("Surat"),
    key="nexus_popular_city",
)
if selected_popular != st.session_state.get("nexus_last_popular_city", "Surat"):
    st.session_state.nexus_active_city = selected_popular
    st.session_state.nexus_active_coords = CITY_COORDS[selected_popular]
    st.session_state.nexus_last_popular_city = selected_popular

with st.sidebar.form("nexus_city_search", clear_on_submit=False):
    query = st.text_input("SEARCH ANY CITY", placeholder="e.g. Chikhli, Gujarat")
    submitted = st.form_submit_button("Find city", use_container_width=True)
if submitted:
    if not query.strip():
        st.sidebar.warning("Enter a city name.")
    else:
        try:
            with st.spinner("Searching city..."):
                place = geocode_city(query.strip())
            st.session_state.nexus_active_city = place["display_name"]
            st.session_state.nexus_active_coords = (place["latitude"], place["longitude"])
            st.rerun()
        except Exception as exc:
            st.sidebar.error(f"City search failed: {exc}")

city = st.session_state.nexus_active_city
coords = st.session_state.nexus_active_coords
st.sidebar.info(f"📍 Active location: {city}")

# -------------------- REFRESH + PAGE --------------------
top_left, top_right = st.columns([1, 4])
with top_left:
    if st.button("↻ Refresh live data", type="primary", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
with top_right:
    st.caption("Live readings are shown only when returned by the named data provider.")

render_innovation_center(
    active_page=active_page,
    selected_city=city,
    selected_coords=coords,
)

st.markdown("---")
st.caption(
    "NEXUS CITY AI · DETECT → PREDICT → DECIDE · "
    "Live provider data only; unavailable values are never replaced with random readings."
)
load_chatbot()
