from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Service, Alert
from app.routes.auth import get_current_user

router = APIRouter(prefix="/services", tags=["services"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_services(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    services = db.query(Service).all()
    return templates.TemplateResponse("services/list.html", {
        "request": request, "user": user, "services": services
    })


@router.get("/new")
def new_service_form(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    return templates.TemplateResponse("services/form.html", {
        "request": request, "user": user, "service": None
    })


@router.post("/new")
def create_service(request: Request,
                   name: str = Form(...),
                   service_type: str = Form(""),
                   url: str = Form(""),
                   ip_address: str = Form(""),
                   port: int = Form(0),
                   db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    svc = Service(name=name, service_type=service_type, url=url,
                  ip_address=ip_address, port=port, status="unknown")
    db.add(svc)
    db.commit()
    return RedirectResponse(url="/services", status_code=302)


@router.get("/{service_id}/edit")
def edit_service_form(request: Request, service_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse("services/form.html", {
        "request": request, "user": user, "service": svc
    })


@router.post("/{service_id}/edit")
def update_service(request: Request, service_id: int,
                   name: str = Form(...),
                   service_type: str = Form(""),
                   url: str = Form(""),
                   ip_address: str = Form(""),
                   port: int = Form(0),
                   db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404)
    svc.name = name
    svc.service_type = service_type
    svc.url = url
    svc.ip_address = ip_address
    svc.port = port
    db.commit()
    return RedirectResponse(url="/services", status_code=302)


@router.post("/{service_id}/check")
def check_service(request: Request, service_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404)
    import httpx
    old_status = svc.status
    try:
        url_to_check = svc.url if svc.url else f"http://{svc.ip_address}:{svc.port}"
        r = httpx.get(url_to_check, timeout=5.0)
        svc.status = "up" if r.status_code < 500 else "degraded"
    except Exception:
        svc.status = "down"
    svc.last_checked = datetime.now(timezone.utc)

    if old_status != "down" and svc.status == "down":
        alert = Alert(
            title=f"Service Down: {svc.name}",
            message=f"Service {svc.name} ({svc.url or svc.ip_address}) tidak merespon",
            severity="critical", source="service"
        )
        db.add(alert)
    elif old_status == "down" and svc.status == "up":
        alert = Alert(
            title=f"Service Recovered: {svc.name}",
            message=f"Service {svc.name} sudah kembali normal",
            severity="success", source="service"
        )
        db.add(alert)
    db.commit()
    return RedirectResponse(url="/services", status_code=302)


@router.post("/{service_id}/delete")
def delete_service(request: Request, service_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404)
    db.delete(svc)
    db.commit()
    return RedirectResponse(url="/services", status_code=302)
