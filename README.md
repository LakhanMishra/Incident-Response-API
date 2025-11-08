# Automated Incident Response API – Root-Cause & Remediation Engine (Azure)

Production-ready starter repo that implements an end-to-end, API-first observability and incident response platform on Microsoft Azure. It detects anomalies (via Azure Monitor -> Service Bus), correlates telemetry, enriches incidents with root-cause hints, persists to Cosmos DB, supports semantic search with Azure AI Search vectors, and orchestrates remediation via Logic Apps. Includes Application Insights/OpenTelemetry, KQL queries, Bicep IaC, and Azure DevOps CI/CD.

> **Stack**: FastAPI • Azure Functions (Python v2) • Azure Service Bus • Cosmos DB • Azure Blob • Azure AI Search (vector) • Logic Apps • App Insights/Log Analytics • Azure Key Vault • Managed Identity • Azure DevOps • Bicep

---

## Repo Layout

```
.
├── README.md
├── LICENSE
├── .gitignore
├── .env.sample
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── src
│   ├── api
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── configs.py
│   │   └── services
│   │       ├── cosmos_client.py
│   │       ├── servicebus_client.py
│   │       ├── storage_client.py
│   │       ├── search_client.py
│   │       ├── logicapps_client.py
│   │       ├── embeddings.py
│   │       └── telemetry.py
│   └── functions
│       ├── host.json
│       ├── local.settings.example.json
│       ├── correlate_incidents/__init__.py
│       ├── correlate_incidents/function.json
│       ├── compute_root_cause/__init__.py
│       ├── compute_root_cause/function.json
│       ├── archive_payloads/__init__.py
│       └── archive_payloads/function.json
├── src/bicep
│   ├── main.bicep
│   └── modules/*.bicep (key resources split by module)
├── src/kql
│   ├── queries.kql
│   └── workbooks/mttr-workbook.json
├── src/pipelines/azure-pipelines.yml
└── tests/test_api.py
```

---

## Features Mapped to Your Requirements

- **FastAPI REST APIs** for incident ingestion (`POST /incidents`), querying (`GET /incidents/:id`, `/incidents?filters`), semantic search (`POST /incidents/search`), and remediation orchestration (`POST /remediations/run`).  
- **Real-time detection** via **Azure Monitor** alerts routing to **Service Bus**. Functions consume queue to **correlate by `correlation_id` / time window** and **enrich**.
- **Root-cause hints**: rule-based signals (e.g., `DB timeouts + high CPU → probable overload`) + room to plug ML later.
- **Cosmos DB** (TTL) stores canonical incident docs: severity, affected services, hints, remediation suggestions.
- **Azure AI Search Vector Index** for semantic incident/runbook search (embeddings via Azure OpenAI or any embedding API).
- **Logic Apps** integration for remediation playbooks (restart/scale/DB maintenance) with approver step.
- **Blob Storage** archives raw telemetry, container logs, core dumps, runbook artifacts.
- **App Insights / OpenTelemetry** with KQL dashboards in Log Analytics (MTTR, SLA breaches, pipeline health).
- **Security** with **Managed Identity** + Key Vault secrets fallback for local dev.
- **Bicep IaC** to provision core resources and **Azure DevOps** pipeline for CI/CD (Docker build/push + deploy).

---

## Quick Start (Local)

1. **Python 3.10+** & **Docker** installed.
2. Copy `.env.sample` to `.env` and fill values.
3. Install and run API:
   ```bash
   python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn src.api.main:app --reload --port 8000
   ```
4. (Optional) Run Functions locally:
   ```bash
   pip install -r requirements.txt
   func start  # requires Azure Functions Core Tools
   ```
5. Call ingestion endpoint:
   ```bash
   curl -X POST http://localhost:8000/incidents \
     -H "Content-Type: application/json" \
     -d '{"correlation_id":"abc-123","service":"checkout","severity":"High","signals":{"cpu":92,"db_timeouts":4},"payload":{"msg":"spikes"}}'
   ```

---

## High-Level Deployment

- Use **Bicep** templates under `src/bicep` to provision: App Service (container), Function App, Service Bus, Cosmos DB, Storage, AI Search, Key Vault, Log Analytics + App Insights.
- Use **Azure DevOps** pipeline `src/pipelines/azure-pipelines.yml` to build image, push to ACR, deploy Web App/Functions, and run smoke tests.
- Configure Alerts in Azure Monitor to route to Service Bus queue defined in Bicep.
- Import the workbook `src/kql/workbooks/mttr-workbook.json` into Azure Monitor Workbooks.

---

## Notes

- Embedding generation is abstracted in `embeddings.py`. For production, enable **Azure OpenAI** or any embedding provider with API key in Key Vault.  
- The repo is production-lean but intentionally concise—extend rule sets, add RBAC and granular policy as needed.
- Use **Managed Identity** in Azure. Locally, SDKs fall back to `AZURE_*` connection strings/keys from `.env`.

---

## License
MIT
