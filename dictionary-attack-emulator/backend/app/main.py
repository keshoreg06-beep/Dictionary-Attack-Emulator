from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, attack, experiments, logs, dashboard, offline
from app.database.database import init_db
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables and seed target user on startup
    init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="FastAPI Backend for Dictionary Attack Simulation, Countermeasure Analysis & Cybersecurity Labs",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication & Defenses"])
app.include_router(attack.router, prefix="/api/attack", tags=["Attack Simulation"])
app.include_router(experiments.router, prefix="/api/experiments", tags=["A/B Experiments"])
app.include_router(logs.router, prefix="/api/logs", tags=["Security Logs"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(offline.router, prefix="/api/offline", tags=["Offline Hash Lab"])

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "endpoints": {
            "docs": "/docs",
            "auth": "/api/auth",
            "attack": "/api/attack",
            "experiments": "/api/experiments",
            "logs": "/api/logs",
            "dashboard": "/api/dashboard",
            "offline": "/api/offline"
        }
    }
