import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from assets.chatbot import load_chatbot
from assets.theme import apply_theme
from assets.cities import cities

apply_theme()

import streamlit as st
from PIL import Image

favicon = Image.open("assets/favicon.png")

st.set_page_config(
    page_title="Public Health Analytics",
    page_icon=favicon,
    layout="wide"
)

st.title("Public Health Analytics")

# ---------------------------------
# API KEY
# ---------------------------------

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

# ---------------------------------
# CITY SELECT
# ---------------------------------

city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)

selected = next(
    city for city in cities
    if city[0] == selected_city
)

lat = selected[1]
lon = selected[2]

# ---------------------------------
# WEATHER API
# ---------------------------------

weather_url = (
    f"https://api.openweathermap.org/data/2.5/weather"
    f"?lat={lat}&lon={lon}"
    f"&appid={API_KEY}&units=metric"
)

weather = requests.get(weather_url).json()

temperature = weather["main"]["temp"]
humidity = weather["main"]["humidity"]

# ---------------------------------
# AQI API
# ---------------------------------

aqi_url = (
    f"https://api.openweathermap.org/data/2.5/air_pollution"
    f"?lat={lat}&lon={lon}"
    f"&appid={API_KEY}"
)

aqi_data = requests.get(aqi_url).json()

aqi = aqi_data["list"][0]["main"]["aqi"]

aqi_map = {
    1: 25,
    2: 50,
    3: 100,
    4: 150,
    5: 250
}

aqi_value = aqi_map.get(aqi, 50)

# ---------------------------------
# HEALTH SCORE
# ---------------------------------

health_score = 100

if aqi_value > 100:
    health_score -= 20

if humidity > 80:
    health_score -= 10

if temperature > 35:
    health_score -= 10

health_score = max(0, health_score)

# ---------------------------------
# AI HEALTH RISK
# ---------------------------------

if health_score >= 80:
    risk_level = "Low"

elif health_score >= 60:
    risk_level = "Moderate"

else:
    risk_level = "High"

# ---------------------------------
# METRICS
# ---------------------------------

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        "💚 Health Score",
        f"{health_score}%"
    )

with c2:
    st.metric(
        "⚠️ Risk Level",
        risk_level
    )

with c3:
    st.metric(
        "🌫 AQI",
        aqi_value
    )

# ---------------------------------
# DISEASE RISKS
# ---------------------------------

dengue = "High" if humidity > 75 else "Low"
malaria = "Moderate" if humidity > 70 else "Low"
resp = "High" if aqi_value > 100 else "Low"
heat = "High" if temperature > 35 else "Low"

risk_df = pd.DataFrame({
    "Disease": [
        "Dengue",
        "Malaria",
        "Respiratory Disease",
        "Heat Stroke"
    ],
    "Risk Level": [
        dengue,
        malaria,
        resp,
        heat
    ]
})

st.subheader("🦠 Health Impact Assessment")
st.dataframe(
    risk_df,
    use_container_width=True
)

# ---------------------------------
# CHART
# ---------------------------------

chart_df = pd.DataFrame({
    "Indicator": [
        "Temperature",
        "Humidity",
        "AQI"
    ],
    "Value": [
        temperature,
        humidity,
        aqi_value
    ]
})

fig = px.bar(
    chart_df,
    x="Indicator",
    y="Value",
    text="Value"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------
# ALERTS
# ---------------------------------

st.subheader("🚨 Health Alert")

if risk_level == "High":
    st.error(
        "High public health risk detected."
    )

elif risk_level == "Moderate":
    st.warning(
        "Moderate public health concerns detected."
    )

else:
    st.success(
        "Public health conditions are stable."
    )

# ---------------------------------
# DISCLAIMER
# ---------------------------------

st.caption("""
⚠️ Disclaimer

Disease risks shown on this page are AI-generated
predictions based on live weather and air quality data.

These are not official medical records or confirmed cases.
""")

load_chatbot()
