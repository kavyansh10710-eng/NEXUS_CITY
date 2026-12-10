import streamlit as st
import requests
from datetime import datetime
from assets.theme import apply_theme
from assets.chatbot import load_chatbot

apply_theme()

st.title("🖥 Navsari City Command Center")

API_KEY = st.secrets["OPENWEATHER_API_KEY"]

# નવસારી (Navsari) ના Latitude અને Longitude
LAT = 20.95
LON = 72.93

@st.cache_data(ttl=600)
def get_navsari_live_data():
    headers = {"User-Agent": "Mozilla/5.0"}
    # ડિફોલ્ટ વેલ્યુ (જો API માં કોઈ વિલંબ થાય તો)
    data = {
        "is_live": False,
        "temp": 30,
        "humidity": 60,
        "rain": 0.0,
        "aqi_text": "Moderate",
        "flood_alert": "Low",
        "power_demand": "75%",
        "risk_level": "Low",
        "auto_situation": "Air Pollution",
        "updated_time": datetime.now().strftime("%I:%M %p")
    }
    
    try:
        # 1. નવસારીનો લાઈવ વેધર ડેટા (OpenWeather)
        w_resp = requests.get(
            "https://openweathermap.org",
            params={"lat": LAT, "lon": LON, "appid": API_KEY, "units": "metric"},
            headers=headers,
            timeout=10
        )
        
        if w_resp.status_code == 200 and w_resp.text.strip():
            w_json = w_resp.json()
            temp = round(float(w_json["main"]["temp"]))
            humidity = int(w_json["main"]["humidity"])
            rain = float(w_json.get("rain", {}).get("1h", 0))
            
            data["temp"] = temp
            data["humidity"] = humidity
            data["rain"] = rain
            data["is_live"] = True
            
            # વરસાદ અને ભેજ મુજબ Flood Alert નક્કી કરવું
            if rain >= 10 or (rain > 2 and humidity > 85):
                data["flood_alert"] = "High"
            elif rain > 0 or humidity > 80:
                data["flood_alert"] = "Medium"
            else:
                data["flood_alert"] = "Low"
                
            # તાપમાન મુજબ Power Demand ગણતરી
            calc_power = min(98, max(55, int(50 + (temp * 1.1))))
            data["power_demand"] = f"{calc_power}%"
            
        # 2. નવસારીનો લાઈવ AQI ડેટા
        a_resp = requests.get(
            "https://openweathermap.org",
            params={"lat": LAT, "lon": LON, "appid": API_KEY},
            headers=headers,
            timeout=10
        )
        
        aqi_idx = 2
        if a_resp.status_code == 200 and a_resp.text.strip():
            a_json = a_resp.json()
            aqi_idx = a_json["list"][0]["main"]["aqi"]
            aqi_labels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
            data["aqi_text"] = aqi_labels.get(aqi_idx, "Moderate")
            
        # એકંદર Risk Level અને મુખ્ય પરિસ્થિતિ (Situation) નક્કી કરવી
        if data["flood_alert"] == "High" or aqi_idx >= 5 or data["temp"] >= 42:
            data["risk_level"] = "High"
        elif data["flood_alert"] == "Medium" or aqi_idx >= 3 or data["temp"] >= 37:
            data["risk_level"] = "Medium"
        else:
            data["risk_level"] = "Low"
            
        # હાલના હવામાન મુજબ AI Decision Center માં કયો વિકલ્પ પહેલા બતાવવો
        if data["flood_alert"] in ["High", "Medium"]:
            data["auto_situation"] = "Flood"
        elif data["temp"] >= 36:
            data["auto_situation"] = "Heatwave"
        else:
            data["auto_situation"] = "Air Pollution"
            
    except Exception:
        pass
        
    return data

# નવસારીનો લાઈવ ડેટા મેળવો
live_data = get_navsari_live_data()

# સ્ટેટસ બાર
if live_data["is_live"]:
    st.success(f"🛰 542 Sensors Online in **Navsari** | Live Temp: **{live_data['temp']}°C** | Humidity: **{live_data['humidity']}%**")
else:
    st.warning("🛰 542 Sensors Online")

st.success("⚡ Power Grid Connected")
st.success(f"☁ Weather Monitoring Active (Last Sync: {live_data['updated_time']})")

# 5 લાઈવ મેટ્રિક્સ કાર્ડ્સ (Temperature ઉમેર્યું અને Risk Level નામ રાખ્યું)
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "🌡 Temperature",
    f"{live_data['temp']} °C",
    f"Humidity: {live_data['humidity']}%"
)

col2.metric(
    "🌊 Flood Alert",
    live_data["flood_alert"],
    f"Rain: {live_data['rain']} mm"
)

col3.metric(
    "🌫 AQI Status",
    live_data["aqi_text"],
    "Navsari Live"
)

col4.metric(
    "⚡ Power Demand",
    live_data["power_demand"]
)

col5.metric(
    "⚠️ Risk Level",
    live_data["risk_level"]
)

st.divider()

# AI Decision Center (નવસારીની હાલની પરિસ્થિતિ મુજબ આપમેળે પસંદ થશે)
st.subheader("🧠 AI Decision Center (Navsari)")

situations = ["Drought", "Heatwave","Typhoon","Air Pollution"]
default_index = situations.index(live_data["auto_situation"])

status = st.selectbox(
    "Select Situation (Auto-detected based on live weather)",
    situations,
    index=default_index
)

if status == "Drought":
    st.error("""
    ✅ Store Emergency Drinking Water: Keep at least 3 to 5 days' worth of clean drinking water stored in clean, covered containers (about 3 to 4 liters per person per day).
        Always boil or filter stored water before drinking to prevent waterborne diseases.

     ✅Cut Daily Water Waste: Turn off taps tightly while brushing teeth, shaving, or soaping hands.
        Take short bucket baths instead of long showers, and fix dripping taps or leaking pipes immediately.
        
     ✅Reuse Household Greywater: Collect water used for washing fruits, vegetables, rice, or clothes, and reuse it to water plants, flush toilets, or mop floors.
     
     ✅Stay Hydrated and Cool: Droughts often bring extreme heat and dry dust.
        Drink water regularly, avoid heavy outdoor work during peak afternoon sun, and keep a damp cloth handy to prevent heat exhaustion.
        
     ✅Follow Local Water Restrictions: Obey municipal water rationing rules, avoid washing cars or courtyards with running hoses,
         and water essential plants only in the early morning or late evening to reduce evaporation.
    """)

elif status == "Heatwave":
    st.warning("""
        ✅ Drink Water Often: Drink plenty of water throughout the day, even if you do not feel thirsty.
            Avoid tea, coffee, alcohol, and sugary drinks as they dehydrate your body.

        ✅ Stay Indoors During Peak Heat: Avoid going outside between 12:00 PM and 4:00 PM, when the sun is strongest. 
           Keep your windows and curtains closed during the day to block out hot air and sunlight.  

        ✅ Wear Light Clothes: Wear loose-fitting, lightweight, 
            and light-colored cotton clothes so your skin can breathe and sweat can evaporate easily.

        ✅ Keep Your Body Cool: Take cool showers, 
            wash your face with cold water frequently, 
            or place a damp cloth on your neck and forehead to lower your body temperature.  

         ✅ Protect Yourself When Going Out: If you must step outside, 
             cover your head with a cap, hat, scarf, or umbrella, wear sunglasses,
             and always carry a bottle of water with you.
    """)

elif status == "Typhoon":
    st.warning("""
        ✅ Prepare a 3-Day Emergency Go-Bag: Pack clean drinking water, non-perishable food,
            a first-aid kit, medicines, a flashlight with extra batteries,
            a fully charged power bank, and important documents in a waterproof bag.
            
        ✅Secure Your Home Early: Close and latch all doors and windows, bring loose outdoor items (like flower pots,
            furniture, and drying racks) inside so strong winds do not turn them into flying hazards, 
            and unplug non-essential electronics.
        
        ✅Stay Indoors Away from Windows: Move to an interior room, hallway, or lower floor away from glass windows and doors during the storm.
           Keep your shoes on and a mattress or sturdy table nearby for cover in case winds damage the roof.
           
        ✅Watch Out for the "Eye" of the Storm: Do not go outside if the wind and rain suddenly stop—this may only be the calm center of the typhoon, 
            and violent winds will return shortly from the opposite direction.
        ✅Avoid Floodwaters After the Storm: Never walk, swim, or drive through moving floodwater, and stay away from fallen power lines, broken glass,
            and damaged buildings until local authorities declare the area safe.
    """)

else:
    st.info("""
    ✅ Check Daily AQI Levels: Monitor the Air Quality Index (AQI) on your phone before stepping out.
        When AQI exceeds 200 (Poor/Unhealthy), limit outdoor exposure and avoid heavy outdoor exercise like running or cycling.

    ✅ Wear a Proper Mask Outdoors: Use a well-fitted N95 or KN95 mask when walking near traffic or dusty areas. 
        Cloth and surgical masks do not block fine particulate matter (PM2.5).

    ✅ Keep Indoor Air Clean: Close windows and doors during peak traffic hours and early mornings when smog settles near the ground.
        Run a HEPA air purifier in your bedroom or main living space, and avoid burning incense, candles, or mosquito coils indoors.

    ✅ Clean and Hydrate Your Airways: Wash your face, hands, and nasal passages after returning from outside to clear trapped dust.
        Drink plenty of water to keep your throat and respiratory tract moist.

    ✅ Eat Antioxidant-Rich Foods: Include vitamin C, vitamin E, and omega-3 foods—such as 
        citrus fruits, amla, turmeric, nuts, and leafy greens—to help your body fight inflammation caused by polluted air.  
    """)
load_chatbot()
