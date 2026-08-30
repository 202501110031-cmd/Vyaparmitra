"""
Competitor Mapping Service (Feature 3).
Maps business categories to OpenStreetMap tags, searches within radius,
calculates distances, and caches results.
"""
from typing import Dict, List, Optional, Tuple
import httpx

from app.config import get_settings
from app.core.cache import competitor_cache
from app.core.geo import haversine_km, round_coord
from app.schemas.competitor import Competitor, CompetitorQuery, CompetitorResponse


class OverpassError(RuntimeError):
    """Raised when the Overpass API is unreachable or returns malformed data."""


# Category -> list of (osm_key, osm_value) tag pairs
CATEGORY_TAGS: Dict[str, List[Tuple[str, str]]] = {
    "dairy": [("shop", "dairy"), ("shop", "farm")],
    "grocery": [("shop", "grocery"), ("shop", "supermarket"), ("shop", "convenience")],
    "kirana": [("shop", "grocery"), ("shop", "convenience")],
    "stationery": [("shop", "stationery"), ("shop", "books")],
    "mobile_repair": [("shop", "mobile_phone"), ("craft", "electronics_repair")],
    "electronics": [("shop", "electronics")],
    "food_processing": [("craft", "food"), ("shop", "food")],
    "restaurant": [("amenity", "restaurant"), ("amenity", "fast_food")],
    "pharmacy": [("amenity", "pharmacy"), ("shop", "chemist")],
    "hardware": [("shop", "hardware"), ("shop", "doityourself")],
    "salon": [("shop", "hairdresser"), ("shop", "beauty")],
    "bakery": [("shop", "bakery")],
}

# Free-text fallback name hints for loose keyword match
CATEGORY_NAME_HINTS: Dict[str, List[str]] = {
    "dairy": ["dairy", "milk"],
    "grocery": ["grocery", "kirana", "general store"],
    "kirana": ["kirana", "grocery"],
    "mobile_repair": ["mobile repair", "phone repair"],
    "food_processing": ["food processing", "food products"],
}


def resolve_category(category: str) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Return (tag_pairs, name_hints) for a category with safe fallback."""
    cat_norm = category.strip().lower()
    tags = CATEGORY_TAGS.get(cat_norm)
    hints = CATEGORY_NAME_HINTS.get(cat_norm, [cat_norm])
    if tags is None:
        tags = [("shop", cat_norm)]
    return tags, hints


def build_competitor_query(category: str, lat: float, lng: float, radius_km: float) -> str:
    """Builds Overpass QL query for nodes and ways matching the category's tags."""
    radius_m = int(radius_km * 1000)
    tag_pairs, _ = resolve_category(category)

    clauses = []
    for key, value in tag_pairs:
        clauses.append(f'node["{key}"="{value}"](around:{radius_m},{lat},{lng});')
        clauses.append(f'way["{key}"="{value}"](around:{radius_m},{lat},{lng});')

    body = "\n  ".join(clauses)
    return f"""
[out:json][timeout:25];
(
  {body}
);
out center tags;
""".strip()


def fetch_competitors_raw(
    category: str, lat: float, lng: float, radius_km: float
) -> List[dict]:
    """
    Query Overpass API and return raw 'elements'.
    Seam for mocking in unit tests.
    """
    settings = get_settings()
    query = build_competitor_query(category, lat, lng, radius_km)
    headers = {}
    if settings.overpass_api_key:
        headers["X-API-Key"] = settings.overpass_api_key

    try:
        response = httpx.post(
            settings.overpass_base_url,
            data={"data": query},
            headers=headers,
            timeout=settings.overpass_timeout_seconds,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise OverpassError(f"Overpass API request failed: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise OverpassError("Overpass API returned non-JSON response") from exc

    elements = payload.get("elements")
    if elements is None:
        raise OverpassError("Overpass API response missing 'elements'")
    return elements


def _element_to_competitor(element: dict, lat: float, lng: float) -> Optional[Competitor]:
    """Convert one raw Overpass element into a Competitor, or None if lacking coordinates."""
    if "lat" in element and "lon" in element:
        el_lat, el_lng = element["lat"], element["lon"]
    elif "center" in element:
        el_lat, el_lng = element["center"]["lat"], element["center"]["lon"]
    else:
        return None

    tags = element.get("tags", {})
    name = tags.get("name") or f"Unnamed {tags.get('shop') or tags.get('amenity') or 'business'}"
    distance = haversine_km(lat, lng, el_lat, el_lng)

    return Competitor(
        name=name,
        lat=round(el_lat, 6),
        lng=round(el_lng, 6),
        distance_km=round(distance, 3)
    )


def _cache_key(query: CompetitorQuery) -> tuple:
    settings = get_settings()
    precision = settings.cache_coord_precision
    return (
        query.category.strip().lower(),
        round_coord(query.lat, precision),
        round_coord(query.lng, precision),
        round(query.radius_km, 1),
    )


def get_competitors(query: CompetitorQuery) -> CompetitorResponse:
    """Fetch or retrieve cached competitor data for the given category/location."""
    settings = get_settings()
    key = _cache_key(query)

    def _fetch() -> List[dict]:
        return fetch_competitors_raw(
            category=query.category,
            lat=query.lat,
            lng=query.lng,
            radius_km=query.radius_km,
        )

    try:
        raw_elements = competitor_cache.get_or_set(
            key, ttl_seconds=settings.competitor_cache_ttl_seconds, factory=_fetch
        )
    except Exception as exc:
        # If upstream fails and no cache, fallback gracefully with demo data if in demo mode
        if settings.demo_mode:
            raw_elements = [
                {
                    "lat": query.lat + 0.004,
                    "lon": query.lng + 0.003,
                    "tags": {"name": f"Demo {query.category.title()} Hub A", "shop": query.category}
                },
                {
                    "lat": query.lat - 0.006,
                    "lon": query.lng - 0.005,
                    "tags": {"name": f"Demo {query.category.title()} Store B", "shop": query.category}
                }
            ]
        else:
            raise

    competitors = [
        c
        for c in (_element_to_competitor(el, query.lat, query.lng) for el in raw_elements)
        if c is not None
    ]
    competitors.sort(key=lambda c: c.distance_km)

    return CompetitorResponse(
        category=query.category,
        count=len(competitors),
        competitors=competitors,
    )
