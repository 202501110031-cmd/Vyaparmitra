"""
Pydantic models for Government Scheme Matching, Explanation & Comparison (Features 10, 11, 12).
"""
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class BusinessProfile(BaseModel):
    """Input profile used for deterministic scheme matching."""
    business_type: str = Field(..., min_length=1, examples=["Food Processing"])
    project_cost: float = Field(..., ge=0, examples=[800000.0])
    location: str = Field(..., min_length=1, examples=["Rural", "Urban"])
    category: str = Field(..., min_length=1, examples=["Eligible Category"])

    @field_validator("business_type", "location", "category")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("must not be blank")
        return v.strip()


class ConditionResult(BaseModel):
    condition: str
    passed: bool


class SchemeMatchResult(BaseModel):
    scheme_id: str
    scheme_name: str
    passed: bool
    score: float
    conditions: List[ConditionResult]
    disclaimer: str


class SchemeMatchResponse(BaseModel):
    profile: BusinessProfile
    results: List[SchemeMatchResult]
    matched_scheme_ids: List[str]
    mandatory_disclaimer: str


class ExplanationCondition(BaseModel):
    condition: str
    passed: bool
    actual: Optional[str] = None
    expected: Optional[str] = None


class SchemeExplanation(BaseModel):
    scheme_id: str
    scheme_name: str
    passed: bool
    score: float
    conditions: List[ExplanationCondition]
    disclaimer: str


class SchemeExplanationResponse(BaseModel):
    profile: BusinessProfile
    explanations: List[SchemeExplanation]
    mandatory_disclaimer: str


class SchemeAIExplanationResponse(BaseModel):
    profile: BusinessProfile
    matched_scheme_ids: List[str]
    explanations: List[SchemeExplanation]
    ai_narrative: str
    language: str
    mandatory_disclaimer: str


class SchemeInfo(BaseModel):
    scheme_id: str
    scheme_name: str
    description: str
    criteria: dict
    disclaimer: str


class SchemeListResponse(BaseModel):
    schemes: List[SchemeInfo]
    note: str


# --- Scheme Comparison Matrix (Feature 11) ---
class SchemeCriterionRow(BaseModel):
    key: str
    label: str
    values: Dict[str, str]


class SchemeComparisonResponse(BaseModel):
    schemes: List[str]
    criteria: List[SchemeCriterionRow]
