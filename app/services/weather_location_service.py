import httpx

async def get_location(latitude: float,longitude: float):
    """
    Get the location information for a given latitude and longitude.
    """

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