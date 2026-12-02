import streamlit as st
from openai import OpenAI
from system_prompt import SYSTEM_PROMPT
from services.aqi import get_aqi
if "messages" not in st.session_state:
    st.session_state.messages = []
st.session_state.messages.append(
{
    "role":"user",
    "content":question
}
)
for msg in st.session_state.messages:

    with st.chat_message(
        msg["role"]
    ):
        st.write(msg["content"])

st.set_page_config(page_title="NEXUS AI")

st.title("🤖 NEXUS AI Assistant")

question = st.chat_input("Ask NEXUS...")

if question:
    st.chat_message("user").write(question)
 
client = OpenAI(
   API_KEY = st.secrets["OPENWEATHER_API_KEY"]
)
question = st.chat_input(
    "Ask NEXUS..."
)
if question:

    response = client.chat.completions.create(
        model="gpt-4o-mini",

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },

            {
                "role": "user",
                "content": question
            }
        ]
    )

    answer = response.choices[0].message.content

    st.write(answer)
if "aqi" in question.lower():

    city = question.lower()

    city = city.replace(
        "aqi of",
        ""
    ).strip()

    result = get_aqi(city)

    if result:

        aqi = result["aqi"]

        st.success(
            f"AQI of {city} is {aqi}"
        )
        st.info(
        f"""
        🌍 City: {city}

        AQI: {aqi}

        Status: {status}

        Advice:
        {advice}
        """
        )
        if "weather" in question.lower():

    city = question.lower().replace(
        "weather of",
        ""
    ).strip()

    weather = get_weather(city)

    temp = weather["main"]["temp"]

    humidity = weather["main"]["humidity"]

    st.success(
        f"{city} Temperature: {temp}°C"
    )
    if "flood" in question.lower():

    city = question.lower().replace(
        "flood risk of",
        ""
    ).strip()

    risk = predict_flood(city)

    st.warning(
        f"Flood Risk : {risk}"
    )
