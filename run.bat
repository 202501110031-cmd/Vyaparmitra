@echo off
echo ===================================================
echo Starting Vyaparmitra Unified Backend Service...
echo ===================================================

REM Check for virtual environment
if not exist .venv (
    echo Creating virtual environment .venv...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate

REM Ensure dependencies are installed
echo Checking dependencies...
pip install -r requirements.txt

REM Ensure .env exists
if not exist .env (
    echo .env not found. Copying from .env.example...
    copy .env.example .env
)

echo.
echo Starting FastAPI server at http://127.0.0.1:8000
echo Swagger UI docs available at http://127.0.0.1:8000/docs
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
