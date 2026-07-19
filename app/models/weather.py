from pydantic import BaseModel

class Weather(BaseModel):
    location: str
    temperature: float
    humidity: int | None
    wind_speed: str
    description: str
