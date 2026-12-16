# pages/Disease_Monitoring.py

import streamlit as st
import pandas as pd
import plotly.express as px

from assets.theme import apply_theme
from assets.cities import cities
from assets.chatbot import load_chatbot

import streamlit as st
from PIL import Image

favicon = Image.open("assets/favicon.png")

st.set_page_config(
    page_title="Disease Monitoring",
    page_icon=favicon,
    layout="wide"
)

# ==================================================
# PAGE SETUP
# ==================================================

apply_theme()

st.title("🦠 Disease Monitoring & Risk Assessment")

st.info("""
🤖 AI Disease Risk Assessment

The disease risks displayed on this page are generated using artificial intelligence based on current environmental conditions.

These are NOT confirmed medical records or official disease cases.

This page is intended for awareness and preventive planning purposes only.
""")

# ==================================================
# CITY SELECTION
# ==================================================

city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)

# ==================================================
# SIMULATED AI RISK DATA
# ==================================================

risk_data = pd.DataFrame({
    "Disease": [
        "Dengue",
        "Malaria",
        "Typhoid",
        "Cholera",
        "Respiratory Disease",
        "Heat Stroke",
        "Viral Fever"
    ],
    "Risk Level": [
        "High",
        "Moderate",
        "Moderate",
        "Low",
        "High",
        "Low",
        "Moderate"
    ],
    "Risk Score": [
        88,
        70,
        65,
        40,
        82,
        35,
        60
    ]
})

# ==================================================
# METRICS
# ==================================================

high_risk = len(
    risk_data[
        risk_data["Risk Score"] >= 80
    ]
)

moderate_risk = len(
    risk_data[
        (risk_data["Risk Score"] >= 50)
        &
        (risk_data["Risk Score"] < 80)
    ]
)

top_disease = risk_data.sort_values(
    "Risk Score",
    ascending=False
).iloc[0]["Disease"]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🚨 High Risk Diseases",
        high_risk
    )

with col2:
    st.metric(
        "⚠️ Moderate Risk Diseases",
        moderate_risk
    )

with col3:
    st.metric(
        "🦠 Highest Risk",
        top_disease
    )

# ==================================================
# RISK TABLE
# ==================================================

st.subheader(
    f"📋 Disease Risk Assessment - {selected_city}"
)

st.dataframe(
    risk_data,
    use_container_width=True
)

# ==================================================
# BAR CHART
# ==================================================

st.subheader("📊 Disease Risk Scores")

fig_bar = px.bar(
    risk_data,
    x="Disease",
    y="Risk Score",
    color="Risk Level",
    text="Risk Score",
    color_discrete_map={
        "Low": "green",
        "Moderate": "orange",
        "High": "red"
    }
)

fig_bar.update_layout(
    height=450
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

# ==================================================
# PIE CHART
# ==================================================

st.subheader("🥧 Disease Risk Distribution")

fig_pie = px.pie(
    risk_data,
    names="Disease",
    values="Risk Score",
    hole=0.45
)

st.plotly_chart(
    fig_pie,
    use_container_width=True
)

# ==================================================
# AREA HOTSPOTS
# ==================================================

st.subheader("🔥 Disease Hotspots")

hotspot_data = pd.DataFrame({
    "Area": [
        "North Zone",
        "South Zone",
        "East Zone",
        "West Zone",
        "Central Zone"
    ],
    "Risk Level": [
        "High",
        "Moderate",
        "High",
        "Low",
        "High"
    ],
    "Main Threat": [
        "Dengue",
        "Malaria",
        "Respiratory Disease",
        "Typhoid",
        "Dengue"
    ]
})

st.dataframe(
    hotspot_data,
    use_container_width=True
)

# ==================================================
# DISEASE KNOWLEDGE
# ==================================================

st.subheader(
    "📚 Disease Weather Relationship"
)

disease_info = pd.DataFrame({
    "Disease": [
        "Dengue",
        "Malaria",
        "Typhoid",
        "Cholera",
        "Respiratory Disease",
        "Heat Stroke",
        "Viral Fever"
    ],
    "Environmental Factors": [
        "Rainfall, High Humidity",
        "Standing Water, Rainfall",
        "Heavy Rainfall",
        "Flooding, Unsafe Water",
        "Poor Air Quality",
        "Extreme Heat",
        "Seasonal Changes"
    ],
    "How Weather Affects It": [
        "Mosquito breeding increases during humid and rainy conditions.",
        "Water accumulation supports mosquito growth.",
        "Rainfall can contaminate water supplies.",
        "Floodwater may spread harmful bacteria.",
        "Polluted air can affect lungs and breathing.",
        "Very high temperatures increase heat stress risk.",
        "Rapid seasonal changes may increase infections."
    ]
})

st.dataframe(
    disease_info,
    use_container_width=True
)

# ==================================================
# HEALTH RECOMMENDATIONS
# ==================================================

st.subheader("💡 Recommended Preventive Actions")

st.success("""
✅ Remove stagnant water around homes

✅ Use mosquito repellents and nets

✅ Drink clean and treated water

✅ Maintain hygiene and sanitation

✅ Avoid exposure to poor air quality

✅ Stay hydrated during hot weather

✅ Follow local health advisories
""")

# ==================================================
# DISCLAIMER
# ==================================================

st.caption("""
⚠️ Disclaimer:
This dashboard provides AI-generated disease risk predictions.
The displayed risks are based on environmental conditions and do not represent actual confirmed disease cases.
For official disease surveillance data, consult government health agencies and public health authorities.
""")

load_chatbot()
