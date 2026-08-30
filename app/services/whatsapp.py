"""
WhatsApp Messaging Service (Feature 9).
Supports Twilio WhatsApp Sandbox for production / live tests,
and transparent DEMO_MODE simulation for offline evaluation.
"""
import importlib
import logging
import re
from typing import Optional

from app.config import get_settings

logger = logging.getLogger("whatsapp_service")

SURVEY_TEMPLATE = (
    "Business Health Check\n\n"
    "1) How are sales?\n"
    "GOOD / FALLING\n\n"
    "2) EMI status?\n"
    "ON_TIME / MISSED\n\n"
    "3) Any issue?\n"
    "NO / YES\n\n"
    "Reply like:\n"
    "GOOD, ON_TIME, NO"
)


class WhatsAppSendError(Exception):
    """Raised when live WhatsApp dispatch fails or credentials are missing."""


def _get_twilio_client():
    """Lazily construct Twilio REST client when DEMO_MODE=false via dynamic importlib."""
    settings = get_settings()
    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        raise WhatsAppSendError(
            "DEMO_MODE is false but TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN are not configured. "
            "Set DEMO_MODE=true to run without credentials, or add credentials to .env."
        )
    try:
        twilio_rest = importlib.import_module("twilio.rest")
        client_cls = getattr(twilio_rest, "Client")
        return client_cls(settings.twilio_account_sid, settings.twilio_auth_token)
    except Exception as exc:
        raise WhatsAppSendError(
            f"The 'twilio' package is required when DEMO_MODE=false: {exc}. Install with: pip install twilio"
        ) from exc


def format_whatsapp_number(phone: str) -> str:
    """Sanitizes any phone string (with spaces, dashes, brackets) into 'whatsapp:+E164'."""
    raw = phone.strip()
    if raw.lower().startswith("whatsapp:"):
        raw = raw[9:]
    digits_and_plus = re.sub(r"[^\d+]", "", raw)
    if not digits_and_plus.startswith("+"):
        digits_and_plus = f"+{digits_and_plus}"
    return f"whatsapp:{digits_and_plus}"


def send_whatsapp_message(to_phone_number: str, body: str) -> dict:
    """
    Sends or simulates sending a WhatsApp message.
    Returns: {"status": "sent"|"simulated", "demo_mode": bool, "sid": str|None, "to": str}
    """
    settings = get_settings()
    to_whatsapp = format_whatsapp_number(to_phone_number)

    if settings.demo_mode:
        logger.info("[DEMO_MODE] Simulated WhatsApp message to %s:\n%s", to_whatsapp, body)
        return {"status": "simulated", "demo_mode": True, "sid": None, "to": to_whatsapp}

    client = _get_twilio_client()
    from_whatsapp = format_whatsapp_number(settings.twilio_whatsapp_from)

    try:
        message = client.messages.create(
            from_=from_whatsapp,
            to=to_whatsapp,
            body=body,
        )
    except Exception as exc:
        raise WhatsAppSendError(f"Failed to send WhatsApp message via Twilio: {exc}") from exc

    logger.info("Sent WhatsApp message to %s, sid=%s", to_whatsapp, message.sid)
    return {"status": "sent", "demo_mode": False, "sid": message.sid, "to": to_whatsapp}


def build_survey_message(business_name: Optional[str] = None) -> str:
    """Formats 3-question survey message for MSME health check."""
    if business_name:
        return f"Hi, this is your Vyaparmitra check-in for {business_name}.\n\n{SURVEY_TEMPLATE}"
    return SURVEY_TEMPLATE
