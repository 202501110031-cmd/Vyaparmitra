"""
APScheduler-based periodic job for automated post-loan health checks.
Broadcasts survey to every active loan on the configurable SURVEY_INTERVAL_MINUTES interval.
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler

from app.config import get_settings
from app.services import health_checks

logger = logging.getLogger("scheduler_service")
JOB_ID = "periodic_survey_broadcast"

_scheduler: BackgroundScheduler | None = None


def _broadcast_surveys_job() -> None:
    """Send health check survey to every loan in the database."""
    loans = health_checks.list_all_loans()
    for loan in loans:
        try:
            health_checks.send_survey(loan["loan_id"])
        except Exception:
            logger.exception("Failed to send scheduled survey for loan %s", loan["loan_id"])
    logger.info("Periodic health-check survey broadcast complete for %d loan(s).", len(loans))


def start_scheduler() -> BackgroundScheduler:
    """Start or retrieve the background scheduler instance safely."""
    global _scheduler
    settings = get_settings()

    if _scheduler is not None and _scheduler.running:
        logger.info("Scheduler already running - skipping duplicate start.")
        return _scheduler

    _scheduler = BackgroundScheduler(timezone="UTC")

    if _scheduler.get_job(JOB_ID) is None:
        _scheduler.add_job(
            _broadcast_surveys_job,
            trigger="interval",
            minutes=settings.survey_interval_minutes,
            id=JOB_ID,
            replace_existing=True,
            coalesce=True,
            max_instances=1,
        )

    _scheduler.start()
    logger.info(
        "Scheduler started. Survey broadcast interval: %s minute(s).",
        settings.survey_interval_minutes,
    )
    return _scheduler


def shutdown_scheduler() -> None:
    """Safely shut down background scheduler."""
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler successfully shut down.")
    _scheduler = None


def get_scheduler() -> BackgroundScheduler | None:
    return _scheduler
