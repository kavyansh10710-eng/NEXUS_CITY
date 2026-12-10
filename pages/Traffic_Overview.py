import streamlit as st
import folium
from streamlit_folium import st_folium

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="Traffic Overview",
    page_icon="🚦",
    layout="wide"
)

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

cities = {
    "Ahmedabad": [23.0225, 72.5714],
    "Surat": [21.1702, 72.8311],
    "Vadodara": [22.3072, 73.1812],
    "Rajkot": [22.3039, 70.8022],
    "Navsari": [20.9467, 72.9520],
    "Mumbai": [19.0760, 72.8777],
    "Delhi": [28.6139, 77.2090]
}

selected_city = st.selectbox(
    "🏙️ Select City",
    list(cities.keys())
)

lat, lon = cities[selected_city]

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
