import streamlit as st
import json

st.set_page_config(page_title="NEXUS Live API")

try:
    with open("nexus_data.json", "r") as f:
        data = json.load(f)

    st.json(data)

except Exception as e:
    st.error(f"Error: {e}")
