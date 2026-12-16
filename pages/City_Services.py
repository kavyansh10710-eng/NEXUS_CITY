import streamlit as st
import pandas as pd
import requests
import folium

from PIL import Image
from streamlit_folium import st_folium
from assets.chatbot import load_chatbot
from assets.theme import apply_theme
from assets.cities import cities

# =========================
# FAVICON
# =========================

favicon = Image.open("assets/favicon.png")

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="NEXUS City Services",
    page_icon=favicon,
    layout="wide"
)

apply_theme()

# =========================
# API KEY
# =========================

API_KEY = st.secrets["TOMTOM_API_KEY"]

# =========================
# DATA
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

st.title("🏙 NEXUS City Services")

st.info(
    "Search nearby services powered by TomTom"
)

# =========================
# SESSION STATE
# =========================

if "service_results" not in st.session_state:
    st.session_state.service_results = None

# =========================
# CITY
# =========================

city = st.selectbox(
    "🏙 Select City",
    df["City"].tolist()
)

city_row = df[
    df["City"] == city
].iloc[0]

lat = city_row["Latitude"]
lon = city_row["Longitude"]

# =========================
# SERVICE
# =========================

service = st.selectbox(
    "📍 Select Service",
    [
        "Hospital",
        "School",
        "Airport",
        "Railway Station",
        "Bus Station",
        "EV Charging Station",
        "Hotel",
        "Restaurant"
    ]
)

query_map = {

    "Hospital":
        "hospital",

    "School":
        "school",

    "Airport":
        "airport",

    "Railway Station":
        "railway station",

    "Bus Station":
        "bus station",

    "EV Charging Station":
        "ev charging station",

    "Hotel":
        "hotel",

    "Restaurant":
        "restaurant"
}

query = query_map[service]

# =========================
# SEARCH BUTTON
# =========================

if st.button(
    f"🔍 Search {service}",
    use_container_width=True
):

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

        st.session_state.service_results = (
            response.json()
        )

    except Exception as e:

        st.error(
            f"Search failed: {e}"
        )

# =========================
# DISPLAY RESULTS
# =========================

if st.session_state.service_results:

    data = st.session_state.service_results

    results = data.get(
        "results",
        []
    )

    if len(results) == 0:

        st.warning(
            "No results found."
        )

    else:

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "🏙 City",
                city
            )

        with c2:
            st.metric(
                "📍 Service",
                service
            )

        with c3:
            st.metric(
                "📊 Results",
                len(results)
            )

        # =====================
        # MAP
        # =====================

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

            folium.Marker(
                [p_lat, p_lon],
                tooltip=name,
                popup=f"""
                <b>{name}</b><br>
                {address}<br>
                Distance: {distance} m
                """,
                icon=folium.Icon(
                    color="green"
                )
            ).add_to(m)

        st_folium(
            m,
            use_container_width=True,
            height=700
        )

        st.subheader(
            f"📋 Nearby {service}"
        )

        st.dataframe(
            pd.DataFrame(table_data),
            use_container_width=True
        )

        nearest = table_data[0]

        st.success(
            f"✅ Nearest {service}: "
            f"{nearest['Name']} "
            f"({nearest['Distance (m)']} m)"
        )
load_chatbot()
