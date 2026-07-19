from fastapi import APIRouter
from app.services.weather_current_service import get_current_weather
from app.models.historical_weather import HistoricalPeriod
from app.services.weather_historical_service import get_historical_weather

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/current")
async def weather(latitude: float, longitude: float):
    """
    Get the current weather for a given latitude and longitude.
    """
    return await get_current_weather(latitude, longitude)

@router.get("/history")
async def historical_weather(latitude: float, longitude: float, period: HistoricalPeriod):
    """
    Get historical weather for a given latitude and longitude.
    """
    return await get_historical_weather(latitude, longitude, period)