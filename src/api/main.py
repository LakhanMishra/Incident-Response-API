from fastapi import FastAPI, HTTPException
from datetime import datetime
import uuid

# ✅ Try local import (when running in Azure / flattened ZIP)
try:
    from models import IncidentIn, Incident, SearchRequest, RemediationRequest
    from services import cosmos_client, servicebus_client, storage_client, search_client, logicapps_client
    from services.telemetry import setup_tracing
    from configs import settings
except ModuleNotFoundError:
    # ✅ Fallback for local development (when src exists)
    from src.api.models import IncidentIn, Incident, SearchRequest, RemediationRequest
    from src.api.services import cosmos_client, servicebus_client, storage_client, search_client, logicapps_client
    from src.api.services.telemetry import setup_tracing
    from src.api.configs import settings




# ---------------------------------------------------------------------------
# 🚀 FASTAPI INITIALIZATION WITH METADATA
# ---------------------------------------------------------------------------
app = FastAPI(
    title="⚡ Automated Incident Response API",
    version="2.1.0",
    description="""
An **API-first observability and incident response platform** built on Microsoft Azure.

This system:
- Detects and correlates service incidents in real-time  
- Generates root-cause hints automatically  
- Triggers remediation workflows via **Logic Apps**
- Stores incidents in **Cosmos DB** (metadata only, embeddings excluded)  
- Publishes events to **Service Bus**  
- Archives payloads to **Blob Storage**  
- Enables semantic search through **Azure Cognitive Search**
    """,
    contact={
        "name": "Lakhan Mishra",
        "url": "https://azure.microsoft.com",
        "email": "support@incident-response.ai",
    },
    license_info={"name": "MIT License"},
)

# ---------------------------------------------------------------------------
# 🔍 TELEMETRY SETUP
# ---------------------------------------------------------------------------
tracer = setup_tracing("incident-api", app)


# ---------------------------------------------------------------------------
# 🧠 ROOT-CAUSE HINT LOGIC
# ---------------------------------------------------------------------------
def _root_cause_hint(signals: dict) -> str | None:
    cpu = signals.get("cpu", 0)
    db_timeouts = signals.get("db_timeouts", 0)
    lat_p95 = signals.get("latency_p95", 0)

    if db_timeouts >= 3 and cpu >= 85:
        return "Probable overload: DB timeouts with high CPU"
    if lat_p95 > 1500 and cpu > 80:
        return "High latency likely due to CPU saturation"
    if db_timeouts >= 5:
        return "DB connectivity/lock contention suspected"
    return None


# ---------------------------------------------------------------------------
# 🧾 INCIDENT MANAGEMENT ENDPOINTS
# ---------------------------------------------------------------------------
@app.post(
    "/incidents",
    response_model=Incident,
    status_code=201,
    tags=["🧭 Incidents"],
    summary="Create a new incident",
    response_description="Returns the saved incident document with root-cause hints and remediation suggestions.",
)
def create_incident(inc: IncidentIn):
    """
    Ingests a new incident record into the system.

    **Process Flow:**
    - Archives raw payload to Blob Storage  
    - Saves enriched incident data (without vector) in Cosmos DB  
    - Pushes vector only to Azure Search  
    - Publishes event to Service Bus
    """
    doc = inc.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["created_at"] = datetime.utcnow().isoformat()
    doc["updated_at"] = doc["created_at"]
    doc["affected_services"] = [inc.service]
    doc["root_cause_hint"] = _root_cause_hint(inc.signals) or "Needs investigation"
    doc["remediation_suggestions"] = [
        "restart_service" if inc.signals.get("cpu", 0) > 80 else "scale_out",
        "db_maintenance" if inc.signals.get("db_timeouts", 0) >= 3 else "observe",
    ]

    # ✅ Archive raw payload to Blob Storage
    storage_client.archive_payload(
        inc.correlation_id, {"signals": inc.signals, "payload": inc.payload}
    )

    # ✅ Save incident metadata to Cosmos DB (no embedding)
    doc_copy = dict(doc)
    doc_copy.pop("vector", None)  # remove vector if present
    saved = cosmos_client.save_incident(doc_copy)

    # ✅ Generate embedding & push to Azure Cognitive Search
    try:
        search_client.upsert_incident_vector(doc)  # search_client handles embedding internally
    except Exception as e:
        print(f"[Warning] Search index update failed: {e}")

    # ✅ Publish event to Service Bus
    try:
        servicebus_client.send_incident_event({"type": "incident.created", "id": saved["id"]})
    except Exception:
        pass

    return saved


@app.get("/incidents/{incident_id}", response_model=Incident, tags=["🧭 Incidents"], summary="Get a specific incident by ID")
def get_incident(incident_id: str):
    try:
        return cosmos_client.get_incident(incident_id)
    except KeyError:
        raise HTTPException(404, "Incident not found")


@app.get("/incidents", tags=["🧭 Incidents"], summary="List all incidents with optional filters")
def list_incidents(service: str | None = None, severity: str | None = None, top: int = 50):
    return cosmos_client.query_incidents(service, severity, top)


@app.post("/incidents/search", tags=["🔎 Search"], summary="Semantic search across incidents")
def search_incidents(req: SearchRequest):
    results = search_client.semantic_search(req.query, req.top_k)
    return {"results": [dict(r) for r in results]}


# ---------------------------------------------------------------------------
# ⚙️ REMEDIATION ENDPOINT
# ---------------------------------------------------------------------------
@app.post("/remediations/run", tags=["🧩 Remediation"], summary="Trigger remediation Logic App workflow")
def run_remediation(req: RemediationRequest):
    return logicapps_client.trigger_remediation(
        req.incident_id,
        req.action,
        req.approve,
        req.message,
    )


# ---------------------------------------------------------------------------
# ✅ HEALTHCHECK
# ---------------------------------------------------------------------------
@app.get("/health", tags=["🩺 Health"], summary="Health check endpoint")
def health_check():
    return {"status": "healthy", "app": "incident-api", "version": "2.1.0"}
