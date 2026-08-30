"""
Pydantic models for Post-Loan WhatsApp Health Checks & Mentor Alerts (Feature 9).
"""
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class LoanCreate(BaseModel):
    loan_id: Optional[str] = Field(None, description="Optional custom ID. Auto-generated if omitted.")
    user_id: str = Field(..., min_length=1)
    phone_number: str = Field(..., min_length=6, description="E.164 international format, e.g. +919999999999")
    business_name: str = Field(..., min_length=1)
    loan_amount: float = Field(..., gt=0)

    @field_validator("phone_number")
    @classmethod
    def phone_looks_valid(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned.startswith("+") or not cleaned[1:].replace(" ", "").isdigit():
            raise ValueError("phone_number must be in international format, e.g. +919999999999")
        return cleaned


class LoanOut(BaseModel):
    loan_id: str
    user_id: str
    phone_number: str
    business_name: str
    loan_amount: float
    created_at: str


class SurveySendResponse(BaseModel):
    loan_id: str
    status: str
    demo_mode: bool
    message_preview: str
    sent_at: str


class SurveyResponseIn(BaseModel):
    """
    Raw WhatsApp-style reply. Accepts free text like:
    'GOOD, ON_TIME, NO'
    Case-insensitive, comma/semicolon/newline separated.
    """
    loan_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class SurveyResponseOut(BaseModel):
    loan_id: str
    sales_status: str
    emi_status: str
    issue_status: str
    concerning_count: int
    alert_created: bool
    created_at: str


class MentorAlertOut(BaseModel):
    id: int
    loan_id: str
    reason: str
    created_at: str
    resolved: bool


class MentorAlertListResponse(BaseModel):
    alerts: List[MentorAlertOut]
    count: int


class HealthResponse(BaseModel):
    status: str
    service: str
    demo_mode: bool
    survey_interval_minutes: int
