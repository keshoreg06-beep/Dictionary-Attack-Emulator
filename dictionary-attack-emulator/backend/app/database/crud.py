import uuid
import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.database import models
from app.core.security import get_password_hash

# ==========================================
# 1. USER CRUD
# ==========================================

def create_user(db: Session, username: str, password_hash: str) -> models.User:
    user = models.User(
        username=username.strip(),
        password_hash=password_hash,
        created_at=datetime.datetime.utcnow(),
        failed_attempts=0
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username.strip()).first()

def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def update_user_failed_attempts(db: Session, username: str, failed_attempts: int) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if user:
        user.failed_attempts = failed_attempts
        db.commit()
        db.refresh(user)
    return user

def lock_user(db: Session, username: str, lockout_duration_sec: int) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if user:
        user.locked_until = datetime.datetime.utcnow() + datetime.timedelta(seconds=lockout_duration_sec)
        db.commit()
        db.refresh(user)
    return user

def unlock_user(db: Session, username: str) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if user:
        user.locked_until = None
        user.failed_attempts = 0
        db.commit()
        db.refresh(user)
    return user

# User compatibility helpers
def get_target_user(db: Session, username: str) -> Optional[models.User]:
    return get_user_by_username(db, username)

def set_target_password(db: Session, username: str, plain_password: str) -> models.User:
    user = get_user_by_username(db, username)
    hashed = get_password_hash(plain_password)
    if not user:
        user = create_user(db, username=username, password_hash=hashed)
    else:
        user.password_hash = hashed
        user.failed_attempts = 0
        user.locked_until = None
        db.commit()
        db.refresh(user)
    return user


# ==========================================
# 2. LOGIN ATTEMPT CRUD
# ==========================================

def create_login_attempt(
    db: Session,
    username: str,
    result: str,
    response_time_ms: float,
    ip_address: str,
    experiment_id: Optional[int] = None
) -> models.LoginAttempt:
    attempt = models.LoginAttempt(
        username=username,
        result=result,
        response_time_ms=response_time_ms,
        ip_address=ip_address,
        experiment_id=experiment_id,
        timestamp=datetime.datetime.utcnow()
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt

def get_login_attempts(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    username: Optional[str] = None,
    result: Optional[str] = None,
    experiment_id: Optional[int] = None
) -> List[models.LoginAttempt]:
    query = db.query(models.LoginAttempt)
    if username:
        query = query.filter(models.LoginAttempt.username.ilike(f"%{username}%"))
    if result and result.upper() != "ALL":
        query = query.filter(models.LoginAttempt.result == result.upper())
    if experiment_id is not None:
        query = query.filter(models.LoginAttempt.experiment_id == experiment_id)
    return query.order_by(desc(models.LoginAttempt.timestamp)).offset(offset).limit(limit).all()

def count_login_attempts(
    db: Session,
    username: Optional[str] = None,
    result: Optional[str] = None,
    experiment_id: Optional[int] = None
) -> int:
    query = db.query(func.count(models.LoginAttempt.id))
    if username:
        query = query.filter(models.LoginAttempt.username.ilike(f"%{username}%"))
    if result and result.upper() != "ALL":
        query = query.filter(models.LoginAttempt.result == result.upper())
    if experiment_id is not None:
        query = query.filter(models.LoginAttempt.experiment_id == experiment_id)
    return query.scalar() or 0

def get_attempts_by_experiment(db: Session, experiment_id: int) -> List[models.LoginAttempt]:
    return db.query(models.LoginAttempt).filter(models.LoginAttempt.experiment_id == experiment_id).order_by(models.LoginAttempt.timestamp).all()


# ==========================================
# 3. EXPERIMENT CRUD
# ==========================================

def create_experiment(db: Session, **fields) -> models.Experiment:
    experiment = models.Experiment(**fields)
    if not experiment.start_time:
        experiment.start_time = datetime.datetime.utcnow()
    db.add(experiment)
    db.commit()
    db.refresh(experiment)
    return experiment

def get_experiment(db: Session, experiment_id: int) -> Optional[models.Experiment]:
    return db.query(models.Experiment).filter(models.Experiment.id == experiment_id).first()

def get_experiments(db: Session, limit: int = 50, offset: int = 0) -> List[models.Experiment]:
    return db.query(models.Experiment).order_by(desc(models.Experiment.start_time)).offset(offset).limit(limit).all()

def update_experiment(db: Session, experiment_id: int, **fields) -> Optional[models.Experiment]:
    experiment = get_experiment(db, experiment_id)
    if experiment:
        for key, value in fields.items():
            if hasattr(experiment, key):
                setattr(experiment, key, value)
        db.commit()
        db.refresh(experiment)
    return experiment

def delete_experiment(db: Session, experiment_id: int) -> bool:
    experiment = get_experiment(db, experiment_id)
    if experiment:
        db.delete(experiment)
        db.commit()
        return True
    return False

# Experiment compatibility helpers
def create_experiment_log(db: Session, exp_data: dict) -> models.Experiment:
    # Map legacy schema fields if present
    mapped = dict(exp_data)
    if "experiment_name" in mapped and "experiment_label" not in mapped:
        mapped["experiment_label"] = mapped.pop("experiment_name")
    if "successful_intrusion" in mapped and "successful" not in mapped:
        mapped["successful"] = mapped.pop("successful_intrusion")
    if "duration_seconds" in mapped:
        dur = mapped.pop("duration_seconds", 0.0)
        start = mapped.get("start_time") or datetime.datetime.utcnow()
        mapped["start_time"] = start
        mapped["end_time"] = start + datetime.timedelta(seconds=dur)
    if "cracked_password" in mapped:
        mapped.pop("cracked_password", None)
    if "defense_config" in mapped:
        mapped.pop("defense_config", None)
    if "scenario" in mapped:
        mapped["mode"] = mapped.pop("scenario")

    # Clean out any non-column keys
    valid_cols = {c.name for c in models.Experiment.__table__.columns}
    clean_data = {k: v for k, v in mapped.items() if k in valid_cols}
    return create_experiment(db, **clean_data)

def get_experiment_logs(db: Session, limit: int = 50, offset: int = 0) -> List[models.Experiment]:
    return get_experiments(db, limit=limit, offset=offset)

def get_experiment_log(db: Session, exp_id: int) -> Optional[models.Experiment]:
    return get_experiment(db, exp_id)

def delete_experiment_log(db: Session, exp_id: int) -> bool:
    return delete_experiment(db, exp_id)


# ==========================================
# 4. SECURITY EVENT CRUD
# ==========================================

def create_security_event(
    db: Session,
    event_type: str,
    ip_address: str,
    severity: str,
    description: str,
    username: str,
    experiment_id: Optional[int] = None
) -> models.SecurityEvent:
    event = models.SecurityEvent(
        event_type=event_type,
        ip_address=ip_address,
        severity=severity,
        description=description,
        username=username,
        experiment_id=experiment_id,
        timestamp=datetime.datetime.utcnow()
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

def get_security_events(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    severity: Optional[str] = None,
    event_type: Optional[str] = None,
    username: Optional[str] = None
) -> List[models.SecurityEvent]:
    query = db.query(models.SecurityEvent)
    if severity and severity.upper() != "ALL":
        query = query.filter(models.SecurityEvent.severity == severity.upper())
    if event_type and event_type.upper() != "ALL":
        query = query.filter(models.SecurityEvent.event_type == event_type.upper())
    if username:
        query = query.filter(models.SecurityEvent.username.ilike(f"%{username}%"))
    return query.order_by(desc(models.SecurityEvent.timestamp)).offset(offset).limit(limit).all()

def count_security_events(
    db: Session,
    severity: Optional[str] = None,
    event_type: Optional[str] = None,
    username: Optional[str] = None
) -> int:
    query = db.query(func.count(models.SecurityEvent.id))
    if severity and severity.upper() != "ALL":
        query = query.filter(models.SecurityEvent.severity == severity.upper())
    if event_type and event_type.upper() != "ALL":
        query = query.filter(models.SecurityEvent.event_type == event_type.upper())
    if username:
        query = query.filter(models.SecurityEvent.username.ilike(f"%{username}%"))
    return query.scalar() or 0

def get_events_by_experiment(db: Session, experiment_id: int) -> List[models.SecurityEvent]:
    return db.query(models.SecurityEvent).filter(models.SecurityEvent.experiment_id == experiment_id).order_by(models.SecurityEvent.timestamp).all()


# Audit log compatibility bridge
def create_audit_log(db: Session, log_data: dict) -> models.LoginAttempt:
    """Bridges logging_service to create both LoginAttempt and SecurityEvent records."""
    res_status = log_data.get("status", "FAIL")
    result_map = {
        "SUCCESS": "SUCCESS",
        "FAILED": "FAIL",
        "RATE_LIMITED": "RATE_LIMITED",
        "LOCKED_OUT": "LOCKED",
        "IDS_BLOCKED": "RATE_LIMITED"
    }
    result_code = result_map.get(res_status, "FAIL")

    attempt = create_login_attempt(
        db=db,
        username=log_data.get("username", "admin"),
        result=result_code,
        response_time_ms=log_data.get("latency_ms", 0.0),
        ip_address=log_data.get("ip_address", "127.0.0.1")
    )

    # If failure or blocked, record SecurityEvent as well
    if result_code != "SUCCESS":
        sev = "LOW"
        ev_type = "LOGIN_FAIL"
        if result_code == "RATE_LIMITED":
            sev = "MEDIUM"
            ev_type = "RATE_LIMIT"
        elif result_code == "LOCKED":
            sev = "HIGH"
            ev_type = "ACCOUNT_LOCK"

        create_security_event(
            db=db,
            event_type=ev_type,
            ip_address=log_data.get("ip_address", "127.0.0.1"),
            severity=sev,
            description=log_data.get("details") or f"Attempt with '{log_data.get('password_attempted', '')}' resulted in {res_status}",
            username=log_data.get("username", "admin")
        )

    return attempt

def get_audit_logs(db: Session, limit: int = 50, offset: int = 0, status: Optional[str] = None, username: Optional[str] = None):
    # Retrieve unified attempts formatted for UI
    attempts = get_login_attempts(db, limit=limit, offset=offset, username=username, result=status)
    formatted = []
    for a in attempts:
        formatted.append({
            "id": a.id,
            "timestamp": a.timestamp,
            "ip_address": a.ip_address,
            "username": a.username,
            "password_attempted": "***",
            "status": a.result,
            "http_status": 200 if a.result == "SUCCESS" else (429 if a.result == "RATE_LIMITED" else (423 if a.result == "LOCKED" else 401)),
            "latency_ms": a.response_time_ms,
            "defense_trigger": a.result if a.result in ["RATE_LIMITED", "LOCKED"] else None,
            "details": f"Attempt result: {a.result}"
        })
    return formatted

def count_audit_logs(db: Session, status: Optional[str] = None, username: Optional[str] = None) -> int:
    return count_login_attempts(db, username=username, result=status)

def clear_all_audit_logs(db: Session) -> int:
    return delete_all_logs(db)


# ==========================================
# 5. AB TEST GROUP CRUD
# ==========================================

def create_ab_test_group(
    db: Session,
    name: str,
    description: str = "",
    group_id: Optional[str] = None
) -> models.ABTestGroup:
    gid = group_id or str(uuid.uuid4())
    group = models.ABTestGroup(
        id=gid,
        name=name,
        description=description,
        experiment_ids="",
        created_at=datetime.datetime.utcnow()
    )
    db.add(group)
    db.commit()
    db.refresh(group)
    return group

def get_ab_test_group(db: Session, group_id: str) -> Optional[models.ABTestGroup]:
    return db.query(models.ABTestGroup).filter(models.ABTestGroup.id == group_id).first()

def get_all_ab_test_groups(db: Session, limit: int = 50, offset: int = 0) -> List[models.ABTestGroup]:
    return db.query(models.ABTestGroup).order_by(desc(models.ABTestGroup.created_at)).offset(offset).limit(limit).all()

def add_experiment_to_group(db: Session, group_id: str, experiment_id: int) -> Optional[models.ABTestGroup]:
    group = get_ab_test_group(db, group_id)
    if group:
        existing_ids = [s.strip() for s in group.experiment_ids.split(",") if s.strip()]
        if str(experiment_id) not in existing_ids:
            existing_ids.append(str(experiment_id))
            group.experiment_ids = ",".join(existing_ids)
            db.commit()
            db.refresh(group)

        # Update experiment's ab_group_id foreign key
        exp = get_experiment(db, experiment_id)
        if exp:
            exp.ab_group_id = group_id
            db.commit()

    return group

def get_experiments_by_ab_group(db: Session, group_id: str) -> List[models.Experiment]:
    """Retrieves all Experiment rows associated with an A/B test group."""
    group = get_ab_test_group(db, group_id)
    if not group:
        return []
    
    # Check both direct ab_group_id column and comma-separated ids list
    exp_id_list = []
    if group.experiment_ids:
        for sid in group.experiment_ids.split(","):
            if sid.strip().isdigit():
                exp_id_list.append(int(sid.strip()))

    query = db.query(models.Experiment).filter(
        (models.Experiment.ab_group_id == group_id) | (models.Experiment.id.in_(exp_id_list))
    )
    return query.order_by(models.Experiment.start_time).all()

def get_ab_group_summary(db: Session, group_id: str) -> Dict[str, Any]:
    """
    Returns structured comparative summary for an A/B group with per-experiment metrics.
    """
    group = get_ab_test_group(db, group_id)
    if not group:
        return {"error": f"Group '{group_id}' not found"}

    experiments = get_experiments_by_ab_group(db, group_id)
    
    experiment_metrics = []
    for exp in experiments:
        duration_sec = None
        if exp.end_time and exp.start_time:
            duration_sec = round((exp.end_time - exp.start_time).total_seconds(), 2)

        experiment_metrics.append({
            "experiment_id": exp.id,
            "experiment_label": exp.experiment_label,
            "mode": exp.mode,
            "total_attempts": exp.total_attempts,
            "successful": exp.successful,
            "attempts_per_second": exp.attempts_per_second,
            "blocked_requests": exp.blocked_requests,
            "time_to_block_ms": exp.time_to_block_ms,
            "time_to_detect_ms": exp.time_to_detect_ms,
            "duration_sec": duration_sec,
            "defenses": {
                "rate_limit_enabled": exp.rate_limit_enabled,
                "lockout_enabled": exp.lockout_enabled,
                "detection_enabled": exp.detection_enabled,
                "rate_limit_rpm": exp.rate_limit_rpm,
                "lockout_threshold": exp.lockout_threshold,
                "lockout_duration_sec": exp.lockout_duration_sec,
            }
        })

    return {
        "group_id": group.id,
        "name": group.name,
        "description": group.description,
        "created_at": group.created_at.isoformat() if group.created_at else None,
        "total_experiments": len(experiments),
        "experiments": experiment_metrics
    }


# ==========================================
# 6. OFFLINE HASH DEMO CRUD
# ==========================================

def create_offline_demo_result(db: Session, **fields) -> models.OfflineHashDemo:
    """Records an offline hash cracking run result."""
    demo = models.OfflineHashDemo(**fields)
    if not demo.run_at:
        demo.run_at = datetime.datetime.utcnow()
    db.add(demo)
    db.commit()
    db.refresh(demo)
    return demo

def get_offline_demo_results(db: Session, limit: int = 50, offset: int = 0) -> List[models.OfflineHashDemo]:
    return db.query(models.OfflineHashDemo).order_by(desc(models.OfflineHashDemo.run_at)).offset(offset).limit(limit).all()


# ==========================================
# 7. LOGS PURGE & DATABASE UTILITIES
# ==========================================

def delete_all_logs(db: Session) -> Dict[str, int]:
    """Deletes all security events, login attempts, and offline hash demo records."""
    deleted_attempts = db.query(models.LoginAttempt).delete()
    deleted_events = db.query(models.SecurityEvent).delete()
    deleted_offline = db.query(models.OfflineHashDemo).delete()
    db.commit()
    return {
        "deleted_login_attempts": deleted_attempts,
        "deleted_security_events": deleted_events,
        "deleted_offline_demos": deleted_offline,
        "total_deleted": deleted_attempts + deleted_events + deleted_offline
    }
