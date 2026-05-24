from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Pipeline, Stage, Approval, User, Alert
from app.routes.auth import get_current_user

router = APIRouter(prefix="/pipelines", tags=["pipelines"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_pipelines(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipelines = db.query(Pipeline).order_by(Pipeline.created_at.desc()).all()
    return templates.TemplateResponse("pipelines/list.html", {
        "request": request, "user": user, "pipelines": pipelines
    })


@router.get("/new")
def new_pipeline_form(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    return templates.TemplateResponse("pipelines/form.html", {
        "request": request, "user": user, "pipeline": None
    })


@router.post("/new")
def create_pipeline(request: Request,
                    name: str = Form(...),
                    description: str = Form(""),
                    repo_url: str = Form(""),
                    branch: str = Form("main"),
                    db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipeline = Pipeline(
        name=name, description=description, repo_url=repo_url,
        branch=branch, status="idle", triggered_by=user.username
    )
    db.add(pipeline)
    db.commit()
    db.refresh(pipeline)
    return RedirectResponse(url=f"/pipelines/{pipeline.id}", status_code=302)


@router.get("/{pipeline_id}")
def detail_pipeline(request: Request, pipeline_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    stages = db.query(Stage).filter(Stage.pipeline_id == pipeline_id).order_by(Stage.order).all()
    approvals = db.query(Approval).filter(Approval.pipeline_id == pipeline_id).all()
    return templates.TemplateResponse("pipelines/detail.html", {
        "request": request, "user": user, "pipeline": pipeline,
        "stages": stages, "approvals": approvals
    })


@router.get("/{pipeline_id}/flow")
def flow_pipeline(request: Request, pipeline_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404)
    stages = db.query(Stage).filter(Stage.pipeline_id == pipeline_id).order_by(Stage.order).all()
    return templates.TemplateResponse("pipelines/flow.html", {
        "request": request, "user": user, "pipeline": pipeline, "stages": stages
    })


@router.post("/{pipeline_id}/run")
def run_pipeline(request: Request, pipeline_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404)

    pipeline.status = "running"
    pipeline.started_at = datetime.now(timezone.utc)

    stage_defs = [
        ("Checkout Code", 1, False),
        ("Dependency Scan (Trivy)", 2, False),
        ("SAST Analysis (Semgrep)", 3, False),
        ("Secret Scanning (TruffleHog)", 4, False),
        ("Build & Unit Test", 5, False),
        ("Container Image Scan", 6, True),
        ("Deploy to Staging", 7, True),
        ("Integration Test", 8, False),
        ("DAST Analysis", 9, True),
        ("Approval to Production", 10, True),
        ("Deploy to Production", 11, False),
        ("Post-Deploy Monitoring", 12, False),
    ]
    for sname, order, req_app in stage_defs:
        stage = db.query(Stage).filter(
            Stage.pipeline_id == pipeline_id, Stage.order == order
        ).first()
        if not stage:
            stage = Stage(
                pipeline_id=pipeline_id, name=sname, order=order,
                status="pending", requires_approval=req_app
            )
            db.add(stage)
    db.commit()
    return RedirectResponse(url=f"/pipelines/{pipeline_id}/flow", status_code=302)


@router.post("/{pipeline_id}/stage/{stage_id}/simulate")
def simulate_stage(request: Request, pipeline_id: int, stage_id: int,
                   db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    stage = db.query(Stage).filter(Stage.id == stage_id, Stage.pipeline_id == pipeline_id).first()
    if not stage:
        raise HTTPException(status_code=404)
    from random import choice
    status = choice(["success", "failed"])
    stage.status = status
    stage.started_at = datetime.now(timezone.utc)
    stage.finished_at = datetime.now(timezone.utc)
    log_text = f"[{datetime.now().strftime('%H:%M:%S')}] Stage: {stage.name}\n"
    log_text += f"[{datetime.now().strftime('%H:%M:%S')}] Status: {status.upper()}\n"
    log_text += f"[{datetime.now().strftime('%H:%M:%S')}] Duration: {choice(['12s', '34s', '1m 2s', '45s'])}\n"
    if stage.requires_approval and status == "success":
        log_text += f"[{datetime.now().strftime('%H:%M:%S')}] ⏳ Menunggu approval...\n"
        approval = Approval(pipeline_id=pipeline_id, stage_id=stage.id, status="pending")
        db.add(approval)
        alert = Alert(
            title=f"Approval Required: {stage.name}",
            message=f"Pipeline '{stage.pipeline.name}' membutuhkan approval untuk {stage.name}",
            severity="warning", source="pipeline"
        )
        db.add(alert)
    stage.log = log_text
    db.commit()
    return RedirectResponse(url=f"/pipelines/{pipeline_id}/flow", status_code=302)


@router.post("/{pipeline_id}/complete")
def complete_pipeline(request: Request, pipeline_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404)
    stages = db.query(Stage).filter(Stage.pipeline_id == pipeline_id).all()
    all_success = all(s.status == "success" for s in stages)
    pipeline.status = "success" if all_success else "failed"
    pipeline.finished_at = datetime.now(timezone.utc)

    alert = Alert(
        title=f"Pipeline {pipeline.name}: {'✅ Succeeded' if all_success else '❌ Failed'}",
        message=f"Pipeline {pipeline.name} selesai dengan status {'success' if all_success else 'failed'}",
        severity="success" if all_success else "critical",
        source="pipeline"
    )
    db.add(alert)
    db.commit()
    return RedirectResponse(url=f"/pipelines/{pipeline_id}", status_code=302)
