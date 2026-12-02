import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="NEXUS AI")

st.title("🤖 NEXUS AI Assistant")

question = st.chat_input("Ask NEXUS...")

if question:
    st.chat_message("user").write(question)
 
client = OpenAI(
    api_key=st.secrets["OPENAI_API_KEY"]
)
