from fastapi import APIRouter
from app.services.weather_service import get_current_weather

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/current")
async def weather(latitude: float, longitude: float):
    """
    Get the current weather for a given latitude and longitude.
    """
    return await get_current_weather(latitude, longitude)