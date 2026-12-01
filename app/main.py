
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.database.database import engine, Base
from app.service.firebase_service import initialize_firebase

from app.client.routes import auth_route
from app.owner.routes import owner_auth_route
from app.admin.routes import admin_owner_route
from app.owner.routes import notification_route
from app.owner.routes import turf_route
from app.client.routes import user_turf_routes
from app.admin.routes import admin_user_route
from app.admin.routes import admin_auth_route
from app.admin.routes import admin_booking_routes
from app.owner.routes import owner_booking_route
from app.payment_route import payment_router


app = FastAPI(
    title="TurfX API",
    version="1.0.0"
)

# Upload directory (project_root/uploads)
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Serve uploaded images and documents
app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOAD_DIR)),
    name="uploads"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(engine)
initialize_firebase()

app.include_router(auth_route.routes)
app.include_router(owner_auth_route.routes)
app.include_router(admin_owner_route.routes)
app.include_router(notification_route.routes)
app.include_router(turf_route.routes)
app.include_router(user_turf_routes.routes)
app.include_router(admin_user_route.routes)
app.include_router(admin_auth_route.routes)
app.include_router(admin_booking_routes.routes)
app.include_router(owner_booking_route.routes)
app.include_router(payment_router.router)


@app.get("/")
def root():
    return {
        "message": "Server is created"
    }
