# HW3 Q2.3 - weather MCP server (Open-Meteo API, no key needed)
# Chiachi Yuan - Group 9

import requests
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("weather")

# Open-Meteo weather codes
weather_codes = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    56: "freezing drizzle", 57: "freezing drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain",
    66: "freezing rain", 67: "freezing rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow grains",
    80: "light rain showers", 81: "rain showers", 82: "heavy rain showers",
    85: "snow showers", 86: "heavy snow showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with hail",
}


def find_city(city, state_or_country=""):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    results = requests.get(url, params={"name": city, "count": 10}).json().get("results", [])
    if len(results) == 0:
        return None
    for place in results:
        if state_or_country.lower() in [place.get("admin1", "").lower(), place.get("country", "").lower()]:
            return place
    return results[0]


@mcp.tool()
def get_current_weather(city: str, state_or_country: str = "") -> str:
    """Get the current weather in a city.
    city: city name only, for example "Bloomington".
    state_or_country: full name of the state or country, for example "Indiana" (optional)."""
    place = find_city(city, state_or_country)
    if place is None:
        return f"Could not find a city called {city}."

    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": place["latitude"], "longitude": place["longitude"],
              "current": "temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
              "temperature_unit": "fahrenheit", "wind_speed_unit": "mph",
              "precipitation_unit": "inch", "timezone": "auto"}
    now = requests.get(url, params=params).json()["current"]

    return (f"Current weather in {place['name']}, {place.get('admin1', '')}, {place.get('country', '')} "
            f"(local time {now['time']}): {weather_codes.get(now['weather_code'], 'unknown')}, "
            f"{now['temperature_2m']} F (feels like {now['apparent_temperature']} F), "
            f"wind {now['wind_speed_10m']} mph, precipitation {now['precipitation']} inch.")


@mcp.tool()
def get_forecast(city: str, state_or_country: str = "", days: int = 7) -> str:
    """Get the daily weather forecast for a city for the next 1 to 14 days.
    city: city name only, for example "Bloomington".
    state_or_country: full name of the state or country, for example "Indiana" (optional).
    days: number of days (default 7)."""
    place = find_city(city, state_or_country)
    if place is None:
        return f"Could not find a city called {city}."

    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": place["latitude"], "longitude": place["longitude"],
              "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum",
              "temperature_unit": "fahrenheit", "precipitation_unit": "inch",
              "timezone": "auto", "forecast_days": min(max(days, 1), 14)}
    daily = requests.get(url, params=params).json()["daily"]

    lines = [f"Forecast for {place['name']}, {place.get('admin1', '')}, {place.get('country', '')}:"]
    for i in range(len(daily["time"])):
        lines.append(f"{daily['time'][i]}: {weather_codes.get(daily['weather_code'][i], 'unknown')}, "
                     f"high {daily['temperature_2m_max'][i]} F, low {daily['temperature_2m_min'][i]} F, "
                     f"precipitation {daily['precipitation_sum'][i]} inch, snowfall {daily['snowfall_sum'][i]} inch")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
