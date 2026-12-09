import streamlit as st
import pandas as pd
import requests
from assets.theme import apply_theme
from assets.cities import cities  # તમારી 22 શહેરોની લિસ્ટ સીધી ઇમ્પોર્ટ કરી

st.title("📑 AI Report Generator")
apply_theme()

# ૧. શહેરોના નામ અને તેમના Latitude-Longitude ની ડિક્શનરી બનાવો
city_dict = {item[0]: (item[1], item[2]) for item in cities}

# Selectbox માં 22 શહેરોના નામ બતાવો
city = st.selectbox("Select City", list(city_dict.keys()))

# ૨. સીધા Latitude અને Longitude પરથી લાઇવ ડેટા લાવવાનું ફંક્શન
def get_live_city_data(lat, lon):
    try:
        # લાઇવ Temperature અને વરસાદ (Precipitation) માટે Open-Meteo Weather API
        weather_url = f"https://open-meteo.com{lat}&longitude={lon}&current=temperature_2m,precipitation"
        weather_res = requests.get(weather_url, timeout=10).json()
        
        temp = weather_res["current"]["temperature_2m"]
        rain = weather_res["current"]["precipitation"]
        
        # લાઇવ AQI માટે Open-Meteo Air Quality API
        aqi_url = f"https://open-meteo.com{lat}&longitude={lon}&current=us_aqi"
        aqi_res = requests.get(aqi_url, timeout=10).json()
        
        aqi = aqi_res["current"]["us_aqi"]
        
        # વરસાદ મુજબ Flood Risk નક્કી કરો
        if rain > 15:
            flood_risk = "High (75%)"
        elif rain > 2:
            flood_risk = "Moderate (40%)"
        else:
            flood_risk = "Low (10%)"
            
        # AQI મુજબ Status નક્કી કરો
        if aqi <= 50:
            status = "Good"
        elif aqi <= 100:
            status = "Moderate"
        elif aqi <= 150:
            status = "Unhealthy for Sensitive Groups"
        else:
            status = "Unhealthy"
            
        return temp, aqi, flood_risk, status
    except Exception:
        return None

# ૩. રિપોર્ટ જનરેટ બટન
if st.button("Generate Report"):
    lat, lon = city_dict[city]
    
    with st.spinner(f"Fetching live data for {city}..."):
        live_data = get_live_city_data(lat, lon)
        
    if live_data:
        temp, aqi, flood_risk, status = live_data
        
        report = pd.DataFrame({
            "Parameter": [
                "City",
                "Flood Risk",
                "AQI",
                "Temperature",
                "Status"
            ],
            "Value": [
                city,
                flood_risk,
                str(aqi),
                f"{temp}°C",
                status
            ]
        })

        st.dataframe(report, use_container_width=True)

        csv = report.to_csv(index=False)

        st.download_button(
            label="⬇ Download Report",
            data=csv,
            file_name=f"{city}_live_report.csv",
            mime="text/csv"
        )
    else:
        st.error("સર્વરમાંથી લાઇવ ડેટા લાવવામાં સમસ્યા આવી રહી છે. થોડીવાર પછી ફરી પ્રયાસ કરો.")
