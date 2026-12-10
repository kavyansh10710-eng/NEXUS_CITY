import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="NEXUS AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 NEXUS AI Assistant")

chatbot_html = """
<link rel="stylesheet" href="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.css" />

<script src="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.js"></script>

<div id="webchat"></div>

<script>
fetch("https://vdk-viber-runtime-prod.bot.botpress.host/edge/bots/01e52410-60be-4e5d-8b93-a530339fedc8/config")
  .then((res) => res.json())
  .then(({ webchat }) =>
    VdkEdgeWebchat.mount({
      ...webchat,
      mode: "embedded",
      container: "#webchat",
      baseUrl: "https://vdk-viber-runtime-prod.bot.botpress.host",
      botId: "01e52410-60be-4e5d-8b93-a530339fedc8"
    })
  );
</script>

<style>
#webchat{
    width:100%;
    height:700px;
}
</style>
"""

components.html(chatbot_html, height=750, scrolling=True)
