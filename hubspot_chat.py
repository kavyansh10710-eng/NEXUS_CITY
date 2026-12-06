import streamlit.components.v1 as components

def load_hubspot_chat():
    components.html("""
    <!-- Start of HubSpot Embed Code -->
    <script
        type="text/javascript"
        id="hs-script-loader"
        async
        defer
        src="//js-na2.hs-scripts.com/248270776.js">
    </script>
    <!-- End of HubSpot Embed Code -->
    """, height=0)
