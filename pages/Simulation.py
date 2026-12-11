import streamlit as st

from assets.theme import apply_theme
from assets.chatbot import load_chatbot

apply_theme()

st.title("🎮 Future Scenario Simulator")

st.markdown(
    """
    Simulate future city conditions and understand
    how rainfall, temperature and population growth
    can impact urban risk levels.
    """
)

# ==========================
# INPUTS
# ==========================

rainfall = st.slider(
    "🌧 Rainfall Change (%)",
    -50,
    100,
    20
)

temperature = st.slider(
    "🌡 Temperature Change (°C)",
    -10,
    10,
    2
)

population = st.slider(
    "🏙 Population Growth (%)",
    0,
    100,
    15
)

# ==========================
# SIMULATION
# ==========================

if st.button("🚀 Run Simulation"):

    score = (
        rainfall * 0.3 +
        temperature * 2 +
        population * 0.4
    )

    score = max(0, round(score, 2))

    st.subheader("📊 Future Risk Assessment")

    st.metric(
        "Future Risk Score",
        f"{score}%"
    )

    progress_value = min(
        int(score),
        100
    )

    st.progress(progress_value)

    # ==========================
    # RISK LEVEL
    # ==========================

    if score < 30:
        st.success("🟢 Low Risk Scenario")

    elif score < 60:
        st.warning("🟡 Medium Risk Scenario")

    else:
        st.error("🔴 High Risk Scenario")

    st.markdown("---")

    st.subheader("🤖 AI Analysis")

    reasons = []

    if rainfall > 50:
        reasons.append(
            "Heavy rainfall can increase urban flooding, drainage overload and waterlogging."
        )

    elif rainfall < 0:
        reasons.append(
            "Reduced rainfall lowers flood risk but may create future water shortages."
        )

    if temperature > 5:
        reasons.append(
            "Higher temperatures can increase heatwave intensity and electricity demand."
        )

    elif temperature < 0:
        reasons.append(
            "Lower temperatures reduce heat stress and cooling requirements."
        )

    if population > 50:
        reasons.append(
            "Rapid population growth puts pressure on roads, housing, water and public services."
        )

    elif population < 20:
        reasons.append(
            "Controlled population growth helps maintain infrastructure efficiency."
        )

    if not reasons:
        reasons.append(
            "The selected scenario shows balanced urban conditions."
        )

    for reason in reasons:
        st.info(reason)

    st.markdown("---")

    # ==========================
    # RECOMMENDATIONS
    # ==========================

    st.subheader("✅ Risk Reduction Recommendations")

    tips = []

    if rainfall > 50:
        tips.append(
            "Upgrade drainage infrastructure and expand rainwater harvesting systems."
        )

    if temperature > 5:
        tips.append(
            "Increase urban green cover and develop smart cooling strategies."
        )

    if population > 50:
        tips.append(
            "Expand public transportation and smart urban infrastructure."
        )

    if score < 30:
        tips.append(
            "Continue current sustainable development practices."
        )

    if not tips:
        tips.append(
            "Maintain environmental monitoring and smart-city planning initiatives."
        )

    for tip in tips:
        st.success(f"✅ {tip}")

    st.markdown("---")

    # ==========================
    # NEXUS AI CONCLUSION
    # ==========================

    st.subheader("🎯 NEXUS AI Conclusion")

    st.write(
        f"""
        Based on the selected scenario, the city is projected to
        have a **Future Risk Score of {score}%**.

        The risk level is influenced by changes in rainfall,
        temperature and population growth.

        Long-term investments in climate resilience,
        environmental sustainability, smart infrastructure,
        and urban planning can significantly reduce future risks
        and improve city resilience.
        """
    )

load_chatbot()
