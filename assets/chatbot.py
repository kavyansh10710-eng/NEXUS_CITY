
import streamlit.components.v1 as components


def load_chatbot():

    chatbot_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">

        <link
            rel="stylesheet"
            href="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.css"
        />

        <style>
            body {
                margin: 0;
                padding: 0;
                background: transparent;
                font-family: Arial, sans-serif;
            }
        </style>
    </head>

    <body>

        <script src="https://vdk-viber-runtime-prod.bot.botpress.host/edge/webchat.js"></script>

        <script>
            (function () {

                const botUrl =
                    "https://vdk-viber-runtime-prod.bot.botpress.host";

                const botId =
                    "01e52410-60be-4e5d-8b93-a530339fedc8";

                fetch(`${botUrl}/edge/bots/${botId}/config`)
                    .then((response) => {
                        if (!response.ok) {
                            throw new Error("Botpress configuration failed");
                        }
                        return response.json();
                    })
                    .then(({ webchat }) => {

                        VdkEdgeWebchat.mount({
                            ...webchat,
                            mode: "bubble",
                            baseUrl: botUrl,
                            botId: botId
                        });

                    })
                    .catch((error) => {
                        console.error(
                            "Botpress Chatbot Error:",
                            error
                        );
                    });

            })();
        </script>

    </body>
    </html>
    """

    components.html(
        chatbot_html,
        height=600,
        scrolling=False
    )
