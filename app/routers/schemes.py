"""
Router for Government Schemes (Features 10, 11, 12).
Handles matching, condition-by-condition explanation, catalog listing, and side-by-side comparison.
"""
from fastapi import APIRouter, HTTPException, Query

from app.config import get_settings
from app.schemas.schemes import (
    BusinessProfile,
    ConditionResult,
    ExplanationCondition,
    SchemeAIExplanationResponse,
    SchemeComparisonResponse,
    SchemeExplanation,
    SchemeExplanationResponse,
    SchemeInfo,
    SchemeListResponse,
    SchemeMatchResponse,
    SchemeMatchResult,
)
from app.services import rules_engine
from app.services.schemes_matrix import SchemeMatrixDataError, get_comparison_matrix

router = APIRouter(prefix="/schemes", tags=["Government Schemes"])


@router.get("", response_model=SchemeListResponse, summary="List all government schemes")
def list_schemes():
    """Returns all configured schemes with criteria and disclaimers."""
    settings = get_settings()
    try:
        raw = rules_engine.load_schemes_raw()
    except rules_engine.SchemeDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    schemes = [
        SchemeInfo(
            scheme_id=s["scheme_id"],
            scheme_name=s["scheme_name"],
            description=s.get("description", ""),
            criteria=s.get("criteria", {}),
            disclaimer=s.get("disclaimer", settings.mandatory_disclaimer),
        )
        for s in raw["schemes"]
    ]
    note = raw.get("_meta", {}).get(
        "note",
        "Official scheme eligibility guidelines. Final terms subject to government and lender verification.",
    )
    return SchemeListResponse(schemes=schemes, note=note)


@router.post("/match", response_model=SchemeMatchResponse, summary="Feature 10: Match business profile to schemes")
def match_schemes(profile: BusinessProfile):
    """
    Feature 10 — Deterministic Scheme Matching.
    Evaluates business profile against configured criteria in schemes.json.
    """
    settings = get_settings()
    try:
        raw_results = rules_engine.match_schemes(profile.model_dump())
    except rules_engine.SchemeDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    results = [
        SchemeMatchResult(
            scheme_id=r["scheme_id"],
            scheme_name=r["scheme_name"],
            passed=r["passed"],
            score=r["score"],
            conditions=[ConditionResult(condition=c["condition"], passed=c["passed"]) for c in r["conditions"]],
            disclaimer=r["disclaimer"],
        )
        for r in raw_results
    ]
    matched_ids = [r.scheme_id for r in results if r.passed]

    return SchemeMatchResponse(
        profile=profile,
        results=results,
        matched_scheme_ids=matched_ids,
        mandatory_disclaimer=settings.mandatory_disclaimer,
    )


@router.post("/explain", response_model=SchemeExplanationResponse, summary="Feature 12: Condition-by-condition explanation")
def explain_schemes(profile: BusinessProfile):
    """
    Feature 12 — Scheme Eligibility Explanation.
    Reuses the single deterministic engine to return condition-level pass/fail audit
    with actual vs expected values, designed for direct frontend display or AI/RAG layers.
    """
    settings = get_settings()
    try:
        raw_results = rules_engine.explain_schemes(profile.model_dump())
    except rules_engine.SchemeDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    explanations = [
        SchemeExplanation(
            scheme_id=r["scheme_id"],
            scheme_name=r["scheme_name"],
            passed=r["passed"],
            score=r["score"],
            conditions=[
                ExplanationCondition(
                    condition=c["condition"],
                    passed=c["passed"],
                    actual=c.get("actual"),
                    expected=c.get("expected"),
                )
                for c in r["conditions"]
            ],
            disclaimer=r["disclaimer"],
        )
        for r in raw_results
    ]

    return SchemeExplanationResponse(
        profile=profile,
        explanations=explanations,
        mandatory_disclaimer=settings.mandatory_disclaimer,
    )


@router.post(
    "/explain-ai",
    response_model=SchemeAIExplanationResponse,
    summary="Feature 12 + Gemini AI: Conversational multilingual scheme explanation",
)
def explain_schemes_ai(profile: BusinessProfile, language: str = Query("english", description="Preferred language (e.g., english, hindi, hinglish, marathi)")):
    """
    Combines deterministic condition evaluation with Google Gemini 3.6 Flash.
    Returns both structured condition results and an empathetic natural-language narrative.
    """
    settings = get_settings()
    try:
        raw_results = rules_engine.explain_schemes(profile.model_dump())
    except rules_engine.SchemeDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    explanations = [
        SchemeExplanation(
            scheme_id=r["scheme_id"],
            scheme_name=r["scheme_name"],
            passed=r["passed"],
            score=r["score"],
            conditions=[
                ExplanationCondition(
                    condition=c["condition"],
                    passed=c["passed"],
                    actual=c.get("actual"),
                    expected=c.get("expected"),
                )
                for c in r["conditions"]
            ],
            disclaimer=r["disclaimer"],
        )
        for r in raw_results
    ]

    matched_ids = [r["scheme_id"] for r in raw_results if r.get("passed")]

    from app.services.gemini import explain_scheme_eligibility_ai
    ai_narrative = explain_scheme_eligibility_ai(
        profile=profile.model_dump(),
        evaluations=raw_results,
        language=language,
    )

    return SchemeAIExplanationResponse(
        profile=profile,
        matched_scheme_ids=matched_ids,
        explanations=explanations,
        ai_narrative=ai_narrative,
        language=language,
        mandatory_disclaimer=settings.mandatory_disclaimer,
    )


@router.get("/comparison", response_model=SchemeComparisonResponse, summary="Feature 11: Side-by-side scheme comparison")
def scheme_comparison() -> SchemeComparisonResponse:
    """
    Feature 11 — Scheme Comparison Matrix.
    Returns comparison matrix of PMEGP, PMFME, and MUDRA across business fit, subsidy,
    loan availability, and best-for criteria.
    """
    try:
        return get_comparison_matrix()
    except SchemeMatrixDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
