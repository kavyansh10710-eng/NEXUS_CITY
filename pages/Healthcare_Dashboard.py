import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import folium
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
from geopy.distance import geodesic

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="Healthcare Dashboard",
    page_icon="🏥",
    layout="wide"
)

# ==========================
# CITY LIST
# ==========================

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

# ==========================
# API KEYS
# ==========================

OPENWEATHER_API_KEY = st.secrets.get("OPENWEATHER_API_KEY", "")
AQICN_TOKEN = st.secrets.get("AQICN_TOKEN", "")

# ==========================
# TITLE
# ==========================

st.title("🏥 Healthcare Dashboard")
st.markdown("Live Healthcare & Environmental Monitoring")

st.subheader("📍 Live Location")

location = streamlit_geolocation()

user_lat = None
user_lon = None

if location:

    try:
        user_lat = location["latitude"]
        user_lon = location["longitude"]

        st.success("✅ Live Location Found")

        st.write(f"Latitude : {user_lat}")
        st.write(f"Longitude : {user_lon}")

    except:
        st.warning("Location permission required")
# ==========================
# CITY SELECTOR
# ==========================

selected_city = st.selectbox(
    "Select City",
    [c[0] for c in cities]
)

city_data = next(c for c in cities if c[0] == selected_city)

lat = city_data[1]
lon = city_data[2]

# ==========================
# WEATHER
# ==========================

@st.cache_data(ttl=600)
def get_weather(lat, lon):

    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}"
            f"&lon={lon}"
            f"&appid={OPENWEATHER_API_KEY}"
            f"&units=metric"
        )

        response = requests.get(url, timeout=20)

        if response.status_code == 200:
            return response.json()

    except Exception:
        pass

    return None


# ==========================
# AQI
# ==========================

@st.cache_data(ttl=600)
def get_aqi(city):

    try:
        url = (
            f"https://api.waqi.info/feed/{city}/"
            f"?token={AQICN_TOKEN}"
        )

        response = requests.get(url, timeout=20)

        if response.status_code == 200:
            return response.json()

    except Exception:
        pass

    return None


# ==========================
# HOSPITALS
# ==========================

@st.cache_data(ttl=1800)
def get_hospitals(lat, lon):

    query = f"""
    [out:json][timeout:30];
    (
      node["amenity"="hospital"](around:30000,{lat},{lon});
      way["amenity"="hospital"](around:30000,{lat},{lon});
      relation["amenity"="hospital"](around:30000,{lat},{lon});

      node["amenity"="clinic"](around:30000,{lat},{lon});
      way["amenity"="clinic"](around:30000,{lat},{lon});

      node["healthcare"](around:30000,{lat},{lon});
      way["healthcare"](around:30000,{lat},{lon});
    );
    out center;
    """

    try:

        response = requests.get(
            "https://overpass-api.de/api/interpreter",
            params={"data": query},
            timeout=60
        )

        data = response.json()

        hospitals = []

        for item in data.get("elements", []):

            # Latitude Longitude મેળવવું

            if "lat" in item:
                h_lat = item["lat"]
                h_lon = item["lon"]

            elif "center" in item:
                h_lat = item["center"]["lat"]
                h_lon = item["center"]["lon"]

            else:
                continue

            tags = item.get("tags", {})

            hospitals.append({
                "Hospital": tags.get(
                    "name",
                    "Unnamed Hospital"
                ),
                "Type": tags.get(
                    "amenity",
                    tags.get("healthcare", "Healthcare")
                ),
                "Latitude": h_lat,
                "Longitude": h_lon
            })

        # Duplicate દૂર કરો

        unique = {}

        for h in hospitals:
            unique[h["Hospital"]] = h

        hospitals = list(unique.values())

        return hospitals

    except Exception as e:

        st.error(f"Hospital API Error: {e}")
        return []
        st.write("Hospitals Found:", len(hospitals))

# ==========================
# FETCH DATA
# ==========================

weather = get_weather(lat, lon)
aqi = get_aqi(selected_city)
hospitals = get_hospitals(lat, lon)

# ==========================
# DEFAULT VALUES
# ==========================

temp = "N/A"
humidity = "N/A"
pressure = "N/A"

aqi_value = "N/A"
pm25 = "N/A"
pm10 = "N/A"

# ==========================
# WEATHER VALUES
# ==========================

if weather:

    temp = weather.get("main", {}).get("temp", "N/A")
    humidity = weather.get("main", {}).get("humidity", "N/A")
    pressure = weather.get("main", {}).get("pressure", "N/A")

# ==========================
# AQI VALUES
# ==========================

try:

    if aqi and aqi.get("status") == "ok":

        aqi_value = aqi["data"].get("aqi", "N/A")

        iaqi = aqi["data"].get("iaqi", {})

        pm25 = iaqi.get("pm25", {}).get("v", "N/A")
        pm10 = iaqi.get("pm10", {}).get("v", "N/A")

except Exception:
    pass

# ==========================
# RISK
# ==========================

risk = "Unknown"

if isinstance(aqi_value, (int, float)):

    if aqi_value < 50:
        risk = "🟢 Low"

    elif aqi_value < 100:
        risk = "🟡 Moderate"

    else:
        risk = "🔴 High"

# ==========================
# KPI
# ==========================

col1, col2, col3 = st.columns(3)

col1.metric("🏥 Hospitals", len(hospitals))
col2.metric("🌡 Temperature", f"{temp}")
col3.metric("💧 Humidity", f"{humidity}")

col4, col5, col6 = st.columns(3)

col4.metric("🌫 AQI", f"{aqi_value}")
col5.metric("PM2.5", f"{pm25}")
col6.metric("⚠ Risk", risk)

# ==========================
# MAP
# ==========================

st.subheader("🗺 Healthcare Facilities")

m = folium.Map(
    location=[lat, lon],
    zoom_start=11
)

for hospital in hospitals:

    folium.Marker(
        [hospital["Latitude"], hospital["Longitude"]],
        popup=hospital["Hospital"],
        icon=folium.Icon(color="red")
    ).add_to(m)

st_folium(
    m,
    width=1200,
    height=500
)

# ==========================
# TABLE
# ==========================

st.subheader("🏨 Hospital Directory")

if hospitals:

    df = pd.DataFrame(hospitals)

    st.dataframe(
        df,
        width="stretch"
    )

else:

    st.warning("No hospitals found")

# ==========================
# AQI CHART
# ==========================

st.subheader("📈 Air Quality Analytics")

chart_df = pd.DataFrame({
    "Metric":["AQI","PM2.5","PM10"],
    "Value":[
        aqi_value if isinstance(aqi_value,(int,float)) else 0,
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

fig.update_layout(height=450)

st.plotly_chart(
    fig,
    width="stretch"
)

# ==========================
# SUMMARY
# ==========================

st.subheader("🩺 Health Summary")

st.info(f"""

City : {selected_city}

Hospitals : {len(hospitals)}

Temperature : {temp}

Humidity : {humidity}

AQI : {aqi_value}

PM2.5 : {pm25}

PM10 : {pm10}

Risk Level : {risk}

""")
