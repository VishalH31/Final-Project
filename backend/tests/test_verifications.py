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


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_verification_genuine_flow():
    # Payload for authentic seed batch B2026-001
    payload = "CPD:mfg-001:prod-100:B2026-001"
    response = client.post(
        "/v1/verifications",
        data={"scanned_payload": payload, "device_hash": "test-dev-1"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "genuine"
    assert "VERIFIED_GENUINE" in data["reason_codes"]
    assert data["product"]["display_name"] == "KisanGuard Chlorpyrifos 50% EC"


def test_verification_unregistered_code():
    payload = "CPD:mfg-999:prod-999:UNKNOWN-BATCH-999"
    response = client.post(
        "/v1/verifications",
        data={"scanned_payload": payload, "device_hash": "test-dev-2"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "suspicious"
    assert "REGISTRY_NOT_FOUND" in data["reason_codes"]


def test_verification_expired_batch():
    payload = "CPD:mfg-001:prod-300:B2024-EXP"
    response = client.post(
        "/v1/verifications",
        data={"scanned_payload": payload, "device_hash": "test-dev-3"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "suspicious"
    assert "BATCH_EXPIRED" in data["reason_codes"]
