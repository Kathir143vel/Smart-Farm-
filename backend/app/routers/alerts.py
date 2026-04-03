"""
Alerts System Router
Triggered when: NDVI cell hits high/critical, pest detected with high confidence,
or soil nutrient falls below threshold.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import random

router = APIRouter()

class Alert(BaseModel):
    id: str; cell_id: str; module: str; alert_type: str
    severity: str; message: str; recommendation: str
    triggered_at: str; resolved: bool; value: Optional[float] = None

class AlertsResponse(BaseModel):
    alerts: List[Alert]; total: int; active: int; critical: int

MOCK_ALERTS = [
    Alert(id="ALT001", cell_id="A4", module="NDVI", alert_type="NDVI Critical Drop",
          severity="critical", value=0.28,
          message="NDVI dropped from 0.61 to 0.28 — 54% decline in 7 days.",
          recommendation="Immediate irrigation check + soil moisture test. Possible drought stress or pest damage.",
          triggered_at=(datetime.now() - timedelta(hours=2)).isoformat(), resolved=False),
    Alert(id="ALT002", cell_id="B7", module="Pest", alert_type="Leaf Blight Detected",
          severity="high", value=0.91,
          message="MobileNet-V2 detected Leaf Blight with 91% confidence.",
          recommendation="Apply Mancozeb 75% WP @ 2.5 g/L immediately. Re-inspect in 7 days.",
          triggered_at=(datetime.now() - timedelta(hours=5)).isoformat(), resolved=False),
    Alert(id="ALT003", cell_id="C2", module="Soil", alert_type="Nitrogen Deficiency",
          severity="medium", value=22.0,
          message="N reading at 22 mg/kg — 45% below optimal (40-60 mg/kg).",
          recommendation="Apply Urea (46-0-0) at 120 kg/ha. Split application recommended.",
          triggered_at=(datetime.now() - timedelta(days=1)).isoformat(), resolved=False),
    Alert(id="ALT004", cell_id="D5", module="NDVI", alert_type="NDVI Recovery",
          severity="low", value=0.63,
          message="Cell D5 NDVI improved from 0.41 to 0.63 after irrigation intervention.",
          recommendation="Continue current irrigation schedule. Monitor weekly.",
          triggered_at=(datetime.now() - timedelta(days=2)).isoformat(), resolved=True),
    Alert(id="ALT005", cell_id="E1", module="Soil", alert_type="Potassium Deficiency",
          severity="medium", value=95.0,
          message="K at 95 mg/kg — below optimal (120-200 mg/kg).",
          recommendation="Apply MOP (0-0-60) at 60 kg/ha before next irrigation.",
          triggered_at=(datetime.now() - timedelta(days=3)).isoformat(), resolved=True),
]

@router.get("/", response_model=AlertsResponse)
def get_alerts(resolved: Optional[bool] = None, module: Optional[str] = None, severity: Optional[str] = None):
    alerts = MOCK_ALERTS
    if resolved is not None:
        alerts = [a for a in alerts if a.resolved == resolved]
    if module:
        alerts = [a for a in alerts if a.module.lower() == module.lower()]
    if severity:
        alerts = [a for a in alerts if a.severity.lower() == severity.lower()]
    active = sum(1 for a in MOCK_ALERTS if not a.resolved)
    critical = sum(1 for a in MOCK_ALERTS if a.severity == "critical" and not a.resolved)
    return AlertsResponse(alerts=alerts, total=len(MOCK_ALERTS), active=active, critical=critical)

class ResolveRequest(BaseModel):
    alert_id: str

@router.post("/resolve")
def resolve_alert(req: ResolveRequest):
    for alert in MOCK_ALERTS:
        if alert.id == req.alert_id:
            alert.resolved = True
            return {"success": True, "alert_id": req.alert_id}
    return {"success": False, "error": "Alert not found"}
