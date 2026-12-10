import streamlit as st
import pandas as pd
import requests
import folium

from streamlit_folium import st_folium
from assets.theme import apply_theme
from assets.cities import cities
from assets.chatbot import load_chatbot

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="NEXUS Route Planner",
    page_icon="assets/favicon.png",
    layout="wide"
)

apply_theme()

# =========================
# API KEY
# =========================

API_KEY = st.secrets["TOMTOM_API_KEY"]

# =========================
# DATAFRAME
# =========================

df = pd.DataFrame(
    cities,
    columns=[
        "City",
        "Latitude",
        "Longitude"
    ]
)

# =========================
# TITLE
# =========================

st.title("🛣️ NEXUS Route Planner")

st.info(
    "Live Route Planning powered by TomTom Routing API"
)

# =========================
# SESSION STATE
# =========================

if "route_data" not in st.session_state:
    st.session_state.route_data = None

# =========================
# CITY SELECT
# =========================

col1, col2 = st.columns(2)

with col1:
    source_city = st.selectbox(
        "📍 Source City",
        df["City"].tolist()
    )

with col2:
    destination_city = st.selectbox(
        "🎯 Destination City",
        df["City"].tolist(),
        index=1
    )

# =========================
# VALIDATION
# =========================

if source_city == destination_city:
    st.warning(
        "⚠️ Please select different cities."
    )
    st.stop()

# =========================
# COORDINATES
# =========================

source_row = df[
    df["City"] == source_city
].iloc[0]

dest_row = df[
    df["City"] == destination_city
].iloc[0]

source_lat = source_row["Latitude"]
source_lon = source_row["Longitude"]

dest_lat = dest_row["Latitude"]
dest_lon = dest_row["Longitude"]

# =========================
# BUTTON
# =========================

calculate_route = st.button(
    "🚀 Calculate Route",
    use_container_width=True
)

# =========================
# API CALL
# =========================

if calculate_route:

    try:

        url = (
            f"https://api.tomtom.com/routing/1/"
            f"calculateRoute/"
            f"{source_lat},{source_lon}:"
            f"{dest_lat},{dest_lon}/json"
            f"?key={API_KEY}"
        )

        response = requests.get(
            url,
            timeout=20
        )

        response.raise_for_status()

        st.session_state.route_data = (
            response.json()
        )

    except Exception as e:

        st.error(
            f"Route calculation failed: {e}"
        )

# =========================
# DISPLAY ROUTE
# =========================

if st.session_state.route_data is not None:

    try:

        data = st.session_state.route_data

        route = data["routes"][0]

        summary = route["summary"]

        distance_km = round(
            summary["lengthInMeters"] / 1000,
            1
        )

        travel_minutes = round(
            summary["travelTimeInSeconds"] / 60
        )

        travel_hours = round(
            travel_minutes / 60,
            1
        )

        # =====================
        # METRICS
        # =====================

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "📏 Distance",
                f"{distance_km} KM"
            )

        with c2:
            st.metric(
                "⏱ ETA",
                f"{travel_minutes} Min"
            )

        with c3:
            st.metric(
                "🚗 Travel Time",
                f"{travel_hours} Hr"
            )

        # =====================
        # ROUTE POINTS
        # =====================

        route_points = []

        for point in route["legs"][0]["points"]:

            route_points.append(
                [
                    point["latitude"],
                    point["longitude"]
                ]
            )

        # =====================
        # MAP
        # =====================

        center_lat = (
            source_lat + dest_lat
        ) / 2

        center_lon = (
            source_lon + dest_lon
        ) / 2

        m = folium.Map(
            location=[
            center_lat,
            center_lon
        ],
        zoom_start=7,
        tiles=None,
        control_scale=True
        )

        folium.TileLayer(
            tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
            attr="Google",
            name="Google Hybrid"
        ).add_to(m)

        # SOURCE

        folium.Marker(
            [
                source_lat,
                source_lon
            ],
            tooltip=f"Source: {source_city}",
            icon=folium.Icon(
                color="green",
                icon="play"
            )
        ).add_to(m)

        # DESTINATION

        folium.Marker(
            [
                dest_lat,
                dest_lon
            ],
            tooltip=f"Destination: {destination_city}",
            icon=folium.Icon(
                color="red",
                icon="flag"
            )
        ).add_to(m)

        # ROUTE LINE

        folium.PolyLine(
            route_points,
            color="#00FFFF",
            weight=6,
            opacity=0.9
        ).add_to(m)

        st_folium(
            m,
            use_container_width=True,
            height=700
        )

        st.success(
            f"✅ Fastest route calculated from "
            f"{source_city} → {destination_city}"
        )

    except Exception as e:

        st.error(
            f"Map rendering failed: {e}"
        )
load_chatbot()
