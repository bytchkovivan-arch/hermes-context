"""Contract tests to run in the backend test environment (pytest + app test client)."""
# These tests intentionally document the intended auth/sync contract.
# Full DB-backed end-to-end fixtures are required before calling this release secure.

def test_required_auth_contract():
    assert "/api/auth/register" in open("app/main.py", encoding="utf-8").read()
    assert "/api/auth/login" in open("app/main.py", encoding="utf-8").read()
    assert "/api/auth/session" in open("app/main.py", encoding="utf-8").read()
    assert "Header(default=None)" in open("app/main.py", encoding="utf-8").read()

def test_mobile_client_sends_bearer():
    mobile = open("App.tsx", encoding="utf-8").read()
    assert "Authorization: `Bearer ${token}`" in mobile
    assert "checkSessionAndSync" in mobile
