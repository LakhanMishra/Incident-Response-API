from unittest.mock import patch, MagicMock
from src.api.services import cosmos_client

def test_save_incident():
    doc = {"service": "auth-api", "severity": "Critical"}

    fake_container = MagicMock()
    fake_container.upsert_item.return_value = {"id": "xyz", **doc}

    with (
        patch("src.api.services.cosmos_client._container", fake_container),
        patch("src.api.services.cosmos_client._init", return_value=None),
    ):
        result = cosmos_client.save_incident(doc)

    assert result["service"] == "auth-api"
    fake_container.upsert_item.assert_called_once()
