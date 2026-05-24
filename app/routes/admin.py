from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Pipeline, Service, Integration, Alert
from app.routes.auth import get_current_user, hash_password, require_admin

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/templates")


def admin_only(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user or user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return user


@router.get("/users")
def manage_users(request: Request, db: Session = Depends(get_db)):
    user = admin_only(request, db)
    if isinstance(user, HTTPException.__class__):
        return RedirectResponse(url="/auth/login", status_code=302)
    users = db.query(User).all()
    return templates.TemplateResponse("admin/users.html", {
        "request": request, "user": user, "users": users
    })


@router.get("/users/new")
def new_user_form(request: Request, db: Session = Depends(get_db)):
    user = admin_only(request, db)
    return templates.TemplateResponse("admin/user_form.html", {
        "request": request, "user": user, "edit_user": None
    })


@router.post("/users/new")
def create_user(request: Request,
                username: str = Form(...),
                email: str = Form(...),
                password: str = Form(...),
                full_name: str = Form(""),
                role: str = Form("user"),
                db: Session = Depends(get_db)):
    user = admin_only(request, db)
    existing = db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first()
    if existing:
        users = db.query(User).all()
        return templates.TemplateResponse("admin/users.html", {
            "request": request, "user": user, "users": users,
            "error": "Username atau email sudah terdaftar"
        })
    new_user = User(
        username=username, email=email,
        hashed_password=hash_password(password),
        full_name=full_name, role=role
    )
    db.add(new_user)
    db.commit()
    return RedirectResponse(url="/admin/users", status_code=302)


@router.get("/users/{user_id}/edit")
def edit_user_form(request: Request, user_id: int, db: Session = Depends(get_db)):
    user = admin_only(request, db)
    edit_user = db.query(User).filter(User.id == user_id).first()
    if not edit_user:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse("admin/user_form.html", {
        "request": request, "user": user, "edit_user": edit_user
    })


@router.post("/users/{user_id}/edit")
def update_user(request: Request, user_id: int,
                username: str = Form(...),
                email: str = Form(...),
                password: str = Form(""),
                full_name: str = Form(""),
                role: str = Form("user"),
                is_active: bool = Form(True),
                db: Session = Depends(get_db)):
    user = admin_only(request, db)
    edit_user = db.query(User).filter(User.id == user_id).first()
    if not edit_user:
        raise HTTPException(status_code=404)
    edit_user.username = username
    edit_user.email = email
    edit_user.full_name = full_name
    edit_user.role = role
    edit_user.is_active = is_active
    if password:
        edit_user.hashed_password = hash_password(password)
    db.commit()
    return RedirectResponse(url="/admin/users", status_code=302)


@router.get("/settings")
def admin_settings(request: Request, db: Session = Depends(get_db)):
    user = admin_only(request, db)
    pipelines = db.query(Pipeline).count()
    services = db.query(Service).count()
    integrations = db.query(Integration).count()
    alerts = db.query(Alert).count()
    return templates.TemplateResponse("admin/settings.html", {
        "request": request, "user": user,
        "stats": {
            "pipelines": pipelines, "services": services,
            "integrations": integrations, "alerts": alerts
        }
    })
