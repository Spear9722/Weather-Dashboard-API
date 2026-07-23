import asyncio
import logging
import os

from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect

from app.core.cache import TTLCache
from app.models.weather import GeocodeResult, WeatherPayload
from app.services.weather_current_service import get_current_weather
from app.services.weather_geocode_service import reverse_geocode, search_locations

logger = logging.getLogger("weather_api")

router = APIRouter(prefix="/api", tags=["Weather"])

# Shared cache — one instance for the lifetime of the app
_cache = TTLCache(ttl_seconds=55.0)

MIN_INTERVAL = 15
MAX_INTERVAL = 300
DEFAULT_INTERVAL = 60


def _cache_key(lat: float, lon: float) -> str:
    return f"{round(lat, 2)}:{round(lon, 2)}"


# ── GET /api/health ──────────────────────────────────────────────────────────

@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


# ── GET /api/geocode ─────────────────────────────────────────────────────────

@router.get("/geocode", response_model=list[GeocodeResult])
async def geocode(q: str = Query(..., min_length=1, max_length=100)):
    """City search — called on every keystroke in the frontend search bar."""
    try:
        return await search_locations(q)
    except Exception as exc:
        logger.warning("Geocode failed for %r: %s", q, exc)
        raise HTTPException(status_code=502, detail="Geocoding service unavailable")


# ── GET /api/geocode/reverse ─────────────────────────────────────────────────

@router.get("/geocode/reverse", response_model=GeocodeResult)
async def geocode_reverse(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    """Reverse geocode — called when the user presses 'Use my location'."""
    try:
        return await reverse_geocode(lat, lon)
    except Exception as exc:
        logger.warning("Reverse geocode failed for %s,%s: %s", lat, lon, exc)
        raise HTTPException(status_code=502, detail="Reverse geocoding unavailable")


# ── GET /api/weather ─────────────────────────────────────────────────────────

@router.get("/weather", response_model=WeatherPayload)
async def weather(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    """One-shot weather payload — used for testing and as a WebSocket fallback."""
    key = _cache_key(lat, lon)
    try:
        return await _cache.get_or_fetch(key, lambda: get_current_weather(lat, lon))
    except Exception as exc:
        logger.warning("Weather fetch failed for %s: %s", key, exc)
        raise HTTPException(status_code=502, detail="Weather service unavailable")


# ── WS /ws/weather ───────────────────────────────────────────────────────────

@router.websocket("/ws/weather")
async def ws_weather(
    websocket: WebSocket,
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    interval: int = Query(DEFAULT_INTERVAL),
):
    """
    Live weather channel. Pushes a fresh WeatherPayload every `interval`
    seconds for as long as the client stays connected.
    """
    interval = max(MIN_INTERVAL, min(MAX_INTERVAL, interval))
    await websocket.accept()
    key = _cache_key(lat, lon)

    try:
        while True:
            try:
                payload = await _cache.get_or_fetch(
                    key, lambda: get_current_weather(lat, lon)
                )
                await websocket.send_json(
                    {"type": "update", "data": payload.model_dump()}
                )
            except Exception as exc:
                logger.warning("WS push failed for %s: %s", key, exc)
                await websocket.send_json(
                    {"type": "error", "message": "Temporarily unable to reach weather service."}
                )

            await asyncio.sleep(interval)

    except WebSocketDisconnect:
        logger.info("Client disconnected from %s", key)