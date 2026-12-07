import streamlit as st
import pydeck as pdk
import pandas as pd

st.set_page_config(
    page_title="NEXUS 3D City Twin",
    page_icon="🏙️",
    layout="wide"
)

st.title("🏙️ NEXUS 3D City Twin")

# Sample Buildings
data = pd.DataFrame({
    "lat": [20.95, 20.96, 20.97, 20.98],
    "lon": [72.93, 72.94, 72.95, 72.96],
    "height": [100, 200, 150, 300]
})

layer = pdk.Layer(
    "ColumnLayer",
    data=data,
    get_position=["lon", "lat"],
    get_elevation="height",
    elevation_scale=1,
    radius=100,
    get_fill_color=[0, 150, 255],
    pickable=True,
    extruded=True,
)

view_state = pdk.ViewState(
    latitude=20.96,
    longitude=72.95,
    zoom=12,
    pitch=50,
)

deck = pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    map_style="road"
)

st.pydeck_chart(deck)
