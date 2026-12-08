import time
import datetime
from typing import Optional, List
from fastapi import APIRouter, Request, HTTPException, Depends, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database import crud, models
from app.core.config import active_config, ExperimentConfig, reset_active_config
from app.core.security import hash_password, verify_password, create_access_token
from app.core.rate_limiter import is_rate_limited, get_rate_limit_status, reset_rate_limit, rate_limiter
from app.core.lockout import is_locked, should_lock, get_lock_until, get_lockout_remaining, lockout_manager
from app.core.detection import detect_attack, ids
from app.services.logging_service import logging_service
from app.services.attack_service import attack_service

router = APIRouter()

# ----------------------------------------------------
# Pydantic Schemas
# ----------------------------------------------------

class RegisterRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str
    experiment_id: Optional[int] = None
    ip: Optional[str] = None

class TargetUserUpdate(BaseModel):
    username: str
    password: str

class DefenseConfigPayload(BaseModel):
    rate_limiter_enabled: Optional[bool] = None
    rate_limit_max: Optional[int] = None
    rate_limit_rpm: Optional[int] = None
    rate_limit_window: Optional[int] = None

    lockout_enabled: Optional[bool] = None
    lockout_max_failures: Optional[int] = None
    lockout_threshold: Optional[int] = None
    lockout_seconds: Optional[int] = None
    lockout_duration_sec: Optional[int] = None

    ids_enabled: Optional[bool] = None
    detection_enabled: Optional[bool] = None
    ids_threshold: Optional[int] = None
    detection_min_attempts: Optional[int] = None
    detection_threshold_rps: Optional[float] = None
    ids_auto_block: Optional[bool] = None

def get_request_ip(request: Request, override_ip: Optional[str] = None) -> str:
    if override_ip and override_ip.strip():
        return override_ip.strip()
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


# ----------------------------------------------------
# Endpoints
# ----------------------------------------------------

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Registers a new user account.
    Password is ALWAYS stored securely using bcrypt regardless of mode.
    """
    username = payload.username.strip()
    if not username or not payload.password:
        raise HTTPException(status_code=400, detail="Username and password are required.")

    existing = crud.get_user_by_username(db, username)
    if existing:
        raise HTTPException(status_code=400, detail=f"Username '{username}' already exists.")

    # Always use bcrypt (PROTECTED) for secure storage
    pwd_hash = hash_password(payload.password, mode="PROTECTED")
    user = crud.create_user(db, username=username, password_hash=pwd_hash)

    return {
        "message": "User registered successfully",
        "username": user.username
    }


@router.post("/login")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """
    Target login endpoint used by the attack emulator and client logins.
    Applies defenses according to active_config:
    1. Rate Limiting check
    2. Account Lockout check
    3. Password Verification (mode from Experiment if provided)
    4. Threat Detection & Security Event Logging
    """
    username = payload.username.strip()
    password = payload.password
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required.")

    start_t = time.perf_counter()
    client_ip = get_request_ip(request, payload.ip)
    experiment_id = payload.experiment_id
    defenses_triggered: List[str] = []

    # 1. Rate Limiting Check
    if active_config.rate_limit_enabled:
        if is_rate_limited(client_ip, active_config):
            latency_ms = round((time.perf_counter() - start_t) * 1000, 2)
            defenses_triggered.append("RATE_LIMIT")

            crud.create_login_attempt(
                db=db,
                username=username,
                result="RATE_LIMITED",
                response_time_ms=latency_ms,
                ip_address=client_ip,
                experiment_id=experiment_id
            )
            crud.create_security_event(
                db=db,
                event_type="RATE_LIMIT",
                ip_address=client_ip,
                severity="MEDIUM",
                description=f"Rate limit exceeded: > {active_config.rate_limit_rpm} req/min.",
                username=username,
                experiment_id=experiment_id
            )
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=password,
                status="RATE_LIMITED",
                http_status=429,
                latency_ms=latency_ms,
                defense_trigger="RateLimiter",
                details=f"Rate limit exceeded (rpm: {active_config.rate_limit_rpm})"
            )
            return {
                "result": "RATE_LIMITED",
                "response_time_ms": latency_ms,
                "defenses_triggered": defenses_triggered,
                "message": "Too many requests. Rate limit active."
            }

    # Retrieve user from database
    user = crud.get_user_by_username(db, username)

    # 2. Account Lockout Check
    if active_config.lockout_enabled and user:
        if is_locked(user, active_config):
            latency_ms = round((time.perf_counter() - start_t) * 1000, 2)
            defenses_triggered.append("ACCOUNT_LOCK")
            rem_sec = get_lockout_remaining(user)

            crud.create_login_attempt(
                db=db,
                username=username,
                result="LOCKED",
                response_time_ms=latency_ms,
                ip_address=client_ip,
                experiment_id=experiment_id
            )
            crud.create_security_event(
                db=db,
                event_type="ACCOUNT_LOCK",
                ip_address=client_ip,
                severity="HIGH",
                description=f"Login attempt on locked account '{username}'. {rem_sec}s remaining.",
                username=username,
                experiment_id=experiment_id
            )
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=password,
                status="LOCKED_OUT",
                http_status=423,
                latency_ms=latency_ms,
                defense_trigger="AccountLockout",
                details=f"Account locked. {rem_sec}s cooldown remaining."
            )
            return {
                "result": "LOCKED",
                "response_time_ms": latency_ms,
                "defenses_triggered": defenses_triggered,
                "message": f"Account '{username}' is locked. Remaining: {rem_sec}s"
            }

    # 3. Credential Verification with Mode Selection
    mode = "PROTECTED"
    if experiment_id:
        exp = crud.get_experiment(db, experiment_id)
        if exp and exp.mode:
            mode = exp.mode

    authenticated = False
    if user:
        authenticated = verify_password(password, user.password_hash, mode=mode)

    latency_ms = round((time.perf_counter() - start_t) * 1000, 2)

    # 4. Success handling
    if authenticated:
        user.failed_attempts = 0
        user.locked_until = None
        db.commit()

        crud.create_login_attempt(
            db=db,
            username=username,
            result="SUCCESS",
            response_time_ms=latency_ms,
            ip_address=client_ip,
            experiment_id=experiment_id
        )
        logging_service.log_attempt(
            ip_address=client_ip,
            username=username,
            password_attempted=password,
            status="SUCCESS",
            http_status=200,
            latency_ms=latency_ms,
            details="Authentication succeeded"
        )
        return {
            "result": "SUCCESS",
            "response_time_ms": latency_ms,
            "defenses_triggered": [],
            "access_token": create_access_token({"sub": username})
        }

    # 5. Failure Handling
    if user:
        new_fails = user.failed_attempts + 1
        user.failed_attempts = new_fails

        if active_config.lockout_enabled and should_lock(new_fails, active_config):
            user.locked_until = get_lock_until(active_config)
            defenses_triggered.append("ACCOUNT_LOCK")
            crud.create_security_event(
                db=db,
                event_type="ACCOUNT_LOCK",
                ip_address=client_ip,
                severity="HIGH",
                description=f"Account '{username}' locked after {new_fails} consecutive failed attempts.",
                username=username,
                experiment_id=experiment_id
            )

        db.commit()

    # Record LOGIN_FAIL SecurityEvent
    crud.create_security_event(
        db=db,
        event_type="LOGIN_FAIL",
        ip_address=client_ip,
        severity="LOW",
        description=f"Failed login attempt for user '{username}'",
        username=username,
        experiment_id=experiment_id
    )

    # Intrusion Detection Check
    if active_config.detection_enabled:
        # Approximate RPS from current activity
        det = detect_attack(
            attempts_per_second=6.0,
            total_attempts=user.failed_attempts if user else 1,
            config=active_config
        )
        if det.detected:
            defenses_triggered.append("ATTACK_DETECTED")
            crud.create_security_event(
                db=db,
                event_type="ATTACK_DETECTED",
                ip_address=client_ip,
                severity=det.severity,
                description=det.reason,
                username=username,
                experiment_id=experiment_id
            )

    crud.create_login_attempt(
        db=db,
        username=username,
        result="FAIL",
        response_time_ms=latency_ms,
        ip_address=client_ip,
        experiment_id=experiment_id
    )
    logging_service.log_attempt(
        ip_address=client_ip,
        username=username,
        password_attempted=password,
        status="FAILED",
        http_status=401,
        latency_ms=latency_ms,
        defense_trigger=defenses_triggered[0] if defenses_triggered else None,
        details="Invalid credentials"
    )

    return {
        "result": "FAIL",
        "response_time_ms": latency_ms,
        "defenses_triggered": defenses_triggered
    }


@router.get("/status/{username}")
def get_user_security_status(username: str, db: Session = Depends(get_db)):
    """
    Returns the real-time security lock status for a target account.
    """
    user = crud.get_user_by_username(db, username.strip())
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{username}' not found")

    locked = is_locked(user, active_config)
    remaining_sec = get_lockout_remaining(user)

    return {
        "username": user.username,
        "locked": locked,
        "failed_attempts": user.failed_attempts,
        "locked_until": user.locked_until.isoformat() if user.locked_until else None,
        "lockout_remaining_sec": remaining_sec
    }


@router.post("/reset/{username}")
def reset_user_security_status(username: str, db: Session = Depends(get_db)):
    """
    Resets failed attempts and unlocks account for re-running experiments.
    Also clears in-memory security state and IP rate limiting records.
    """
    user = crud.get_user_by_username(db, username.strip())
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{username}' not found")

    user.failed_attempts = 0
    user.locked_until = None
    db.commit()
    reset_rate_limit()
    lockout_manager.reset()
    ids.reset()

    return {
        "message": f"Security status for '{user.username}' has been reset.",
        "username": user.username
    }


# ----------------------------------------------------
# Defense Switchboard & Target Helpers (for UI)
# ----------------------------------------------------

@router.get("/defenses")
def get_defenses_status():
    return {
        "rate_limiter": {
            "enabled": active_config.rate_limit_enabled,
            "max_requests": active_config.rate_limit_rpm,
            "rate_limit_rpm": active_config.rate_limit_rpm,
            "window_seconds": 60,
            "blocked": 0
        },
        "account_lockout": {
            "enabled": active_config.lockout_enabled,
            "max_failures": active_config.lockout_threshold,
            "lockout_threshold": active_config.lockout_threshold,
            "lockout_seconds": active_config.lockout_duration_sec,
            "lockout_duration_sec": active_config.lockout_duration_sec,
            "blocked": 0
        },
        "ids": {
            "enabled": active_config.detection_enabled,
            "threshold": active_config.detection_min_attempts,
            "detection_min_attempts": active_config.detection_min_attempts,
            "detection_threshold_rps": active_config.detection_threshold_rps,
            "alerts": 0,
            "blocked": 0
        }
    }

@router.post("/defenses")
async def update_defenses(config: DefenseConfigPayload):
    if config.rate_limiter_enabled is not None:
        active_config.rate_limit_enabled = bool(config.rate_limiter_enabled)
        rate_limiter.enabled = active_config.rate_limit_enabled
    if config.rate_limit_rpm is not None:
        active_config.rate_limit_rpm = config.rate_limit_rpm
        rate_limiter.max_requests = config.rate_limit_rpm
    elif config.rate_limit_max is not None:
        active_config.rate_limit_rpm = config.rate_limit_max
        rate_limiter.max_requests = config.rate_limit_max

    if config.lockout_enabled is not None:
        active_config.lockout_enabled = bool(config.lockout_enabled)
        lockout_manager.enabled = active_config.lockout_enabled
    if config.lockout_threshold is not None:
        active_config.lockout_threshold = config.lockout_threshold
        lockout_manager.max_failures = config.lockout_threshold
    elif config.lockout_max_failures is not None:
        active_config.lockout_threshold = config.lockout_max_failures
        lockout_manager.max_failures = config.lockout_max_failures
    if config.lockout_duration_sec is not None:
        active_config.lockout_duration_sec = config.lockout_duration_sec
        lockout_manager.lockout_seconds = config.lockout_duration_sec
    elif config.lockout_seconds is not None:
        active_config.lockout_duration_sec = config.lockout_seconds
        lockout_manager.lockout_seconds = config.lockout_seconds

    if config.detection_enabled is not None:
        active_config.detection_enabled = bool(config.detection_enabled)
        ids.enabled = active_config.detection_enabled
    elif config.ids_enabled is not None:
        active_config.detection_enabled = bool(config.ids_enabled)
        ids.enabled = active_config.detection_enabled
    if config.detection_min_attempts is not None:
        active_config.detection_min_attempts = config.detection_min_attempts
        ids.threshold = config.detection_min_attempts
    elif config.ids_threshold is not None:
        active_config.detection_min_attempts = config.ids_threshold
        ids.threshold = config.ids_threshold
    if config.detection_threshold_rps is not None:
        active_config.detection_threshold_rps = config.detection_threshold_rps

    defenses = get_defenses_status()
    await attack_service.broadcast_event({
        "type": "DEFENSES_UPDATED",
        "data": {
            "timestamp": time.time(),
            "defenses": defenses
        }
    })

    return {
        "status": "updated",
        "defenses": defenses
    }

@router.post("/reset")
def reset_all_defenses(db: Session = Depends(get_db)):
    reset_rate_limit()
    rate_limiter.reset()
    lockout_manager.reset()
    ids.reset()
    defaults = reset_active_config()

    rate_limiter.enabled = defaults.rate_limit_enabled
    rate_limiter.max_requests = defaults.rate_limit_rpm
    lockout_manager.enabled = defaults.lockout_enabled
    lockout_manager.max_failures = defaults.lockout_threshold
    lockout_manager.lockout_seconds = defaults.lockout_duration_sec
    ids.enabled = defaults.detection_enabled
    ids.threshold = defaults.detection_min_attempts

    users = db.query(models.User).all()
    for user in users:
        user.failed_attempts = 0
        user.locked_until = None
    db.commit()

    return {"status": "reset", "message": "All defense counters and lockout state have been cleared."}

@router.get("/target-user")
def get_target_credentials(db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, "admin")
    return {
        "username": user.username if user else "admin",
        "exists": user is not None
    }

@router.post("/target-user")
def update_target_credentials(payload: TargetUserUpdate, db: Session = Depends(get_db)):
    username = payload.username.strip()
    password = payload.password.strip()
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required.")

    user = crud.set_target_password(db, username, password)
    return {
        "status": "updated",
        "username": user.username,
        "message": f"Password for target user '{user.username}' successfully updated."
    }
