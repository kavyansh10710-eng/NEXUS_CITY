"""
NEXUS CITY AI - Innovation Intelligence Center
Add-on module: Digital Twin snapshot, Traffic + Weather Intelligence,
What-if Scenario Simulator, and Groq-powered Solution Blueprint.
All live values are labelled with source and timestamp. Scenario outputs are
illustrative unless calibrated with city-specific historical data.
"""
import os
from datetime import datetime
from typing import Optional

import requests
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"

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
}

def _secret(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, default).strip()

@st.cache_data(ttl=300, show_spinner=False)
def fetch_weather(lat: float, lon: float) -> dict:
    """Live weather from Open-Meteo; no API key required."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,rain,wind_speed_10m,weather_code",
        "hourly": "precipitation_probability,precipitation",
        "forecast_days": 1, "timezone": "auto"
    }
    r = requests.get(url, params=params, timeout=12)
    r.raise_for_status()
    data = r.json()
    current = data.get("current", {})
    hourly = data.get("hourly", {})
    return {
        "temperature_c": current.get("temperature_2m"),
        "humidity_pct": current.get("relative_humidity_2m"),
        "precipitation_mm": current.get("precipitation"),
        "rain_mm": current.get("rain"),
        "wind_kmh": current.get("wind_speed_10m"),
        "weather_code": current.get("weather_code"),
        "hourly_rain_probability": (hourly.get("precipitation_probability") or [])[:6],
        "hourly_precipitation_mm": (hourly.get("precipitation") or [])[:6],
        "observed_at": current.get("time"),
        "source": "Open-Meteo"
    }

@st.cache_data(ttl=300, show_spinner=False)
def fetch_air_quality(lat: float, lon: float) -> dict:
    """Current air quality from Open-Meteo Air Quality API."""
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat, "longitude": lon,
        "current": "pm2_5,pm10,us_aqi",
        "timezone": "auto"
    }
    r = requests.get(url, params=params, timeout=12)
    r.raise_for_status()
    current = r.json().get("current", {})
    return {
        "pm2_5": current.get("pm2_5"),
        "pm10": current.get("pm10"),
        "us_aqi": current.get("us_aqi"),
        "observed_at": current.get("time"),
        "source": "Open-Meteo Air Quality"
    }

@st.cache_data(ttl=120, show_spinner=False)
def fetch_traffic(lat: float, lon: float) -> dict:
    """TomTom live flow snapshot. Returns unavailable if key/coverage is absent."""
    key = _secret("TOMTOM_API_KEY")
    if not key:
        return {"available": False, "reason": "TOMTOM_API_KEY not configured"}
    url = "https://api.tomtom.com/traffic/services/4/flowSegmentData/relative0/10/json"
    try:
        r = requests.get(url, params={"point": f"{lat},{lon}", "key": key}, timeout=12)
        r.raise_for_status()
        flow = r.json().get("flowSegmentData", {})
        return {
            "available": True,
            "current_speed_kmh": flow.get("currentSpeed"),
            "free_flow_speed_kmh": flow.get("freeFlowSpeed"),
            "current_travel_time_sec": flow.get("currentTravelTime"),
            "free_flow_travel_time_sec": flow.get("freeFlowTravelTime"),
            "confidence": flow.get("confidence"),
            "road_closure": flow.get("roadClosure"),
            "source": "TomTom Traffic Flow"
        }
    except Exception as exc:
        return {"available": False, "reason": f"Traffic API unavailable: {str(exc)[:180]}"}

def groq_generate(prompt: str, system_prompt: Optional[str] = None) -> str:
    key = _secret("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY missing. Add it in Streamlit Cloud → Settings → Secrets.")
    model = _secret("GROQ_MODEL", DEFAULT_MODEL)
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt or (
                "You are NEXUS City Intelligence, an evidence-led urban innovation assistant. "
                "Separate measured facts from assumptions. Never invent live data, sensor counts, "
                "prediction accuracy, budgets, or official approvals. Give practical, safe, "
                "inclusive and environmentally responsible suggestions. Clearly label hypotheses."
            )},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.35,
        "max_completion_tokens": 2400
    }
    r = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json=payload, timeout=60
    )
    if r.status_code >= 400:
        detail = r.text[:700]
        raise RuntimeError(f"Groq API error {r.status_code}: {detail}")
    result = r.json()
    return result["choices"][0]["message"]["content"]

def _get_city_data(city: str):
    lat, lon = CITY_COORDS[city]
    weather, air, traffic, errors = {}, {}, {}, []
    for label, fn in [
        ("weather", lambda: fetch_weather(lat, lon)),
        ("air quality", lambda: fetch_air_quality(lat, lon)),
        ("traffic", lambda: fetch_traffic(lat, lon)),
    ]:
        try:
            value = fn()
            if label == "weather": weather = value
            elif label == "air quality": air = value
            else: traffic = value
        except Exception as exc:
            errors.append(f"{label}: {str(exc)[:180]}")
    return lat, lon, weather, air, traffic, errors

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_osm_city_boundary(city: str) -> dict:
    """Fetch a named city's available administrative boundary from OSM/Nominatim."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "city": city,
        "state": "Gujarat" if city in ("Surat", "Ahmedabad", "Vadodara", "Rajkot", "Navsari") else "",
        "country": "India",
        "format": "jsonv2",
        "polygon_geojson": 1,
        "limit": 1,
        "addressdetails": 1,
    }
    response = requests.get(
        url,
        params=params,
        headers={"User-Agent": "NEXUS-CITY-AI/1.0 (educational city mapping project)"},
        timeout=20,
    )
    response.raise_for_status()
    results = response.json()
    if not results:
        raise ValueError(f"No OpenStreetMap boundary result found for {city}.")
    item = results[0]
    geometry = item.get("geojson")
    if not geometry or geometry.get("type") not in ("Polygon", "MultiPolygon"):
        raise ValueError("OpenStreetMap returned a place result but no polygon boundary.")
    return {
        "geojson": geometry,
        "display_name": item.get("display_name", city),
        "bbox": [float(v) for v in item.get("boundingbox", [])],
        "osm_type": item.get("osm_type"),
        "osm_id": item.get("osm_id"),
        "source": "OpenStreetMap Nominatim",
    }


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_osm_city_features(south: float, north: float, west: float, east: float) -> dict:
    """Fetch mapped major roads and waterways within the city's OSM bounding box."""
    query = f"""[out:json][timeout:35];
(
  way[highway~\"^(motorway|trunk|primary|secondary|tertiary)$\"]({south},{west},{north},{east});
  way[waterway~\"^(river|canal|stream)$\"]({south},{west},{north},{east});
);
out geom;"""
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    last_error = None
    for endpoint in endpoints:
        try:
            response = requests.post(endpoint, data={"data": query}, timeout=50,
                                     headers={"User-Agent": "NEXUS-CITY-AI/1.0"})
            response.raise_for_status()
            payload = response.json()
            roads, waterways = [], []
            for element in payload.get("elements", []):
                points = element.get("geometry", [])
                if len(points) < 2:
                    continue
                coordinates = [[point["lon"], point["lat"]] for point in points]
                tags = element.get("tags", {})
                feature = {
                    "type": "Feature",
                    "properties": {
                        "name": tags.get("name", "Unnamed feature"),
                        "kind": tags.get("highway", tags.get("waterway", "mapped feature")),
                        "osm_id": element.get("id"),
                    },
                    "geometry": {"type": "LineString", "coordinates": coordinates},
                }
                if tags.get("highway"):
                    roads.append(feature)
                elif tags.get("waterway"):
                    waterways.append(feature)
            return {"roads": roads, "waterways": waterways,
                    "source": "OpenStreetMap contributors", "endpoint": endpoint}
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"OpenStreetMap road/waterway data unavailable: {str(last_error)[:220]}")


def _render_map(city: str, lat: float, lon: float, weather: dict, air: dict, traffic: dict):
    """Render real OSM city boundary/feature layers with honest fallbacks."""
    m = folium.Map(
        location=[lat, lon], zoom_start=11, control_scale=True,
        tiles=None, prefer_canvas=True,
    )
    folium.TileLayer(
        "CartoDB dark_matter", name="Dark premium basemap", control=True,
        show=True, attr="© OpenStreetMap contributors © CARTO",
    ).add_to(m)
    folium.TileLayer(
        "OpenStreetMap", name="Street map", control=True, show=False,
    ).add_to(m)

    boundary_ok = False
    roads_count = waterways_count = 0
    data_errors = []
    try:
        boundary = fetch_osm_city_boundary(city)
        folium.GeoJson(
            boundary["geojson"],
            name=f"{city} administrative boundary",
            style_function=lambda _feature: {
                "color": "#35C8FF", "weight": 3, "fillColor": "#168BCE",
                "fillOpacity": 0.10, "opacity": 0.95,
            },
            tooltip=folium.Tooltip(f"{city} · OpenStreetMap boundary"),
        ).add_to(m)
        boundary_ok = True
        # Use the returned boundary bbox (Nominatim order: south, north, west, east).
        if len(boundary.get("bbox", [])) == 4:
            south, north, west, east = boundary["bbox"]
        else:
            south, west = lat - 0.12, lon - 0.12
            north, east = lat + 0.12, lon + 0.12
        # Guard against unusually large administrative areas and huge Overpass requests.
        if (north - south) > 0.8 or (east - west) > 0.8:
            south, north = max(south, lat - 0.18), min(north, lat + 0.18)
            west, east = max(west, lon - 0.18), min(east, lon + 0.18)
        features = fetch_osm_city_features(south, north, west, east)
        if features["roads"]:
            roads_count = len(features["roads"])
            folium.GeoJson(
                {"type": "FeatureCollection", "features": features["roads"]},
                name="Major road network",
                style_function=lambda _feature: {"color": "#FFB454", "weight": 2.2, "opacity": 0.85},
                tooltip=folium.GeoJsonTooltip(fields=["name", "kind"], aliases=["Road", "Class"]),
            ).add_to(m)
        if features["waterways"]:
            waterways_count = len(features["waterways"])
            folium.GeoJson(
                {"type": "FeatureCollection", "features": features["waterways"]},
                name="Mapped rivers and waterways",
                style_function=lambda _feature: {"color": "#32BFFF", "weight": 3, "opacity": 0.9},
                tooltip=folium.GeoJsonTooltip(fields=["name", "kind"], aliases=["Waterway", "Type"]),
            ).add_to(m)
    except Exception as exc:
        data_errors.append(str(exc))

    folium.Marker(
        [lat, lon],
        tooltip=f"{city} city reference coordinate",
        popup=(f"<b>{city}</b><br>Reference coordinate: {lat:.5f}, {lon:.5f}<br>"
               "Weather and air-quality values are API grid-point estimates, not readings from a physical sensor."),
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(m)

    if traffic.get("available"):
        folium.CircleMarker(
            [lat, lon], radius=9, color="#FF6B35", fill=True,
            fill_color="#FF6B35", fill_opacity=0.65,
            tooltip=(f"TomTom traffic query point · current speed: "
                     f"{traffic.get('current_speed_kmh')} km/h"),
        ).add_to(m)

    folium.LayerControl(collapsed=False, position="topright").add_to(m)
    if boundary_ok:
        m.fit_bounds(m.get_bounds())
    else:
        m.location = [lat, lon]
        m.zoom_start = 11

    st_folium(m, use_container_width=True, height=540, key=f"nexus_twin_{city}")

    status_cols = st.columns(3)
    status_cols[0].metric("City boundary", "Loaded" if boundary_ok else "Unavailable")
    status_cols[1].metric("Major road features", f"{roads_count:,}")
    status_cols[2].metric("Waterway features", f"{waterways_count:,}")
    st.caption(
        "Map layers: OpenStreetMap administrative boundary, mapped major roads and waterways. "
        "Basemap © OpenStreetMap contributors / CARTO. Feature coverage and completeness vary."
    )
    if data_errors:
        with st.expander("Map data limitations / source errors", expanded=not boundary_ok):
            for error in data_errors:
                st.warning(error)
    if not boundary_ok:
        st.info("Showing the city reference coordinate only because the city boundary service did not return usable geometry. Try Refresh live data later.")

def _city_context(city, weather, air, traffic, extra=""):
    return {
        "city": city,
        "data_timestamp": datetime.now().astimezone().isoformat(timespec="minutes"),
        "weather": weather or "Unavailable",
        "air_quality": air or "Unavailable",
        "traffic": traffic or "Unavailable",
        "user_context": extra or "No additional city-specific context supplied."
    }

def render_digital_twin(city, lat, lon, weather, air, traffic):
    st.subheader("🛰️ City Digital Twin")
    st.write("Interactive city map using available OpenStreetMap boundary, major-road and waterway data, alongside live weather and air-quality API context. Layer coverage depends on mapped source data.")
    _render_map(city, lat, lon, weather, air, traffic)
    c1, c2, c3 = st.columns(3)
    c1.metric("Temperature", f"{weather.get('temperature_c')} °C" if weather.get("temperature_c") is not None else "Unavailable")
    c2.metric("US AQI", str(air.get("us_aqi", "Unavailable")))
    c3.metric("Traffic speed", f"{traffic.get('current_speed_kmh')} km/h" if traffic.get("available") else "Unavailable")
    with st.expander("View raw source data"):
        st.json({"weather": weather, "air_quality": air, "traffic": traffic})

def render_traffic_weather(city, weather, traffic):
    st.subheader("🚦 Smart Traffic + Weather Intelligence")
    st.write("Combines current weather observations/forecast with a TomTom traffic-flow point when the API key and local coverage are available.")
    c1, c2, c3 = st.columns(3)
    rain = weather.get("rain_mm")
    c1.metric("Current rain", f"{rain} mm" if rain is not None else "Unavailable")
    c2.metric("Wind", f"{weather.get('wind_kmh')} km/h" if weather.get("wind_kmh") is not None else "Unavailable")
    c3.metric("Traffic speed", f"{traffic.get('current_speed_kmh')} km/h" if traffic.get("available") else "Unavailable")
    if traffic.get("available"):
        speed, free = traffic.get("current_speed_kmh"), traffic.get("free_flow_speed_kmh")
        if isinstance(speed, (int, float)) and isinstance(free, (int, float)) and free > 0:
            ratio = speed / free
            st.progress(max(0.0, min(1.0, ratio)))
            st.caption(f"Observed speed is {ratio:.0%} of TomTom free-flow speed at the queried point. This is a point-level indicator, not a citywide congestion score.")
        st.json(traffic)
    else:
        st.warning(traffic.get("reason", "Traffic data unavailable."))
    st.markdown("**Weather outlook (next available forecast hours)**")
    probs = weather.get("hourly_rain_probability") or []
    amounts = weather.get("hourly_precipitation_mm") or []
    if probs:
        df = pd.DataFrame({"Forecast hour index": range(1, len(probs)+1),
                           "Rain probability (%)": probs,
                           "Precipitation (mm)": amounts[:len(probs)]})
        st.dataframe(df, use_container_width=True, hide_index=True)
    st.caption("Do not interpret weather as the cause of traffic unless historical observations support that relationship.")

def render_what_if(city, weather, traffic):
    st.subheader("🔮 What-If City Simulator")
    st.info("This is a scenario exploration tool. The index below is a transparent user-input scenario indicator, not a calibrated real-world forecast.")
    a, b, c = st.columns(3)
    rain_change = a.slider("Rainfall scenario change (%)", -50, 200, 30, 5, key="nexus_wi_rain")
    traffic_change = b.slider("Traffic demand change (%)", -50, 150, 20, 5, key="nexus_wi_traffic")
    temperature_change = c.slider("Temperature change (°C)", -10, 15, 2, 1, key="nexus_wi_temp")
    baseline_speed = traffic.get("current_speed_kmh") if traffic.get("available") else None
    st.markdown("#### Scenario assumptions")
    st.write({
        "Selected city": city,
        "Current observed rain (mm)": weather.get("rain_mm", "Unavailable"),
        "Current traffic speed (km/h)": baseline_speed if baseline_speed is not None else "Unavailable",
        "Scenario rainfall change (%)": rain_change,
        "Scenario traffic demand change (%)": traffic_change,
        "Scenario temperature change (°C)": temperature_change
    })
    scenario = (
        f"City: {city}. Current weather: {weather}. Current traffic snapshot: {traffic}. "
        f"User scenario: rainfall changes by {rain_change}%, traffic demand changes by "
        f"{traffic_change}%, temperature changes by {temperature_change}°C. "
        "Explain plausible consequences, dependencies, uncertainty, data needed to validate, "
        "and low-risk response options. Do not claim a numerical prediction."
    )
    if st.button("Analyse this scenario with NEXUS AI", type="primary", key="nexus_run_whatif"):
        with st.spinner("Groq AI is analysing the scenario..."):
            try:
                answer = groq_generate(
                    scenario,
                    "You are NEXUS What-If City Simulator. Provide: 1) scenario summary, "
                    "2) likely impact pathways, 3) which areas/data would need checking, "
                    "4) practical response options, 5) uncertainty and what is not known. "
                    "Do not fabricate quantitative predictions or claim this is an official alert."
                )
                st.markdown(answer)
            except Exception as exc:
                st.error(str(exc))

def render_solution_studio(city, weather, air, traffic):
    st.subheader("💡 AI Innovation & Solution Blueprint Studio")
    st.write("This is the innovation layer: NEXUS identifies a city challenge, proposes original solution directions, and turns a selected direction into an implementation blueprint.")
    issue = st.text_area(
        "Describe the city problem (or leave blank to analyse the available live data)",
        placeholder="Example: recurring peak-hour congestion near a busy junction during rainy weather...",
        height=110,
        key="nexus_problem_input"
    )
    priority = st.selectbox("Primary goal", [
        "Reduce congestion", "Improve flood preparedness", "Improve air quality",
        "Reduce urban heat", "Improve public transport", "Improve emergency accessibility",
        "Improve energy/water efficiency", "Inclusive public-space planning"
    ])
    constraints = st.text_area(
        "Known constraints (optional)",
        placeholder="Example: limited budget, existing roads cannot be widened, schools nearby...",
        height=75,
        key="nexus_constraints"
    )
    if st.button("Generate innovative city solutions", type="primary", key="nexus_ideas"):
        context = _city_context(city, weather, air, traffic, issue)
        prompt = f"""
Create a grounded innovation proposal for this city context:
{context}
Priority: {priority}
User-provided problem: {issue or 'Infer possible challenges only from supplied live data; clearly mark them as hypotheses.'}
Constraints: {constraints or 'Not supplied.'}

Return these sections:
1. Evidence snapshot: facts actually present in the supplied data; explicitly list missing data.
2. Problem statement: distinguish confirmed issue from hypothesis.
3. Root-cause tree: likely causes and how each would be verified.
4. Five differentiated innovation ideas. For each: novelty angle, mechanism, data needed, feasibility, possible downside.
5. Recommend one pilot idea and explain why.
6. Complete solution architecture: data inputs -> processing -> AI/model -> user interface -> human review -> feedback loop.
7. Implementation roadmap: prototype, pilot, evaluation, scale-up.
8. Resources: software, APIs/sensors/data, people/roles; do not invent vendor commitments.
9. Impact metrics: measurable KPIs and how to measure baseline vs after.
10. Risks, privacy, fairness, accessibility, safety and fallback if APIs fail.
11. A 90-second judge demonstration script.
Do not claim world-first novelty. Explain what literature/competitor research would be needed to substantiate novelty. Do not invent budgets, accuracy, city statistics, or official endorsements.
"""
        with st.spinner("Groq AI is designing city-specific solution ideas..."):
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
            mime="text/markdown"
        )
        st.markdown("#### Turn an idea into an implementation plan")
        selected_idea = st.text_area(
            "Paste the idea you want to develop",
            placeholder="Paste one of the ideas from the proposal...",
            height=90,
            key="nexus_selected_idea"
        )
        if st.button("Build detailed implementation plan", key="nexus_blueprint"):
            prompt = f"""
For NEXUS CITY AI in {city}, turn this selected idea into an implementable software prototype plan:
{selected_idea}
Available live context: {st.session_state.get('nexus_idea_context', {})}
Provide: exact user journey; module boundaries; data schema; API/data source requirements;
Python/Streamlit file structure; functions and inputs/outputs; validation tests; failure handling;
privacy/security; pilot protocol; evaluation metrics; and a realistic staged build plan.
Separate features that can be built now from those needing external city data, sensors, permissions,
or field partnerships. Do not pretend to deploy actions into real city infrastructure.
"""
            with st.spinner("Building the detailed implementation blueprint..."):
                try:
                    st.markdown(groq_generate(prompt))
                except Exception as exc:
                    st.error(str(exc))


def render_innovation_center(active_page: str):
    """Render one selected feature as its own standalone dashboard page."""
    page_titles = {
        "🛰️ City Digital Twin AI": "🛰️ City Digital Twin AI",
        "🚦 Traffic + Weather Intelligence": "🚦 Traffic + Weather Intelligence",
        "🔮 What-If City Simulator": "🔮 What-If City Simulator",
        "💡 AI Innovation Studio": "💡 AI Innovation Studio",
    }

    st.title(page_titles.get(active_page, "NEXUS CITY INTELLIGENCE AI"))
    st.caption("Independent feature dashboard · Shared city data sources")

    city = st.selectbox(
        "Select city",
        list(CITY_COORDS.keys()),
        index=0,
        key=f"nexus_city_{active_page}",
    )
    lat, lon = CITY_COORDS[city]

    refresh_col, status_col = st.columns([1, 3])
    with refresh_col:
        if st.button("↻ Refresh live data", key=f"nexus_refresh_{active_page}", type="primary"):
            st.cache_data.clear()
            st.rerun()

    with st.spinner(f"Fetching available live data for {city}..."):
        lat, lon, weather, air, traffic, errors = _get_city_data(city)

    checked_at = datetime.now().astimezone().strftime("%d %b %Y, %I:%M %p %Z")
    with status_col:
        st.caption(f"Reference coordinates: {lat:.4f}, {lon:.4f} · Checked: {checked_at}")

    source_cols = st.columns(3)
    source_cols[0].metric(
        "Weather source", "Live" if weather else "Unavailable",
        help="Open-Meteo current conditions and forecast; cached for up to 5 minutes.",
    )
    source_cols[1].metric(
        "Air quality source", "Live" if air else "Unavailable",
        help="Open-Meteo Air Quality API; cached for up to 5 minutes.",
    )
    source_cols[2].metric(
        "Traffic source", "Live" if traffic.get("available") else "Unavailable",
        help="TomTom Traffic Flow point data; requires TOMTOM_API_KEY and local coverage.",
    )

    if errors:
        with st.expander("Data source warnings", expanded=True):
            for error in errors:
                st.warning(error)

    if not _secret("GROQ_API_KEY") and active_page in (
        "🔮 What-If City Simulator", "💡 AI Innovation Studio"
    ):
        st.warning(
            "Groq AI is not configured. Add GROQ_API_KEY in Streamlit Cloud → "
            "App settings → Secrets to enable AI analysis and solution generation."
        )

    st.markdown("---")

    if active_page == "🛰️ City Digital Twin AI":
        render_digital_twin(city, lat, lon, weather, air, traffic)
    elif active_page == "🚦 Traffic + Weather Intelligence":
        render_traffic_weather(city, weather, traffic)
    elif active_page == "🔮 What-If City Simulator":
        render_what_if(city, weather, traffic)
    elif active_page == "💡 AI Innovation Studio":
        render_solution_studio(city, weather, air, traffic)
    else:
        st.error("Unknown feature selected. Please choose a feature from the sidebar.")

    st.markdown("---")
    st.caption(
        "Data note: live API data is displayed only when the source returns it. "
        "AI-generated content is advisory, not an official city alert. "
        "Scenario analysis is exploratory unless validated against city-specific historical data."
    )
