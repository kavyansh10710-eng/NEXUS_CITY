import requests

API_KEY = "98d6296f124a940e6ac58e28bbf3625f"

def get_weather(city):

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    return requests.get(url).json()
