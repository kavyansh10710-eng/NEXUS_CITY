import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import folium
from streamlit_folium import st_folium

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Healthcare Dashboard",
    page_icon="🏥",
    layout="wide"
)

# =========================
# CITY DATA
# =========================

cities = [
    ["Ahmedabad",23.0225,72.5714],
    ["Surat",21.1702,72.8311],
    ["Vadodara",22.3072,73.1812],
    ["Navsari",20.9467,72.9520],
    ["Chikhli",20.7575,73.0627],
    ["Vansda",20.7582,73.3657],
    ["Rajkot",22.3039,70.8022],
    ["Mumbai",19.0760,72.8777],
    ["Pune",18.5204,73.8567],
    ["Nagpur",21.1458,79.0882],
    ["Delhi",28.6139,77.2090],
    ["Noida",28.5355,77.3910],
    ["Gurugram",28.4595,77.0266],
    ["Bengaluru",12.9716,77.5946],
    ["Chennai",13.0827,80.2707],
    ["Hyderabad",17.3850,78.4867],
    ["Kolkata",22.5726,88.3639]
]

# =========================
# API KEYS
# =========================

OPENWEATHER_API_KEY = st.secrets["OPENWEATHER_API_KEY"]
AQICN_TOKEN = st.secrets["AQICN_TOKEN"]

# =========================
# SELECT CITY
# =========================

st.title("🏥 Healthcare Dashboard")

city_name = st.selectbox(
    "Select City",
    [x[0] for x in cities]
)

city = [x for x in cities if x[0] == city_name][0]

lat = city[1]
lon = city[2]

# =========================
# WEATHER DATA
# =========================

@st.cache_data(ttl=600)
def get_weather(lat, lon):

    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?lat={lat}"
        f"&lon={lon}"
        f"&appid={OPENWEATHER_API_KEY}"
        "&units=metric"
    )

    r = requests.get(url, timeout=20)

    if r.status_code == 200:
        return r.json()

    return None

# =========================
# AQI DATA
# =========================

@st.cache_data(ttl=600)
def get_aqi(city_name):

    url = (
        f"https://api.waqi.info/feed/{city_name}/"
        f"?token={AQICN_TOKEN}"
    )

    r = requests.get(url, timeout=20)

    if r.status_code == 200:
        return r.json()

    return None

# =========================
# HOSPITAL DATA
# =========================

@st.cache_data(ttl=1800)
def get_hospitals(lat, lon):

    query = f"""
    [out:json];
    (
      node["amenity"="hospital"](around:15000,{lat},{lon});
      way["amenity"="hospital"](around:15000,{lat},{lon});
      relation["amenity"="hospital"](around:15000,{lat},{lon});
    );
    out center;
    """

    url = "https://overpass-api.de/api/interpreter"

    response = requests.get(
        url,
        params={"data": query},
        timeout=60
    )

    data = response.json()

    hospitals = []

    for item in data.get("elements", []):

        if "lat" in item:
            h_lat = item["lat"]
            h_lon = item["lon"]

        elif "center" in item:
            h_lat = item["center"]["lat"]
            h_lon = item["center"]["lon"]

        else:
            continue

        hospitals.append({
            "Hospital": item.get("tags", {}).get(
                "name",
                "Unnamed Hospital"
            ),
            "Latitude": h_lat,
            "Longitude": h_lon,
        })

    return hospitals

# =========================
# FETCH DATA
# =========================

weather = get_weather(lat, lon)
aqi = get_aqi(city_name)
hospitals = get_hospitals(lat, lon)

# =========================
# EXTRACT VALUES
# =========================

temp = weather["main"]["temp"]
humidity = weather["main"]["humidity"]
pressure = weather["main"]["pressure"]

aqi_value = "N/A"
pm25 = "N/A"
pm10 = "N/A"

try:
    aqi_value = aqi["data"]["aqi"]

    iaqi = aqi["data"]["iaqi"]

    pm25 = iaqi.get("pm25", {}).get("v", "N/A")
    pm10 = iaqi(hospitals)

# =========================
# HEALTH RISK
# =========================

if isinstance(aqi_value, int):

    if aqi_value < 50:
        risk = "🟢 Low"

    elif aqi_value < 100:
        risk = "🟡 Moderate"

    else:
        risk = "🔴 High"

else:
    risk = "Unknown"

# =========================
# KPI CARDS
# =========================

c1,c2,c3,c4,c5,c6 = st.columns(6)

c1.metric("🏥 Hospitals", hospital_count)
c2.metric("🌡 Temp", f"{temp}°C")
c3.metric("💧 Humidity", f"{humidity}%")
c4.metric("🌫 AQI", aqi_value)
c5.metric("PM2.5", pm25)
c6.metric("⚠ Risk", risk)

# =========================
# MAP
# =========================

st.subheader("🗺 Hospital Locations")

m = folium.Map(
    location=[lat, lon],
    zoom_start=11
)

folium.Marker(
    [lat, lon],
    tooltip=city_name,
    icon=folium.Icon(color="blue")
).add_to(m)

for hospital in hospitals:

    folium.Marker(
        [hospital["Latitude"], hospital["Longitude"]],
        popup=hospital["Hospital"],
        icon=folium.Icon(color="red")
    ).add_to(m)

st_folium(
    m,
    width=None,
    height=550
)

# =========================
# HOSPITAL TABLE
# =========================

st.subheader("🏨 Nearby Hospitals")

if hospitals:

    df = pd.DataFrame(hospitals)

    st.dataframe(
        df,
        use_container_width=True
    )

else:
    st.warning("No hospitals found")

# =========================
# AIR QUALITY CHART
# =========================

st.subheader("📈 Air Quality Analytics")

chart_df = pd.DataFrame({
    "Metric":["AQI","PM2.5","PM10"],
    "Value":[
        aqi_value if isinstance(aqi_value,int) else 0,
        pm25 if isinstance(pm25,(int,float)) else 0,
        pm10 if isinstance(pm10,(int,float)) else 0
    ]
})

fig = px.bar(
    chart_df,
    x="Metric",
    y="Value",
    color="Metric",
    text="Value"
)

fig.update_layout(
    height=450
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =========================
# HEALTH SUMMARY
# =========================

st.subheader("🩺 Public Health Summary")

st.info(
    f"""
City: {city_name}

Hospitals Found: {hospital_count}

Temperature: {temp} °C

Humidity: {humidity} %

AQI: {aqi_value}

PM2.5: {pm25}

PM10: {pm10}

Risk Level: {risk}
"""
)
