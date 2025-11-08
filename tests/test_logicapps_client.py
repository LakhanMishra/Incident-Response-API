from unittest.mock import patch
from src.api.services import logicapps_client

def test_trigger_remediation():
    with patch("requests.post") as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"status": "ok"}
        result = logicapps_client.trigger_remediation("123", "restart_service")
        assert result["status"] == "ok"
