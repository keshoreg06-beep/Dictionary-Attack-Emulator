import pytest
import datetime
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import ExperimentConfig, active_config
from app.core.security import (
    hash_password,
    verify_password,
    get_hash_algorithm_name
)
from app.core.rate_limiter import (
    is_rate_limited,
    get_rate_limit_status,
    reset_rate_limit,
    ip_request_log
)
from app.core.lockout import (
    is_locked,
    should_lock,
    get_lock_until,
    get_lockout_remaining
)
from app.core.detection import (
    detect_attack,
    DetectionResult
)
from app.database.database import SessionLocal, init_db
from app.database import crud, models

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_globals():
    init_db()
    reset_rate_limit()
    # Reset active_config to defaults
    active_config.rate_limit_enabled = True
    active_config.lockout_enabled = True
    active_config.detection_enabled = True
    active_config.rate_limit_rpm = 10
    active_config.lockout_threshold = 5
    active_config.lockout_duration_sec = 300
    active_config.detection_threshold_rps = 5.0
    active_config.detection_min_attempts = 20
    yield

# ==========================================
# 1. SECURITY.PY TESTS
# ==========================================

def test_get_hash_algorithm_name():
    assert get_hash_algorithm_name("VULNERABLE") == "MD5"
    assert get_hash_algorithm_name("vulnerable") == "MD5"
    assert get_hash_algorithm_name("PROTECTED") == "bcrypt"
    assert get_hash_algorithm_name("protected") == "bcrypt"

def test_hash_password_vulnerable_md5():
    h = hash_password("secret123", mode="VULNERABLE")
    assert len(h) == 32
    assert all(c in "0123456789abcdef" for c in h)
    assert verify_password("secret123", h, mode="VULNERABLE") is True
    assert verify_password("wrongpass", h, mode="VULNERABLE") is False

def test_hash_password_protected_bcrypt():
    h = hash_password("secret123", mode="PROTECTED")
    assert h.startswith("$2")
    assert verify_password("secret123", h, mode="PROTECTED") is True
    assert verify_password("wrongpass", h, mode="PROTECTED") is False

# ==========================================
# 2. CONFIG.PY TESTS
# ==========================================

def test_experiment_config_defaults():
    cfg = ExperimentConfig()
    assert cfg.rate_limit_enabled is True
    assert cfg.lockout_enabled is True
    assert cfg.detection_enabled is True
    assert cfg.rate_limit_rpm == 10
    assert cfg.lockout_threshold == 5
    assert cfg.lockout_duration_sec == 300
    assert cfg.detection_threshold_rps == 5.0
    assert cfg.detection_min_attempts == 20

# ==========================================
# 3. RATE_LIMITER.PY TESTS
# ==========================================

def test_rate_limiter():
    cfg = ExperimentConfig(rate_limit_enabled=True, rate_limit_rpm=3)
    ip = "192.168.10.55"
    reset_rate_limit(ip)

    assert is_rate_limited(ip, cfg) is False
    assert is_rate_limited(ip, cfg) is False
    assert is_rate_limited(ip, cfg) is False
    # 4th request must be rate limited
    assert is_rate_limited(ip, cfg) is True

    status = get_rate_limit_status(ip, cfg)
    assert status["count"] == 3
    assert status["limit"] == 3
    assert status["remaining"] == 0
    assert status["window_seconds"] == 60
    assert status["enabled"] is True

    # When disabled
    cfg.rate_limit_enabled = False
    assert is_rate_limited(ip, cfg) is False

def test_reset_rate_limit():
    ip = "192.168.10.77"
    cfg = ExperimentConfig(rate_limit_enabled=True, rate_limit_rpm=1)
    assert is_rate_limited(ip, cfg) is False
    assert is_rate_limited(ip, cfg) is True

    reset_rate_limit(ip)
    assert is_rate_limited(ip, cfg) is False

# ==========================================
# 4. LOCKOUT.PY TESTS
# ==========================================

def test_lockout_functions():
    cfg = ExperimentConfig(lockout_enabled=True, lockout_threshold=3, lockout_duration_sec=60)
    
    # Check should_lock
    assert should_lock(2, cfg) is False
    assert should_lock(3, cfg) is True
    assert should_lock(4, cfg) is True

    # User mock
    class DummyUser:
        def __init__(self):
            self.locked_until = None

    user = DummyUser()
    assert is_locked(user, cfg) is False
    assert get_lockout_remaining(user) == 0

    # Lock user
    lock_time = get_lock_until(cfg)
    user.locked_until = lock_time
    assert is_locked(user, cfg) is True
    assert get_lockout_remaining(user) > 0

    # When lockout disabled
    cfg.lockout_enabled = False
    assert is_locked(user, cfg) is False

# ==========================================
# 5. DETECTION.PY TESTS
# ==========================================

def test_detect_attack():
    cfg = ExperimentConfig(
        detection_enabled=True,
        detection_threshold_rps=5.0,
        detection_min_attempts=20
    )

    # Below both
    res = detect_attack(attempts_per_second=2.0, total_attempts=10, config=cfg)
    assert res.detected is False
    assert res.severity == "LOW"

    # Velocity only
    res = detect_attack(attempts_per_second=8.0, total_attempts=10, config=cfg)
    assert res.detected is True
    assert res.severity == "MEDIUM"

    # Volume only
    res = detect_attack(attempts_per_second=2.0, total_attempts=25, config=cfg)
    assert res.detected is True
    assert res.severity == "MEDIUM"

    # Both conditions
    res = detect_attack(attempts_per_second=9.0, total_attempts=30, config=cfg)
    assert res.detected is True
    assert res.severity == "HIGH"

    # When disabled
    cfg.detection_enabled = False
    res = detect_attack(attempts_per_second=10.0, total_attempts=100, config=cfg)
    assert res.detected is False

# ==========================================
# 6. AUTH API TESTS
# ==========================================

def test_register_and_duplicate():
    uname = f"reg_user_{int(datetime.datetime.utcnow().timestamp())}"
    resp = client.post("/api/auth/register", json={"username": uname, "password": "StrongPassword123!"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == uname
    assert "User registered successfully" in data["message"]

    # Duplicate should return 400
    resp_dup = client.post("/api/auth/register", json={"username": uname, "password": "otherpassword"})
    assert resp_dup.status_code == 400

def test_auth_status_and_reset():
    uname = f"status_user_{int(datetime.datetime.utcnow().timestamp())}"
    client.post("/api/auth/register", json={"username": uname, "password": "Pass123!"})

    st = client.get(f"/api/auth/status/{uname}")
    assert st.status_code == 200
    data = st.json()
    assert data["username"] == uname
    assert data["locked"] is False
    assert data["failed_attempts"] == 0

    # Reset endpoint
    res_rst = client.post(f"/api/auth/reset/{uname}")
    assert res_rst.status_code == 200
    assert "reset" in res_rst.json()["message"]

def test_auth_login_defenses():
    uname = f"login_victim_{int(datetime.datetime.utcnow().timestamp())}"
    client.post("/api/auth/register", json={"username": uname, "password": "CorrectPassword"})

    active_config.rate_limit_enabled = True
    active_config.rate_limit_rpm = 3
    active_config.lockout_enabled = True
    active_config.lockout_threshold = 2
    active_config.lockout_duration_sec = 60

    test_ip = "192.168.99.10"
    reset_rate_limit(test_ip)

    # 1. First wrong password: FAIL
    res1 = client.post("/api/auth/login", json={"username": uname, "password": "wrong", "ip": test_ip})
    assert res1.status_code == 200
    d1 = res1.json()
    assert d1["result"] == "FAIL"

    # 2. Second wrong password: FAIL and triggers ACCOUNT_LOCK
    res2 = client.post("/api/auth/login", json={"username": uname, "password": "wrong", "ip": test_ip})
    assert res2.status_code == 200
    d2 = res2.json()
    assert d2["result"] == "FAIL"
    assert "ACCOUNT_LOCK" in d2["defenses_triggered"]

    # 3. Third attempt: Rejected by ACCOUNT_LOCK
    res3 = client.post("/api/auth/login", json={"username": uname, "password": "CorrectPassword", "ip": test_ip})
    assert res3.status_code == 200
    d3 = res3.json()
    assert d3["result"] == "LOCKED"
    assert "ACCOUNT_LOCK" in d3["defenses_triggered"]

    # 4. Fourth attempt: Exceeds rate_limit_rpm=3 -> returns RATE_LIMITED
    res4 = client.post("/api/auth/login", json={"username": uname, "password": "CorrectPassword", "ip": test_ip})
    assert res4.status_code == 200
    d4 = res4.json()
    assert d4["result"] == "RATE_LIMITED"
    assert "RATE_LIMIT" in d4["defenses_triggered"]


def test_all_defenses_toggle_off_resets_active_state_and_lockout():
    from app.core.rate_limiter import rate_limiter
    from app.core.lockout import lockout_manager
    from app.core.detection import ids

    active_config.rate_limit_enabled = True
    active_config.lockout_enabled = True
    active_config.detection_enabled = True

    assert rate_limiter.enabled is True
    assert lockout_manager.enabled is True
    assert ids.enabled is True

    active_config.rate_limit_enabled = False
    active_config.lockout_enabled = False
    active_config.detection_enabled = False

    assert rate_limiter.enabled is False
    assert lockout_manager.enabled is False
    assert ids.enabled is False

    class DummyUser:
        def __init__(self):
            self.locked_until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5)

    user = DummyUser()
    assert is_locked(user, active_config) is False


def test_experiment_suite_runs_and_returns_results():
    response = client.post("/api/experiments/run", json={"suite_name": "Regression Suite", "target_username": "admin"})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "completed"
    assert data["total_scenarios"] == 4
    assert len(data["results"]) == 4
