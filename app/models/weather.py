from typing import Optional
from pydantic import BaseModel


class CurrentConditions(BaseModel):
    temperature: float           # °C — frontend converts to °F if needed
    apparent_temperature: float  # °C
    humidity: float              # %
    precipitation: float         # mm
    weather_code: int            # WMO code
    wind_speed: float            # km/h
    wind_direction: float        # degrees
    pressure: float              # hPa
    is_day: bool
    time: str                    # ISO 8601 local time


class HourlyPoint(BaseModel):
    time: str
    temperature: float           # °C
    wind_speed: float            # km/h
    precipitation_probability: Optional[float] = None  # %
    weather_code: int


class DailyPoint(BaseModel):
    date: str                    # YYYY-MM-DD
    weather_code: int
    temperature_max: float       # °C
    temperature_min: float       # °C
    precipitation_probability_max: Optional[float] = None  # %
    sunrise: str                 # ISO 8601 local time
    sunset: str                  # ISO 8601 local time


class WeatherPayload(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    fetched_at: str              # ISO 8601 UTC
    current: CurrentConditions
    hourly: list[HourlyPoint]    # 24 points from current hour
    daily: list[DailyPoint]      # 7 days


class GeocodeResult(BaseModel):
    name: str
    admin1: Optional[str] = None   # state / province
    country: Optional[str] = None
    latitude: float
    longitude: float
    timezone: Optional[str] = None