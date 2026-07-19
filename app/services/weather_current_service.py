import httpx
from app.models.weather import Weather
from app.services.weather_location_service import get_location

async def get_current_weather(latitude: float,longitude: float) -> Weather:
    """
    Get the current weather for a given latitude and longitude."""

    headers = {"User-Agent": "weather-dashboard"}

    async with httpx.AsyncClient() as client:

        # Get NOAA point metadata
        response = await client.get(f"https://api.weather.gov/points/{latitude},{longitude}",
                                    headers=headers)
        response.raise_for_status()
        point_data = response.json()
        properties = point_data["properties"]


        # Location
        location_data = await get_location(latitude, longitude)
        city = location_data["city"]
        state = location_data["state"]
        country = location_data["country"]     

        # Forecast
        forecast_response = await client.get( properties["forecast"],
                                             headers=headers)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        current = (forecast_data["properties"]["periods"][0])

        # Current observation station
        station_response = await client.get(properties["observationStations"],
                                            headers=headers)
        station_response.raise_for_status()
        stations = station_response.json()
        station_id = (stations["features"][0]["properties"]["stationIdentifier"])

        # Current observation
        observation_response = await client.get(f"https://api.weather.gov/stations/{station_id}/observations/latest",
                                                headers=headers)
        observation_response.raise_for_status()
        observation = observation_response.json()
        observation_properties = (observation["properties"])
        humidity = None
        if observation_properties.get("relativeHumidity"):
            humidity = round(observation_properties["relativeHumidity"]["value"])

        return Weather(
            location=f"{city}, {state}, {country}",
            temperature=current["temperature"],
            humidity=humidity,
            wind_speed=current["windSpeed"],
            description=current["shortForecast"]
        )