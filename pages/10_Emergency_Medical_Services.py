import streamlit as st
import pandas as pd
import requests
import folium

from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
from geopy.distance import geodesic
from assets.theme import apply_theme
from assets.cities import cities
from assets.chatbot import load_chatbot

# ==================================
# PAGE CONFIG
# ==================================

import streamlit as st
from PIL import Image

favicon = Image.open("assets/favicon.png")

st.set_page_config(
    page_title="Emergency_Medical_Services",
    page_icon=favicon,
    layout="wide"
)

st.title("🚑 Emergency Medical Services")
st.markdown(
    "Find the nearest hospitals and emergency medical facilities."
)

apply_theme()

# ==================================
# LOCATION
# ==================================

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
        st.warning("Please allow location access")


# ==================================
# CITY SELECTOR
# ==================================

selected_city = st.selectbox(
    "🏙 Select Backup City",
    [c[0] for c in cities]
)

city_data = next(
    c for c in cities
    if c[0] == selected_city
)

city_lat = city_data[1]
city_lon = city_data[2]

# ==================================
# TOMTOM HOSPITAL SEARCH
# ==================================

@st.cache_data(ttl=600)
def get_hospitals(lat, lon):

    api_key = st.secrets.get(
        "TOMTOM_API_KEY",
        ""
    )

    url = (
        f"https://api.tomtom.com/search/2/categorySearch/hospital.json"
        f"?lat={lat}"
        f"&lon={lon}"
        f"&radius=50000"
        f"&limit=50"
        f"&key={api_key}"
    )

    try:

        response = requests.get(
            url,
            timeout=30
        )

        data = response.json()

        hospitals = []

        for item in data.get(
            "results",
            []
        ):

            hospitals.append(
                {
                    "Hospital": item.get(
                        "poi",
                        {}
                    ).get(
                        "name",
                        "Unknown Hospital"
                    ),

                    "Address": item.get(
                        "address",
                        {}
                    ).get(
                        "freeformAddress",
                        "N/A"
                    ),

                    "Latitude": item["position"]["lat"],
                    "Longitude": item["position"]["lon"]
                }
            )

        return hospitals

    except:
        return []

# ==================================
# LOCATION SOURCE
# ==================================

search_lat = city_lat
search_lon = city_lon

if user_lat and user_lon:

    search_lat = user_lat
    search_lon = user_lon

# ==================================
# FETCH HOSPITALS
# ==================================

hospitals = get_hospitals(
    search_lat,
    search_lon
)

# ==================================
# DISTANCE
# ==================================

if user_lat is not None and user_lon is not None:

    for hospital in hospitals:

        try:

            hospital["Distance"] = round(
                geodesic(
                    (
                        float(user_lat),
                        float(user_lon)
                    ),
                    (
                        hospital["Latitude"],
                        hospital["Longitude"]
                    )
                ).km,
                2
            )

        except:

            hospital["Distance"] = None


if len(hospitals) > 0 and "Distance" in hospitals[0]:

    hospitals = sorted(
        hospitals,
        key=lambda x: x.get(
            "Distance",
            999999
        )
    )

# ==================================
# KPI
# ==================================

total_hospitals = len(hospitals)

nearest_distance = "N/A"

if hospitals:

    nearest_distance = hospitals[0].get(
        "Distance",
        "N/A"
    )

col1, col2, col3 = st.columns(3)

col1.metric(
    "🏥 Hospitals Found",
    total_hospitals
)

col2.metric(
    "📏 Nearest Distance",
    nearest_distance
)

col3.metric(
    "🚑 Emergency Rank",
    "Active"
)

# ==================================
# EMERGENCY CONTACTS
# ==================================

st.subheader("📞 Emergency Contacts")

c1, c2, c3, c4 = st.columns(4)

c1.info("🚑 108\nAmbulance")
c2.info("📞 112\nNational Emergency")
c3.info("🚒 101\nFire Service")
c4.info("👮 100\nPolice")

# ==================================
# TOP 5
# ==================================

st.subheader("🚨 Nearest Emergency Hospitals")

for idx, hospital in enumerate(hospitals[:5]):

    st.markdown(
        f"""
### {idx+1}. {hospital['Hospital']}

📍 {hospital['Address']}

📏 Distance: {hospital.get('Distance','N/A')} KM
"""
    )

    google_link = (
        "https://www.google.com/maps/dir/?api=1"
        f"&destination="
        f"{hospital['Latitude']},"
        f"{hospital['Longitude']}"
    )

    st.link_button(
        "🧭 Navigate",
        google_link
    )

# ==================================
# MAP
# ==================================

st.subheader("🗺 Emergency Response Map")

center_lat = search_lat
center_lon = search_lon

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=12,
    tiles="OpenStreetMap"
)

# USER

if user_lat and user_lon:

    folium.CircleMarker(
        location=[
            user_lat,
            user_lon
        ],
        radius=10,
        color="blue",
        fill=True,
        fill_color="blue",
        popup="My Location"
    ).add_to(m)

# HOSPITALS

for hospital in hospitals:

    try:

        folium.Marker(
            [
                hospital["Latitude"],
                hospital["Longitude"]
            ],
            popup=hospital["Hospital"],
            tooltip=hospital["Hospital"],
            icon=folium.Icon(
                color="red"
            )
        ).add_to(m)

    except:
        pass

st_folium(
    m,
    width=1200,
    height=550
)

# ==================================
# DIRECTORY
# ==================================

st.subheader("🏨 Hospital Directory")

if hospitals:

    df = pd.DataFrame(
        hospitals
    )

    st.dataframe(
        df,
        width="stretch"
    )

else:

    st.warning(
        "No hospitals found."
    )

# ==================================
# ANALYTICS
# ==================================

st.subheader("📊 Emergency Coverage Summary")

summary = pd.DataFrame(
    {
        "Metric": [
            "Hospitals Found",
            "Nearest Distance"
        ],
        "Value": [
            total_hospitals,
            nearest_distance
        ]
    }
)

st.dataframe(
    summary,
    width="stretch"
)

load_chatbot()
