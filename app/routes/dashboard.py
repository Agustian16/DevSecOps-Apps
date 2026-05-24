from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Pipeline, Stage, Service, Alert, Approval, Integration
from app.routes.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return templates.TemplateResponse("login.html", {"request": request})

    pipelines = db.query(Pipeline).order_by(Pipeline.created_at.desc()).limit(10).all()
    pipeline_count = db.query(func.count(Pipeline.id)).scalar() or 0
    active_pipelines = db.query(func.count(Pipeline.id)).filter(
        Pipeline.status.in_(["running", "pending"])
    ).scalar() or 0

    services = db.query(Service).all()
    service_up = sum(1 for s in services if s.status == "up")
    service_down = sum(1 for s in services if s.status == "down")

    alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(10).all()
    alert_count = db.query(func.count(Alert.id)).filter(Alert.is_read == False).scalar() or 0
    critical_alerts = db.query(func.count(Alert.id)).filter(
        Alert.severity == "critical", Alert.is_read == False
    ).scalar() or 0

    pending_approvals = db.query(func.count(Approval.id)).filter(
        Approval.status == "pending"
    ).scalar() or 0

    integrations = db.query(Integration).all()

    stage_stats = db.query(Stage.status, func.count(Stage.id)).group_by(Stage.status).all()
    stage_pass = sum(c for s, c in stage_stats if s == "success")
    stage_fail = sum(c for s, c in stage_stats if s == "failed")
    stage_total = sum(c for _, c in stage_stats) or 1

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "pipelines": pipelines,
        "pipeline_count": pipeline_count,
        "active_pipelines": active_pipelines,
        "services": services,
        "service_up": service_up,
        "service_down": service_down,
        "alerts": alerts,
        "alert_count": alert_count,
        "critical_alerts": critical_alerts,
        "pending_approvals": pending_approvals,
        "integrations": integrations,
        "stage_pass": stage_pass,
        "stage_fail": stage_fail,
        "stage_total": stage_total,
        "now": datetime.now(timezone.utc),
    })
