"""
Pydantic models for AI/Analytics Lead features (Features 4, 5, 6):
- Demand-Supply Gap Detection
- Hyperlocal Opportunity Scoring
- Factual Grounded SWOT Analysis
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DemandSupplyGapRequest(BaseModel):
    category: str = Field(..., description="Business category, e.g. 'dairy', 'grocery', 'salon'")
    estimated_population: int = Field(..., gt=0, description="Estimated population in target radius")
    competitor_count: int = Field(..., ge=0, description="Existing competitors of this category")
    benchmark_pop_per_shop: Optional[int] = Field(
        default=None, description="Ideal population per shop ratio (optional fallback based on category)"
    )


class DemandSupplyGapResponse(BaseModel):
    category: str
    estimated_population: int
    competitor_count: int
    current_pop_per_shop: float
    benchmark_pop_per_shop: int
    gap_status: str  # High Demand / Underserved, Balanced, Over-saturated
    unmet_demand_score: float  # 0 to 100
    recommendation: str


class OpportunityScoreRequest(BaseModel):
    lat: float
    lng: float
    radius_km: float = 5.0
    category: str
    fixed_cost: float
    profit_per_unit: float
    target_monthly_sales: Optional[float] = None


class OpportunityFactor(BaseModel):
    factor_name: str
    weight: float
    raw_score: float
    weighted_score: float
    explanation: str


class OpportunityScoreResponse(BaseModel):
    category: str
    location: Dict[str, float]
    radius_km: float
    overall_opportunity_score: float  # 0 to 100
    grade: str  # Excellent (A), Good (B), Moderate (C), High Risk (D)
    factors: List[OpportunityFactor]
    summary_verdict: str


class SWOTAnalysisRequest(BaseModel):
    category: str
    location_name: Optional[str] = "Selected Locality"
    estimated_population: int
    competitor_count: int
    nearest_competitor_km: Optional[float] = None
    fixed_cost: float
    profit_per_unit: float
    breakeven_units: float


class SWOTAnalysisResponse(BaseModel):
    category: str
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    strategic_advice: str
    grounding_source: str  # Deterministic spatial heuristic / Gemini GenAI


class MarketBriefRequest(BaseModel):
    category: str
    lat: float
    lng: float
    radius_km: float = 5.0


class MarketBriefResponse(BaseModel):
    category: str
    location: Dict[str, float]
    radius_km: float
    estimated_population: int
    total_shops: int
    colleges: int
    opportunity_score: float
    grade: str
    executive_summary: str


class ChatAdvisorRequest(BaseModel):
    message: str = Field(..., description="Entrepreneur's query or prompt")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Current geospatial, competitor and financial metrics")


class ChatAdvisorResponse(BaseModel):
    response: str
    status: str = "success"
