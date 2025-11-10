from unittest.mock import patch
from fastapi.testclient import TestClient
from api.main import app   # ✅ use api.main, not src.api.main
from datetime import datetime

client = TestClient(app)

def test_create_gateway_incident():
    payload = {
        "correlation_id": "gateway-038",
        "service": "api-gateway",
        "severity": "Medium",
        "signals": {"cpu": 76, "db_timeouts": 1, "latency_p95": 1800},
        "payload": {"msg": "Temporary network latency observed on downstream calls"}
    }

    mock_incident = {
        "id": "inc-gateway-038",
        "correlation_id": "gateway-038",
        "service": "api-gateway",
        "severity": "Medium",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "affected_services": ["api-gateway"],
        "root_cause_hint": "High latency likely due to CPU saturation",
        "remediation_suggestions": ["scale_out", "observe"]
    }

    # ✅ Correct patch targets (match actual imports in api.main)
    with (
        patch("api.services.storage_client.archive_payload", return_value="blob-ok"),
        patch("api.services.cosmos_client.save_incident", return_value=mock_incident),
        patch("api.services.search_client.upsert_incident_vector", return_value=None),
        patch("api.services.servicebus_client.send_incident_event", return_value=None)
    ):
        response = client.post("/incidents", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["service"] == "api-gateway"
    assert data["severity"] == "Medium"
