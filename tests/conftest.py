"""
Pytest configuration and shared fixtures for Vyaparmitra.
"""
import os
import tempfile
import pytest
from fastapi.testclient import TestClient

# Create an isolated temporary database for test execution
_tmp_db_fd, _tmp_db_path = tempfile.mkstemp(suffix=".db")
os.close(_tmp_db_fd)
os.environ["DATABASE_PATH"] = _tmp_db_path
os.environ["DEMO_MODE"] = "true"

from app.main import app  # noqa: E402
from app.database import init_db  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Initializes schema in temp DB before any tests run."""
    init_db()
    yield
    if os.path.exists(_tmp_db_path):
        try:
            os.remove(_tmp_db_path)
        except OSError:
            pass


@pytest.fixture
def client():
    """FastAPI TestClient instance."""
    with TestClient(app) as c:
        yield c
