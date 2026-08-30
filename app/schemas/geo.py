"""
Pydantic models for Geospatial & Population Engine (Features 1 & 2).
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class Coordinates(BaseModel):
    lat: float
    lng: float


class MarketAnalysisRequest(BaseModel):
    lat: float = Field(..., description="Latitude of the center point", ge=-90.0, le=90.0)
    lng: float = Field(..., description="Longitude of the center point", ge=-180.0, le=180.0)
    radius_km: float = Field(default=5.0, description="Radius in km (standard: 5.0 or 10.0)", gt=0)


class PopulationSnapshot(BaseModel):
    estimated_population: int
    data_year: int = 2024
    label: str = "Estimated Population (Census/Spatial Proxy)"


class MarketMetrics(BaseModel):
    total_shops: int
    schools_colleges: int
    settlements_count: int
    total_pois_analysed: int


class POIItem(BaseModel):
    id: Optional[int | str] = None
    lat: float
    lng: float
    name: str
    category: str
    shop_type: Optional[str] = None
    amenity_type: Optional[str] = None
    distance_meters: Optional[float] = None


class MarketAnalysisData(BaseModel):
    center_coordinates: Coordinates
    radius_km: float
    population_snapshot: PopulationSnapshot
    metrics: MarketMetrics
    pois: List[POIItem]


class MarketAnalysisResponse(BaseModel):
    status: str
    source: Optional[str] = None
    data: MarketAnalysisData
