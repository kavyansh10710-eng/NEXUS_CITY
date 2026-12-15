import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import folium
from folium.features import DivIcon
from streamlit_folium import st_folium
from geopy.distance import geodesic

try:
    from streamlit_geolocation import streamlit_geolocation
except ImportError:
    streamlit_geolocation = None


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
    ["Ahmedabad", 23.0225, 72.5714],
    ["Surat", 21.1702, 72.8311],
    ["Vadodara", 22.3072, 73.1812],
    ["Navsari", 20.9467, 72.9520],
    ["Chikhli", 20.7575, 73.0627],
    ["Vansda", 20.7582, 73.3657],
    ["Rajkot", 22.3039, 70.8022],
    ["Mumbai", 19.0760, 72.8777],
    ["Pune", 18.5204, 73.8567],
    ["Nagpur", 21.1458, 79.0882],
    ["Delhi", 28.6139, 77.2090],
    ["Noida", 28.5355, 77.3910],
    ["Gurugram", 28.4595, 77.0266],
    ["Bengaluru", 12.9716, 77.5946],
    ["Chennai", 13.0827, 80.2707],
    ["Hyderabad", 17.3850, 78.4867],
    ["Kolkata", 22.5726, 88.3639],
]

# ==========================
# API KEYS
# ==========================
OPENWEATHER_API_KEY = st.secrets.get("OPENWEATHER_API_KEY", "")
AQICN_TOKEN = st.secrets.get("AQICN_TOKEN", "")
TOMTOM_API_KEY = st.secrets.get("TOMTOM_API_KEY", "")

# ==========================
# TITLE + LOCATION
# ==========================
st.title("🏥 Healthcare Dashboard")
st.markdown("Live Healthcare & Environmental Monitoring")

st.subheader("📍 Live Location")
location = streamlit_geolocation() if streamlit_geolocation else None

user_lat = None
user_lon = None

if location and location.get("latitude") is not None and location.get("longitude") is not None:
    try:
        user_lat = float(location["latitude"])
        user_lon = float(location["longitude"])
        st.success("✅ Live Location Found")
        st.caption(f"Latitude: {user_lat:.5f} | Longitude: {user_lon:.5f}")
    except (TypeError, ValueError):
        st.warning("Location data could not be read.")
elif streamlit_geolocation is None:
    st.warning("Live location component is not installed. Install streamlit-geolocation to enable it.")
else:
    st.info("Allow location permission to show your position and calculate hospital distances.")

# ==========================
# CITY SELECTOR
# ==========================
selected_city = st.selectbox("Select City", [city[0] for city in cities])
city_data = next(city for city in cities if city[0] == selected_city)
lat, lon = city_data[1], city_data[2]

# ==========================
# WEATHER
# ==========================
@st.cache_data(ttl=600, show_spinner=False)
def get_weather(latitude, longitude, api_key):
    if not api_key:
        return None
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        response = requests.get(
            url,
            params={
                "lat": latitude,
                "lon": longitude,
                "appid": api_key,
                "units": "metric",
            },
            timeout=20,
        )
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        return None
    return None


# ==========================
# AQI
# ==========================
@st.cache_data(ttl=600, show_spinner=False)
def get_aqi(city, token):
    if not token:
        return None
    try:
        url = f"https://api.waqi.info/feed/{city}/"
        response = requests.get(url, params={"token": token}, timeout=20)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        return None
    return None


# ==========================
# HOSPITALS
# ==========================
@st.cache_data(ttl=600, show_spinner=False)
def get_hospitals_tomtom(latitude, longitude, api_key):
    if not api_key:
        return []
    url = "https://api.tomtom.com/search/2/categorySearch/hospital.json"
    try:
        response = requests.get(
            url,
            params={
                "lat": latitude,
                "lon": longitude,
                "radius": 50000,
                "limit": 50,
                "key": api_key,
            },
            timeout=30,
        )
        if response.status_code != 200:
            return []

        results = response.json().get("results", [])
        hospitals_found = []
        for item in results:
            position = item.get("position", {})
            if position.get("lat") is None or position.get("lon") is None:
                continue
            hospitals_found.append({
                "Hospital": item.get("poi", {}).get("name", "Unknown Hospital"),
                "Address": item.get("address", {}).get("freeformAddress", "N/A"),
                "Latitude": position["lat"],
                "Longitude": position["lon"],
            })
        return hospitals_found
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return []


# ==========================
# FETCH DATA
# ==========================
weather = get_weather(lat, lon, OPENWEATHER_API_KEY)
aqi = get_aqi(selected_city, AQICN_TOKEN)
hospitals = get_hospitals_tomtom(lat, lon, TOMTOM_API_KEY)

# Calculate distance from the device location when permission is available.
if user_lat is not None and user_lon is not None:
    for hospital in hospitals:
        try:
            hospital["Distance"] = round(
                geodesic(
                    (user_lat, user_lon),
                    (hospital["Latitude"], hospital["Longitude"]),
                ).km,
                2,
            )
        except (ValueError, TypeError):
            hospital["Distance"] = None

    hospitals.sort(
        key=lambda item: item.get("Distance")
        if item.get("Distance") is not None else float("inf")
    )

# ==========================
# DEFAULT VALUES
# ==========================
temp = "N/A"
humidity = "N/A"
pressure = "N/A"
aqi_value = "N/A"
pm25 = "N/A"
pm10 = "N/A"

if weather:
    main_data = weather.get("main", {})
    temp = main_data.get("temp", "N/A")
    humidity = main_data.get("humidity", "N/A")
    pressure = main_data.get("pressure", "N/A")

if aqi and aqi.get("status") == "ok":
    aqi_data = aqi.get("data", {})
    aqi_value = aqi_data.get("aqi", "N/A")
    iaqi = aqi_data.get("iaqi", {})
    pm25 = iaqi.get("pm25", {}).get("v", "N/A")
    pm10 = iaqi.get("pm10", {}).get("v", "N/A")

# ==========================
# RISK LEVEL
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
# GOOGLE HYBRID HEALTHCARE MAP
# Same base-map style as NEXUS SMART CITY MAP:
# Google satellite imagery + road/place labels + animated markers.
# ==========================
st.subheader("🗺 Healthcare Facilities")

center_lat = user_lat if user_lat is not None else lat
center_lon = user_lon if user_lon is not None else lon
zoom_level = 13 if user_lat is not None else 11

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=zoom_level,
    tiles=None,
    control_scale=True,
)

folium.TileLayer(
    tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
    attr="Google",
    name="Google Hybrid",
    overlay=False,
    control=True,
).add_to(m)

# Animated pulse marker styling, matching the City Map.
m.get_root().html.add_child(
    folium.Element("""
    <style>
    .pulse-marker {
        width: 18px;
        height: 18px;
        border-radius: 50%;
        position: relative;
        border: 2px solid white;
    }
    .pulse-marker:after {
        content: '';
        width: 18px;
        height: 18px;
        border-radius: 50%;
        position: absolute;
        left: -2px;
        top: -2px;
        border: 2px solid currentColor;
        animation: healthcare-pulse 2s infinite;
        box-sizing: content-box;
    }
    @keyframes healthcare-pulse {
        0% { transform: scale(1); opacity: 1; }
        100% { transform: scale(4); opacity: 0; }
    }
    </style>
    """)
)

# Selected city marker.
folium.Marker(
    location=[lat, lon],
    tooltip=f"{selected_city} — Selected City",
    popup=folium.Popup(
        f"<b>🏙️ {selected_city}</b><br>Healthcare search area",
        max_width=280,
    ),
    icon=DivIcon(
        icon_size=(22, 22),
        icon_anchor=(11, 11),
        html="""
        <div class="pulse-marker"
             style="background:#168DFF;color:#168DFF;
                    box-shadow:0 0 18px #168DFF;"></div>
        """,
    ),
).add_to(m)

# Current device location marker.
if user_lat is not None and user_lon is not None:
    folium.Marker(
        location=[user_lat, user_lon],
        tooltip="My Current Location",
        popup="📍 My Current Location",
        icon=DivIcon(
            icon_size=(22, 22),
            icon_anchor=(11, 11),
            html="""
            <div class="pulse-marker"
                 style="background:#48E5FF;color:#48E5FF;
                        box-shadow:0 0 18px #48E5FF;"></div>
            """,
        ),
    ).add_to(m)

# Hospital markers.
for hospital in hospitals:
    try:
        distance_text = (
            f"<br>Distance: {hospital['Distance']} km"
            if hospital.get("Distance") is not None else ""
        )
        popup_html = (
            f"<div style='min-width:220px'>"
            f"<b>🏥 {hospital['Hospital']}</b><br>"
            f"📍 {hospital['Address']}{distance_text}"
            f"</div>"
        )
        folium.Marker(
            location=[hospital["Latitude"], hospital["Longitude"]],
            tooltip=hospital["Hospital"],
            popup=folium.Popup(popup_html, max_width=320),
            icon=DivIcon(
                icon_size=(22, 22),
                icon_anchor=(11, 11),
                html="""
                <div class="pulse-marker"
                     style="background:#FF4D6D;color:#FF4D6D;
                            box-shadow:0 0 18px #FF4D6D;"></div>
                """,
            ),
        ).add_to(m)
    except (KeyError, TypeError, ValueError):
        continue

folium.LayerControl(collapsed=True).add_to(m)

st_folium(
    m,
    use_container_width=True,
    height=650,
    returned_objects=[],
)

st.caption(
    "Map legend: Blue = selected city | Cyan = your current location | "
    "Pink = hospitals. Select a marker to view its details."
)

# ==========================
# HOSPITAL DIRECTORY
# ==========================
st.subheader("🏨 Hospital Directory")

if hospitals:
    hospital_df = pd.DataFrame(hospitals)
    if "Distance" in hospital_df.columns:
        hospital_df = hospital_df.sort_values(
            "Distance", na_position="last"
        )
    st.dataframe(hospital_df, use_container_width=True, hide_index=True)
else:
    if not TOMTOM_API_KEY:
        st.warning("Hospital data is unavailable: add TOMTOM_API_KEY to Streamlit Secrets.")
    else:
        st.warning("No hospitals found for this search area. Try another city.")

# ==========================
# AQI CHART
# ==========================
st.subheader("📈 Air Quality Analytics")

chart_df = pd.DataFrame({
    "Metric": ["AQI", "PM2.5", "PM10"],
    "Value": [
        aqi_value if isinstance(aqi_value, (int, float)) else 0,
        pm25 if isinstance(pm25, (int, float)) else 0,
        pm10 if isinstance(pm10, (int, float)) else 0,
    ],
})

fig = px.bar(
    chart_df,
    x="Metric",
    y="Value",
    color="Metric",
    text="Value",
)
fig.update_layout(height=450)
st.plotly_chart(fig, use_container_width=True)

# ==========================
# HEALTH SUMMARY
# ==========================
st.subheader("🩺 Health Summary")

st.info(f"""
**City:** {selected_city}

**Hospitals:** {len(hospitals)}

**Temperature:** {temp}

**Humidity:** {humidity}

**AQI:** {aqi_value}

**PM2.5:** {pm25}

**PM10:** {pm10}

**Risk Level:** {risk}
""")

# API configuration notices, without hiding the dashboard.
missing_keys = []
if not OPENWEATHER_API_KEY:
    missing_keys.append("OPENWEATHER_API_KEY")
if not AQICN_TOKEN:
    missing_keys.append("AQICN_TOKEN")
if not TOMTOM_API_KEY:
    missing_keys.append("TOMTOM_API_KEY")

if missing_keys:
    st.caption(
        "Some live data may be unavailable. Add these keys in Streamlit Secrets: "
        + ", ".join(missing_keys)
    )
