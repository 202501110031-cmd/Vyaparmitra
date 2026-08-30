"""
Vyaparmitra Unified Backend Entrypoint.
Hyperlocal MSME Advisory & Intelligence Platform.

Integrates:
- Features 1 & 2: Geospatial POI Extraction & Population Engine (Backend Dev 1)
- Feature 3: Competitor Mapping (Backend Dev 2)
- Features 4, 5, 6: Demand-Supply Gap, Opportunity Scoring, & SWOT Analysis (AI/ML Lead)
- Feature 8: Break-Even Analysis & 6-Month Projections (Backend Dev 2)
- Feature 9: Post-Loan WhatsApp Health Checks & Mentor Alerts (Backend Dev 3)
- Features 10, 11, 12: Government Scheme Matching, Explanation & Comparison Matrix (Backend Dev 2 & 3)
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import init_db
from app.routers import analytics, breakeven, competitor, geo, health_checks, schemes
from app.schemas.health_checks import HealthResponse
from app.services import scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("vyaparmitra.main")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    logger.info("Initializing Vyaparmitra service...")
    try:
        init_db()
        logger.info("Database initialized successfully at: %s", settings.database_path)
    except Exception:
        logger.exception("Database initialization failed")
        raise

    try:
        scheduler.start_scheduler()
    except Exception:
        logger.exception("Scheduler initialization failed - background surveys will be unavailable")

    yield

    # --- Shutdown ---
    logger.info("Shutting down Vyaparmitra background services...")
    scheduler.shutdown_scheduler()


app = FastAPI(
    title="Vyaparmitra — Hyperlocal MSME Advisory Platform",
    description=(
        "Unified intelligent backend for micro-enterprise credit, market analysis, "
        "competitor discovery, scheme matching, and post-loan business health monitoring."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend integration (Leaflet, React, Vue dashboards)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Structured 422 Request Validation Handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Invalid request payload"},
    )


# --- Router Inclusions ---
# Dual registration under /api/v1 (standard) and /api (backward compatibility with legacy dev endpoints)
for prefix in [settings.api_prefix, "/api"]:
    app.include_router(geo.router, prefix=prefix)
    app.include_router(competitor.router, prefix=prefix)
    app.include_router(breakeven.router, prefix=prefix)
    app.include_router(schemes.router, prefix=prefix)
    app.include_router(health_checks.router, prefix=prefix)
    app.include_router(analytics.router, prefix=prefix)


from fastapi.responses import FileResponse, HTMLResponse

FRONTEND_DIR = settings.app_dir.parent / "frontend"


@app.get("/", include_in_schema=False)
@app.get("/dashboard", include_in_schema=False)
def serve_dashboard():
    """Serves the Vyaparmitra AI Executive Studio frontend."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(
            str(index_file),
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
        )
    return HTMLResponse("<h1>Vyaparmitra API running. Open frontend/index.html in browser.</h1>")


@app.get("/styles.css", include_in_schema=False)
def serve_css():
    css_file = FRONTEND_DIR / "styles.css"
    if css_file.exists():
        return FileResponse(
            str(css_file),
            media_type="text/css",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
        )
    return JSONResponse(status_code=404, content={"detail": "Not found"})


@app.get("/app.js", include_in_schema=False)
def serve_js():
    js_file = FRONTEND_DIR / "app.js"
    if js_file.exists():
        return FileResponse(
            str(js_file),
            media_type="application/javascript",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
        )
    return JSONResponse(status_code=404, content={"detail": "Not found"})


@app.get("/health", response_model=HealthResponse, tags=["System"], summary="System liveness check")
@app.get("/api/v1/health", response_model=HealthResponse, tags=["System"], include_in_schema=False)
def health():
    return HealthResponse(
        status="ok",
        service=settings.service_name,
        demo_mode=settings.demo_mode,
        survey_interval_minutes=settings.survey_interval_minutes,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
