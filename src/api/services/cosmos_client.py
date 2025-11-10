from azure.cosmos import CosmosClient, PartitionKey
from typing import Dict, Any
# ✅ FIXED IMPORTS (removed dots)
from services import search_client as search
from configs import settings
import uuid, datetime as dt
from services.embeddings import embed_text  # ✅ FIXED IMPORT


_client = None
_db = None
_container = None


def _init():
    global _client, _db, _container
    if _client:
        return
    _client = CosmosClient(settings.cosmos_endpoint, credential=settings.cosmos_key)
    _db = _client.create_database_if_not_exists(settings.cosmos_db)
    _container = _db.create_container_if_not_exists(
        id=settings.cosmos_container,
        partition_key=PartitionKey(path="/service"),
        offer_throughput=400
    )


def save_incident(doc: Dict[str, Any]) -> Dict[str, Any]:
    _init()
    doc.setdefault("id", str(uuid.uuid4()))
    ts = dt.datetime.utcnow().isoformat()
    doc.setdefault("created_at", ts)
    doc["updated_at"] = ts

    # ✅ Add vector embedding for semantic search
    text_for_vector = f"{doc.get('service','')} {doc.get('severity','')} {doc.get('root_cause_hint','')} {doc.get('payload','')}"
    doc["vector"] = embed_text(text_for_vector)

    # ✅ Save to Cosmos DB
    saved = _container.upsert_item(doc)

    # ✅ Push vector document to Azure Cognitive Search
    try:
        search.upsert_incident_vector(saved)
    except Exception as e:
        print(f"[Search Index] Skipped indexing due to error: {e}")

    return saved


def get_incident(incident_id: str) -> Dict[str, Any]:
    _init()
    query = "SELECT * FROM c WHERE c.id=@id"
    items = list(_container.query_items(
        query=query,
        parameters=[{"name": "@id", "value": incident_id}],
        enable_cross_partition_query=True
    ))
    if not items:
        raise KeyError("Incident not found")
    return items[0]


def query_incidents(service: str | None = None, severity: str | None = None, top: int = 50):
    _init()
    filters = []
    params = []
    if service:
        filters.append("c.service=@service")
        params.append({"name": "@service", "value": service})
    if severity:
        filters.append("c.severity=@severity")
        params.append({"name": "@severity", "value": severity})
    where = (" WHERE " + " AND ".join(filters)) if filters else ""
    query = f"SELECT TOP {top} * FROM c{where} ORDER BY c._ts DESC"
    return list(_container.query_items(query=query, parameters=params, enable_cross_partition_query=True))