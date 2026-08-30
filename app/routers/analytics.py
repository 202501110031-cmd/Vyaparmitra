"""
Router for AI & Analytics Features (Features 4, 5, 6).
- Demand-Supply Gap Detection
- Hyperlocal Opportunity Scoring
- Factual Grounded SWOT Analysis
"""
from fastapi import APIRouter

from app.schemas.analytics import (
    DemandSupplyGapRequest,
    DemandSupplyGapResponse,
    OpportunityScoreRequest,
    OpportunityScoreResponse,
    SWOTAnalysisRequest,
    SWOTAnalysisResponse,
)
from app.services.analytics import (
    calculate_demand_supply_gap,
    compute_opportunity_score,
    generate_swot_analysis,
)

router = APIRouter(prefix="/analytics", tags=["AI / Analytics Engine"])


@router.post(
    "/gap-analysis",
    response_model=DemandSupplyGapResponse,
    summary="Feature 4: Detect demand-supply gap and unmet retail capacity",
)
def demand_supply_gap(request: DemandSupplyGapRequest) -> DemandSupplyGapResponse:
    """
    Feature 4 — Demand-Supply Gap Detection.
    Compares local population to competitor saturation against category benchmarks.
    """
    return calculate_demand_supply_gap(request)


@router.post(
    "/opportunity-score",
    response_model=OpportunityScoreResponse,
    summary="Feature 5: Hyperlocal opportunity composite score (0-100)",
)
def opportunity_score(request: OpportunityScoreRequest) -> OpportunityScoreResponse:
    """
    Feature 5 — Opportunity Scoring.
    Synthesizes live Overpass POIs, competitor density, and break-even economics.
    """
    return compute_opportunity_score(request)


@router.post(
    "/swot",
    response_model=SWOTAnalysisResponse,
    summary="Feature 6: Grounded SWOT analysis with strategic advice",
)
def swot_analysis(request: SWOTAnalysisRequest) -> SWOTAnalysisResponse:
    """
    Feature 6 — Factual Grounded SWOT Analysis.
    Generates tailored Strengths, Weaknesses, Opportunities, and Threats anchored
    in population figures, competitors, and break-even economics.
    """
    return generate_swot_analysis(request)
