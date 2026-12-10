import streamlit as st
import pandas as pd
import requests
from fpdf import FPDF
from datetime import datetime
from assets.theme import apply_theme
from assets.cities import cities
from assets.chatbot import load_chatbot

st.title("📑 AI Report Generator")
apply_theme()

API_KEY = st.secrets["OPENWEATHER_API_KEY"].strip()

city_dict = {item[0]: (item[1], item[2]) for item in cities}
city = st.selectbox("Select City", list(city_dict.keys()))

# ૧. PM2.5 અને PM10 પરથી 0 થી 500 (Indian CPCB Standard) મુજબ AQI ગણવાનું ફંક્શન
def calculate_aqi_0_to_500(pm25, pm10):
    def get_sub_index(val, breakpoints):
        for c_low, c_high, i_low, i_high in breakpoints:
            if c_low <= val <= c_high:
                return ((i_high - i_low) / (c_high - c_low)) * (val - c_low) + i_low
        return 500

    pm25_bp = [
        (0, 30, 0, 50),
        (30.1, 60, 51, 100),
        (60.1, 90, 101, 200),
        (90.1, 120, 201, 300),
        (120.1, 250, 301, 400),
        (250.1, 500, 401, 500)
    ]
    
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
        
    return final_aqi, f"{final_aqi} ({category})"

# ૨. હવામાન અને AQI મુજબ નાગરિકો માટે સલાહ (Citizen Advisory) તૈયાર કરવાનું ફંક્શન
def get_citizen_advisory(temp, aqi_num, rainfall, humidity, wind_speed):
    advisories = []
    
    # AQI મુજબ સલાહ
    if aqi_num <= 100:
        advisories.append("Air Quality is good/satisfactory. Safe for outdoor walking, jogging, and morning exercise.")
    elif aqi_num <= 200:
        advisories.append("Air Quality is moderate. Sensitive people (asthma, elderly, children) should limit prolonged outdoor exertion.")
    else:
        advisories.append("Air Quality is poor/severe! Wear an N95 mask outdoors, avoid heavy outdoor exercise, and keep windows closed.")
        
    # તાપમાન (Temperature) મુજબ સલાહ
    if temp >= 38:
        advisories.append("Extreme Heat Alert: Stay hydrated, drink plenty of water/ORS, and avoid direct sunlight between 12 PM and 4 PM.")
    elif temp >= 30:
        advisories.append("Warm Weather: Wear light cotton clothes, use sunscreen/sunglasses, and carry a water bottle when going out.")
    elif temp <= 15:
        advisories.append("Cold Weather: Wear warm layered clothing, especially during early morning and late night hours.")
    else:
        advisories.append("Pleasant Temperature: Ideal weather for commuting, outdoor work, and public travel.")
        
    # વરસાદ (Rainfall) મુજબ સલાહ
    if rainfall > 10:
        advisories.append("Heavy Rainfall Alert: Avoid waterlogged roads, drive slowly with headlights on, and stay away from open electric poles.")
    elif rainfall > 0:
        advisories.append("Light Rain Expected: Carry an umbrella or raincoat and be cautious of slippery roads.")
        
    # પવનની ઝડપ (Wind Speed) મુજબ સલાહ
    if wind_speed > 35:
        advisories.append("High Wind Warning: Avoid parking vehicles under old trees or weak hoardings.")
        
    return advisories

# ૩. OpenWeather API પરથી લાઇવ ડેટા લાવવાનું ફંક્શન
def get_openweather_data(lat, lon):
    try:
        weather_url = f"https://openweathermap.org{lat}&lon={lon}&appid={API_KEY}&units=metric"
        w_res = requests.get(weather_url, timeout=10).json()
        
        if str(w_res.get("cod")) != "200":
            return None, None, f"Weather API Error: {w_res.get('message', 'Unknown error')}"
            
        temp = w_res["main"]["temp"]
        humidity = w_res["main"]["humidity"]
        wind_speed = round(w_res["wind"]["speed"] * 3.6, 1)
        rainfall = w_res.get("rain", {}).get("1h", 0.0)
        
        aqi_url = f"https://openweathermap.org{lat}&lon={lon}&appid={API_KEY}"
        a_res = requests.get(aqi_url, timeout=10).json()
        
        if "list" not in a_res:
            return None, None, f"AQI API Error: {a_res.get('message', 'Unknown error')}"
            
        pm2_5 = a_res["list"][0]["components"]["pm2_5"]
        pm10 = a_res["list"][0]["components"]["pm10"]
        
        aqi_num, aqi_text = calculate_aqi_0_to_500(pm2_5, pm10)
        pollution_text = f"PM2.5: {pm2_5} ug/m3 | PM10: {pm10} ug/m3"
        
        advisories = get_citizen_advisory(temp, aqi_num, rainfall, humidity, wind_speed)
        
        report_data = {
            "TEMP": f"{temp} °C",
            "AQI": aqi_text,
            "RAINFALL": f"{rainfall} mm (last 1h)",
            "POLLUTION": pollution_text,
            "Humidity": f"{humidity} %",
            "Wind Speed": f"{wind_speed} km/h"
        }
        return report_data, advisories, None
    except Exception as e:
        return None, None, str(e)

# ૪. ટેબલ + નાગરિકો માટેની સલાહ સાથેની PDF બનાવવાનું ફંક્શન
def create_pdf(city_name, df, advisories):
    pdf = FPDF()
    pdf.add_page()
    
    # મુખ્ય ટાઇટલ
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"Smart City Environmental & Citizen Report - {city_name}", ln=True, align="C")
    
    pdf.set_font("Arial", "", 10)
    now = datetime.now().strftime("%d-%m-%Y %I:%M %p")
    pdf.cell(0, 8, f"Generated on: {now}", ln=True, align="C")
    pdf.ln(8)
    
    # ટેબલ હેડર
    pdf.set_font("Arial", "B", 12)
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(65, 10, "Parameter", border=1, fill=True)
    pdf.cell(125, 10, "Live Value", border=1, ln=True, fill=True)
    
    # ટેબલ ડેટા
    pdf.set_font("Arial", "", 11)
    for index, row in df.iterrows():
        # PDF માં ડિગ્રી સિમ્બોલ (°) યોગ્ય રીતે પ્રિન્ટ થાય તે માટે
        val_clean = str(row["Value"]).replace("°", " deg ")
        pdf.cell(65, 10, str(row["Parameter"]), border=1)
        pdf.cell(125, 10, val_clean, border=1, ln=True)
        
    pdf.ln(12)
    
    # Citizen Advisory વિભાગ
    pdf.set_font("Arial", "B", 13)
    pdf.set_fill_color(230, 245, 230)
    pdf.cell(0, 10, f"Actionable Citizen Advisory for {city_name}:", border=1, ln=True, fill=True)
    pdf.ln(3)
    
    pdf.set_font("Arial", "", 11)
    for adv in advisories:
        pdf.multi_cell(0, 8, f"- {adv}")
        pdf.ln(2)
        
    return pdf.output(dest="S").encode("latin-1")

# ૫. Generate Report બટન
if st.button("Generate Report"):
    lat, lon = city_dict[city]
    
    with st.spinner(f"Fetching live OpenWeather data for {city}..."):
        data, advisories, error_msg = get_openweather_data(lat, lon)
        
    if data:
        report = pd.DataFrame({
            "Parameter": list(data.keys()),
            "Value": list(data.values())
        })

        # સ્ક્રીન પર ટેબલ બતાવો
        st.subheader(f"📊 Live Weather & Air Quality - {city}")
        st.dataframe(report, use_container_width=True, hide_index=True)

        # સ્ક્રીન પર નાગરિકો માટેની સલાહ બતાવો
        st.subheader("🛡️ Citizen Safety & Action Advisory")
        for adv in advisories:
            st.info(adv)

        # PDF જનરેટ કરો અને Download બટન બતાવો
        pdf_bytes = create_pdf(city, report, advisories)

        st.download_button(
            label="⬇ Download PDF Report",
            data=pdf_bytes,
            file_name=f"{city}_Smart_City_Report.pdf",
            mime="application/pdf"
        )
    else:
        st.error(f"ડેટા મળ્યો નથી. કારણ: {error_msg}")
load_chatbot()
