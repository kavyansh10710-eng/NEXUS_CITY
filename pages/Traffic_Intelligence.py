# =========================
# NEXUS ∞ TRAFFIC COMMAND CENTER
# =========================

import streamlit as st
from assets.theme import apply_theme
from assets.chatbot import load_chatbot

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="NEXUS ∞ Traffic Command Center",
    page_icon="🚦",
    layout="wide"
)

apply_theme()

# =========================
# CUSTOM CSS
# =========================

st.markdown("""
<style>

.center-title{
    text-align:center;
    font-size:3rem;
    font-weight:700;
    margin-bottom:10px;
}

.center-subtitle{
    text-align:center;
    opacity:0.8;
    margin-bottom:30px;
}

.module-card{
    padding:20px;
    border-radius:20px;
    border:1px solid rgba(0,255,255,0.2);
    background:rgba(0,0,0,0.15);
}

</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================

st.markdown(
    """
    <div class="center-title">
    🚦 NEXUS Traffic Command Center
    </div>

    <div class="center-subtitle">
    Smart Transportation • Navigation • Emergency Response • City Intelligence
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

# =========================
# QUICK STATS
# =========================

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric("🚦 Modules", "6")

with c2:
    st.metric("🛰️ Platform", "Online")

with c3:
    st.metric("🌍 Coverage", "All Cities")

with c4:
    st.metric("⚡ Status", "Active")

st.divider()

# =========================
# FIRST ROW
# =========================

col1, col2 = st.columns(2)

with col1:

    st.subheader("🚦 Traffic Intelligence")

    st.write("""
    • Live Traffic Flow

    • Congestion Analysis

    • Road Status

    • Traffic Incidents

    • Traffic Monitoring
    """)

    if st.button(
        "Open Traffic Intelligence",
        use_container_width=True
    ):
        st.switch_page(
            "pages/Traffic_Intelligence.py"
        )

with col2:

    st.subheader("🛣️ Route Planner")

    st.write("""
    • Fastest Route

    • ETA Calculation

    • Distance Analysis

    • Smart Navigation

    • Route Optimization
    """)

    if st.button(
        "Open Route Planner",
        use_container_width=True
    ):
        st.switch_page(
            "pages/Route_Planner.py"
        )

# =========================
# SECOND ROW
# =========================

col3, col4 = st.columns(2)

with col3:

    st.subheader("🚨 Emergency Center")

    st.write("""
    • Emergency Routes

    • Hospitals

    • Police Stations

    • Fire Stations

    • Rapid Response
    """)

    if st.button(
        "Open Emergency Center",
        use_container_width=True
    ):
        st.switch_page(
            "pages/Emergency_Center.py"
        )

with col4:

    st.subheader("🏥 City Services")

    st.write("""
    • Nearby Hospitals

    • Schools

    • Airports

    • Bus Stations

    • EV Stations
    """)

    if st.button(
        "Open City Services",
        use_container_width=True
    ):
        st.switch_page(
            "pages/City_Services.py"
        )

# =========================
# THIRD ROW
# =========================

col5, col6 = st.columns(2)

with col5:

    st.subheader("🌦️ Weather Center")

    st.write("""
    • Weather Monitoring

    • AQI Analysis

    • Rainfall Data

    • Wind Monitoring

    • Climate Insights
    """)

    if st.button(
        "Open Weather Center",
        use_container_width=True
    ):
        st.switch_page(
            "pages/Weather_Center.py"
        )

with col6:

    st.subheader("📊 Analytics Dashboard")

    st.write("""
    • Traffic Analytics

    • Congestion Ranking

    • City Insights

    • Smart Reports

    • KPI Monitoring
    """)

    if st.button(
        "Open Analytics Dashboard",
        use_container_width=True
    ):
        st.switch_page(
            "pages/Analytics_Dashboard.py"
        )

# =========================
# CITY MAP SHORTCUT
# =========================

st.divider()

st.subheader("🗺️ NEXUS Smart City")

if st.button(
    "Open City Map",
    use_container_width=True
):
    st.switch_page(
        "pages/City_Map.py"
    )

# =========================
# FOOTER
# =========================

st.divider()

st.success(
    "✅ NEXUS Traffic Command Center Ready"
)

st.caption(
    "Powered by NEXUS Smart City Platform"
)
load_chatbot()
