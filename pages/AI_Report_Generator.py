import streamlit as st
import pandas as pd
import requests
from fpdf import FPDF
from datetime import datetime
from assets.theme import apply_theme
from assets.cities import cities

st.title("📑 AI Report Generator")
apply_theme()

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

city_dict = {item[0]: (item[1], item[2]) for item in cities}
city = st.selectbox("Select City", list(city_dict.keys()))

# PM2.5 અને PM10 પરથી 0 થી 500 (Indian CPCB Standard) મુજબ AQI ગણવાનું ફંક્શન
def calculate_aqi_0_to_500(pm25, pm10):
    def get_sub_index(val, breakpoints):
        for c_low, c_high, i_low, i_high in breakpoints:
            if c_low <= val <= c_high:
                return ((i_high - i_low) / (c_high - c_low)) * (val - c_low) + i_low
        return 500

    # PM2.5 breakpoints (Indian AQI)
    pm25_bp = [
        (0, 30, 0, 50),
        (30.1, 60, 51, 100),
        (60.1, 90, 101, 200),
        (90.1, 120, 201, 300),
        (120.1, 250, 301, 400),
        (250.1, 500, 401, 500)
    ]
    
    # PM10 breakpoints (Indian AQI)
    pm10_bp = [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (431, 600, 401, 500)
    ]
    
    aqi_pm25 = get_sub_index(pm25, pm25_bp)
    aqi_pm10 = get_sub_index(pm10, pm10_bp)
    final_aqi = int(round(max(aqi_pm25, aqi_pm10)))
    
    if final_aqi <= 50:
        category = "Good"
    elif final_aqi <= 100:
        category = "Satisfactory"
    elif final_aqi <= 200:
        category = "Moderate"
    elif final_aqi <= 300:
        category = "Poor"
    elif final_aqi <= 400:
        category = "Very Poor"
    else:
        category = "Severe"
        
    return f"{final_aqi} ({category})"

# OpenWeather API પરથી લાઇવ ડેટા લાવવાનું ફંક્શન
def get_openweather_data(lat, lon):
    try:
        # ૧. Current Weather API (Note: પૂરો સાચો URL વાપરવો)
        weather_url = f"https://openweathermap.org{lat}&lon={lon}&appid={API_KEY}&units=metric"
        w_res = requests.get(weather_url, timeout=10).json()
        
        if w_res.get("cod") != 200:
            return None
            
        temp = w_res["main"]["temp"]
        humidity = w_res["main"]["humidity"]
        wind_speed = round(w_res["wind"]["speed"] * 3.6, 1)
        rainfall = w_res.get("rain", {}).get("1h", 0.0)
        
        # ૨. Air Pollution API
        aqi_url = f"https://openweathermap.org{lat}&lon={lon}&appid={API_KEY}"
        a_res = requests.get(aqi_url, timeout=10).json()
        
        pm2_5 = a_res["list"][0]["components"]["pm2_5"]
        pm10 = a_res["list"][0]["components"]["pm10"]
        
        # 0 થી 500 વાળો AQI ગણો
        aqi_500 = calculate_aqi_0_to_500(pm2_5, pm10)
        pollution_text = f"PM2.5: {pm2_5} ug/m3 | PM10: {pm10} ug/m3"
        
        return {
            "TEMP": f"{temp} °C",
            "AQI": aqi_500,
            "RAINFALL": f"{rainfall} mm (last 1h)",
            "POLLUTION": pollution_text,
            "Humidity": f"{humidity} %",
            "Wind Speed": f"{wind_speed} km/h"
        }
    except Exception:
        return None

# PDF બનાવવાનું ફંક્શન
def create_pdf(city_name, df):
    pdf = FPDF()
    pdf.add_page()
    
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"Smart City Environmental Report - {city_name}", ln=True, align="C")
    
    pdf.set_font("Arial", "", 10)
    now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
    pdf.cell(0, 8, f"Generated on: {now}", ln=True, align="C")
    pdf.ln(10)
    
    pdf.set_font("Arial", "B", 12)
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(65, 10, "Parameter", border=1, fill=True)
    pdf.cell(125, 10, "Live Value", border=1, ln=True, fill=True)
    
    pdf.set_font("Arial", "", 11)
    for index, row in df.iterrows():
        pdf.cell(65, 10, str(row["Parameter"]), border=1)
        pdf.cell(125, 10, str(row["Value"]), border=1, ln=True)
        
    return pdf.output(dest="S").encode("latin-1")

# Generate Report બટન
if st.button("Generate Report"):
    lat, lon = city_dict[city]
    
    with st.spinner(f"Fetching live OpenWeather data for {city}..."):
        data = get_openweather_data(lat, lon)
        
    if data:
        report = pd.DataFrame({
            "Parameter": list(data.keys()),
            "Value": list(data.values())
        })

        st.dataframe(report, use_container_width=True, hide_index=True)

        pdf_bytes = create_pdf(city, report)

        st.download_button(
            label="⬇ Download PDF Report",
            data=pdf_bytes,
            file_name=f"{city}_Weather_AQI_Report.pdf",
            mime="application/pdf"
        )
    else:
        st.error("OpenWeather API માંથી ડેટા મળ્યો નથી. તમારી API Key અથવા ઇન્ટરનેટ કનેક્શન તપાસો.")
