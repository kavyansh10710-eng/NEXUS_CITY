import streamlit as st
from openai import OpenAI
from system_prompt import SYSTEM_PROMPT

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
