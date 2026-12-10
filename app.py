import streamlit as st
import requests
import base64
from logo import show_logo
from assets.theme import apply_theme
from nexus_innovation_center import render_innovation_center

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="NEXUS ∞ AI Future Simulator",
    page_icon="assets/favicon.png",
    layout="wide"
)

# -----------------------------
# LOAD CSS
# -----------------------------
def load_css():
    try:
        with open("assets/style.css", "r", encoding="utf-8") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )
    except:
        pass

load_css()
st.markdown("""
<style>

/* Top white space દૂર કરો */
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 1rem !important;
    max-width: 95% !important;
}

/* Scroll ઓછો કરવા */
section.main > div {
    padding-top: 0rem !important;
}

/* Sidebar: full-width individual feature buttons (no radio menu) */
section[data-testid="stSidebar"] [data-testid="stButton"] {
    width: 100%;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button {
    width: 100%;
    min-height: 44px;
    justify-content: flex-start;
    text-align: left;
    border-radius: 8px;
    padding: 0.55rem 0.8rem;
    margin: 2px 0;
    transition: all 0.18s ease;
}
section[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    border-color: #2587d8;
    transform: translateX(2px);
}
section[data-testid="stSidebar"] [data-testid="stButton"] button p {
    font-size: 0.98rem;
    font-weight: 500;
}

/* Hero Section Compact */
.hero-title {
    margin-top: 0px !important;
    margin-bottom: 5px !important;
    padding-top: 5px !important;
}

</style>
""", unsafe_allow_html=True)
# -----------------------------
# LOGO & Theme
# -----------------------------
apply_theme()

# -----------------------------
# SET BACKGROUND IMAGE (GitHub File: assets/hero_banner.png)
# -----------------------------
def set_bg_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            encoded = base64.b64encode(img_file.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: linear-gradient(rgba(10, 15, 30, 0.80), rgba(10, 15, 30, 0.80)), url("data:image/png;base64,{encoded}") !important;
                background-size: cover !important;
                background-position: center !important;
                background-repeat: no-repeat !important;
                background-attachment: fixed !important;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        st.warning("⚠️ assets/hero_banner.png ફાઇલ મળી નથી. GitHub માં ફાઇલનું નામ અને ફોલ્ડર ચેક કરો.")

# તમારી GitHub ફાઇલનો પાથ
set_bg_image("background.png")

show_logo()

# -----------------------------
# SIDEBAR NAVIGATION — INDIVIDUAL CLICKABLE MENU ITEMS
# -----------------------------
st.sidebar.title("🤖 NEXUS ∞")
st.sidebar.markdown("### City Intelligence")
st.sidebar.markdown("---")

NEXUS_PAGES = [
    "🛰️ City Digital Twin AI",
    "🚦 Traffic + Weather Intelligence",
    "🔮 What-If City Simulator",
    "💡 AI Innovation Studio",
]

# Keep the selected page in session state so it stays selected after reruns.
if "nexus_main_navigation" not in st.session_state:
    st.session_state["nexus_main_navigation"] = "🏠 Home"

active_module = st.session_state["nexus_main_navigation"]

# Home is a normal full-width sidebar button, matching the feature menu style.
if st.sidebar.button(
    "🏠 Home",
    key="nexus_nav_home",
    use_container_width=True,
    type="primary" if active_module == "🏠 Home" else "secondary",
):
    st.session_state["nexus_main_navigation"] = "🏠 Home"
    st.rerun()

st.sidebar.markdown("**NEXUS CITY AI FEATURES**")

# Each feature is its own clickable button — no radio buttons and no tabs.
for page_index, page_name in enumerate(NEXUS_PAGES):
    if st.sidebar.button(
        page_name,
        key=f"nexus_nav_feature_{page_index}",
        use_container_width=True,
        type="primary" if active_module == page_name else "secondary",
    ):
        st.session_state["nexus_main_navigation"] = page_name
        st.rerun()

active_module = st.session_state["nexus_main_navigation"]

# Open only the selected feature as its own dashboard page.
if active_module != "🏠 Home":
    render_innovation_center(active_module)
    st.stop()

# -----------------------------
# HOME SIDEBAR STATUS
# -----------------------------
st.sidebar.markdown("---")

st.sidebar.success("🟢 AI Core Online")

st.sidebar.metric(
    "AI Confidence",
    "98%"
)

st.sidebar.metric(
    "Prediction Accuracy",
    "94%"
)



# -----------------------------
# HERO SECTION (New Title + Neon Gradient)
# -----------------------------
st.markdown("""
<div class="hero-title" style="text-align:center; padding:5px 5px;">
    <h1 style="
        font-size: 48px;
        font-weight: 800;
        background: linear-gradient(90deg, #00F2FE 0%, #4FACFE 45%, #C084FC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0px 0px 25px rgba(0, 242, 254, 0.35);
        margin-bottom: 8px;
        letter-spacing: 1.5px;
    ">
        SMART CITY COMMAND CENTER
    </h1>
    <p style="
        font-size: 20px;
        font-weight: 500;
        color: #E0F2FE;
        letter-spacing: 3px;
        text-shadow: 0px 0px 10px rgba(0, 229, 255, 0.6);
    ">
        DETECT → PREDICT → DECIDE
    </p>
</div>
""", unsafe_allow_html=True)


col1, col2, col3 = st.columns(3)

with col1:
    st.metric("🌊 Flood Prediction", "ACTIVE")

with col2:
    st.metric("🤖 AI Engine", "ONLINE")

with col3:
    st.metric("🛰️ Smart Sensors", "128")


    
# -----------------------------
# MAIN CONTENT
# -----------------------------

st.markdown("## 🚀 Welcome to NEXUS ∞ ")

st.markdown("""
### AI Powered Smart City Command Center

NEXUS ∞ is an advanced Decision Intelligence Platform.

✅ Flood Prediction

✅ Air Quality Monitoring

✅ Weather Intelligence

✅ Future Scenario Simulation

✅ Real-Time Risk Assessment

✅ AI Traffic Intelligence

""")

# -----------------------------
# MAIN CONTENT (About Platform)
# -----------------------------
st.markdown("## 🚀 About NEXUS ∞")

st.info("""
**NEXUS ∞** is an advanced **AI-Powered Smart City Command Center** and Decision Intelligence Platform. It continuously monitors urban environments, weather patterns, and pollution levels to predict future risks and empower smarter, timely decisions.
""")

st.markdown("### 🌟 Key Platform Features")

col_f1, col_f2 = st.columns(2)

with col_f1:
   # -----------------------------
# MAIN CONTENT
# -----------------------------
    

    st.markdown("""
    <div style="
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(0, 242, 254, 0.4);
        border-radius: 15px;
        padding: 25px 30px;
        box-shadow: 0 0 25px rgba(0, 242, 254, 0.15);
        backdrop-filter: blur(10px);
        margin: 20px 0;
    ">
        <h3 style="color: #00F2FE; margin-top: 0; margin-bottom: 15px;">🌟 Key Platform Features</h3>
        <ul style="list-style-type: none; padding-left: 0; color: #E0F2FE; font-size: 16px; line-height: 2;">
            <li>🌊 <b>Flood Prediction:</b> Analyzes rainfall intensity and water levels to generate early flood risk warnings.</li>
            <li>🍃 <b>Air Quality & Pollution:</b> Tracks real-time AQI, PM 2.5, PM 10, and harmful gas concentrations across the city.</li>
            <li>🌦️ <b>Weather Intelligence:</b> Provides accurate, live updates on temperature, humidity, and wind speed.</li>
            <li>🔮 <b>Future Scenario Simulation:</b> Uses AI modeling to forecast environmental changes and urban disaster impacts.</li>
            <li>⚠️ <b>Real-Time Risk Assessment:</b> Evaluates environmental threats instantly and triggers actionable safety alerts.</li>
            <li>🏙️ <b>Smart City Digital Twin:</b> Connects 128+ smart sensors into a unified digital monitoring dashboard.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    # 👆 અહીં સુધી 👆

# -----------------------------
# AI MODULES
# -----------------------------

    

# -----------------------------
# AI MODULES (Detailed Module Overview)
# -----------------------------
st.markdown("---")
st.markdown("## 🧠 Core AI Modules")

c1, c2 = st.columns(2)

with c1:
    st.markdown("""
<div class="ai-card">
<h3>🌊 1. Flood Prediction Engine</h3>
<p>Processes historical and real-time rainfall data alongside geographical terrain to calculate flood probabilities and generate risk scores.</p>
</div>
""", unsafe_allow_html=True)

with c2:
    st.markdown("""
<div class="ai-card">
<h3>💨 2. Air Quality & Pollution Tracker</h3>
<p>Monitors live Air Quality Index (AQI), particulate matter (PM 2.5 & PM 10), and Carbon Monoxide (CO) levels to deliver instant health alerts.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

c3, c4 = st.columns(2)

with c3:
    st.markdown("""
<div class="ai-card">
<h3>🌦️ 3. Weather Intelligence System</h3>
<p>Delivers hyper-local, real-time meteorological insights including temperature fluctuations, humidity levels, and wind dynamics.</p>
</div>
""", unsafe_allow_html=True)

with c4:
    st.markdown("""
<div class="ai-card">
<h3>🔮 4. AI Future Simulator & Digital Twin</h3>
<p>Simulates future climate and urban scenarios using data from 128+ smart sensors to assist in proactive disaster management.</p>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# HOW IT WORKS
# -----------------------------
st.markdown("---")
st.markdown("## ⚙️ How It Works: DETECT → PREDICT → DECIDE")

st.markdown("""
1. **📡 DETECT:** Gathers continuous real-time environmental, weather, and pollution data from smart sensors and live satellite APIs.
2. **🤖 PREDICT:** Processes incoming data through our 98% confidence AI engine to forecast potential hazards and future scenarios.
3. **✅ DECIDE:** Translates complex analytics into clear risk scores and actionable insights for city planners and citizens.
""")

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
