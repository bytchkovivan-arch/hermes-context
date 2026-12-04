import os
os.environ["DATABASE_URL"] = "sqlite:///./virellia_crud_contract_test.db"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_journal_crud_routes_exist_and_require_auth():
    assert client.put("/journal/1", json={"title":"edited","body":"","mood":"neutral","expected_version":1}).status_code in (401,403)
    assert client.delete("/journal/1?expected_version=1").status_code in (401,403)

def test_food_crud_routes_exist_and_require_auth():
    assert client.put("/food/1", json={"name":"meal","calories":300,"protein_g":20,"fat_g":10,"carbs_g":30,"expected_version":1}).status_code in (401,403)
    assert client.delete("/food/1?expected_version=1").status_code in (401,403)
