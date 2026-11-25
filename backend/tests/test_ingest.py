import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal, engine, Base
from app.scripts.seed_data import seed_database

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield


def test_batch_ingest_unauthorized():
    response = client.post(
        "/v1/ingest/batches",
        json={
            "manufacturer_id": "mfg-001",
            "product_id": "prod-100",
            "batch_number": "BNEW-123",
            "expiry_date": "2028-12-31",
            "qr_payload": "CPD:mfg-001:prod-100:BNEW-123",
        },
    )
    assert response.status_code == 422 or response.status_code == 401


def test_batch_ingest_success():
    headers = {"X-API-Key": "mfg_key_kisanguard_123"}
    response = client.post(
        "/v1/ingest/batches",
        headers=headers,
        json={
            "manufacturer_id": "mfg-001",
            "product_id": "prod-100",
            "batch_number": "BNEW-123",
            "expiry_date": "2028-12-31",
            "qr_payload": "CPD:mfg-001:prod-100:BNEW-123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "active"
    assert "batch_id" in data
