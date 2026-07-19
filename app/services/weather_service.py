import httpx

from app.models.weather import Weather

async def get_location(latitude: float,longitude: float):
    headers = {"User-Agent": "weather-dashboard"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": latitude, "lon": longitude, "format": "json"},
            headers=headers
        )
        response.raise_for_status()
        data = response.json()
        address = data["address"]
        return {
            "city": address.get("city") or address.get("town") or address.get("village"),
            "state": address.get("state"),
            "country": address.get("country")
        }


async def get_current_weather(latitude: float,longitude: float) -> Weather:

    headers = {"User-Agent": "weather-dashboard"}

    async with httpx.AsyncClient() as client:

        # Get NOAA point metadata
        response = await client.get(f"https://api.weather.gov/points/{latitude},{longitude}",headers=headers)
        response.raise_for_status()
        point_data = response.json()
        properties = point_data["properties"]


        # Location
        """
        location_data = (properties["relativeLocation"]["properties"])
        city = location_data["city"]
        state = location_data["state"]
        """
        location_data = await get_location(latitude, longitude)
        city = location_data["city"]
        state = location_data["state"]
        country = location_data["country"]     

        # Forecast
        forecast_response = await client.get( properties["forecast"],headers=headers)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        current = (forecast_data["properties"]["periods"][0])

        # Current observation station
        station_response = await client.get(properties["observationStations"],headers=headers)
        station_response.raise_for_status()
        stations = station_response.json()
        station_id = (stations["features"][0]["properties"]["stationIdentifier"])

        # Current observation
        observation_response = await client.get(f"https://api.weather.gov/stations/{station_id}/observations/latest",headers=headers)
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