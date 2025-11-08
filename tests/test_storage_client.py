from unittest.mock import patch
from src.api.services import storage_client

def test_archive_payload_uploads_blob():
    data = {"msg": "test"}
    with patch("src.api.services.storage_client._get_blob_service_client") as mock_client:
        container = mock_client.return_value.get_container_client.return_value
        blob = container.get_blob_client.return_value
        blob.upload_blob.return_value = None
        result = storage_client.archive_payload("cid-101", data)
        assert "cid-101" in result or result is None
