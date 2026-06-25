# backend/tests/test_api.py
# Unit tests for the FastAPI application endpoints.

import sys
import os
from fastapi.testclient import TestClient

# Add parent directory to path so python can find the `app` package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

# Initialize the mock test client
client = TestClient(app)

def test_read_root():
    """
    Tests that the root welcome endpoint is online and returns JSON documentation link.
    """
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "project" in data
    assert "institution" in data
    assert "documentation" in data
    assert "/docs" in data["documentation"]

def test_health_check():
    """
    Tests that the health check endpoint successfully connects to our active database
    and returns healthy system metrics.
    """
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert "postgres_status" in data["details"]
    assert data["details"]["postgres_status"] == "online"
