"""
Analytics & AI/ML Service (Features 4, 5, 6).
Implements:
- Feature 4: Demand-Supply Gap Detection
- Feature 5: Hyperlocal Opportunity Scoring
- Feature 6: Factual Grounded SWOT Analysis (with optional Gemini LLM synthesis)
"""
import logging
from typing import Dict, List, Optional
import httpx

from app.config import get_settings
from app.schemas.analytics import (
    DemandSupplyGapRequest,
    DemandSupplyGapResponse,
    OpportunityFactor,
    OpportunityScoreRequest,
    OpportunityScoreResponse,
    SWOTAnalysisRequest,
    SWOTAnalysisResponse,
)
from app.services.breakeven import calculate_breakeven_units
from app.services.competitor import get_competitors
from app.services.overpass import query_market_analysis
from app.schemas.competitor import CompetitorQuery

logger = logging.getLogger("analytics_service")

# Benchmark ideal population served per single retail unit
CATEGORY_BENCHMARKS: Dict[str, int] = {
    "dairy": 2500,
    "grocery": 800,
    "kirana": 800,
    "stationery": 3000,
    "mobile_repair": 3500,
    "electronics": 4500,
    "food_processing": 5000,
    "restaurant": 2000,
    "pharmacy": 3500,
    "hardware": 4000,
    "salon": 2200,
    "bakery": 3500,
}
DEFAULT_BENCHMARK = 2000


def calculate_demand_supply_gap(request: DemandSupplyGapRequest) -> DemandSupplyGapResponse:
    """
    Feature 4 — Demand-Supply Gap Detection.
    Compares population-per-shop ratio against benchmark thresholds to identify unmet demand.
    """
    cat = request.category.strip().lower()
    benchmark = request.benchmark_pop_per_shop or CATEGORY_BENCHMARKS.get(cat, DEFAULT_BENCHMARK)

    active_competitors = request.competitor_count
    # Calculate effective population per existing shop
    current_ratio = request.estimated_population / max(active_competitors, 1)

    ratio_multiple = current_ratio / benchmark

    if active_competitors == 0 or ratio_multiple >= 1.6:
        gap_status = "High Unmet Demand (Underserved)"
        unmet_score = min(100.0, round(ratio_multiple * 50.0, 1))
        recommendation = (
            f"Strong green-light opportunity for {request.category.title()}. "
            f"The local customer base of {request.estimated_population:,} is significantly underserved."
        )
    elif ratio_multiple >= 0.9:
        gap_status = "Balanced Market"
        unmet_score = round(ratio_multiple * 55.0, 1)
        recommendation = (
            f"Moderate market balance for {request.category.title()}. "
            "Success depends on competitive pricing, product differentiation, and service quality."
        )
    else:
        gap_status = "High Competition (Saturated)"
        unmet_score = max(10.0, round(ratio_multiple * 50.0, 1))
        recommendation = (
            f"Caution advised for {request.category.title()}. "
            f"{active_competitors} existing competitors already serve this radius. Differentiate sharply."
        )

    return DemandSupplyGapResponse(
        category=request.category,
        estimated_population=request.estimated_population,
        competitor_count=active_competitors,
        current_pop_per_shop=round(current_ratio, 1),
        benchmark_pop_per_shop=benchmark,
        gap_status=gap_status,
        unmet_demand_score=min(100.0, max(0.0, unmet_score)),
        recommendation=recommendation,
    )


def compute_opportunity_score(request: OpportunityScoreRequest) -> OpportunityScoreResponse:
    """
    Feature 5 — Hyperlocal Opportunity Scoring.
    Synthesizes Geo-Data POIs, Competitor saturation, and financial feasibility into a composite index.
    """
    # 1. Fetch geo demographics
    geo_data, _ = query_market_analysis(request.lat, request.lng, request.radius_km)
    pop_snapshot = geo_data.get("population_snapshot", {})
    population = pop_snapshot.get("estimated_population", 10000)

    # 2. Fetch competitors
    comp_resp = get_competitors(
        CompetitorQuery(
            category=request.category,
            lat=request.lat,
            lng=request.lng,
            radius_km=request.radius_km,
        )
    )
    competitors_count = comp_resp.count

    # 3. Calculate break-even
    be_units = calculate_breakeven_units(request.fixed_cost, request.profit_per_unit)

    # 4. Score Factors (Weights: Demand-Supply: 40%, Financial Feasibility: 35%, Demographic Scale: 25%)
    # Factor A: Demand-Supply
    gap_info = calculate_demand_supply_gap(
        DemandSupplyGapRequest(
            category=request.category,
            estimated_population=population,
            competitor_count=competitors_count,
        )
    )
    factor_a_score = gap_info.unmet_demand_score

    # Factor B: Financial Viability (lower break-even units vs expected market size)
    # If breakeven is achievable in < 15% of estimated population, score is high
    be_ratio = be_units / max(population, 1)
    if be_ratio <= 0.05:
        factor_b_score = 95.0
    elif be_ratio <= 0.15:
        factor_b_score = 80.0
    elif be_ratio <= 0.30:
        factor_b_score = 60.0
    else:
        factor_b_score = 35.0

    # Factor C: Demographic Scale
    if population >= 20000:
        factor_c_score = 90.0
    elif population >= 8000:
        factor_c_score = 75.0
    else:
        factor_c_score = 55.0

    weighted_total = (factor_a_score * 0.40) + (factor_b_score * 0.35) + (factor_c_score * 0.25)
    overall_score = round(min(100.0, max(0.0, weighted_total)), 1)

    if overall_score >= 80.0:
        grade = "Excellent (Grade A)"
        verdict = "Outstanding hyperlocal expansion location. High demand gap and favorable economics."
    elif overall_score >= 65.0:
        grade = "Good (Grade B)"
        verdict = "Viable opportunity with sound fundamentals. Manage operating expenses carefully."
    elif overall_score >= 50.0:
        grade = "Moderate (Grade C)"
        verdict = "Moderate potential. Recommend niche specialization to stand out against rivals."
    else:
        grade = "High Risk (Grade D)"
        verdict = "High commercial risk due to competition density and high break-even threshold."

    factors = [
        OpportunityFactor(
            factor_name="Demand-Supply Gap",
            weight=0.40,
            raw_score=factor_a_score,
            weighted_score=round(factor_a_score * 0.40, 1),
            explanation=f"Market status is '{gap_info.gap_status}' with {competitors_count} existing outlets.",
        ),
        OpportunityFactor(
            factor_name="Financial Viability",
            weight=0.35,
            raw_score=factor_b_score,
            weighted_score=round(factor_b_score * 0.35, 1),
            explanation=f"Requires {be_units:,.0f} units/month to break even at ₹{request.profit_per_unit:,.0f} margin.",
        ),
        OpportunityFactor(
            factor_name="Demographic Scale",
            weight=0.25,
            raw_score=factor_c_score,
            weighted_score=round(factor_c_score * 0.25, 1),
            explanation=f"Estimated catchment population of {population:,} customers in {request.radius_km} km radius.",
        ),
    ]

    return OpportunityScoreResponse(
        category=request.category,
        location={"lat": request.lat, "lng": request.lng},
        radius_km=request.radius_km,
        overall_opportunity_score=overall_score,
        grade=grade,
        factors=factors,
        summary_verdict=verdict,
    )


def generate_swot_analysis(request: SWOTAnalysisRequest) -> SWOTAnalysisResponse:
    """
    Feature 6 — Factual Grounded SWOT Analysis.
    Generates Strengths, Weaknesses, Opportunities, and Threats anchored in real geo/business metrics.
    """
    settings = get_settings()

    # Rule-grounded deterministic facts
    strengths = [
        f"Captive local customer base of {request.estimated_population:,} residents in target area.",
        f"Unit contribution margin of ₹{request.profit_per_unit:,.2f} provides positive operating leverage.",
    ]
    if request.competitor_count <= 2:
        strengths.append(f"Favorable competitive density with only {request.competitor_count} direct competitor(s).")

    weaknesses = [
        f"Fixed monthly overhead of ₹{request.fixed_cost:,.2f} requires {request.breakeven_units:,.0f} units to reach break-even.",
        "Initial lack of localized brand awareness and customer footfall habit.",
    ]
    if request.breakeven_units > (request.estimated_population * 0.15):
        weaknesses.append("Break-even unit volume represents a substantial share of total local population.")

    opportunities = [
        f"Opportunity to introduce modernized {request.category.title()} services with digital payments (UPI/WhatsApp).",
        "Eligible for credit-linked government subsidy schemes (e.g., PMEGP, PMFME, MUDRA).",
    ]
    if request.nearest_competitor_km and request.nearest_competitor_km > 1.5:
        opportunities.append(
            f"Nearest direct competitor is {request.nearest_competitor_km} km away, leaving an accessible geographic vacuum."
        )

    threats = [
        "Sudden escalation in raw material or rental costs impacting unit profit margin.",
        "Cash flow delays and customer credit defaults during seasonal lulls.",
    ]
    if request.competitor_count >= 5:
        threats.append("Price wars from entrenched local shops with established distributor relationships.")

    strategic_advice = (
        f"Focus on rapid customer acquisition to clear the {request.breakeven_units:,.0f} unit break-even hurdle. "
        "Leverage government schemes like MUDRA/PMEGP to subsidize initial capital expenditures."
    )

    # Optional Gemini AI enhancement if API key is present
    grounding_source = "Deterministic Spatial Grounding"
    if settings.gemini_api_key:
        try:
            # We can invoke Gemini API to enrich the strategic advice
            prompt = (
                f"You are a hyperlocal MSME consultant for Vyaparmitra. "
                f"Business: {request.category}. Population: {request.estimated_population}. "
                f"Competitors: {request.competitor_count}. Fixed Cost: {request.fixed_cost}. "
                f"Break-even: {request.breakeven_units} units. "
                f"Provide a concise 2-sentence actionable growth tip for the business owner."
            )
            # Safe call with timeout
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            res = httpx.post(url, json=payload, timeout=8.0)
            if res.status_code == 200:
                ai_text = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                strategic_advice = f"{strategic_advice} [AI Insight: {ai_text}]"
                grounding_source = f"Hybrid (Spatial Grounding + {settings.gemini_model})"
        except Exception as e:
            logger.debug("Gemini API call skipped: %s", e)

    return SWOTAnalysisResponse(
        category=request.category,
        strengths=strengths,
        weaknesses=weaknesses,
        opportunities=opportunities,
        threats=threats,
        strategic_advice=strategic_advice,
        grounding_source=grounding_source,
    )
