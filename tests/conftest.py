"""Pytest configuration and fixtures."""

import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import pytest
from fastapi.testclient import TestClient

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from url_shortener.api import app
from url_shortener.database import Database
from url_shortener.service import URLShortenerService


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    db = Database(db_path)
    yield db
    
    # Cleanup
    Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def service(temp_db):
    """Create a URLShortenerService instance with temp database."""
    return URLShortenerService(temp_db)


@pytest.fixture
def client(temp_db, monkeypatch):
    """Create a test client for the API."""
    from url_shortener import api
    
    # Make lifespan use our temp_db: when Database() is called, return temp_db
    monkeypatch.setattr(api, "Database", lambda *args, **kwargs: temp_db)
    
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_urls():
    """Sample URLs for testing."""
    return {
        "valid": [
            "https://www.example.com",
            "http://google.com/search?q=test",
            "https://github.com/user/repo",
        ],
        "invalid": [
            "not a url",
            "ftp://example.com",
            "example.com",
            "",
        ]
    }
