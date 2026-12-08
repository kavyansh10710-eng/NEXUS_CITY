# =========================
# NEXUS ∞ TRAFFIC INTELLIGENCE
# =========================

import streamlit as st
import pandas as pd
import folium
import requests

from folium.features import DivIcon
from streamlit_folium import st_folium
from streamlit_autorefresh import st_autorefresh

from assets.theme import apply_theme
from assets.cities import cities

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="NEXUS ∞ Traffic Intelligence",
    page_icon="🚦",
    layout="wide"
)

apply_theme()

# =========================
# API KEY
# =========================

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

# =========================
# AUTO REFRESH
# =========================

st_autorefresh(
    interval=300000,
    key="traffic_refresh"
)

# =========================
# TITLE
# =========================

st.title("🚦 NEXUS ∞ Traffic Intelligence")

st.info(
    "Live Traffic Estimation using Weather + AQI Intelligence"
)

# =========================
# CITY DATA
# =========================

df = pd.DataFrame(
    cities,
    columns=["City", "Latitude", "Longitude"]
)

# =========================
# WEATHER + AQI
# =========================

@st.cache_data(ttl=300)
def get_city_data(lat, lon):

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

        temp = weather["main"]["temp"]
        humidity = weather["main"]["humidity"]
        wind = weather["wind"]["speed"]

        rainfall = 0

        if "rain" in weather:
            rainfall = weather["rain"].get("1h", 0)

        condition = weather["weather"][0]["main"]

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

        pm25 = air["list"][0]["components"]["pm2_5"]

        if pm25 <= 12:
            aqi = int((50 / 12) * pm25)

        elif pm25 <= 35.4:
            aqi = int(
                51 +
                ((100 - 51) / (35.4 - 12.1))
                * (pm25 - 12.1)
            )

        elif pm25 <= 55.4:
            aqi = int(
                101 +
                ((150 - 101) / (55.4 - 35.5))
                * (pm25 - 35.5)
            )

        else:
            aqi = int(
                min(
                    500,
                    151 +
                    ((500 - 151) / (500.4 - 55.5))
                    * (pm25 - 55.5)
                )
            )

        return {
            "temp": round(temp, 1),
            "humidity": humidity,
            "wind": round(wind, 1),
            "rainfall": rainfall,
            "weather": condition,
            "aqi": aqi
        }

    except:
        return None

# =========================
# TRAFFIC INDEX
# =========================

def calculate_traffic(data):

    ntii = (
        (data["aqi"] * 0.25)
        +
        (data["humidity"] * 0.15)
        +
        (data["rainfall"] * 4)
        +
        (data["temp"] * 0.20)
        +
        (data["wind"] * 0.10)
    )

    ntii = round(ntii, 1)

    if ntii <= 40:

        traffic = "Low"
        color = "#00ff00"

    elif ntii <= 70:

        traffic = "Medium"
        color = "#ffff00"

    elif ntii <= 100:

        traffic = "Heavy"
        color = "#ff9900"

    else:

        traffic = "Severe"
        color = "#ff0000"

    avg_speed = max(
        10,
        round(
            60 - (ntii * 0.5)
        )
    )

    delay = max(
        1,
        round(
            ntii / 8
        )
    )

    return (
        ntii,
        traffic,
        color,
        avg_speed,
        delay
    )

# =========================
# CITY FILTER
# =========================

selected_city = st.selectbox(
    "🔍 Search City",
    ["All Cities"] + df["City"].tolist()
)

if selected_city == "All Cities":

    center = [22.5937, 78.9629]
    zoom = 5

else:

    row = df[df["City"] == selected_city].iloc[0]

    center = [
        row["Latitude"],
        row["Longitude"]
    ]

    zoom = 10

# =========================
# MAP
# =========================

m = folium.Map(
    location=center,
    zoom_start=zoom,
    tiles=None
)

folium.TileLayer(
    tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
    attr="Google",
    name="Google Hybrid"
).add_to(m)

# =========================
# STATS
# =========================

low_count = 0
medium_count = 0
heavy_count = 0
severe_count = 0

# =========================
# MARKERS
# =========================

for _, row in df.iterrows():

    data = get_city_data(
        row["Latitude"],
        row["Longitude"]
    )

    if data is None:
        continue

    (
        ntii,
        traffic,
        color,
        avg_speed,
        delay
    ) = calculate_traffic(data)

    if traffic == "Low":
        low_count += 1

    elif traffic == "Medium":
        medium_count += 1

    elif traffic == "Heavy":
        heavy_count += 1

    else:
        severe_count += 1

    popup = f"""
    <div style="width:280px">

    <h3 style="color:{color}">
    🚦 {row['City']}
    </h3>

    <hr>

    📊 Traffic Index: {ntii}<br>
    🚦 Traffic Status: {traffic}<br>
    🚗 Avg Speed: {avg_speed} km/h<br>
    ⏱ Delay: {delay} mins<br><br>

    🌡️ Temperature: {data['temp']} °C<br>
    💧 Humidity: {data['humidity']} %<br>
    🌧 Rainfall: {data['rainfall']} mm<br>
    💨 Wind: {data['wind']} m/s<br>
    🫁 AQI: {data['aqi']}<br>

    </div>
    """

    folium.Marker(
        location=[
            row["Latitude"],
            row["Longitude"]
        ],
        tooltip=f"{row['City']} | {traffic}",
        popup=folium.Popup(
            popup,
            max_width=350
        ),
        icon=DivIcon(
            html=f"""
            <div style="
            width:18px;
            height:18px;
            border-radius:50%;
            background:{color};
            border:2px solid white;
            box-shadow:0 0 15px {color};
            ">
            </div>
            """
        )
    ).add_to(m)

# =========================
# DASHBOARD
# =========================

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "🟢 Low",
    low_count
)

c2.metric(
    "🟡 Medium",
    medium_count
)

c3.metric(
    "🟠 Heavy",
    heavy_count
)

c4.metric(
    "🔴 Severe",
    severe_count
)

# =========================
# MAP DISPLAY
# =========================

st_folium(
    m,
    use_container_width=True,
    height=800
)

st.success(
    f"✅ Monitoring {len(df)} Cities with NEXUS Traffic Intelligence"
)
