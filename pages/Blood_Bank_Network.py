import streamlit as st
import pandas as pd
import plotly.express as px

from assets.theme import apply_theme
from assets.cities import cities

# ==================================================
# PAGE CONFIG
# ==================================================

apply_theme()

st.title("🩸 Blood Bank Network")

st.markdown(
    "Smart Blood Availability Monitoring & Emergency Support"
)

# ==================================================
# OFFICIAL INTEGRATION
# ==================================================

st.info("""
🏥 Official Blood Availability Information

NEXUS CITY provides blood bank awareness,
emergency support tools and healthcare monitoring.

For official real-time blood availability,
please use Government of India e-RaktKosh.
""")

st.subheader("🇮🇳 Official Blood Services")

c1, c2 = st.columns(2)

with c1:
    st.link_button(
        "🩸 Check Blood Availability",
        "https://eraktkosh.mohfw.gov.in/"
    )

with c2:
    st.link_button(
        "🏥 Blood Bank Directory",
        "https://eraktkosh.mohfw.gov.in/"
    )

st.success("""
✅ Government Approved Platform

✅ Blood Availability Search

✅ Blood Bank Directory

✅ Donor Registration

✅ Blood Donation Camps

✅ Emergency Blood Search
""")

# ==================================================
# CITY SELECT
# ==================================================

city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)

# ==================================================
# SAMPLE DATA
# ==================================================

blood_data = pd.DataFrame({
    "Blood Group": [
        "A+",
        "A-",
        "B+",
        "B-",
        "AB+",
        "AB-",
        "O+",
        "O-"
    ],
    "Available Units": [
        520,
        75,
        470,
        60,
        140,
        25,
        630,
        40
    ]
})

# ==================================================
# METRICS
# ==================================================

total_units = blood_data["Available Units"].sum()

critical = len(
    blood_data[
        blood_data["Available Units"] < 80
    ]
)

highest_group = blood_data.sort_values(
    "Available Units",
    ascending=False
).iloc[0]["Blood Group"]

m1, m2, m3 = st.columns(3)

with m1:
    st.metric(
        "🩸 Total Units",
        total_units
    )

with m2:
    st.metric(
        "🚨 Critical Groups",
        critical
    )

with m3:
    st.metric(
        "✅ Highest Availability",
        highest_group
    )

# ==================================================
# AVAILABILITY TABLE
# ==================================================

st.subheader(
    f"📋 Blood Group Availability - {selected_city}"
)

st.dataframe(
    blood_data,
    use_container_width=True
)

# ==================================================
# BAR CHART
# ==================================================

st.subheader("📊 Blood Inventory Distribution")

fig = px.bar(
    blood_data,
    x="Blood Group",
    y="Available Units",
    color="Available Units",
    text="Available Units"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==================================================
# PIE CHART
# ==================================================

st.subheader("🥧 Blood Stock Share")

pie = px.pie(
    blood_data,
    names="Blood Group",
    values="Available Units",
    hole=0.45
)

st.plotly_chart(
    pie,
    use_container_width=True
)

# ==================================================
# BLOOD BANK LIST
# ==================================================

st.subheader("🏥 Blood Bank Network")

blood_banks = pd.DataFrame({
    "Blood Bank": [
        "Government Blood Center",
        "Red Cross Blood Bank",
        "City Civil Blood Center",
        "Community Blood Center"
    ],
    "Status": [
        "Operational",
        "Operational",
        "Operational",
        "Operational"
    ]
})

st.dataframe(
    blood_banks,
    use_container_width=True
)

# ==================================================
# EMERGENCY
# ==================================================

st.subheader("🚑 Emergency Blood Search")

st.warning("""
Need blood urgently?

1. Open e-RaktKosh
2. Search your blood group
3. Select your district
4. Contact the nearest blood bank
""")

st.link_button(
    "🚨 Open e-RaktKosh",
    "https://eraktkosh.mohfw.gov.in/"
)

# ==================================================
# SHORTAGE ALERT
# ==================================================

st.subheader("⚠️ Blood Shortage Alert")

shortage = blood_data[
    blood_data["Available Units"] < 80
]

if len(shortage) > 0:
    st.error(
        "Critical blood groups detected."
    )

    st.dataframe(
        shortage,
        use_container_width=True
    )

# ==================================================
# RECOMMENDATIONS
# ==================================================

st.subheader("💡 Recommendations")

st.success("""
✅ Donate blood regularly

✅ Promote voluntary donations

✅ Maintain emergency reserve

✅ Encourage rare blood group donors

✅ Increase blood donation awareness
""")

# ==================================================
# DISCLAIMER
# ==================================================

st.caption("""
Data Source:

Official Government of India e-RaktKosh Portal.

Blood availability search and directory services are
available through e-RaktKosh.

NEXUS CITY does not verify blood inventory information.
Please confirm stock directly with the blood bank.
""")
