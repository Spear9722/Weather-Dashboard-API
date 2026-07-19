from fastapi import FastAPI

from app.api.weather import router as weather_router

app = FastAPI(
    title="Weather Dashboard API", 
    description="Weather data aggregation service",
    version="1.0.0"
)

app.include_router(weather_router)

@app.get("/")
async def root():
    return {
        "status": "running",
        "service": "weather-api"
    }