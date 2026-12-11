"""
NEXUS CITY AI — live city intelligence module.

Live public data:
- Open-Meteo Forecast API: current conditions, hourly and daily forecast.
- Open-Meteo Air Quality API: current AQI and particulate readings.
- Open-Meteo Geocoding API: city search.

Optional integrations:
- TomTom Traffic Flow API (requires TOMTOM_API_KEY).
- Groq chat completions API (requires GROQ_API_KEY).

Traffic is a point-level observation, not a citywide traffic map.
What-if results are qualitative scenarios, not calibrated predictions.
"""
import os
import base64
from datetime import datetime
from typing import Optional

import folium
import pandas as pd
import requests
import streamlit as st
from streamlit_folium import st_folium

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"

CITY_COORDS = {
    "Surat": (21.1702, 72.8311),
    "Ahmedabad": (23.0225, 72.5714),
    "Vadodara": (22.3072, 73.1812),
    "Rajkot": (22.3039, 70.8022),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Delhi": (28.6139, 77.2090),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Kolkata": (22.5726, 88.3639),
    "Jaipur": (26.9124, 75.7873),
    "Navsari": (20.95, 72.93),
    "Chikhli": (20.75, 73.06),
}


def _secret(name: str, default: str = "") -> str:
    """Read a secret from Streamlit Cloud or environment variables."""
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, default).strip()


@st.cache_data(ttl=86400, show_spinner=False)
def geocode_city(query: str) -> dict:
    """Resolve a city name using Open-Meteo's public geocoding API."""
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": query, "count": 1, "language": "en", "format": "json"},
        timeout=15,
    )
    response.raise_for_status()
    results = response.json().get("results") or []
    if not results:
        raise ValueError("No matching city was found. Try adding the state or country.")
    place = results[0]
    return {
        "name": place.get("name", query),
        "country": place.get("country", ""),
        "latitude": float(place["latitude"]),
        "longitude": float(place["longitude"]),
        "display_name": ", ".join(
            part for part in [place.get("name"), place.get("admin1"), place.get("country")]
            if part
        ),
    }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_weather(lat: float, lon: float) -> dict:
    """Fetch current weather, 24-hour outlook and 7-day forecast."""
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "is_day,precipitation,rain,showers,snowfall,weather_code,"
                "cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,"
                "wind_gusts_10m"
            ),
            "hourly": (
                "temperature_2m,apparent_temperature,precipitation_probability,"
                "precipitation,weather_code,wind_speed_10m"
            ),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "sunrise,sunset,uv_index_max,precipitation_sum,"
                "precipitation_probability_max,wind_speed_10m_max"
            ),
            "forecast_days": 7,
            "timezone": "auto",
        },
        timeout=20,
    )
    response.raise_for_status()
    data = response.json()
    current = data.get("current", {})
    hourly = data.get("hourly", {})
    daily = data.get("daily", {})
    return {
        "current": current,
        "hourly": hourly,
        "daily": daily,
        "timezone": data.get("timezone"),
        "observed_at": current.get("time"),
        "source": "Open-Meteo Forecast API",
    }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_air_quality(lat: float, lon: float) -> dict:
    """Fetch current AQI and particulate readings from Open-Meteo."""
    response = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "us_aqi,european_aqi,pm2_5,pm10,nitrogen_dioxide,ozone",
            "timezone": "auto",
        },
        timeout=20,
    )
    response.raise_for_status()
    current = response.json().get("current", {})
    return {
        "current": current,
        "observed_at": current.get("time"),
        "source": "Open-Meteo Air Quality API",
    }


@st.cache_data(ttl=120, show_spinner=False)
def fetch_traffic(lat: float, lon: float) -> dict:
    """Fetch TomTom traffic at one coordinate; unavailable without key/coverage."""
    key = _secret("TOMTOM_API_KEY")
    if not key:
        return {"available": False, "reason": "TomTom key is not configured."}
    try:
        response = requests.get(
            "https://api.tomtom.com/traffic/services/4/flowSegmentData/relative0/10/json",
            params={"point": f"{lat},{lon}", "key": key},
            timeout=15,
        )
        response.raise_for_status()
        flow = response.json().get("flowSegmentData", {})
        return {
            "available": True,
            "current_speed_kmh": flow.get("currentSpeed"),
            "free_flow_speed_kmh": flow.get("freeFlowSpeed"),
            "current_travel_time_sec": flow.get("currentTravelTime"),
            "free_flow_travel_time_sec": flow.get("freeFlowTravelTime"),
            "confidence": flow.get("confidence"),
            "road_closure": flow.get("roadClosure"),
            "source": "TomTom Traffic Flow API",
        }
    except Exception as exc:
        return {"available": False, "reason": f"TomTom request failed: {str(exc)[:180]}"}


def groq_generate(prompt: str, system_prompt: Optional[str] = None) -> str:
    """Generate an evidence-led response using Groq, when configured."""
    key = _secret("GROQ_API_KEY")
    if not key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured. Add it in Streamlit Cloud → "
            "Manage app → Settings → Secrets."
        )
    payload = {
        "model": _secret("GROQ_MODEL", DEFAULT_MODEL),
        "messages": [
            {
                "role": "system",
                "content": system_prompt or (
                    "You are NEXUS City Intelligence, an evidence-led urban innovation assistant. "
                    "Separate measured facts from assumptions. Never invent live data, sensor counts, "
                    "prediction accuracy, budgets, or official approvals. Clearly label hypotheses."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.35,
        "max_completion_tokens": 2400,
    }
    response = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    if response.status_code >= 400:
        raise RuntimeError(f"Groq API error {response.status_code}: {response.text[:500]}")
    return response.json()["choices"][0]["message"]["content"]


def generate_ai_image(prompt: str) -> bytes:
    """Generate an image with the OpenAI Images API and return PNG bytes."""
    key = _secret("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured. Add it in Streamlit Cloud → "
            "Manage app → Settings → Secrets."
        )

    response = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": _secret("OPENAI_IMAGE_MODEL", "gpt-image-2.6-flare"),
            "prompt": prompt,
            "size": "1024x1024",
            "n": 1,
            "output_format": "png",
        },
        timeout=180,
    )
    if response.status_code >= 400:
        detail = response.text[:700]
        raise RuntimeError(f"Image API error {response.status_code}: {detail}")

    result = response.json()
    images = result.get("data") or []
    if not images or not images[0].get("b64_json"):
        raise RuntimeError("The image API returned no image. Please try again.")
    return base64.b64decode(images[0]["b64_json"])


def _fetch_city_bundle(lat: float, lon: float):
    weather, air, traffic, errors = {}, {}, {}, []
    for label, function in (
        ("Weather", lambda: fetch_weather(lat, lon)),
        ("Air quality", lambda: fetch_air_quality(lat, lon)),
        ("Traffic", lambda: fetch_traffic(lat, lon)),
    ):
        try:
            result = function()
            if label == "Weather":
                weather = result
            elif label == "Air quality":
                air = result
            else:
                traffic = result
        except Exception as exc:
            errors.append(f"{label}: {str(exc)[:200]}")
    if not traffic:
        traffic = {"available": False, "reason": "Traffic data unavailable."}
    return weather, air, traffic, errors


def _weather_description(code):
    descriptions = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle",
        53: "Moderate drizzle", 55: "Dense drizzle", 56: "Freezing drizzle",
        57: "Dense freezing drizzle", 61: "Slight rain", 63: "Moderate rain",
        65: "Heavy rain", 66: "Freezing rain", 67: "Heavy freezing rain",
        71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
        77: "Snow grains", 80: "Rain showers", 81: "Moderate rain showers",
        82: "Violent rain showers", 85: "Snow showers", 86: "Heavy snow showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail",
    }
    return descriptions.get(code, "Condition unavailable")


def _aqi_label(value):
    if value is None:
        return "Unavailable"
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Moderate"
    if value <= 150:
        return "Unhealthy for sensitive groups"
    if value <= 200:
        return "Unhealthy"
    if value <= 300:
        return "Very unhealthy"
    return "Hazardous"


def _metric_value(value, suffix=""):
    return f"{value}{suffix}" if value is not None else "Unavailable"


def render_weather_dashboard(city, weather, air):
st.markdown("### Live Traffic Details")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Current Speed",
    f"{speed} km/h"
)

c2.metric(
    "Free Flow Speed",
    f"{free} km/h"
)

travel = traffic.get("current_travel_time_sec")

c3.metric(
    "Travel Time",
    f"{travel // 60} minutes" if travel else "Unavailable"
)

st.progress(
    max(0.0, min(1.0, speed / free)) if free else 0.0
)

st.caption(
    f"Data Confidence: {traffic.get('confidence', 0) * 100:.0f}%"
)
st.caption(
    f"Road Closure: {'Yes' if traffic.get('road_closure') else 'No'}"
)
    temp = current.get("temperature_2m")
    feels = current.get("apparent_temperature")
    code = current.get("weather_code")
    desc = _weather_description(code)
    aqi = air.get("current", {}).get("us_aqi") if air else None

    hero_left, hero_right = st.columns([1.15, 1])
    with hero_left:
        st.markdown(f'<div class="nexus-temperature">{_metric_value(temp, "°")}</div>', unsafe_allow_html=True)
        st.markdown(f"### {desc}")
        st.caption(f"Feels like {_metric_value(feels, ' °C')} · Updated: {current.get('time', 'Unavailable')}")
    with hero_right:
        st.metric("🌡️ Feels like", _metric_value(feels, " °C"))
        st.metric("🍃 US Air Quality Index", _metric_value(aqi))
        st.caption(_aqi_label(aqi))

    st.markdown("### Current conditions")
    values = [
        ("Humidity", current.get("relative_humidity_2m"), "%"),
        ("Wind", current.get("wind_speed_10m"), " km/h"),
        ("Wind direction", current.get("wind_direction_10m"), "°"),
        ("Wind gusts", current.get("wind_gusts_10m"), " km/h"),
        ("Cloud cover", current.get("cloud_cover"), "%"),
        ("Pressure", current.get("pressure_msl"), " hPa"),
        ("Precipitation", current.get("precipitation"), " mm"),
        ("Rain", current.get("rain"), " mm"),
    ]
    cols = st.columns(4)
    for index, (label, value, suffix) in enumerate(values):
        cols[index % 4].metric(label, _metric_value(value, suffix))

    if air:
        aq = air.get("current", {})
        st.markdown("### Air quality details")
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("US AQI", _metric_value(aq.get("us_aqi")))
        a2.metric("European AQI", _metric_value(aq.get("european_aqi")))
        a3.metric("PM2.5", _metric_value(aq.get("pm2_5"), " µg/m³"))
        a4.metric("PM10", _metric_value(aq.get("pm10"), " µg/m³"))
        st.caption(f"Source: {air.get('source')} · {air.get('observed_at', 'Timestamp unavailable')}")
    else:
        st.warning("Air-quality readings are currently unavailable; no substitute values are shown.")

    hourly = weather.get("hourly", {})
    times = hourly.get("time", [])
    if times:
        st.markdown("### Next 24 hours")
        count = min(24, len(times))
        frame = pd.DataFrame({
            "Time": times[:count],
            "Temperature (°C)": (hourly.get("temperature_2m") or [])[:count],
            "Feels like (°C)": (hourly.get("apparent_temperature") or [])[:count],
            "Rain chance (%)": (hourly.get("precipitation_probability") or [])[:count],
            "Rain (mm)": (hourly.get("precipitation") or [])[:count],
            "Wind (km/h)": (hourly.get("wind_speed_10m") or [])[:count],
        })
        st.dataframe(frame, use_container_width=True, hide_index=True)

    daily = weather.get("daily", {})
    days = daily.get("time", [])
    if days:
        st.markdown("### 7-day forecast")
        count = min(7, len(days))
        frame = pd.DataFrame({
            "Date": days[:count],
            "Condition code": (daily.get("weather_code") or [])[:count],
            "Max (°C)": (daily.get("temperature_2m_max") or [])[:count],
            "Min (°C)": (daily.get("temperature_2m_min") or [])[:count],
            "Rain chance (%)": (daily.get("precipitation_probability_max") or [])[:count],
            "Rain total (mm)": (daily.get("precipitation_sum") or [])[:count],
            "Max wind (km/h)": (daily.get("wind_speed_10m_max") or [])[:count],
            "UV max": (daily.get("uv_index_max") or [])[:count],
        })
        st.dataframe(frame, use_container_width=True, hide_index=True)

    st.caption(
        f"Weather source: {weather.get('source')} · "
        f"Timezone: {weather.get('timezone', 'provider default')} · "
        "Forecasts are provider model outputs, not guaranteed observations."
    )


def _render_map(city, lat, lon, traffic):
    map_object = folium.Map(location=[lat, lon], zoom_start=12, control_scale=True)
    folium.Marker(
        [lat, lon],
        tooltip=f"{city} selected reference coordinate",
        popup=f"{city}<br>Reference coordinate only; not a full city GIS model.",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(map_object)
    if traffic.get("available"):
        speed = traffic.get("current_speed_kmh")
        folium.CircleMarker(
            [lat, lon], radius=11, color="#f97316", fill=True,
            fill_opacity=0.35, tooltip=f"TomTom speed: {speed} km/h",
        ).add_to(map_object)
    st_folium(map_object, use_container_width=True, height=420, key=f"nexus_map_{city}")
    st.caption("Map pin is a selected city coordinate. It is not a verified city boundary or sensor network.")


def render_digital_twin(city, lat, lon, weather, air, traffic):
    st.subheader("🛰️ City Digital Twin AI")
    st.write(
        "A live city reference snapshot combining available weather, air-quality and traffic feeds. "
        "The current map uses one city coordinate, not a full municipal digital twin."
    )
    _render_map(city, lat, lon, traffic)
    current = weather.get("current", {})
    aq = air.get("current", {})
    c1, c2, c3 = st.columns(3)
    c1.metric("Temperature", _metric_value(current.get("temperature_2m"), " °C"))
    c2.metric("US AQI", _metric_value(aq.get("us_aqi")))
    c3.metric(
        "Traffic speed",
        _metric_value(traffic.get("current_speed_kmh"), " km/h")
        if traffic.get("available") else "Unavailable",
    )
    with st.expander("View provider data"):
        st.json({"weather": weather, "air_quality": air, "traffic": traffic})


def render_traffic_weather(city, weather, traffic):
    st.subheader("🚦 Traffic + Weather Intelligence")
    st.caption(f"Selected location: {city}")
    current = weather.get("current", {})
    c1, c2, c3 = st.columns(3)
    c1.metric("Rain now", _metric_value(current.get("rain"), " mm"))
    c2.metric("Wind", _metric_value(current.get("wind_speed_10m"), " km/h"))
    c3.metric(
        "Traffic speed",
        _metric_value(traffic.get("current_speed_kmh"), " km/h")
        if traffic.get("available") else "Unavailable",
    )
    if traffic.get("available"):
        speed = traffic.get("current_speed_kmh")
        free = traffic.get("free_flow_speed_kmh")
        if isinstance(speed, (int, float)) and isinstance(free, (int, float)) and free > 0:
            ratio = max(0.0, min(1.0, speed / free))
            st.progress(ratio)
            st.caption(
                f"Observed speed is {ratio:.0%} of free-flow speed at the queried point. "
                "This is not a citywide congestion score."
            )
        st.json(traffic)
    else:
        st.warning(traffic.get("reason", "Traffic data is unavailable."))

    hourly = weather.get("hourly", {})
    times = hourly.get("time", [])
    if times:
        st.markdown("### Weather outlook — next 24 hours")
        count = min(24, len(times))
        frame = pd.DataFrame({
            "Time": times[:count],
            "Rain probability (%)": (hourly.get("precipitation_probability") or [])[:count],
            "Precipitation (mm)": (hourly.get("precipitation") or [])[:count],
            "Wind (km/h)": (hourly.get("wind_speed_10m") or [])[:count],
        })
        st.dataframe(frame, use_container_width=True, hide_index=True)


def _city_context(city, weather, air, traffic, extra=""):
    return {
        "city": city,
        "retrieved_at": datetime.now().astimezone().isoformat(timespec="minutes"),
        "weather_provider_data": weather or "Unavailable",
        "air_quality_provider_data": air or "Unavailable",
        "traffic_provider_data": traffic or "Unavailable",
        "user_context": extra or "No additional city-specific context supplied.",
    }


def render_what_if(city, weather, traffic):
    st.subheader("🔮 What-If City Simulator")
    st.info(
        "Explore hypothetical changes. Outputs are qualitative scenario analysis, "
        "not calibrated real-world forecasts."
    )
    a, b, c = st.columns(3)
    rain_change = a.slider("Rainfall scenario change (%)", -50, 200, 30, 5, key="nexus_wi_rain")
    traffic_change = b.slider("Traffic demand change (%)", -50, 150, 20, 5, key="nexus_wi_traffic")
    temperature_change = c.slider("Temperature change (°C)", -10, 15, 2, 1, key="nexus_wi_temp")
    current = weather.get("current", {})
    baseline_speed = traffic.get("current_speed_kmh") if traffic.get("available") else None
    st.markdown("#### Scenario assumptions")
    st.caption(f"Selected city: {city} · Values below are observations or user-selected assumptions.")

    observed_cols = st.columns(3)
    observed_cols[0].metric("Observed rain", _metric_value(current.get("rain"), " mm"))
    observed_cols[1].metric("Observed temperature", _metric_value(current.get("temperature_2m"), " °C"))
    observed_cols[2].metric(
        "Traffic speed",
        _metric_value(baseline_speed, " km/h"),
    )

    scenario_cols = st.columns(3)
    scenario_cols[0].metric("Rainfall change", f"{rain_change:+d}%")
    scenario_cols[1].metric("Traffic demand change", f"{traffic_change:+d}%")
    scenario_cols[2].metric("Temperature change", f"{temperature_change:+d} °C")
    prompt = (
        f"City: {city}. Current provider weather: {weather}. Current traffic snapshot: {traffic}. "
        f"Hypothetical scenario: rainfall {rain_change}%, traffic demand {traffic_change}%, "
        f"temperature {temperature_change}°C. Explain possible impact pathways, uncertainties, "
        "additional data needed, and low-risk response options. Do not invent numerical forecasts."
    )
    if st.button("Analyse scenario with NEXUS AI", type="primary", key="nexus_run_whatif"):
        with st.spinner("Analysing scenario..."):
            try:
                st.markdown(groq_generate(
                    prompt,
                    "You are an evidence-led urban scenario analyst. Distinguish observations, "
                    "assumptions and hypotheses. Do not claim official alerts or calibrated predictions.",
                ))
            except Exception as exc:
                st.error(str(exc))


def render_solution_studio(city, weather, air, traffic):
    st.subheader("💡 AI Innovation Studio")
    st.write(
        "Generate a city-problem proposal and implementation blueprint grounded in the available "
        "provider data. Any inferred issue must be labelled as a hypothesis."
    )

    st.markdown("### 🎨 AI Image Generator")
    st.caption("Create a visual concept for your city project. This uses the OpenAI Images API.")
    image_prompt = st.text_area(
        "Describe the image you want",
        placeholder="Example: A futuristic, sustainable smart city in Surat at night, blue neon transit routes, green buildings, realistic architectural visualization, no text.",
        height=100,
        key="nexus_image_prompt",
    )
    if st.button("Generate image", type="primary", key="nexus_generate_image"):
        if not image_prompt.strip():
            st.warning("Please enter an image description first.")
        else:
            with st.spinner("Generating your image... This may take a minute."):
                try:
                    image_bytes = generate_ai_image(image_prompt.strip())
                    st.session_state["nexus_generated_image"] = image_bytes
                    st.success("Image generated successfully.")
                except Exception as exc:
                    st.error(str(exc))

    generated_image = st.session_state.get("nexus_generated_image")
    if generated_image:
        st.image(generated_image, caption="AI-generated project concept", use_container_width=True)
        st.download_button(
            "Download generated image",
            data=generated_image,
            file_name="nexus_city_ai_generated.png",
            mime="image/png",
            key="nexus_download_generated_image",
        )

    st.markdown("---")
    issue = st.text_area(
        "Describe the city problem (optional)",
        placeholder="Example: recurring congestion near a junction during rainy weather...",
        height=100,
        key="nexus_problem_input",
    )
    priority = st.selectbox(
        "Primary goal",
        [
            "Reduce congestion", "Improve flood preparedness", "Improve air quality",
            "Reduce urban heat", "Improve public transport",
            "Improve emergency accessibility", "Improve energy/water efficiency",
            "Inclusive public-space planning",
        ],
    )
    constraints = st.text_area(
        "Known constraints (optional)",
        placeholder="Example: limited budget, existing roads cannot be widened...",
        height=75,
        key="nexus_constraints",
    )
    if st.button("Generate city solutions", type="primary", key="nexus_ideas"):
        context = _city_context(city, weather, air, traffic, issue)
        prompt = f"""
Create a grounded innovation proposal for this city context:
{context}
Priority: {priority}
User-provided problem: {issue or 'No problem supplied. Only infer hypotheses from provider data.'}
Constraints: {constraints or 'Not supplied.'}

Return:
1. Evidence snapshot and missing data.
2. Confirmed problem vs hypothesis.
3. Root-cause tree and how to verify each cause.
4. Five differentiated solution ideas with mechanism, novelty angle, data needs and risks.
5. Recommended pilot and rationale.
6. Architecture: data -> processing -> AI/model -> interface -> human review -> feedback.
7. Prototype, pilot, evaluation and scale-up roadmap.
8. Required APIs, datasets, people and permissions.
9. Measurable impact KPIs and baseline method.
10. Privacy, fairness, accessibility, safety and API-failure fallback.
11. A 90-second project-judge demonstration script.

Do not claim world-first novelty, invent budgets, accuracy, city statistics or official approvals.
Clearly distinguish measured provider values from assumptions.
"""
        with st.spinner("Generating evidence-led solution ideas..."):
            try:
                st.session_state["nexus_idea_result"] = groq_generate(prompt)
                st.session_state["nexus_idea_context"] = context
            except Exception as exc:
                st.error(str(exc))

    if st.session_state.get("nexus_idea_result"):
        st.markdown("---")
        st.markdown(st.session_state["nexus_idea_result"])
        st.download_button(
            "Download solution blueprint (.md)",
            data=st.session_state["nexus_idea_result"],
            file_name=f"NEXUS_{city.replace(' ', '_')}_solution_blueprint.md",
            mime="text/markdown",
        )
        selected_idea = st.text_area(
            "Select an idea to expand into an implementation plan",
            height=90,
            key="nexus_selected_idea",
        )
        if st.button("Build implementation plan", key="nexus_blueprint"):
            prompt = f"""
For NEXUS CITY AI in {city}, turn this selected idea into a practical prototype plan:
{selected_idea}
Available live context: {st.session_state.get('nexus_idea_context', {})}
Provide user journey, modules, data schema, API needs, Python/Streamlit file structure,
validation tests, failure handling, privacy, pilot protocol and evaluation metrics.
Separate what can be built now from what requires city datasets, sensors or permissions.
Do not pretend to deploy actions into real city infrastructure.
"""
            with st.spinner("Building implementation plan..."):
                try:
                    st.markdown(groq_generate(prompt))
                except Exception as exc:
                    st.error(str(exc))


def render_innovation_center(active_page, selected_city, selected_coords):
    """Render the selected page while sharing one city and one sidebar."""
    city = selected_city
    lat, lon = selected_coords

    with st.spinner(f"Retrieving live provider data for {city}..."):
        weather, air, traffic, errors = _fetch_city_bundle(lat, lon)

    checked_at = datetime.now().astimezone().strftime("%d %b %Y, %I:%M %p %Z")
    st.caption(f"📍 {city} · Coordinates: {lat:.4f}, {lon:.4f} · Checked: {checked_at}")

    status = st.columns(3)
    status[0].metric("Weather API", "Live" if weather else "Unavailable")
    status[1].metric("Air quality API", "Live" if air else "Unavailable")
    status[2].metric(
        "Traffic API",
        "Live" if traffic.get("available") else "Unavailable",
    )

    if errors:
        with st.expander("Live data source warnings", expanded=True):
            for error in errors:
                st.warning(error)

    if active_page == "🌤️ Live Weather Dashboard":
        render_weather_dashboard(city, weather, air)
    elif active_page == "🛰️ City Digital Twin AI":
        render_digital_twin(city, lat, lon, weather, air, traffic)
    elif active_page == "🚦 Traffic + Weather Intelligence":
        render_traffic_weather(city, weather, traffic)
    elif active_page == "🔮 What-If City Simulator":
        render_what_if(city, weather, traffic)
    elif active_page == "💡 AI Innovation Studio":
        render_solution_studio(city, weather, air, traffic)
    else:
        st.error("Unknown page. Please choose a page from the sidebar.")

    st.markdown("---")
    st.caption(
        "Data integrity: only returned provider values are displayed. "
        "A missing reading remains unavailable. AI analysis is advisory and "
        "scenario exploration is not an official city alert."
    )
