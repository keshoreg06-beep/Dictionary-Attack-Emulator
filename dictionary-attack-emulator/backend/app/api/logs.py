from fastapi import APIRouter, Depends, Query
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.database import get_db
from app.database import crud, models
from app.services.logging_service import logging_service

router = APIRouter()

@router.get("/")
def get_logs(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    status: Optional[str] = Query(None),
    username: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    logs = crud.get_audit_logs(db, limit=limit, offset=offset, status=status, username=username)
    total = crud.count_audit_logs(db, status=status, username=username)
    return {
        "logs": logs,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@router.get("/recent")
def get_recent_logs(limit: int = Query(25, ge=1, le=100)):
    return {"logs": logging_service.get_recent_memory_logs(limit=limit)}

@router.get("/stats")
def get_log_stats(db: Session = Depends(get_db)):
    results = db.query(models.LoginAttempt.result, func.count(models.LoginAttempt.id)).group_by(models.LoginAttempt.result).all()
    stats = {res: count for res, count in results}
    total = sum(stats.values())
    return {
        "total_events": total,
        "breakdown": {
            "SUCCESS": stats.get("SUCCESS", 0),
            "FAILED": stats.get("FAIL", 0),
            "RATE_LIMITED": stats.get("RATE_LIMITED", 0),
            "LOCKED_OUT": stats.get("LOCKED", 0),
            "IDS_BLOCKED": stats.get("IDS_BLOCKED", 0)
        }
    }

@router.delete("/clear")
def clear_logs(db: Session = Depends(get_db)):
    deleted = logging_service.clear()
    return {"status": "cleared", "deleted_count": deleted}
