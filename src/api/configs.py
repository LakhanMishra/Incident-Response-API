import os
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path

# ==========================================================
# Load .env reliably — whether running via uvicorn, pytest, or VS Code
# ==========================================================
root_dir = Path(__file__).resolve()
while root_dir.name != "incident-response-api" and root_dir.parent != root_dir:
    root_dir = root_dir.parent

env_path = root_dir / ".env"

if env_path.exists():
    load_dotenv(dotenv_path=env_path, override=True)
    print(f"[ENV LOADER] Loaded .env from: {env_path}")
else:
    print("[ENV LOADER] .env file not found at", env_path)

# Optional: Confirm a few key envs are loaded
print("[ENV CHECK] COSMOS_ENDPOINT =", os.getenv("COSMOS_ENDPOINT"))
print("[ENV CHECK] SERVICEBUS_FQNS =", os.getenv("SERVICEBUS_FQNS"))

# ==========================================================
# Settings Model - loads environment variables safely
# ==========================================================
class Settings(BaseModel):
    # ===== Core =====
    env: str = os.getenv("ENV", "local")

    # ===== Cosmos DB =====
    cosmos_endpoint: str = os.getenv("COSMOS_ENDPOINT", "")
    cosmos_key: str = os.getenv("COSMOS_KEY", "")
    cosmos_db: str = os.getenv("COSMOS_DB", "incidentdb")
    cosmos_container: str = os.getenv("COSMOS_CONTAINER", "incidentdata")

    # ===== Service Bus =====
    servicebus_fqns: str = os.getenv("SERVICEBUS_FQNS", "")
    servicebus_queue: str = os.getenv("SERVICEBUS_QUEUE", "incidents")
    servicebus_connection_string: str = os.getenv("SERVICEBUS_CONNECTION_STRING", "")

    # ===== Storage =====
    blob_account_url: str = os.getenv("BLOB_ACCOUNT_URL", "")
    blob_container: str = os.getenv("BLOB_CONTAINER", "forensics")
    blob_sas_token: str = os.getenv("BLOB_SAS_TOKEN", "")
    storage_account_key: str = os.getenv("STORAGE_ACCOUNT_KEY", "")
    storage_account_name: str = os.getenv("STORAGE_ACCOUNT_NAME", "")

    # ===== Azure Cognitive Search =====
    search_endpoint: str = os.getenv("SEARCH_ENDPOINT", "")
    search_admin_key: str = os.getenv("SEARCH_ADMIN_KEY", "")
    search_index_name: str = os.getenv("SEARCH_INDEX_NAME", "incidents-index")

    # ===== Application Insights / OTEL =====
    appinsights_conn: str = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING", "")

    # ===== Logic App =====
    logic_app_remediation_url: str = os.getenv("LOGIC_APP_REMEDIATION_URL", "")

    # ===== Embeddings =====
    embeddings_provider: str = os.getenv("EMBEDDINGS_PROVIDER", "azure_openai")
    embeddings_endpoint: str = os.getenv("EMBEDDINGS_ENDPOINT", "")
    embeddings_api_key: str = os.getenv("EMBEDDINGS_API_KEY", "")
    embeddings_deployment: str = os.getenv("EMBEDDINGS_DEPLOYMENT", "text-embedding-3-large")


# ==========================================================
# Create global settings instance
# ==========================================================
settings = Settings()
