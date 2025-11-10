# src/api/services/search_client.py
import json
import requests
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
# ✅ FIXED IMPORTS (removed dots)
from configs import settings
from services.embeddings import embed_text

_client = None


def _init():
    """Initialize the Azure Cognitive Search SDK client for non-vector ops."""
    global _client
    if _client:
        return

    if settings.search_endpoint and settings.search_admin_key:
        print("[SearchClient] 🔗 Connected to Azure Cognitive Search.")
        _client = SearchClient(
            endpoint=settings.search_endpoint,
            index_name=settings.search_index_name,
            credential=AzureKeyCredential(settings.search_admin_key),
        )
    else:
        print("[SearchClient] ❌ Missing SEARCH_ENDPOINT or SEARCH_ADMIN_KEY.")


def upsert_incident_vector(doc: dict):
    """
    Upload or update an incident document in Azure Search
    along with its 384-dimensional embedding vector.
    """
    _init()
    if not _client:
        print("[SearchClient] ⚠️ Skipped — client not initialized.")
        return

    # ✅ Combine fields for embedding
    text = (
        f"{doc.get('service', '')} "
        f"{doc.get('severity', '')} "
        f"{doc.get('root_cause_hint', '')} "
        f"{doc.get('content', '')} "
        f"{doc.get('payload', '')}"
    ).strip()

    # ✅ Generate normalized 384-dim vector
    vec = embed_text(text)

    payload = {
        "id": doc["id"],
        "service": doc.get("service"),
        "severity": doc.get("severity"),
        "content": text,
        "vector": vec,
    }

    try:
        _client.merge_or_upload_documents([payload])
        print(f"[SearchClient] ✅ Indexed incident {doc['id']} successfully.")
    except Exception as e:
        print(f"[SearchClient] ❌ Indexing failed: {e}")


def semantic_search(query: str, top_k: int = 5):
    """
    Perform a **hybrid semantic search** (vector + keyword) using Azure Search REST API.
    This bypasses SDK limitations and works with API version 2024-07-01.
    """
    _init()

    if not settings.search_endpoint or not settings.search_admin_key:
        print("[SearchClient] ❌ Missing endpoint or key.")
        return []

    # ✅ Generate query embedding
    query_vec = embed_text(query)

    # ✅ Build REST payload (hybrid mode)
    payload = {
        "count": True,
        "top": top_k,
        "select": "id, service, severity, content",
        "vectorQueries": [
            {
                "kind": "vector",
                "fields": "vector",
                "k": top_k,
                "vector": query_vec,
            }
        ],
        "search": query  # keyword fallback
    }

    headers = {
        "Content-Type": "application/json",
        "api-key": settings.search_admin_key,
    }

    search_url = (
        f"{settings.search_endpoint}/indexes/{settings.search_index_name}/docs/search"
        f"?api-version=2024-07-01"
    )

    print(f"[SearchClient] 🔍 Performing REST hybrid search for: '{query}'")

    try:
        resp = requests.post(search_url, headers=headers, data=json.dumps(payload))
        if resp.status_code not in (200, 201):
            print(f"[SearchClient] ❌ REST search failed ({resp.status_code}) → {resp.text}")
            return []

        data = resp.json()
        results = data.get("value", [])
        print(f"[SearchClient] ✅ Retrieved {len(results)} results from Azure Search (REST).")
        return results

    except Exception as e:
        print(f"[SearchClient] ❌ REST search exception: {e}")
        return []