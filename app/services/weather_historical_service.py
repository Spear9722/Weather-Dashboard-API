from datetime import date
import httpx
from app.constants.weather import PERIOD_RANGES, WEATHER_CODE_MAP
from app.models.historical_weather import HistoricalPeriod
from app.models.weather import Weather
from app.services.weather_location_service import get_location

def get_date_range(period: HistoricalPeriod) -> tuple[str, str]:
    """
    Convert a historical period into a start and end date.
    """
    today = date.today()
    start_date = today - PERIOD_RANGES[period]
    return (
        start_date.isoformat(),
        today.isoformat(),
    )

async def get_historical_weather(latitude: float, longitude: float, period: HistoricalPeriod) -> list[Weather]:
    """
    Retrieve historical weather data for a given location.
    """
    start_date, end_date = get_date_range(period)
    location = await get_location(latitude, longitude)
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://archive-api.open-meteo.com/v1/archive",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date,
                "end_date": end_date,
                "daily": ",".join(
                    [
                        "weather_code",
                        "temperature_2m_mean",
                        "relative_humidity_2m_mean",
                        "windspeed_10m_max",
                    ]
                ),
                "temperature_unit": "fahrenheit",
                "wind_speed_unit": "mph",
                "timezone": "auto",
            },
        )
        response.raise_for_status()
        data = response.json()
        daily = data.get("daily")
        if daily is None:
            raise ValueError("No historical weather data was returned.")
        dates = daily["time"]
        temperatures = daily["temperature_2m_mean"]
        humidities = daily["relative_humidity_2m_mean"]
        wind_speeds = daily["windspeed_10m_max"]
        weather_codes = daily["weather_code"]

        location_name = (
            f"{location['city']}, "
            f"{location['state']}, "
            f"{location['country']}"
        )

        results: list[Weather] = []
        for index, timestamp in enumerate(dates):
            humidity = (
                round(humidities[index])
                if humidities[index] is not None
                else None
            )
            wind_speed = (
                f"{wind_speeds[index]} mph"
                if wind_speeds[index] is not None
                else "Unknown"
            )
            description = WEATHER_CODE_MAP.get(
                weather_codes[index],
                "Unknown",
            )
            results.append(
                Weather(
                    location=location_name,
                    date=timestamp,
                    temperature=temperatures[index],
                    humidity=humidity,
                    wind_speed=wind_speed,
                    description=description,
                )
            )
        return results