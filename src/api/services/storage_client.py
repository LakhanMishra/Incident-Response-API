import json
from datetime import datetime
from azure.storage.blob import BlobServiceClient
# ✅ FIXED IMPORT (removed dots)
from configs import settings


def _get_blob_service_client():
    """
    Create a BlobServiceClient using Account URL and Account Key
    """
    if not settings.blob_account_url or not settings.storage_account_key:
        raise ValueError("Blob Storage configuration missing. Check .env values.")
    
    return BlobServiceClient(
        account_url=settings.blob_account_url,
        credential=settings.storage_account_key
    )


def archive_payload(correlation_id: str, content: dict):
    """
    Upload incident payload JSON to Azure Blob Storage for forensic records.
    """
    try:
        # Initialize BlobServiceClient
        blob_service_client = _get_blob_service_client()

        # Get container client
        container_client = blob_service_client.get_container_client(settings.blob_container)
        try:
            container_client.create_container()  # Create if not exists
            print(f"Created container '{settings.blob_container}' (if not already existing)")
        except Exception:
            pass  # Ignore if container already exists

        # Create blob name with timestamp
        blob_name = f"{correlation_id}/{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.json"

        # Upload JSON payload
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(json.dumps(content).encode("utf-8"))

        print(f"Uploaded payload to Blob Storage as '{blob_name}'")
        return blob_name

    except Exception as e:
        print(f"Blob upload failed: {e}")
        raise