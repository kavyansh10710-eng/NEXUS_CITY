import streamlit as st
import pandas as pd

from assets.theme import apply_theme
from assets.cities import cities

# ==================================================
# PAGE CONFIG
# ==================================================

apply_theme()

st.title("🩸 Blood Bank Network")

st.markdown(
    "Smart Blood Bank Connectivity & Emergency Blood Support"
)

# ==================================================
# CITY SELECTION
# ==================================================

city_names = [city[0] for city in cities]

selected_city = st.selectbox(
    "🏙️ Select City",
    city_names
)

# ==================================================
# OFFICIAL INFORMATION
# ==================================================

st.info("""
🏥 Blood Availability Information

NEXUS CITY does not maintain blood inventories.

For official real-time blood availability, blood requests,
blood bank directories and donor services,
please use Government of India e-RaktKosh.
""")

# ==================================================
# ERAKTKOSH SERVICES
# ==================================================

st.subheader("🇮🇳 Official e-RaktKosh Services")

col1, col2 = st.columns(2)

with col1:
    st.link_button(
        "🩸 Check Blood Availability",
        "https://eraktkosh.mohfw.gov.in/"
    )

with col2:
    st.link_button(
        "🏥 Blood Bank Directory",
        "https://eraktkosh.mohfw.gov.in/"
    )

st.success("""
✅ Real-Time Blood Availability Search

✅ Blood Bank Directory

✅ Donor Registration

✅ Blood Donation Camps

✅ Emergency Blood Search

✅ Government Blood Services
""")

# ==================================================
# EMERGENCY BLOOD SEARCH
# ==================================================

st.subheader("🚨 Emergency Blood Support")

st.warning("""
Need blood urgently?

1. Open e-RaktKosh
2. Search for your blood group
3. Select your district
4. Contact the nearest blood bank
5. Verify availability before visiting
""")

st.link_button(
    "🚑 Open Official e-RaktKosh",
    "https://eraktkosh.mohfw.gov.in/"
)

# ==================================================
# BLOOD DONATION
# ==================================================

st.subheader("🧑‍🤝‍🧑 Blood Donation")

st.markdown("""
Regular blood donation helps hospitals maintain
adequate blood supplies for emergencies, surgeries,
and critical healthcare needs.

Benefits:

✅ Helps save lives

✅ Supports emergency response

✅ Strengthens healthcare readiness

✅ Encourages community participation
""")

st.link_button(
    "❤️ Donate Blood via e-RaktKosh",
    "https://eraktkosh.mohfw.gov.in/"
)

# ==================================================
# BLOOD BANK SERVICES
# ==================================================

st.subheader("🏥 Available Services")

services = pd.DataFrame({
    "Service": [
        "Blood Availability Search",
        "Blood Bank Directory",
        "Blood Donation Camps",
        "Donor Registration",
        "Emergency Blood Search",
        "Hospital Support"
    ],
    "Status": [
        "Available",
        "Available",
        "Available",
        "Available",
        "Available",
        "Available"
    ]
})

st.dataframe(
    services,
    use_container_width=True
)

# ==================================================
# SMART CITY RECOMMENDATIONS
# ==================================================

st.subheader("💡 Smart City Recommendations")

st.success("""
✅ Increase voluntary blood donation drives

✅ Improve public awareness programs

✅ Strengthen emergency blood transport

✅ Expand donor registration participation

✅ Encourage rare blood group donations

✅ Improve healthcare preparedness
""")

# ==================================================
# FUTURE FEATURES
# ==================================================

st.subheader("🚀 Future Scope")

st.markdown("""
Future NEXUS CITY healthcare modules may include:

• Live Blood Bank Location Maps

• Nearest Blood Bank Finder

• Emergency Blood Request Portal

• Donor Registration Portal

• Hospital Connectivity Dashboard

• AI Blood Demand Forecasting

• Healthcare Emergency Analytics
""")

# ==================================================
# DISCLAIMER
# ==================================================

st.caption("""
⚠️ Disclaimer

NEXUS CITY does not provide or verify blood inventory information.

Real-time blood availability, donor services,
blood bank directories and emergency blood search
are provided through the official Government of India
e-RaktKosh platform.

Users should always confirm blood availability directly
with the respective blood bank before visiting.
""")
