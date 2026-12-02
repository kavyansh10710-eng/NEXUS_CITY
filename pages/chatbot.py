import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="NEXUS AI")

st.title("🤖 NEXUS AI Assistant")

question = st.chat_input("Ask NEXUS...")

if question:
    st.chat_message("user").write(question)
 
client = OpenAI(
   API_KEY = st.secrets["OPENWEATHER_API_KEY"]
)
