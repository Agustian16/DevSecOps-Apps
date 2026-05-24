from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Approval, Stage, Pipeline, Alert
from app.routes.auth import get_current_user

router = APIRouter(prefix="/approvals", tags=["approvals"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_approvals(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    approvals = db.query(Approval).order_by(Approval.created_at.desc()).all()
    return templates.TemplateResponse("approvals/list.html", {
        "request": request, "user": user, "approvals": approvals
    })


@router.get("/pending")
def pending_approvals(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    approvals = db.query(Approval).filter(Approval.status == "pending").order_by(
        Approval.created_at.desc()).all()
    return templates.TemplateResponse("approvals/list.html", {
        "request": request, "user": user, "approvals": approvals, "filter": "pending"
    })


@router.post("/{approval_id}/approve")
def approve_stage(request: Request, approval_id: int,
                  comment: str = Form(""),
                  db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    approval = db.query(Approval).filter(Approval.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404)
    approval.status = "approved"
    approval.approver_id = user.id
    approval.comment = comment
    approval.decided_at = datetime.now(timezone.utc)

    stage = db.query(Stage).filter(Stage.id == approval.stage_id).first()
    if stage:
        stage.approved_by = user.id

    alert = Alert(
        title=f"✅ Approval Diberikan: {stage.name if stage else 'N/A'}",
        message=f"Pipeline '{approval.pipeline.name}' di-approve oleh {user.username}",
        severity="success", source="approval"
    )
    db.add(alert)
    db.commit()
    return RedirectResponse(url="/approvals/pending", status_code=302)


@router.post("/{approval_id}/reject")
def reject_stage(request: Request, approval_id: int,
                 comment: str = Form(""),
                 db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    approval = db.query(Approval).filter(Approval.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404)
    approval.status = "rejected"
    approval.approver_id = user.id
    approval.comment = comment
    approval.decided_at = datetime.now(timezone.utc)

    stage = db.query(Stage).filter(Stage.id == approval.stage_id).first()
    pipeline = approval.pipeline
    if pipeline:
        pipeline.status = "failed"

    alert = Alert(
        title=f"❌ Approval Ditolak: {stage.name if stage else 'N/A'}",
        message=f"Pipeline '{pipeline.name if pipeline else 'N/A'}' ditolak oleh {user.username}. Alasan: {comment}",
        severity="critical", source="approval"
    )
    db.add(alert)
    db.commit()
    return RedirectResponse(url="/approvals/pending", status_code=302)
