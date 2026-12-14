
import requests
from config import Config


def get_weather(city):

    api_key = Config.WEATHER_API_KEY

    if not api_key:
        return {
            "success": False,
            "message": "Weather API key is missing."
        }

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 404:
            return {
                "success": False,
                "message": "City not found. Please enter a valid city."
            }

        if response.status_code == 401:
            return {
                "success": False,
                "message": "Invalid API key or API key not activated yet."
            }

        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"].title(),
            "wind_speed": data["wind"]["speed"],
            "pressure": data["main"]["pressure"]
        }

    except requests.exceptions.RequestException as error:
        print("Weather API Error:", error)

        return {
            "success": False,
            "message": "Unable to fetch weather. Please try again."
        }

def get_farming_advice(weather_data):

    advice = []

    temperature = weather_data["temperature"]
    humidity = weather_data["humidity"]
    wind_speed = weather_data["wind_speed"]
    condition = weather_data["condition"].lower()

    # Temperature advice
    if temperature >= 35:
        advice.append(
            "High temperature: Irrigate crops during morning or evening."
        )
    elif temperature <= 10:
        advice.append(
            "Low temperature: Protect sensitive crops from cold conditions."
        )
    else:
        advice.append(
            "Temperature is moderate. Continue regular crop monitoring."
        )

    # Humidity advice
    if humidity >= 80:
        advice.append(
            "High humidity: Monitor crops for fungal diseases and ensure proper spacing."
        )
    elif humidity <= 30:
        advice.append(
            "Low humidity: Check soil moisture and provide irrigation when needed."
        )

    # Rain and weather condition
    if any(word in condition for word in ["rain", "drizzle", "thunderstorm"]):
        advice.append(
            "Rainy weather: Avoid unnecessary pesticide spraying and check field drainage."
        )

    # Wind advice
    if wind_speed >= 8:
        advice.append(
            "Strong wind: Avoid spraying and protect tall or weak plants."
        )

    if not advice:
        advice.append(
            "Weather conditions look normal. Continue regular crop monitoring."
        )

    return advice
