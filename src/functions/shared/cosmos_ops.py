from azure.cosmos import CosmosClient
import os

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
COSMOS_KEY = os.getenv("COSMOS_KEY")
COSMOS_DB = os.getenv("COSMOS_DB", "incidentdb")
COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "pipeline_health")

_client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
_db = _client.create_database_if_not_exists(COSMOS_DB)
_container = _db.create_container_if_not_exists(
    id=COSMOS_CONTAINER,
    partition_key={"paths": ["/name"], "kind": "Hash"}
)

def touch_pipeline_health(name: str, status: str, ts: str):
    """
    Upserts a document in Cosmos DB to track pipeline function health.
    """
    try:
        _container.upsert_item({
            "id": name,
            "name": name,
            "status": status,
            "timestamp": ts
        })
        print(f"[cosmos_ops] Updated pipeline health: {name} -> {status}")
    except Exception as e:
        print(f"[cosmos_ops] Failed to update pipeline health: {e}")
