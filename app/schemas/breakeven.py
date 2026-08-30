"""
Pydantic models for Break-Even Analysis (Feature 8).
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class BreakEvenRequest(BaseModel):
    fixed_cost: float = Field(..., gt=0, examples=[20000.0], description="Total monthly fixed costs (rent, salaries, utilities)")
    profit_per_unit: float = Field(..., gt=0, examples=[100.0], description="Net margin/contribution per unit sold")
    include_projection: bool = Field(default=False, description="Return 6-month ramp projection if true")
    monthly_sales_estimate: Optional[float] = Field(
        default=None, gt=0, description="Estimated units sold per month (optional)"
    )


class ProjectionPoint(BaseModel):
    month: int
    cumulative_units: float
    breakeven_reached: bool


class BreakEvenResponse(BaseModel):
    fixed_cost: float
    profit_per_unit: float
    breakeven_units: float
    projection: Optional[List[ProjectionPoint]] = None
