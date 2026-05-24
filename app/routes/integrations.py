from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Integration
from app.routes.auth import get_current_user

router = APIRouter(prefix="/integrations", tags=["integrations"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_integrations(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integrations = db.query(Integration).all()
    return templates.TemplateResponse("integrations/list.html", {
        "request": request, "user": user, "integrations": integrations
    })


@router.get("/new")
def new_integration_form(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    return templates.TemplateResponse("integrations/form.html", {
        "request": request, "user": user, "integration": None
    })


@router.post("/new")
def create_integration(request: Request,
                       name: str = Form(...),
                       provider: str = Form(...),
                       api_url: str = Form(""),
                       token: str = Form(""),
                       token_type: str = Form("bearer"),
                       ip_address: str = Form(""),
                       db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integ = Integration(
        name=name, provider=provider, api_url=api_url,
        token=token, token_type=token_type, ip_address=ip_address
    )
    db.add(integ)
    db.commit()
    return RedirectResponse(url="/integrations", status_code=302)


@router.get("/{integ_id}/edit")
def edit_integration_form(request: Request, integ_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integ = db.query(Integration).filter(Integration.id == integ_id).first()
    if not integ:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse("integrations/form.html", {
        "request": request, "user": user, "integration": integ
    })


@router.post("/{integ_id}/edit")
def update_integration(request: Request, integ_id: int,
                       name: str = Form(...),
                       provider: str = Form(...),
                       api_url: str = Form(""),
                       token: str = Form(""),
                       token_type: str = Form("bearer"),
                       ip_address: str = Form(""),
                       db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integ = db.query(Integration).filter(Integration.id == integ_id).first()
    if not integ:
        raise HTTPException(status_code=404)
    integ.name = name
    integ.provider = provider
    integ.api_url = api_url
    if token:
        integ.token = token
    integ.token_type = token_type
    integ.ip_address = ip_address
    db.commit()
    return RedirectResponse(url="/integrations", status_code=302)


@router.post("/{integ_id}/test")
def test_integration(request: Request, integ_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integ = db.query(Integration).filter(Integration.id == integ_id).first()
    if not integ:
        raise HTTPException(status_code=404)
    import httpx
    try:
        headers = {}
        if integ.token:
            if integ.token_type == "bearer":
                headers["Authorization"] = f"Bearer {integ.token}"
            elif integ.token_type == "basic":
                headers["Authorization"] = f"Basic {integ.token}"
        r = httpx.get(integ.api_url, headers=headers, timeout=10.0)
        if r.status_code < 500:
            integ.last_used = datetime.now(timezone.utc)
            db.commit()
            return RedirectResponse(url="/integrations?test=ok", status_code=302)
    except Exception:
        pass
    return RedirectResponse(url="/integrations?test=fail", status_code=302)


@router.post("/{integ_id}/delete")
def delete_integration(request: Request, integ_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    integ = db.query(Integration).filter(Integration.id == integ_id).first()
    if not integ:
        raise HTTPException(status_code=404)
    db.delete(integ)
    db.commit()
    return RedirectResponse(url="/integrations", status_code=302)
