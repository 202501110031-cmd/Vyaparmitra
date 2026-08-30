"""
Central application configuration for Vyaparmitra.
Loads configuration from environment variables or .env file with safe defaults.
"""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # --- Service Identity ---
    service_name: str = "Vyaparmitra"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    # --- Database ---
    database_path: str = str(BASE_DIR / "app_data.db")

    # --- Overpass API (OpenStreetMap Engine) ---
    overpass_base_url: str = "https://overpass-api.de/api/interpreter"
    overpass_timeout_seconds: int = 25
    overpass_api_key: Optional[str] = None

    # --- Spatial Caching ---
    competitor_cache_ttl_seconds: int = 300
    cache_coord_precision: int = 3

    # --- Twilio WhatsApp Integration ---
    demo_mode: bool = True
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_from: str = "whatsapp:+14155238886"

    # --- Periodic Health Check Scheduler ---
    survey_interval_minutes: int = 3
    concerning_answer_alert_threshold: int = 2

    # --- AI / LLM Configuration ---
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-flash-lite-latest"

    # --- Data Paths ---
    app_dir: Path = APP_DIR
    data_dir: Path = DATA_DIR
    schemes_file: Path = DATA_DIR / "schemes.json"
    schemes_comparison_file: Path = DATA_DIR / "schemes_comparison.yaml"

    # --- Disclaimers ---
    mandatory_disclaimer: str = "Final eligibility is subject to government/lender verification."


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()


# Convenient alias for direct access
settings = get_settings()
