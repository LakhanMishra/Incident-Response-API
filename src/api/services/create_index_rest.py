import os
import json
import requests
from dotenv import load_dotenv

# ✅ Load .env from root folder
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))

endpoint = os.getenv("SEARCH_ENDPOINT")
key = os.getenv("SEARCH_ADMIN_KEY")
index_name = os.getenv("SEARCH_INDEX_NAME", "incidents-index")

if not endpoint or not key:
    raise ValueError("❌ SEARCH_ENDPOINT or SEARCH_ADMIN_KEY missing in .env file")

print(f"Using endpoint: {endpoint}")
print(f"Creating index: {index_name}")

# ✅ Delete old index if exists
delete_url = f"{endpoint}/indexes('{index_name}')?api-version=2024-07-01"
requests.delete(delete_url, headers={"api-key": key, "Content-Type": "application/json"})
print(f"🗑️ Deleted old index (if existed) '{index_name}'")

# ✅ Define new index schema (updated to 384 dims for MiniLM-L6-v2)
index_body = {
    "name": index_name,
    "fields": [
        {"name": "id", "type": "Edm.String", "key": True, "searchable": False, "filterable": False},
        {"name": "service", "type": "Edm.String", "searchable": True, "filterable": True},
        {"name": "severity", "type": "Edm.String", "searchable": True, "filterable": True},
        {"name": "content", "type": "Edm.String", "searchable": True},
        {
            "name": "vector",
            "type": "Collection(Edm.Single)",
            "searchable": True,
            "dimensions": 384,  # ✅ Corrected for MiniLM-L6-v2
            "vectorSearchProfile": "vprof"
        }
    ],
    "vectorSearch": {
        "algorithms": [
            {"name": "hnsw-algo", "kind": "hnsw"}
        ],
        "profiles": [
            {"name": "vprof", "algorithm": "hnsw-algo"}
        ]
    }
}

# ✅ Create new index
create_url = f"{endpoint}/indexes?api-version=2024-07-01"
headers = {"Content-Type": "application/json", "api-key": key}

resp = requests.post(create_url, headers=headers, data=json.dumps(index_body))

if resp.status_code in (200, 201):
    print(f"✅ Successfully created index '{index_name}' with vector search (384 dims)")
else:
    print(f"❌ Failed to create index ({resp.status_code})")
    print(resp.text)
