# NAZAR OS - Location Geocoding Module
# Resolves coordinate strings to structured sector addresses using Google Maps Geocoding API.

import os
import logging
import httpx
from typing import Optional

logger = logging.getLogger("nazar-os-geocoding")


async def geocode_coordinates(lat_lng_str: str) -> Optional[str]:
    """
    Calls Google Maps Geocoding API to resolve coordinates (lat,lng) to a sector or street address.
    """
    if not lat_lng_str or "," not in lat_lng_str:
        return None
        
    import config
    api_key = config.GOOGLE_GEOCODING_API_KEY or os.environ.get("GOOGLE_MAPS_KEY") or os.environ.get("GOOGLE_ROUTES_KEY")
    if not api_key or api_key in ("YOUR_GOOGLE_ROUTES_KEY", "YOUR_KEY", "YOUR_GOOGLE_GEOCODING_API_KEY"):
        logger.warning("Google Geocoding: API key is not configured. Skipping geocoding.")
        return None
        
    try:
        parts = lat_lng_str.split(",")
        lat = float(parts[0].strip())
        lng = float(parts[1].strip())
    except ValueError:
        logger.warning(f"Google Geocoding: Invalid coordinates format: {lat_lng_str}")
        return None
        
    return await _execute_geocode_request(lat, lng, api_key)


async def _execute_geocode_request(lat: float, lng: float, api_key: str) -> Optional[str]:
    """Helper to perform geocoding API network request (under 50 lines)."""
    url = f"https://maps.googleapis.com/maps/api/geocode/json?latlng={lat},{lng}&key={api_key}"
    logger.info(f"Google Geocoding: Resolving coordinates ({lat}, {lng})...")
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "OK" and data.get("results"):
                return _parse_geocode_results(data["results"])
            logger.warning(f"Google Geocoding failed with status: {data.get('status')}")
    except Exception as e:
        logger.error(f"Google Geocoding API call encountered an error: {e}")
    return None


def _parse_geocode_results(results: list) -> Optional[str]:
    """Helper to parse neighborhood/political sector name (under 50 lines)."""
    for res in results:
        for comp in res.get("address_components", []):
            types = comp.get("types", [])
            if any(t in types for t in ("sublocality", "neighborhood", "political")):
                name = comp.get("long_name", "")
                if "sector" in name.lower() or any(f"{c}-" in name.upper() for c in "ABCDEFGHIKLMNOPQR"):
                    logger.info(f"Google Geocoding: Resolved neighborhood to: {name}")
                    return name
                    
    # Fallback to the first formatted address
    formatted = results[0].get("formatted_address", "")
    logger.info(f"Google Geocoding: Resolved to formatted address: {formatted}")
    return formatted
