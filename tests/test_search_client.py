from unittest.mock import patch
from src.api.services import search_client

def test_upsert_incident_vector():
    doc = {"id": "001", "service": "api", "severity": "Low", "content": "test"}
    with (
        patch("src.api.services.search_client._client") as mock_client,
        patch("src.api.services.embeddings.embed_text", return_value=[0.1]*384)
    ):
        search_client.upsert_incident_vector(doc)
        mock_client.merge_or_upload_documents.assert_called_once()
