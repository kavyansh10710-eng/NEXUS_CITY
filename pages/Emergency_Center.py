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
    page_title="NEXUS Emergency Center",
    page_icon="🚨",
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

st.title("🚨 NEXUS Emergency Center")

st.info(
    "Live Emergency Services Finder powered by TomTom"
)

# =========================
# SESSION STATE
# =========================

if "emergency_results" not in st.session_state:
    st.session_state.emergency_results = None

# =========================
# CITY SELECT
# =========================

city = st.selectbox(
    "🏙 Select City",
    df["City"].tolist()
)

selected = df[
    df["City"] == city
].iloc[0]

lat = selected["Latitude"]
lon = selected["Longitude"]

# =========================
# SERVICE TYPE
# =========================

service = st.radio(
    "🚑 Select Service",
    [
        "Hospital",
        "Police",
        "Fire Station"
    ],
    horizontal=True
)

query_map = {
    "Hospital": "hospital",
    "Police": "police station",
    "Fire Station": "fire station"
}

query = query_map[service]

# =========================
# BUTTON
# =========================

search_btn = st.button(
    f"🔍 Find Nearby {service}",
    use_container_width=True
)

# =========================
# API CALL
# =========================

if search_btn:

    try:

        url = (
            f"https://api.tomtom.com/search/2/"
            f"categorySearch/{query}.json"
            f"?lat={lat}"
            f"&lon={lon}"
            f"&limit=20"
            f"&key={API_KEY}"
        )

        response = requests.get(
            url,
            timeout=20
        )

        response.raise_for_status()

        st.session_state.emergency_results = (
            response.json()
        )

    except Exception as e:

        st.error(
            f"Search failed: {e}"
        )

# =========================
# DISPLAY
# =========================

if st.session_state.emergency_results:

    data = st.session_state.emergency_results

    results = data.get(
        "results",
        []
    )

    if len(results) == 0:

        st.warning(
            "No results found."
        )

    else:

        # =====================
        # STATS
        # =====================

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "🏙 City",
                city
            )

        with c2:
            st.metric(
                "🚨 Service",
                service
            )

        with c3:
            st.metric(
                "📍 Results",
                len(results)
            )

        # =====================
        # MAP
        # =====================
if len(results) != 0:

       m = folium.Map(
           location=[lat, lon],
           zoom_start=13,
           tiles=None,
           control_scale=True
       )

       folium.TileLayer(
           tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
           attr="Google",
           name="Google Hybrid"
            ).add_to(m)


        folium.Marker(
            [lat, lon],
            tooltip=city,
            icon=folium.Icon(
                color="blue"
            )
        ).add_to(m)

        table_data = []

        for item in results:

            name = item["poi"]["name"]

            address = item["address"].get(
                "freeformAddress",
                "Unknown"
            )

            distance = round(
                item.get("dist", 0)
            )

            p_lat = item["position"]["lat"]
            p_lon = item["position"]["lon"]

            table_data.append(
                {
                    "Name": name,
                    "Distance (m)": distance,
                    "Address": address
                }
            )

            if service == "Hospital":
                color = "red"

            elif service == "Police":
                color = "darkblue"

            else:
                color = "orange"

            folium.Marker(
                [p_lat, p_lon],
                tooltip=name,
                popup=f"""
                <b>{name}</b>
                <br>
                {address}
                <br>
                Distance:
                {distance} m
                """,
                icon=folium.Icon(
                    color=color
                )
            ).add_to(m)

        st_folium(
            m,
            height=650,
            use_container_width=True
        )

        # =====================
        # TABLE
        # =====================

        st.subheader(
            f"📋 Nearby {service}"
        )

        st.dataframe(
            pd.DataFrame(
                table_data
            ),
            use_container_width=True
        )

        # =====================
        # TOP RESULT
        # =====================

        nearest = table_data[0]

        st.success(
            f"✅ Nearest {service}: "
            f"{nearest['Name']} "
            f"({nearest['Distance (m)']} m)"
        )
