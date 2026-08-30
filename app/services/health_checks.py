"""
Post-Loan Business Health Check & Mentor Alert Service (Feature 9).
Manages loan state, sends surveys via WhatsApp service, tokenizes replies,
evaluates concerning answers, and flags mentor interventions.
"""
import re
from typing import List, Optional

from app.config import get_settings
from app.database import get_connection, utcnow_iso
from app.services import whatsapp

CONCERNING_SALES = {"FALLING", "DOWN", "DECLINING", "POOR", "BAD"}
CONCERNING_EMI = {"MISSED", "LATE", "OVERDUE", "DELAYED", "DEFAULT"}
CONCERNING_ISSUE = {"YES"}

GOOD_SALES = {"GOOD", "GROWING", "STABLE", "STRONG"}
GOOD_EMI = {"ON_TIME", "ONTIME", "PAID", "REGULAR"}
GOOD_ISSUE = {"NO", "NONE"}


class LoanNotFoundError(Exception):
    pass


class MalformedSurveyResponseError(Exception):
    pass


def get_loan(loan_id: str) -> Optional[dict]:
    """Retrieve loan by ID."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM loans WHERE loan_id = ?", (loan_id,)).fetchone()
        return dict(row) if row else None


def send_survey(loan_id: str) -> dict:
    """Send 3-question WhatsApp survey for a loan and log the request."""
    loan = get_loan(loan_id)
    if loan is None:
        raise LoanNotFoundError(f"Loan '{loan_id}' does not exist")

    message = whatsapp.build_survey_message(loan["business_name"])
    result = whatsapp.send_whatsapp_message(loan["phone_number"], message)

    sent_at = utcnow_iso()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO survey_requests (loan_id, sent_at, channel, status) VALUES (?, ?, ?, ?)",
            (loan_id, sent_at, "whatsapp", result["status"]),
        )

    return {
        "loan_id": loan_id,
        "status": result["status"],
        "demo_mode": result["demo_mode"],
        "message_preview": message,
        "sent_at": sent_at,
    }


def _tokenize(message: str) -> List[str]:
    """Tokenize free-text WhatsApp reply by commas, semicolons, slashes, or newlines."""
    raw_parts = re.split(r"[,\n;/]+", message.strip())
    tokens = [p.strip().upper().replace(" ", "_") for p in raw_parts if p.strip()]
    return tokens


def parse_survey_response(message: str) -> dict:
    """
    Parse free-text response into sales_status, emi_status, and issue_status.
    Accepts 3 tokens, and falls back to Gemini NLU for conversational language.
    """
    tokens = _tokenize(message)
    # Standard format has short tokens (<= 15 chars each like GOOD, ON_TIME, NO)
    is_standard = (
        len(tokens) >= 3
        and len(tokens[0]) <= 15
        and len(tokens[1]) <= 15
        and len(tokens[2]) <= 15
    )
    if is_standard:
        return {
            "sales_status": tokens[0],
            "emi_status": tokens[1],
            "issue_status": tokens[2],
        }

    # Attempt Gemini NLU for natural conversational sentences (e.g. Hindi/Hinglish/English)
    from app.services.gemini import interpret_conversational_whatsapp
    interpreted = interpret_conversational_whatsapp(message)
    if interpreted:
        return {
            "sales_status": interpreted["sales_status"],
            "emi_status": interpreted["emi_status"],
            "issue_status": interpreted["issue_status"],
        }

    raise MalformedSurveyResponseError(
        f"Could not parse survey response '{message}'. Expected 3 answers "
        "such as 'GOOD, ON_TIME, NO' (sales, EMI, issue) or a clear conversational sentence."
    )


def _is_concerning(field: str, value: str) -> bool:
    val = value.strip().upper()
    if field == "sales":
        return val in CONCERNING_SALES
    if field == "emi":
        return val in CONCERNING_EMI
    if field == "issue":
        return val in CONCERNING_ISSUE
    return False


def record_response(loan_id: str, raw_message: str) -> dict:
    """
    Parse and record survey reply; trigger mentor alert if concerning count >= threshold.
    """
    settings = get_settings()
    loan = get_loan(loan_id)
    if loan is None:
        raise LoanNotFoundError(f"Loan '{loan_id}' does not exist")

    parsed = parse_survey_response(raw_message)

    concerning_flags = [
        _is_concerning("sales", parsed["sales_status"]),
        _is_concerning("emi", parsed["emi_status"]),
        _is_concerning("issue", parsed["issue_status"]),
    ]
    concerning_count = sum(concerning_flags)
    created_at = utcnow_iso()

    with get_connection() as conn:
        conn.execute(
            """INSERT INTO survey_responses
               (loan_id, sales_status, emi_status, issue_status, concerning_count, raw_message, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                loan_id,
                parsed["sales_status"],
                parsed["emi_status"],
                parsed["issue_status"],
                concerning_count,
                raw_message,
                created_at,
            ),
        )

    alert_created = False
    if concerning_count >= settings.concerning_answer_alert_threshold:
        reasons = []
        if concerning_flags[0]:
            reasons.append(f"Sales reported as '{parsed['sales_status']}'")
        if concerning_flags[1]:
            reasons.append(f"EMI status reported as '{parsed['emi_status']}'")
        if concerning_flags[2]:
            reasons.append(f"Business issue reported: '{parsed['issue_status']}'")
        reason = "; ".join(reasons) if reasons else "Multiple concerning survey answers"

        with get_connection() as conn:
            conn.execute(
                "INSERT INTO mentor_alerts (loan_id, reason, created_at, resolved) VALUES (?, ?, ?, 0)",
                (loan_id, reason, created_at),
            )
        alert_created = True

    return {
        "loan_id": loan_id,
        "sales_status": parsed["sales_status"],
        "emi_status": parsed["emi_status"],
        "issue_status": parsed["issue_status"],
        "concerning_count": concerning_count,
        "alert_created": alert_created,
        "created_at": created_at,
    }


def list_all_loans() -> List[dict]:
    """List all registered loans."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM loans ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def list_alerts(resolved: Optional[bool] = None) -> List[dict]:
    """List mentor alerts with optional resolution filter."""
    with get_connection() as conn:
        if resolved is None:
            rows = conn.execute("SELECT * FROM mentor_alerts ORDER BY created_at DESC").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM mentor_alerts WHERE resolved = ? ORDER BY created_at DESC",
                (1 if resolved else 0,),
            ).fetchall()
        return [dict(r) for r in rows]


def resolve_alert(alert_id: int) -> Optional[dict]:
    """Mark mentor alert resolved."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM mentor_alerts WHERE id = ?", (alert_id,)).fetchone()
        if row is None:
            return None
        conn.execute("UPDATE mentor_alerts SET resolved = 1 WHERE id = ?", (alert_id,))
        updated = conn.execute("SELECT * FROM mentor_alerts WHERE id = ?", (alert_id,)).fetchone()
        return dict(updated)
