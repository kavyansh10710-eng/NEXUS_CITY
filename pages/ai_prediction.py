import streamlit as st
import pandas as pd
import requests
from assets.theme import apply_theme

apply_theme()

st.title("🤖 AI Prediction Engine")

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

# City List
cities = {
    "Ahmedabad": (23.0225,72.5714),
    "Surat": (21.1702,72.8311),
    "Vadodara": (22.3072,73.1812),
    "Rajkot": (22.3039,70.8022),
    "Mumbai": (19.0760,72.8777),
    "Pune": (18.5204,73.8567),
    "Nagpur": (21.1458,79.0882),
    "Delhi": (28.6139,77.2090),
    "Noida": (28.5355,77.3910),
    "Gurugram": (28.4595,77.0266),
    "Bengaluru": (12.9716,77.5946),
    "Chennai": (13.0827,80.2707),
    "Hyderabad": (17.3850,78.4867),
    "Kolkata": (22.5726,88.3639),
    "Jaipur": (26.9124,75.7873),
    "Lucknow": (26.8467,80.9462),
    "Indore": (22.7196,75.8577),
    "Bhopal": (23.2599,77.4126),
    "Patna": (25.5941,85.1376),
    "Kochi": (9.9312,76.2673),
    "Srinagar": (34.0837,74.7973),
    "Guwahati": (26.1445,91.7362)
}

selected_city = st.selectbox(
    "🏙 Select City",
    list(cities.keys())
)

if st.button("Generate Prediction"):

    lat, lon = cities[selected_city]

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
