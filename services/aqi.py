import requests

TOKEN = "a7bb4e59226c1b6d03ebbcfff8c7c0febae8c72f"


def get_aqi(city):

    url = f"https://api.waqi.info/feed/{city}/?token={TOKEN}"

    data = requests.get(url).json()

    if data["status"] == "ok":
        return data["data"]

    return None
  def get_aqi_status(aqi):

    if aqi <= 50:
        return "Good"

    elif aqi <= 100:
        return "Moderate"

    elif aqi <= 150:
        return "Sensitive"

    elif aqi <= 200:
        return "Unhealthy"

    elif aqi <= 300:
        return "Very Unhealthy"

    return "Hazardous"
    def get_advice(aqi):

    if aqi <= 50:
        return "Safe for outdoor activities."

    elif aqi <= 100:
        return "Normal precautions needed."

    elif aqi <= 150:
        return "Sensitive groups should be careful."

    return "Avoid prolonged outdoor exposure."
