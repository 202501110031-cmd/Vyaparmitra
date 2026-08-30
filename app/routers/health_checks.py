"""
Router for Loans & Post-Loan Health Checks (Feature 9).
"""
import uuid
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.database import get_connection, utcnow_iso
from app.schemas.health_checks import (
    LoanCreate,
    LoanOut,
    MentorAlertListResponse,
    MentorAlertOut,
    SurveyResponseIn,
    SurveyResponseOut,
    SurveySendResponse,
)
from app.services import health_checks

router = APIRouter(tags=["Loans & Post-Loan Health Checks"])


@router.post("/loans", response_model=LoanOut, status_code=201, summary="Register a new MSME loan")
def create_loan(loan: LoanCreate):
    loan_id = loan.loan_id or f"LOAN-{uuid.uuid4().hex[:10].upper()}"
    created_at = utcnow_iso()

    try:
        with get_connection() as conn:
            existing = conn.execute("SELECT 1 FROM loans WHERE loan_id = ?", (loan_id,)).fetchone()
            if existing:
                raise HTTPException(status_code=409, detail=f"Loan '{loan_id}' already exists")
            conn.execute(
                """INSERT INTO loans (loan_id, user_id, phone_number, business_name, loan_amount, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (loan_id, loan.user_id, loan.phone_number, loan.business_name, loan.loan_amount, created_at),
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database error while creating loan: {exc}")

    return LoanOut(
        loan_id=loan_id,
        user_id=loan.user_id,
        phone_number=loan.phone_number,
        business_name=loan.business_name,
        loan_amount=loan.loan_amount,
        created_at=created_at,
    )


@router.get("/loans/{loan_id}", response_model=LoanOut, summary="Get loan details by ID")
def get_loan(loan_id: str):
    loan = health_checks.get_loan(loan_id)
    if loan is None:
        raise HTTPException(status_code=404, detail=f"Loan '{loan_id}' not found")
    return LoanOut(**loan)


@router.post(
    "/health-checks/send/{loan_id}",
    response_model=SurveySendResponse,
    summary="Dispatch WhatsApp health survey to borrower",
)
def send_health_check(loan_id: str):
    try:
        result = health_checks.send_survey(loan_id)
    except health_checks.LoanNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to send survey: {exc}")
    return SurveySendResponse(**result)


@router.post(
    "/health-checks/respond",
    response_model=SurveyResponseOut,
    summary="Record borrower reply and evaluate mentor alert threshold",
)
def respond_health_check(payload: SurveyResponseIn):
    try:
        result = health_checks.record_response(payload.loan_id, payload.message)
    except health_checks.LoanNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except health_checks.MalformedSurveyResponseError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to record survey response: {exc}")
    return SurveyResponseOut(**result)


@router.get("/alerts", response_model=MentorAlertListResponse, summary="List mentor alerts")
def get_alerts(resolved: Optional[bool] = Query(None, description="Filter by resolution status")):
    try:
        rows = health_checks.list_alerts(resolved=resolved)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alerts: {exc}")

    alerts = [
        MentorAlertOut(
            id=r["id"],
            loan_id=r["loan_id"],
            reason=r["reason"],
            created_at=r["created_at"],
            resolved=bool(r["resolved"]),
        )
        for r in rows
    ]
    return MentorAlertListResponse(alerts=alerts, count=len(alerts))


@router.patch("/alerts/{alert_id}/resolve", response_model=MentorAlertOut, summary="Mark mentor alert as resolved")
def resolve_alert(alert_id: int):
    updated = health_checks.resolve_alert(alert_id)
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found")

    return MentorAlertOut(
        id=updated["id"],
        loan_id=updated["loan_id"],
        reason=updated["reason"],
        created_at=updated["created_at"],
        resolved=bool(updated["resolved"]),
    )
