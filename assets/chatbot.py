# assets/chatbot.py

import streamlit.components.v1 as components

def load_chatbot():

    chatbot_html = """
    <link rel="stylesheet"
    href="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.css" />

    <script src="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.js"></script>

    <script>
      fetch("https://vdk-viber-runtime-prod.bot.botpress.host/edge/bots/01e52410-60be-4e5d-8b93-a530339fedc8/config")
        .then((res) => res.json())
        .then(({ webchat }) =>
          VdkEdgeWebchat.mount({
            ...webchat,
            mode: "bubble",
            baseUrl: "https://vdk-viber-runtime-prod.bot.botpress.host",
            botId: "01e52410-60be-4e5d-8b93-a530339fedc8"
          })
        );
    </script>
    """

    components.html(
        chatbot_html,
        height=1,
        width=1,
        scrolling=False
    )
