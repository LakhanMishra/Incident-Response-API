# 🚨 Automated Incident Response API  
### **Root-Cause Analysis & Remediation Engine (Built on Azure)**  

A production-grade **FastAPI + Azure Serverless** backend that detects anomalies, correlates telemetry, identifies root causes, and triggers automated remediation workflows across cloud resources.  

Built for **intelligent observability** and **automated incident resolution** using Azure-native services — from Service Bus ingestion to Logic App-based recovery.

---

## 🧩 Table of Contents
- [✨ Overview](#-overview)
- [🧠 Features](#-features)
- [📁 Project Structure](#-project-structure)
- [⚙️ Tech Stack](#️-tech-stack)
- [🧪 Run Locally](#-run-locally)
- [☁️ Deploy to Azure](#️-deploy-to-azure)
- [📊 Observability & Analytics](#-observability--analytics)
- [🧠 Extensibility](#-extensibility)
- [🛡️ Security](#️-security)
- [🚀 Future Enhancements](#-future-enhancements)
- [📜 License](#-license)

---

## ✨ Overview
> A cloud-native **Incident Response Platform** that automates detection → correlation → remediation, powered by Azure Functions, Cosmos DB, AI Search, and Logic Apps.

---

## 🧠 Features

| Category | Description |
|-----------|-------------|
| 🧩 **Modular API Architecture** | Built with **FastAPI**, clean separation under `src/api/services`. |
| ⚡ **Event-Driven Processing** | Azure Functions consume **Service Bus** alerts and enrich incidents. |
| 🧠 **Root-Cause Detection** | Rule-based + telemetry correlation for CPU, DB, and service anomalies. |
| 🔍 **Semantic Search** | Integrates **Azure AI Search (Vector)** via `embeddings.py` for natural-language queries. |
| ☁️ **Cloud-Native IaC** | **Bicep** templates provision all core Azure resources. |
| 🔐 **Security by Default** | Uses **Managed Identity + Key Vault**; no secrets in code. |
| 📈 **Observability** | Application Insights + Log Analytics + OpenTelemetry. |
| 🧰 **CI/CD Automation** | **Azure DevOps Pipeline** for test → package → deploy to App Service. |

---

## 📁 Project Structure
Incident-Response-API/
├── .env
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
│
├── src/
│   ├── api/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── configs.py
│   │   └── services/
│   │       ├── cosmos_client.py
│   │       ├── servicebus_client.py
│   │       ├── storage_client.py
│   │       ├── search_client.py
│   │       ├── logicapps_client.py
│   │       ├── embeddings.py
│   │       └── telemetry.py
│   │
│   ├── bicep/
│   │   ├── main.bicep
│   │   └── modules/
│   │       ├── app-insights.bicep
│   │       ├── cosmos.bicep
│   │       ├── log-analytics.bicep
│   │       ├── search.bicep
│   │       ├── servicebus.bicep
│   │       ├── storage.bicep
│   │       └── telemetry.bicep
│   │
│   ├── functions/
│   │   ├── archive_payloads/
│   │   │   ├── __init__.py
│   │   │   └── function.json
│   │   ├── correlate_incidents/
│   │   │   ├── __init__.py
│   │   │   └── function.json
│   │   ├── compute_root_cause/
│   │   │   ├── __init__.py
│   │   │   └── function.json
│   │   └── host.json
│   │
│   ├── kql/
│   │   ├── queries.kql
│   │   └── workbooks/
│   │       └── mttr-workbook.json
│   │
│   ├── pipelines/
│   │   └── azure-pipelines.yml
│   │
│   └── tests/
│       ├── conftest.py
│       ├── test_api_gateway_incident.py
│       ├── test_cosmos_client.py
│       ├── test_logicapps_client.py
│       ├── test_search_client.py
│       └── test_servicebus_client.py
│
└── bulk_ingest.py


## ⚙️ Tech Stack
| Layer | Technology |
|--------|-------------|
| **Framework** | FastAPI (Python 3.12) |
| **Messaging** | Azure Service Bus |
| **Database** | Azure Cosmos DB (NoSQL) |
| **Vector Search** | Azure AI Search (Cognitive Search) |
| **Storage** | Azure Blob Storage |
| **Automation** | Azure Logic Apps |
| **Monitoring** | Application Insights + Log Analytics (KQL) |
| **Infrastructure** | Azure Bicep Templates |
| **CI/CD** | Azure DevOps Pipelines |
| **Security** | Managed Identity + Azure Key Vault |
| **Telemetry** | OpenTelemetry SDK |

---

## 🧪 Run Locally
```bash
# 1️⃣ Setup virtual environment
python -m venv .venv
. .venv/Scripts/activate      # Windows

# 2️⃣ Install dependencies
pip install -r requirements.txt

# 3️⃣ Start FastAPI server
uvicorn src.api.main:app --reload --port 8000

# 4️⃣ Test API
curl -X POST http://localhost:8000/incidents \
  -H "Content-Type: application/json" \
  -d '{"correlation_id":"abc-123","service":"checkout","severity":"High"}'

☁️ Deploy to Azure
<details> <summary>CI/CD Pipeline (Click to expand ⚙️)</summary>

🚀 Azure DevOps Pipeline Highlights
File: src/pipelines/azure-pipelines.yml
✅ Runs Python unit tests
📦 Creates ZIP artifact
🚀 Deploys to Azure App Service via Service Connection
🔁 Auto-restarts App Service after deployment

Configuration:
azureSubscription: 'My-Azure-Connection'   # Service connection name
appName: 'incident-api-app'                # App Service name
package: '$(Build.ArtifactStagingDirectory)\site.zip'
deploymentMethod: 'zipDeploy'
Resource Group: incident-rg
Region: East Asia
</details>

📊 Observability & Analytics
| Component              | Purpose                                              |
| ---------------------- | ---------------------------------------------------- |
| **queries.kql**        | Predefined KQL queries for incident pattern analysis |
| **mttr-workbook.json** | Azure Monitor workbook for MTTR & SLA metrics        |
| **telemetry.py**       | Custom OpenTelemetry traces → App Insights           |

🧠 Extensibility
✅ Add signal processors → src/api/services/
✅ Extend vector embeddings → embeddings.py
✅ Add Logic Apps via bicep/modules/logicapps.bicep
✅ Scale Function Apps for parallel correlation & analysis

🛡️ Security
🔒 Managed Identity for Azure resources
🔑 Local fallback via .env config
🧰 Secrets stored only in Azure Key Vault, never in code

🚀 Future Enhancements
🤖 LLM-based root-cause explanations
🧮 ML models for dynamic anomaly detection
🛠️ Azure Sentinel integration for SOC automation
🧱 Role-based access and policy layer

📜 License
MIT License © 2025 Lakhan Mishra

⭐ Developed by Lakhan Mishra — Cloud API Engineer | Azure Cloud Developer 