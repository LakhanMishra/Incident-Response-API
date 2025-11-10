import os
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path

# ==========================================================
# Robust .env Loader — works in local dev, pytest, or Azure DevOps
# ==========================================================
current_file = Path(__file__).resolve()

# Check common locations in priority order
possible_paths = [
    current_file.parent / ".env",                     # src/api/.env
    current_file.parent.parent / ".env",              # src/.env
    current_file.parent.parent.parent / ".env",       # root .env (DevOps)
]

env_loaded = False
for path in possible_paths:
    if path.exists():
        load_dotenv(dotenv_path=path, override=True)
        print(f"[ENV LOADER] ✅ Loaded .env from: {path}")
        env_loaded = True
        break

if not env_loaded:
    print("[ENV LOADER] ⚠️ No .env file found in any expected location.")

# Optional checks
print("[ENV CHECK] COSMOS_ENDPOINT =", os.getenv("COSMOS_ENDPOINT"))
print("[ENV CHECK] SERVICEBUS_FQNS =", os.getenv("SERVICEBUS_FQNS"))
print("[ENV CHECK] BLOB_ACCOUNT_URL =", os.getenv("BLOB_ACCOUNT_URL"))

# ==========================================================
# Settings Model — safely pulls environment values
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
