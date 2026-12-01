import streamlit as st
import pandas as pd
import requests
from assets.theme import apply_theme
import plotly.express as px

apply_theme()

st.title("🤖 AI Prediction Engine")

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

# City List
from assets.cities import cities

city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙 Select City",
    city_names
)

if st.button("Generate Prediction"):

    selected_row = next(
    city for city in cities
    if city[0] == selected_city
    )

    lat = selected_row[1]
    lon = selected_row[2]

    forecast_url = (
        f"https://api.openweathermap.org/data/2.5/forecast"
        f"?lat={lat}"
        f"&lon={lon}"
        f"&appid={API_KEY}"
        f"&units=metric"
        )

    response = requests.get(forecast_url)

    if response.status_code != 200:
        st.error("Unable to fetch weather data")
        st.stop()

    forecast = response.json()

    # AQI
    air_url = (
        f"https://api.openweathermap.org/data/2.5/air_pollution"
        f"?lat={lat}"
        f"&lon={lon}"
        f"&appid={API_KEY}"
    )

    air_response = requests.get(air_url)
    air_data = air_response.json()

    components = air_data["list"][0]["components"]

    pm25 = components["pm2_5"]
    pm10 = components["pm10"]
    no2 = components["no2"]
    o3 = components["o3"]

# AQI Calculation

    if pm25 <= 12:
        aqi = int((50 / 12) * pm25)

    elif pm25 <= 35.4:
        aqi = int(
            51 + ((100 - 51) / (35.4 - 12.1))
            * (pm25 - 12.1)
        )

    elif pm25 <= 55.4:
        aqi = int(
            101 + ((150 - 101) / (55.4 - 35.5))
            * (pm25 - 35.5)
        )

    elif pm25 <= 150.4:
        aqi = int(
            151 + ((200 - 151) / (150.4 - 55.5))
            * (pm25 - 55.5)
        )

    elif pm25 <= 250.4:
        aqi = int(
            201 + ((300 - 201) / (250.4 - 150.5))
            * (pm25 - 150.5)
        )

    else:
        aqi = int(
            301 + ((500 - 301) / (500.4 - 250.5))
            * (pm25 - 250.5)
        )

    aqi = min(aqi, 500)

    if aqi <= 50:
        aqi_status = "🟢 Good"

    elif aqi <= 100:
        aqi_status = "🟡 Moderate"

    elif aqi <= 150:
        aqi_status = "🟠 Unhealthy for Sensitive"

    elif aqi <= 200:
        aqi_status = "🔴 Unhealthy"

    elif aqi <= 300:
        aqi_status = "🟣 Very Unhealthy"

    else:
        aqi_status = "⚫ Hazardous"
        
# Pollution Index

    pollution_index = round(
        (
            pm25 * 0.40 +
            pm10 * 0.30 +
            no2 * 0.20 +
            o3 * 0.10
        ),
        1
    )

    rows = []

    for item in forecast["list"]:

        temp = item["main"]["temp"]

        humidity = item["main"]["humidity"]

        rainfall = (
            item.get("rain", {})
            .get("3h", 0)
        )

        pollution = round(pm25 * 1.2, 1)

        rows.append({
            "Date": item["dt_txt"],
            "Temperature": temp,
            "AQI": aqi,
            "Rainfall": rainfall,
            "Pollution": pollution_index,
            "Humidity": humidity
        })

    df = pd.DataFrame(rows)

    st.success(f"✅ Forecast Generated For {selected_city}")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Avg Temp",
            f"{round(df['Temperature'].mean(),1)} °C"
        )

    with col2:
        st.metric(
            "AQI",
            int(aqi)
        )
        

    with col3:
        st.metric(
            "Rainfall",
            f"{round(df['Rainfall'].sum(),1)} mm"
        )

    with col4:
        st.metric(
            "Humidity",
            f"{round(df['Humidity'].mean(),0)}%"
        )
        
        st.info(f"AQI Status : {aqi_status}")

        st.subheader("🌡 Temperature Forecast")

        fig = px.line(
            df,
            x="Date",
            y="Temperature"
        )

        fig.update_traces(
            line_color="#00FFFF",
            line_width=4
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#0A0F1C",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("🫁 AQI Forecast")

        fig = px.line(
            df,
            x="Date",
            y="AQI"
        )

        fig.update_traces(
            line_color="#00FF66",
            line_width=4
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#0A0F1C",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

           fig = px.bar(
            df,
            x="Date",
            y="Rainfall"
        )

        fig.update_traces(
            marker_color="#3399FF"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#0A0F1C",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
        fig = px.line(
            df,
            x="Date",
            y="Pollution"
        )

        fig.update_traces(
            line_color="#FFD700",
            line_width=4
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#0A0F1C",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("📋 Forecast Data")
    st.dataframe(
        df,
        use_container_width=True
    )
