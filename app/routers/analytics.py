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
    MarketBriefRequest,
    MarketBriefResponse,
    ChatAdvisorRequest,
    ChatAdvisorResponse,
)
from app.services.analytics import (
    calculate_demand_supply_gap,
    compute_opportunity_score,
    generate_swot_analysis,
)
from app.services.overpass import query_market_analysis
from app.services.gemini import generate_market_intelligence_brief, chat_with_advisor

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


@router.post(
    "/market-brief",
    response_model=MarketBriefResponse,
    summary="Feature 1/2/5 + Gemini AI: Executive market intelligence brief",
)
def market_brief(request: MarketBriefRequest) -> MarketBriefResponse:
    """
    Synthesizes geospatial POIs, demographic census heuristics, and Gemini 3.6 Flash
    into an executive market opportunity brief for lenders and entrepreneurs.
    """
    geo_data, _ = query_market_analysis(request.lat, request.lng, request.radius_km)
    metrics = geo_data.get("metrics", {})
    pop = geo_data.get("population_snapshot", {}).get("estimated_population", 0)
    total_shops = metrics.get("total_shops", 0)
    colleges = metrics.get("schools_colleges", 0)

    # Opportunity calculation
    opp_resp = compute_opportunity_score(
        OpportunityScoreRequest(
            lat=request.lat,
            lng=request.lng,
            radius_km=request.radius_km,
            category=request.category,
            fixed_cost=20000.0,
            profit_per_unit=100.0,
        )
    )

    summary = generate_market_intelligence_brief(
        category=request.category,
        population=pop,
        shops=total_shops,
        colleges=colleges,
        opportunity_score=opp_resp.overall_opportunity_score,
    )

    return MarketBriefResponse(
        category=request.category,
        location={"lat": request.lat, "lng": request.lng},
        radius_km=request.radius_km,
        estimated_population=pop,
        total_shops=total_shops,
        colleges=colleges,
        opportunity_score=opp_resp.overall_opportunity_score,
        grade=opp_resp.grade,
        executive_summary=summary,
    )


@router.post(
    "/chat",
    response_model=ChatAdvisorResponse,
    summary="Conversational Mitra AI Advisor powered by Google Gemini",
)
def chat_advisor(request: ChatAdvisorRequest) -> ChatAdvisorResponse:
    """
    Real-time conversational thinking advisor for Indian micro-entrepreneurs.
    Grounds answers in live OpenStreetMap POIs, population, competitors, break-even math, and schemes.
    """
    answer = chat_with_advisor(user_message=request.message, context=request.context)
    return ChatAdvisorResponse(response=answer)

