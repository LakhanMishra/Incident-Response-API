from pydantic import BaseModel, Field
from typing import Dict, Optional, List, Any
from datetime import datetime

class IncidentIn(BaseModel):
    correlation_id: str
    service: str
    severity: str = Field(..., pattern="^(Low|Medium|High|Critical)$")
    signals: Dict[str, float] = {}
    payload: Dict[str, Any] = {}

class Incident(IncidentIn):
    id: str
    created_at: datetime
    updated_at: datetime
    affected_services: List[str] = []
    root_cause_hint: Optional[str] = None
    remediation_suggestions: List[str] = []
    vector: Optional[List[float]] = None

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class RemediationRequest(BaseModel):
    incident_id: str
    action: str  # e.g., restart_service | scale_out | db_maintenance
    approve: bool = True
    message: str = "No message provided"

