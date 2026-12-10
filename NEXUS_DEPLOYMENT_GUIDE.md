# NEXUS CITY AI — Innovation Modules Integration

## What's included
- `nexus_innovation_center.py`: four new modules:
  1. City Digital Twin AI (map-based live city reference snapshot)
  2. Traffic + Weather Intelligence (Open-Meteo weather + optional TomTom traffic-flow point)
  3. What-If City Simulator (scenario inputs + Groq explanation; not a calibrated forecast)
  4. AI Innovation & Solution Studio (Groq generates city-specific ideas and implementation blueprints)
- `app.py`: your supplied home page retained, with a sidebar radio navigation for the four new modules.
- `assets/`: package files copied from your supplied root `theme.py`, `cities.py`, and `style.css`, because your app imports `assets.theme`, `assets.cities`, and `assets/style.css`.
- Existing project files are included unchanged except `app.py` and the added compatibility `assets/` package.

## 1. Upload to GitHub
1. Download and extract this ZIP.
2. Upload the updated `app.py`, `nexus_innovation_center.py`, and `assets/` folder to the same GitHub repository as your Streamlit app.
3. Keep your existing modules and other assets. Do not delete your existing `pages/` folder if your actual repository has one.
4. Confirm that `assets/theme.py`, `assets/cities.py`, and `assets/style.css` exist in the repository. If your repository already has newer versions of these files, keep your newer versions rather than overwriting them with the copies in this ZIP.

## 2. Add Streamlit Cloud Secrets
Open Streamlit Community Cloud → your app → Settings → Secrets and add:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
GROQ_MODEL = "openai/gpt-oss-120b"
TOMTOM_API_KEY = "YOUR_TOMTOM_API_KEY"
OPENWEATHER_API_KEY = "YOUR_EXISTING_OPENWEATHER_KEY"
```

- `GROQ_API_KEY` is required for the AI Solution Studio and AI scenario analysis.
- `GROQ_MODEL` is optional; the included default is `openai/gpt-oss-120b`. Groq's current model availability can change; if your account does not support it, set this to a model currently enabled for your Groq account.
- `TOMTOM_API_KEY` enables the traffic-flow lookup. Without it, weather and the AI solution studio still work, while the traffic section reports that live traffic is unavailable.
- Open-Meteo weather and air-quality endpoints do not need an API key.
- Never put real keys in Python files, GitHub commits, screenshots, or public messages.

## 3. Requirements
The supplied `requirements.txt` already includes `requests`, `pandas`, `folium`, and `streamlit-folium`, which the new module uses. No Groq SDK is required because the module calls Groq's official OpenAI-compatible HTTPS Chat Completions endpoint using `requests`.

## 4. How to test
1. Open the Streamlit app and select **City Digital Twin AI** in the sidebar.
2. Select a city and check whether current weather and AQI are returned.
3. Select **Traffic + Weather Intelligence**. Traffic will show live speed only when the TomTom key is valid and a supported road-flow segment is returned at the city's reference coordinate.
4. Select **What-If City Simulator**, adjust the scenario controls, and click **Analyse this scenario with NEXUS AI**.
5. Select **AI Innovation & Solution Studio**, describe a real city problem, and click **Generate innovative city solutions**. The result includes evidence, root-cause hypotheses, ideas, architecture, roadmap, resources, KPIs, risks and a demo script.

## Important accuracy and scope notes
- The map currently plots a city reference coordinate. It is **not** a complete GIS-grade 3D city digital twin. To make it city-wide, add verified ward/zone boundaries, road-network GeoJSON, multiple traffic points, and actual sensor/municipal datasets.
- TomTom flow is queried at one reference point per selected city. It must not be described as city-wide traffic monitoring.
- The What-If sliders create user-defined scenarios. Groq explains possible consequences; it does not create a validated numerical traffic/flood forecast. Calibrate any numeric prediction with local historical data and a held-out test set before presenting it as predictive AI.
- Groq is the reasoning and solution-writing layer. Live facts come from the named data providers. Groq must not be presented as the source of live sensor readings.
- The original project contains some hard-coded dashboard metrics and demo/synthetic values. This update does not certify those values as live or accurate. Label any demo data clearly.
- City-specific recommendations are suggestions only. They do not send commands to traffic signals, emergency services, utilities, or government systems.

## Known archive structure issue
In the uploaded ZIP, `app.py` imports `assets.theme`, while the archive contained `theme.py` at the root and did not contain an `assets/` directory. This ZIP adds an `assets/` package with copies so the imports resolve. If your live GitHub repository already has a correctly populated `assets/` folder, retain its current files.
