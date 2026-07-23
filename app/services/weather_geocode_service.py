import httpx
from app.models.weather import GeocodeResult

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"


async def search_locations(query: str, count: int = 6) -> list[GeocodeResult]:
    """Forward geocode: city name → list of matching locations."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            GEOCODE_URL,
            params={"name": query, "count": count, "language": "en", "format": "json"},
        )
        response.raise_for_status()
        data = response.json()

    results = []
    for item in data.get("results") or []:
        results.append(
            GeocodeResult(
                name=item["name"],
                admin1=item.get("admin1"),
                country=item.get("country"),
                latitude=item["latitude"],
                longitude=item["longitude"],
                timezone=item.get("timezone"),
            )
        )
    return results


async def reverse_geocode(latitude: float, longitude: float) -> GeocodeResult:
    """Reverse geocode: coordinates → city name."""
    headers = {"User-Agent": "weather-dashboard/1.0"}
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            NOMINATIM_URL,
            params={"lat": latitude, "lon": longitude, "format": "json"},
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()

    address = data.get("address", {})
    city = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or "Unknown"
    )
    state = address.get("state")
    country = address.get("country")
    label = ", ".join(filter(None, [city, state, country]))

    return GeocodeResult(
        name=city,
        admin1=state,
        country=country,
        latitude=latitude,
        longitude=longitude,
        timezone=None,
    )