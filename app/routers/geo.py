"""
Router for Geospatial & Population Engine (Features 1 & 2).
"""
from fastapi import APIRouter
from app.schemas.geo import MarketAnalysisRequest, MarketAnalysisResponse
from app.services.overpass import query_market_analysis

router = APIRouter(tags=["Geospatial & Population Engine"])


@router.post("/market-analysis", response_model=MarketAnalysisResponse, summary="Analyze market radius and population")
@router.post("/geo/market-analysis", response_model=MarketAnalysisResponse, include_in_schema=False)
async def analyze_market(payload: MarketAnalysisRequest):
    """
    Features 1 & 2 — Spatial Extraction & Demographic Estimation.
    Queries amenities, shops, and settlements within the target radius (5km or 10km)
    via OpenStreetMap Overpass API, calculates population heuristics, and caches responses.
    """
    data, source = query_market_analysis(payload.lat, payload.lng, payload.radius_km)
    return MarketAnalysisResponse(
        status="success",
        source=source,
        data=data,
    )
