# pages/Disease_Monitoring.py

import streamlit as st
import pandas as pd
import plotly.express as px
from assets.theme import apply_theme
from assets.cities import cities

# -----------------------------
# Page Config
# -----------------------------
apply_theme()

st.title("🦠 Disease Monitoring")
st.markdown(
    "Monitor disease-prone areas, outbreak trends, and public health risks across the city."
)

# -----------------------------
# City Selection
# -----------------------------
# City Names Extract
city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)
# -----------------------------
# Sample Disease Dataset
# Replace with live API later
# -----------------------------
disease_data = pd.DataFrame({
    "Area": [
        "North Zone",
        "South Zone",
        "East Zone",
        "West Zone",
        "Central Zone",
        "Industrial Area",
        "Residential Area",
        "Market Area"
    ],
    "Disease": [
        "Dengue",
        "Malaria",
        "Typhoid",
        "Dengue",
        "Viral Fever",
        "Respiratory",
        "Malaria",
        "Typhoid"
    ],
    "Cases": [230, 180, 120, 210, 300, 170, 140, 195],
    "Risk Level": [
        "High",
        "Medium",
        "Medium",
        "High",
        "Very High",
        "Medium",
        "Low",
        "High"
    ]
})

# -----------------------------
# Metrics
# -----------------------------
total_cases = disease_data["Cases"].sum()

high_risk = len(
    disease_data[
        disease_data["Risk Level"].isin(
            ["High", "Very High"]
        )
    ]
)

top_disease = disease_data.groupby(
    "Disease"
)["Cases"].sum().idxmax()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🚨 Total Cases",
        f"{total_cases:,}"
    )

with col2:
    st.metric(
        "⚠️ High Risk Areas",
        high_risk
    )

with col3:
    st.metric(
        "🦠 Most Common Disease",
        top_disease
    )

# -----------------------------
# Disease Cases By Area
# -----------------------------
st.subheader("📊 Disease Cases by Area")

fig_cases = px.bar(
    disease_data,
    x="Area",
    y="Cases",
    color="Risk Level",
    title=f"{selected_city} Disease Hotspots",
    color_discrete_map={
        "Low": "green",
        "Medium": "orange",
        "High": "red",
        "Very High": "darkred"
    }
)

st.plotly_chart(
    fig_cases,
    use_container_width=True
)

# -----------------------------
# Disease Distribution
# -----------------------------
st.subheader("🧬 Disease Distribution")

disease_summary = disease_data.groupby(
    "Disease"
)["Cases"].sum().reset_index()

fig_pie = px.pie(
    disease_summary,
    names="Disease",
    values="Cases",
    hole=0.45,
    title="Disease Share"
)

st.plotly_chart(
    fig_pie,
    use_container_width=True
)

# -----------------------------
# Heat Risk Chart
# -----------------------------
st.subheader("🔥 Outbreak Risk Analysis")

risk_map = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Very High": 4
}

heat_data = disease_data.copy()
heat_data["Risk Score"] = heat_data[
    "Risk Level"
].map(risk_map)

fig_heat = px.scatter(
    heat_data,
    x="Cases",
    y="Area",
    size="Risk Score",
    color="Risk Level",
    title="Disease Risk Intensity",
    color_discrete_map={
        "Low": "green",
        "Medium": "orange",
        "High": "red",
        "Very High": "darkred"
    }
)

st.plotly_chart(
    fig_heat,
    use_container_width=True
)

# -----------------------------
# High Risk Areas
# -----------------------------
st.subheader("🚨 Critical Disease Hotspots")

critical = disease_data[
    disease_data["Risk Level"].isin(
        ["High", "Very High"]
    )
]

st.dataframe(
    critical,
    use_container_width=True
)

# -----------------------------
# Health Recommendations
# -----------------------------
st.subheader("💡 Recommended Actions")

st.info("""
✅ Increase mosquito control in high-risk zones

✅ Improve sanitation and waste management

✅ Conduct community health awareness programs

✅ Deploy mobile healthcare units

✅ Increase disease surveillance frequency
""")

# -----------------------------
# Area Risk Ranking
# -----------------------------
st.subheader("🏆 Area Risk Ranking")

ranking = disease_data.sort_values(
    "Cases",
    ascending=False
)

ranking["Rank"] = range(
    1,
    len(ranking) + 1
)

st.dataframe(
    ranking[[
        "Rank",
        "Area",
        "Disease",
        "Cases",
        "Risk Level"
    ]],
    use_container_width=True
)
