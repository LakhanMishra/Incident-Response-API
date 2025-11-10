from fastapi.testclient import TestClient
from unittest.mock import patch
from datetime import datetime
from src.api.main import app  # ✅ matches your folder structure

client = TestClient(app)


def test_create_gateway_incident():
    payload = {
        "correlation_id": "gateway-038",
        "service": "api-gateway",
        "severity": "Medium",
        "signals": {"cpu": 76, "db_timeouts": 1, "latency_p95": 1800},
        "payload": {"msg": "Temporary network latency observed on downstream calls"},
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
        "remediation_suggestions": ["scale_out", "observe"],
    }

    # ✅ Correct patch targets that match imports in src/api/main.py
    with (
        patch("src.api.main.storage_client.archive_payload", return_value="blob-ok"),
        patch("src.api.main.cosmos_client.save_incident", return_value=mock_incident),
        patch("src.api.main.search_client.upsert_incident_vector", return_value=None),
        patch("src.api.main.servicebus_client.send_incident_event", return_value=None),
    ):
        response = client.post("/incidents", json=payload)
        assert response.status_code in (200, 201)
        data = response.json()
        assert data["id"] == "inc-gateway-038"
        assert data["service"] == "api-gateway"
        assert "root_cause_hint" in data
        assert "remediation_suggestions" in data
