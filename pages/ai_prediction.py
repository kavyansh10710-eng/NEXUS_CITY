import streamlit as st
import pandas as pd
import requests
from assets.theme import apply_theme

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

    pm25 = air_data["list"][0]["components"]["pm2_5"]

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
            "AQI": pm25,
            "Rainfall": rainfall,
            "Pollution": pollution,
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
            int(pm25)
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

    st.subheader("🌡 Temperature Forecast")
    st.line_chart(
        df.set_index("Date")["Temperature"]
    )

    st.subheader("🫁 AQI Forecast")
    st.line_chart(
        df.set_index("Date")["AQI"]
    )

    st.subheader("🌧 Rainfall Forecast")
    st.bar_chart(
        df.set_index("Date")["Rainfall"]
    )

    st.subheader("🏭 Pollution Forecast")
    st.line_chart(
        df.set_index("Date")["Pollution"]
    )

    st.subheader("📋 Forecast Data")
    st.dataframe(
        df,
        use_container_width=True
    )
