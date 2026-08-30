@echo off
REM Always switch to the directory where this script is located
cd /d "%~dp0"

echo ===================================================
echo Starting Vyaparmitra Unified Studio & Backend...
echo Working directory: %CD%
echo ===================================================

REM Ensure .env exists
if not exist .env (
    echo .env not found. Copying from .env.example...
    copy .env.example .env
)

echo.
echo Starting FastAPI server at http://127.0.0.1:8000
echo UI Dashboard: http://127.0.0.1:8000/
echo Swagger Docs: http://127.0.0.1:8000/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
if %errorlevel% neq 0 (
    echo.
    echo Server stopped with error code %errorlevel%.
    pause
)
