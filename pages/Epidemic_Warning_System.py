import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

# ==================================
# PAGE CONFIG
# ==================================

st.set_page_config(
    page_title="Epidemic Warning System",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 Epidemic Warning System")
st.markdown("AI Powered Public Health Preparedness Center")

# ==================================
# CITY DATA
# ==================================

cities = [
    ["Ahmedabad",23.0225,72.5714],
    ["Surat",21.1702,72.8311],
    ["Vadodara",22.3072,73.1812],
    ["Navsari",20.9467,72.9520],
    ["Mumbai",19.0760,72.8777],
    ["Delhi",28.6139,77.2090],
    ["Bengaluru",12.9716,77.5946]
]

selected_city = st.selectbox(
    "🏙 Select City",
    [c[0] for c in cities]
)

city_data = next(c for c in cities if c[0] == selected_city)

lat = city_data[1]
lon = city_data[2]

# ==================================
# API KEYS
# ==================================

OPENWEATHER_API_KEY = st.secrets.get(
    "OPENWEATHER_API_KEY",
    ""
)

AQICN_TOKEN = st.secrets.get(
    "AQICN_TOKEN",
    ""
)

# ==================================
# WEATHER
# ==================================

@st.cache_data(ttl=600)
def get_weather(lat, lon):

    try:

        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}"
            f"&lon={lon}"
            f"&appid={OPENWEATHER_API_KEY}"
            f"&units=metric"
        )

        response = requests.get(
            url,
            timeout=20
        )

        return response.json()

    except:
        return {}

# ==================================
# AQI
# ==================================

@st.cache_data(ttl=600)
def get_aqi(city):

    try:

        url = (
            f"https://api.waqi.info/feed/{city}/"
            f"?token={AQICN_TOKEN}"
        )

        response = requests.get(
            url,
            timeout=20
        )

        return response.json()

    except:
        return {}

# ==================================
# FETCH DATA
# ==================================

weather = get_weather(lat, lon)
aqi_data = get_aqi(selected_city)

# ==================================
# EXTRACT VALUES
# ==================================

temp = weather.get(
    "main",
    {}
).get(
    "temp",
    30
)

humidity = weather.get(
    "main",
    {}
).get(
    "humidity",
    60
)

aqi = 75

try:
    if aqi_data.get("status") == "ok":
        aqi = aqi_data["data"]["aqi"]
except:
    pass

# ==================================
# VULNERABILITY INDEX
# ==================================

children_score = min(
    100,
    round((aqi * 0.6) + (humidity * 0.4))
)

senior_score = min(
    100,
    round((aqi * 0.7) + (temp * 0.3))
)

resp_score = min(
    100,
    round((aqi * 0.9))
)

overall_index = round(
    (
        children_score +
        senior_score +
        resp_score
    ) / 3
)

st.subheader("🧬 Vulnerability Index")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "👶 Children",
    f"{children_score}%"
)

c2.metric(
    "👴 Seniors",
    f"{senior_score}%"
)

c3.metric(
    "😷 Respiratory",
    f"{resp_score}%"
)

c4.metric(
    "🏙 Overall",
    f"{overall_index}%"
)

st.progress(overall_index / 100)

# ==================================
# HOSPITAL PREPAREDNESS
# ==================================

st.subheader("🏥 Hospital Preparedness Meter")

preparedness = max(
    0,
    100 - overall_index
)

fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=preparedness,
        title={
            "text":"Preparedness Score"
        },
        gauge={
            "axis":{
                "range":[0,100]
            },
            "bar":{
                "color":"green"
            }
        }
    )
)

fig.update_layout(
    height=350
)

st.plotly_chart(
    fig,
    width="stretch"
)

if preparedness >= 80:
    st.success("🟢 Healthcare System Ready")

elif preparedness >= 50:
    st.warning("🟡 Moderate Readiness")

else:
    st.error("🔴 Critical Readiness")

# ==================================
# AI SCENARIO GENERATOR
# ==================================

st.subheader("🧠 AI Scenario Generator")

scenario = st.selectbox(
    "Select Scenario",
    [
        "Heat Wave",
        "Heavy Rainfall",
        "Poor AQI",
        "Disease Outbreak",
        "Flood"
    ]
)

if scenario == "Heat Wave":

    risk = "Heat Stroke"
    severity = "High"

elif scenario == "Heavy Rainfall":

    risk = "Dengue & Malaria"
    severity = "High"

elif scenario == "Poor AQI":

    risk = "Respiratory Diseases"
    severity = "Very High"

elif scenario == "Flood":

    risk = "Waterborne Diseases"
    severity = "High"

else:

    risk = "Community Transmission"
    severity = "Critical"

st.info(
    f"""
Risk: {risk}

Severity: {severity}

Affected City: {selected_city}
"""
)

# ==================================
# ACTION PLAN
# ==================================

st.subheader("📋 Emergency Action Plan Generator")

plans = {
    "Heat Wave":[
        "Increase Water Stations",
        "Health Monitoring",
        "Public Awareness",
        "Emergency Cooling Centers"
    ],

    "Heavy Rainfall":[
        "Mosquito Control",
        "Drainage Inspection",
        "Medical Team Deployment",
        "Disease Surveillance"
    ],

    "Poor AQI":[
        "Issue Mask Advisory",
        "Reduce Outdoor Activities",
        "Monitor Hospitals",
        "Air Quality Monitoring"
    ],

    "Flood":[
        "Emergency Shelters",
        "Safe Water Supply",
        "Medical Camps",
        "Disease Prevention"
    ],

    "Disease Outbreak":[
        "Activate Emergency Teams",
        "Testing Campaign",
        "Contact Tracing",
        "Hospital Preparedness"
    ]
}

for step in plans[scenario]:
    st.success(f"✅ {step}")

# ==================================
# SUMMARY
# ==================================

st.subheader("📊 Situation Summary")

summary_df = pd.DataFrame(
    {
        "Metric": [
            "Temperature",
            "Humidity",
            "AQI",
            "Vulnerability Index",
            "Preparedness"
        ],
        "Value": [
            temp,
            humidity,
            aqi,
            overall_index,
            preparedness
        ]
    }
)

st.dataframe(
    summary_df,
    width="stretch"
)
