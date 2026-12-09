import streamlit as st
import pandas as pd
import requests
import folium

from streamlit_folium import st_folium
from assets.theme import apply_theme
from assets.cities import cities

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="NEXUS Route Planner",
    page_icon="",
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
# GET COORDINATES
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

if "route_data" not in st.session_state:
    st.session_state.route_data = None
    
calculate_route = st.button(
    "🚀 Calculate Route",
    use_container_width=True
)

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

        data = response.json()

        st.session_state.route_data = data

        data = response.json()

        if st.session_state.route_data:

            route = st.session_state.route_data["routes"][0]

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

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "📏 Distance",
                f"{distance_km} KM"
            )

        with col2:
            st.metric(
                "⏱ ETA",
                f"{travel_minutes} Min"
            )

        with col3:
            st.metric(
                "🚗 Travel Time",
                f"{travel_hours} Hr"
            )

        # =====================
        # MAP
        # =====================

        route_points = []

        for point in route["legs"][0]["points"]:

            route_points.append(
                [
                    point["latitude"],
                    point["longitude"]
                ]
            )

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
            control_scale=True
        )

        # SOURCE

        folium.Marker(
            [
                source_lat,
                source_lon
            ],
            tooltip=f"Source: {source_city}",
            icon=folium.Icon(
                color="green"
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
                color="red"
            )
        ).add_to(m)

        # ROUTE

        folium.PolyLine(
            route_points,
            color="#00ffff",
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
            f"{source_city} to "
            f"{destination_city}"
        )

    except Exception as e:

        st.error(
            f"Route calculation failed: {e}"
        )
