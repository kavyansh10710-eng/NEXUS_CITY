import streamlit as st
import folium
from streamlit_folium import st_folium
from assets.theme import apply_theme
from assets.chatbot import load_chatbot

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="Traffic Overview",
    page_icon="assets/favicon.png",
    layout="wide"
)
apply_theme()

# ==========================
# TITLE
# ==========================

st.title("🚦 NEXUS Traffic Overview")
st.markdown("### Real-Time Traffic Flow Monitoring")

# ==========================
# API KEY
# ==========================

TOMTOM_API_KEY = st.secrets["TOMTOM_API_KEY"]

# ==========================
# CITY LIST
# ==========================

cities = [
    ["Ahmedabad", 23.0225, 72.5714],
    ["Surat", 21.1702, 72.8311],
    ["Vadodara", 22.3072, 73.1812],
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
    ["Jaipur", 26.9124, 75.7873],
    ["Lucknow", 26.8467, 80.9462],
    ["Indore", 22.7196, 75.8577],
    ["Bhopal", 23.2599, 77.4126],
    ["Patna", 25.5941, 85.1376],
    ["Navsari",20.9467,72.9520],
    ["Valsad",20.5992,72.9342],
    ["Vapi",20.3893,72.9106],
    ["Bhavnagar",21.7645,72.1519],
    ["Jamnagar",22.4707,70.0577],
    ["Junagadh",21.5222,70.4579],
    ["Anand",22.5645,72.9289],
    ["Gandhinagar",23.2156,72.6369],
    ["Mehsana",23.5880,72.3693],
    ["Bhuj",23.2420,69.6669],
    ["Kochi", 9.9312, 76.2673],
    ["Srinagar", 34.0837, 74.7973],
    ["Guwahati", 26.1445, 91.7362]
]


city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)

selected_data = next(
    city for city in cities
    if city[0] == selected_city
)

lat = selected_data[1]
lon = selected_data[2]
# ==========================
# MAP TYPE
# ==========================

map_type = st.radio(
    "Map View",
    ["Satellite", "Road Map"],
    horizontal=True
)

# ==========================
# CREATE MAP
# ==========================

m = folium.Map(
    location=[lat, lon],
    zoom_start=13,
    control_scale=True,
    tiles=None
)

# ==========================
# BASE MAP
# ==========================

if map_type == "Satellite":

    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
        attr="Google Satellite",
        name="Satellite",
        overlay=False,
        control=True
    ).add_to(m)

else:

    folium.TileLayer(
        "OpenStreetMap",
        name="Road Map"
    ).add_to(m)

# ==========================
# TOMTOM TRAFFIC FLOW
# ==========================

folium.TileLayer(
    tiles=f"https://api.tomtom.com/traffic/map/4/tile/flow/relative/{{z}}/{{x}}/{{y}}.png?key={TOMTOM_API_KEY}",
    attr="TomTom Traffic",
    name="Traffic Flow",
    overlay=True,
    control=True,
    opacity=0.85
).add_to(m)

# ==========================
# CITY CENTER MARKER
# ==========================

folium.CircleMarker(
    location=[lat, lon],
    radius=5,
    color="cyan",
    fill=True,
    fill_opacity=1,
    popup=selected_city
).add_to(m)

# ==========================
# LAYER CONTROL
# ==========================

folium.LayerControl().add_to(m)

# ==========================
# DISPLAY MAP
# ==========================

st_folium(
    m,
    width=None,
    height=750,
    returned_objects=[]
)

# ==========================
# LEGEND
# ==========================

st.markdown("### 🚦 Traffic Legend")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.success("🟢 Low Traffic")

with c2:
    st.warning("🟠 Medium Traffic")

with c3:
    st.error("🔴 Heavy Traffic")

with c4:
    st.info("🔵 City Center")

st.markdown("---")

st.info(
    f"Showing real-time traffic flow for {selected_city}. "
    "Road colors are provided directly by TomTom Traffic Services."
)
load_chatbot()
