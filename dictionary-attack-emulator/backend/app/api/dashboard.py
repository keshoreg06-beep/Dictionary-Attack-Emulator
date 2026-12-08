from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.database import get_db
from app.database import models
from app.core.rate_limiter import rate_limiter
from app.core.lockout import lockout_manager
from app.core.detection import ids
from app.services.logging_service import logging_service

router = APIRouter()

@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    # Query database totals from login_attempts
    total_logs = db.query(func.count(models.LoginAttempt.id)).scalar() or 0
    success_count = db.query(func.count(models.LoginAttempt.id)).filter(models.LoginAttempt.result == "SUCCESS").scalar() or 0
    rate_limited_count = db.query(func.count(models.LoginAttempt.id)).filter(models.LoginAttempt.result == "RATE_LIMITED").scalar() or 0
    locked_count = db.query(func.count(models.LoginAttempt.id)).filter(models.LoginAttempt.result == "LOCKED").scalar() or 0
    
    # Also check IDS blocked events from SecurityEvent
    ids_count = db.query(func.count(models.SecurityEvent.id)).filter(models.SecurityEvent.event_type == "ATTACK_DETECTED").scalar() or 0
    
    total_blocked = rate_limited_count + locked_count + ids_count
    success_rate = round((success_count / total_logs * 100), 1) if total_logs > 0 else 0.0
    mitigation_rate = round((total_blocked / total_logs * 100), 1) if total_logs > 0 else 0.0

    # Total experiments
    total_experiments = db.query(func.count(models.Experiment.id)).scalar() or 0

    # Defenses active
    rl_active = rate_limiter.enabled
    lo_active = lockout_manager.enabled
    ids_active = ids.enabled

    active_count = sum([1 for x in [rl_active, lo_active, ids_active] if x])
    defense_score = int((active_count / 3) * 100)

    if defense_score == 100:
        system_posture = "FORTIFIED"
    elif defense_score >= 33:
        system_posture = "PARTIALLY_DEFENDED"
    else:
        system_posture = "VULNERABLE (NO DEFENSES)"

    return {
        "total_requests": total_logs,
        "total_experiments": total_experiments,
        "successful_intrusions": success_count,
        "success_rate": success_rate,
        "total_blocked": total_blocked,
        "mitigation_rate": mitigation_rate,
        "defense_score": defense_score,
        "system_posture": system_posture,
        "defenses": {
            "rate_limiter": {"enabled": rl_active, "max_requests": rate_limiter.max_requests, "blocked": rate_limiter.blocked_count},
            "account_lockout": {"enabled": lo_active, "max_failures": lockout_manager.max_failures, "blocked": lockout_manager.blocked_count},
            "ids": {"enabled": ids_active, "threshold": ids.threshold, "alerts": ids.alerts_generated, "blocked": ids.blocked_count}
        },
        "recent_logs": logging_service.get_recent_memory_logs(limit=8)
    }
