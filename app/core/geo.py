"""
Shared geospatial calculation utilities.
Kept dependency-free (no heavy GDAL/Shapely dependencies required).
"""
import math

EARTH_RADIUS_KM = 6371.0088  # Mean Earth radius in kilometers (IUGG value)


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Computes great-circle distance between two (lat, lng) points in kilometers.
    Inputs are in decimal degrees.
    """
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.asin(min(1.0, math.sqrt(a)))
    return EARTH_RADIUS_KM * c


def haversine_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Computes great-circle distance between two (lat, lng) points in meters."""
    return haversine_km(lat1, lng1, lat2, lng2) * 1000.0


def round_coord(value: float, precision: int = 3) -> float:
    """Rounds a lat/lng coordinate for spatial cache-key bucketing."""
    return round(value, precision)


def get_grid_cache_key(lat: float, lng: float, radius_km: float, precision: int = 2) -> str:
    """
    Rounds coordinates to fixed decimal places (~1.1 km precision at 2 decimals)
    for grid-cell spatial caching.
    """
    return f"{round(lat, precision)}_{round(lng, precision)}_{radius_km}"
