"""
Router for Break-Even Analysis (Feature 8).
"""
from fastapi import APIRouter, HTTPException

from app.schemas.breakeven import BreakEvenRequest, BreakEvenResponse
from app.services.breakeven import InvalidBreakEvenInput, compute_breakeven

router = APIRouter(prefix="/breakeven", tags=["Break-Even Analysis"])


@router.post("", response_model=BreakEvenResponse, summary="Compute break-even units and projection")
def breakeven(request: BreakEvenRequest) -> BreakEvenResponse:
    """
    Feature 8 — Break-Even Analysis.
    Calculates units needed to cover fixed overhead based on unit profit margin.
    Optionally returns 6-month ramp projection for visualization charts.
    """
    try:
        return compute_breakeven(request)
    except InvalidBreakEvenInput as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
