from fastapi.testclient import TestClient
from app.main import app

def test_sync_status_requires_bearer():
    client = TestClient(app)
    response = client.get("/api/sync/status")
    assert response.status_code == 401

def test_journal_requires_bearer():
    client = TestClient(app)
    response = client.get("/journal")
    assert response.status_code == 401

def test_mobile_uses_secure_token_storage_and_authenticated_journal():
    mobile = open("App.tsx", encoding="utf-8").read()
    assert 'expo-secure-store' in mobile
    assert 'SecureStore.getItemAsync("virellia.token")' in mobile
    assert 'SecureStore.setItemAsync("virellia.token",data.access_token)' in mobile
    assert 'headers: await authHeaders()' in mobile
