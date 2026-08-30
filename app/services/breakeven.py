"""
Break-Even Analysis Service (Feature 8).
Calculates break-even unit volume and projects 6-month recovery trajectories.
"""
from typing import List, Optional

from app.schemas.breakeven import BreakEvenRequest, BreakEvenResponse, ProjectionPoint

PROJECTION_MONTHS = 6


class InvalidBreakEvenInput(ValueError):
    """Raised when margin or cost inputs violate financial business logic."""


def calculate_breakeven_units(fixed_cost: float, profit_per_unit: float) -> float:
    """
    Computes break-even units: fixed_cost / profit_per_unit.
    Raises InvalidBreakEvenInput if profit_per_unit <= 0.
    """
    if profit_per_unit <= 0:
        raise InvalidBreakEvenInput("profit_per_unit must be strictly greater than 0")
    if fixed_cost <= 0:
        raise InvalidBreakEvenInput("fixed_cost must be strictly greater than 0")
    return fixed_cost / profit_per_unit


def build_projection(
    breakeven_units: float, monthly_sales_estimate: Optional[float] = None
) -> List[ProjectionPoint]:
    """
    Constructs a 6-month cumulative sales projection.
    """
    monthly_rate = (
        monthly_sales_estimate
        if monthly_sales_estimate
        else breakeven_units / PROJECTION_MONTHS
    )

    points: List[ProjectionPoint] = []
    cumulative = 0.0
    for month in range(1, PROJECTION_MONTHS + 1):
        cumulative += monthly_rate
        points.append(
            ProjectionPoint(
                month=month,
                cumulative_units=round(cumulative, 2),
                breakeven_reached=cumulative >= breakeven_units,
            )
        )
    return points


def compute_breakeven(request: BreakEvenRequest) -> BreakEvenResponse:
    """Executes full break-even calculation and optional 6-month projection."""
    units = calculate_breakeven_units(request.fixed_cost, request.profit_per_unit)

    projection = None
    if request.include_projection:
        projection = build_projection(units, request.monthly_sales_estimate)

    return BreakEvenResponse(
        fixed_cost=request.fixed_cost,
        profit_per_unit=request.profit_per_unit,
        breakeven_units=round(units, 2),
        projection=projection,
    )
