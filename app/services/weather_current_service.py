from datetime import datetime, timezone
from typing import Optional
import httpx
from app.models.weather import (
    CurrentConditions, DailyPoint, HourlyPoint, WeatherPayload
)

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,"
    "is_day,precipitation,weather_code,wind_speed_10m,"
    "wind_direction_10m,surface_pressure"
)
HOURLY_FIELDS = "temperature_2m,wind_speed_10m,precipitation_probability,weather_code"
DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max,sunrise,sunset"
)


def _find_current_hour_index(times: list[str], current_time: str) -> int:
    """Find the index of the current hour in the hourly array."""
    try:
        return times.index(current_time)
    except ValueError:
        # Fuzzy fallback: find closest hour at or before now
        now = datetime.fromisoformat(current_time)
        best = 0
        for i, t in enumerate(times):
            if datetime.fromisoformat(t) <= now:
                best = i
        return best


async def get_current_weather(latitude: float, longitude: float) -> WeatherPayload:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": CURRENT_FIELDS,
                "hourly": HOURLY_FIELDS,
                "daily": DAILY_FIELDS,
                "timezone": "auto",
                "forecast_days": 7,
            },
        )
        response.raise_for_status()
        data = response.json()

    # ── Current conditions ────────────────────────────────────────────
    raw_current = data["current"]
    current = CurrentConditions(
        temperature=raw_current["temperature_2m"],
        apparent_temperature=raw_current["apparent_temperature"],
        humidity=raw_current["relative_humidity_2m"],
        precipitation=raw_current["precipitation"],
        weather_code=raw_current["weather_code"],
        wind_speed=raw_current["wind_speed_10m"],
        wind_direction=raw_current["wind_direction_10m"],
        pressure=raw_current["surface_pressure"],
        is_day=bool(raw_current["is_day"]),
        time=raw_current["time"],
    )

    # ── Hourly — 24 points starting from current hour ─────────────────
    raw_hourly = data["hourly"]
    start = _find_current_hour_index(raw_hourly["time"], raw_current["time"])
    end = start + 24
    hourly = [
        HourlyPoint(
            time=raw_hourly["time"][i],
            temperature=raw_hourly["temperature_2m"][i],
            wind_speed=raw_hourly["wind_speed_10m"][i],
            precipitation_probability=raw_hourly.get(
                "precipitation_probability", [None] * len(raw_hourly["time"])
            )[i],
            weather_code=raw_hourly["weather_code"][i],
        )
        for i in range(start, min(end, len(raw_hourly["time"])))
    ]

    # ── Daily — 7 days ────────────────────────────────────────────────
    raw_daily = data["daily"]
    daily = [
        DailyPoint(
            date=raw_daily["time"][i],
            weather_code=raw_daily["weather_code"][i],
            temperature_max=raw_daily["temperature_2m_max"][i],
            temperature_min=raw_daily["temperature_2m_min"][i],
            precipitation_probability_max=raw_daily.get(
                "precipitation_probability_max", [None] * len(raw_daily["time"])
            )[i],
            sunrise=raw_daily["sunrise"][i],
            sunset=raw_daily["sunset"][i],
        )
        for i in range(len(raw_daily["time"]))
    ]

    return WeatherPayload(
        latitude=data["latitude"],
        longitude=data["longitude"],
        timezone=data.get("timezone", "auto"),
        fetched_at=datetime.now(timezone.utc).isoformat(),
        current=current,
        hourly=hourly,
        daily=daily,
    )