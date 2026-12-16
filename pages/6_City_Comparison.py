import streamlit as st
import pandas as pd
import requests
import plotly.express as px

from assets.theme import apply_theme
from assets.chatbot import load_chatbot
from assets.cities import cities

apply_theme()

st.title("🏙 NEXUS Smart City Comparison")

st.markdown(
    "Compare up to 4 cities using live weather, AQI and flood risk data."
)

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

city_names = [city[0] for city in cities]

selected_cities = st.multiselect(
    "🏙 Select 4 Cities",
    city_names,
    default=city_names[:4],
    max_selections=4
)

if len(selected_cities) < 2:
    st.warning("Please select at least 2 cities.")
    st.stop()

rows = []

with st.spinner("Fetching live city data..."):

    for city_name in selected_cities:

        city_row = next(
            city for city in cities
            if city[0] == city_name
        )

        lat = city_row[1]
        lon = city_row[2]

        try:

            weather_url = (
                f"https://api.openweathermap.org/data/2.5/weather"
                f"?lat={lat}"
                f"&lon={lon}"
                f"&appid={API_KEY}"
                f"&units=metric"
            )

            weather = requests.get(
                weather_url,
                timeout=10
            ).json()

            air_url = (
                f"https://api.openweathermap.org/data/2.5/air_pollution"
                f"?lat={lat}"
                f"&lon={lon}"
                f"&appid={API_KEY}"
            )

            air = requests.get(
                air_url,
                timeout=10
            ).json()

            temperature = weather["main"]["temp"]

            humidity = weather["main"]["humidity"]

            rainfall = weather.get(
                "rain",
                {}
            ).get(
                "1h",
                0
            )

            aqi = air["list"][0]["main"]["aqi"]

            pm25 = round(
                air["list"][0]["components"]["pm2_5"],
                1
            )

            flood_risk = min(
                int(
                    rainfall * 10 +
                    humidity * 0.4
                ),
                100
            )

            rows.append({
                "City": city_name,
                "Temperature (°C)": round(temperature, 1),
                "Humidity (%)": humidity,
                "AQI": aqi,
                "PM2.5": pm25,
                "Flood Risk (%)": flood_risk
            })

        except Exception:

            rows.append({
                "City": city_name,
                "Temperature (°C)": 0,
                "Humidity (%)": 0,
                "AQI": 0,
                "PM2.5": 0,
                "Flood Risk (%)": 0
            })

df = pd.DataFrame(rows)

st.subheader("📋 Live Comparison Table")

st.dataframe(
    df,
    use_container_width=True
)

# ------------------------
# BEST CITY
# ------------------------

df["Score"] = (
    df["AQI"] * 10 +
    df["Flood Risk (%)"]
)

best_city = df.loc[
    df["Score"].idxmin()
]

st.success(
    f"🏆 Best City Currently: {best_city['City']}"
)

# ------------------------
# TEMPERATURE
# ------------------------

fig_temp = px.bar(
    df,
    x="City",
    y="Temperature (°C)",
    color="City",
    title="🌡 Temperature Comparison"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)

# ------------------------
# AQI
# ------------------------

fig_aqi = px.bar(
    df,
    x="City",
    y="AQI",
    color="City",
    title="🌫 AQI Comparison"
)

st.plotly_chart(
    fig_aqi,
    use_container_width=True
)

# ------------------------
# HUMIDITY
# ------------------------

fig_humidity = px.line(
    df,
    x="City",
    y="Humidity (%)",
    markers=True,
    title="💧 Humidity Comparison"
)

fig_humidity.update_traces(
    line=dict(width=5)
)

st.plotly_chart(
    fig_humidity,
    use_container_width=True
)

# ------------------------
# FLOOD RISK
# ------------------------

fig_flood = px.line(
    df,
    x="City",
    y="Flood Risk (%)",
    markers=True,
    title="🌊 Flood Risk Comparison"
)

fig_flood.update_traces(
    line=dict(width=5)
)

st.plotly_chart(
    fig_flood,
    use_container_width=True
)

# ------------------------
# PM2.5
# ------------------------

fig_pm = px.bar(
    df,
    x="City",
    y="PM2.5",
    color="City",
    title="🏭 PM2.5 Pollution Comparison"
)

st.plotly_chart(
    fig_pm,
    use_container_width=True
)

load_chatbot()
