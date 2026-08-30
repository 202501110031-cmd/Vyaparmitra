"""
Pydantic models for Competitor Mapping (Feature 3).
"""
from typing import List
from pydantic import BaseModel, Field


class CompetitorQuery(BaseModel):
    category: str = Field(..., min_length=1, examples=["dairy", "grocery", "salon", "pharmacy"])
    lat: float = Field(..., ge=-90.0, le=90.0, description="Center latitude")
    lng: float = Field(..., ge=-180.0, le=180.0, description="Center longitude")
    radius_km: float = Field(default=5.0, gt=0, le=50.0, description="Search radius in km")


class Competitor(BaseModel):
    name: str
    lat: float
    lng: float
    distance_km: float


class CompetitorResponse(BaseModel):
    category: str
    count: int
    competitors: List[Competitor]
