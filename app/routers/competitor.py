"""
Router for Competitor Mapping (Feature 3).
"""
from fastapi import APIRouter, HTTPException

from app.schemas.competitor import CompetitorQuery, CompetitorResponse
from app.services.competitor import OverpassError, get_competitors

router = APIRouter(prefix="/competitors", tags=["Competitor Mapping"])


@router.post("", response_model=CompetitorResponse, summary="Find nearby competitors for a category")
def find_competitors(query: CompetitorQuery) -> CompetitorResponse:
    """
    Feature 3 — Competitor Mapping.
    Returns nearby businesses matching the given category within radius_km,
    sorted by distance ascending with caching.
    """
    try:
        return get_competitors(query)
    except OverpassError as exc:
        raise HTTPException(
            status_code=502, detail=f"Upstream map data source failed: {exc}"
        ) from exc
