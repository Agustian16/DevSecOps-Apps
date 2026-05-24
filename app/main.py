from fastapi import FastAPI, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import User
from app.routes import auth, dashboard, pipelines, services, integrations, approvals, admin
from app.routes.auth import get_current_user, hash_password

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevSecOps Dashboard", version="1.0.0")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(pipelines.router)
app.include_router(services.router)
app.include_router(integrations.router)
app.include_router(approvals.router)
app.include_router(admin.router)

templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
def startup():
    db = next(get_db())
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@devsecops.local",
                hashed_password=hash_password("admin123"),
                full_name="Administrator",
                role="admin"
            )
            db.add(admin)
            db.commit()
        user = db.query(User).filter(User.username == "user").first()
        if not user:
            user = User(
                username="user",
                email="user@devsecops.local",
                hashed_password=hash_password("user123"),
                full_name="Regular User",
                role="user"
            )
            db.add(user)
            db.commit()
    finally:
        db.close()


@app.get("/")
def root():
    return RedirectResponse(url="/dashboard")


@app.get("/alerts")
def list_alerts(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    from app.models import Alert
    alerts = db.query(Alert).order_by(Alert.created_at.desc()).all()
    return templates.TemplateResponse("alerts.html", {
        "request": request, "user": user, "alerts": alerts
    })


@app.post("/alerts/{alert_id}/read")
def mark_alert_read(alert_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    from app.models import Alert
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_read = True
        db.commit()
    return RedirectResponse(url="/alerts", status_code=302)


@app.post("/alerts/read-all")
def mark_all_read(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)
    from app.models import Alert
    db.query(Alert).filter(Alert.is_read == False).update({"is_read": True})
    db.commit()
    return RedirectResponse(url="/alerts", status_code=302)
