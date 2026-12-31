import requests

API_KEY = "8137f079df85e6c69d301fdf548e1368"

def get_weather(city):

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url).json()

    temperature = response["main"]["temp"]
    rainfall = response.get("rain", {}).get("1h", 0)

    return temperature, rainfall