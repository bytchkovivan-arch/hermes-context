import os
os.environ["DATABASE_URL"] = "sqlite:///./virellia_sync_test.db"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_sync_status_requires_session():
    response = client.get("/api/sync/status")
    assert response.status_code in (401, 403)

def test_journal_requires_session():
    response = client.post("/journal", json={"title":"test","body":"offline","mood":"neutral"}, headers={"Idempotency-Key":"test-key"})
    assert response.status_code in (401, 403)
