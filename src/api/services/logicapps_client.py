import requests
# ✅ FIXED IMPORT (removed dots)
from configs import settings

def trigger_remediation(incident_id: str, action: str, approve: bool = True, message: str = ""):
    """
    Trigger the Azure Logic App remediation workflow with full incident context.
    """
    if not settings.logic_app_remediation_url:
        return {"status": "skipped", "reason": "No Logic App URL configured"}

    body = {
        "incident_id": incident_id,
        "action": action,
        "approve": approve,
        "message": message or "No message provided"
    }

    try:
        r = requests.post(settings.logic_app_remediation_url, json=body, timeout=20)
        r.raise_for_status()
        return r.json() if r.headers.get("content-type", "").startswith("application/json") else {"status": "ok"}
    except Exception as e:
        return {"status": "failed", "error": str(e)}