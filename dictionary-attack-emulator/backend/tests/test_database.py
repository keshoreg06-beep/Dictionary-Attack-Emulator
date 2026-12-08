import os
import pytest
import datetime
from pathlib import Path
from app.database.database import SessionLocal, init_db, get_db, DB_PATH
from app.database import models, crud
from app.core.security import get_password_hash

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    init_db()
    yield

def test_database_engine_and_file():
    # Verify the database path matches "database/security_emulator.db"
    assert "security_emulator.db" in str(DB_PATH)
    assert DB_PATH.exists()

def test_user_crud():
    db = SessionLocal()
    try:
        # Create user
        uname = f"testuser_{int(datetime.datetime.utcnow().timestamp())}"
        pwd_hash = get_password_hash("secret123")
        user = crud.create_user(db, username=uname, password_hash=pwd_hash)
        assert user.id is not None
        assert user.username == uname
        assert user.failed_attempts == 0
        assert user.locked_until is None

        # Get user
        fetched = crud.get_user_by_username(db, uname)
        assert fetched is not None
        assert fetched.id == user.id

        # Update failed attempts
        crud.update_user_failed_attempts(db, uname, 3)
        updated = crud.get_user_by_username(db, uname)
        assert updated.failed_attempts == 3

        # Lock user
        crud.lock_user(db, uname, lockout_duration_sec=60)
        locked_user = crud.get_user_by_username(db, uname)
        assert locked_user.is_locked() is True
        assert locked_user.locked_until is not None

        # Unlock user
        crud.unlock_user(db, uname)
        unlocked_user = crud.get_user_by_username(db, uname)
        assert unlocked_user.is_locked() is False
        assert unlocked_user.failed_attempts == 0
    finally:
        db.close()

def test_login_attempt_crud():
    db = SessionLocal()
    try:
        attempt = crud.create_login_attempt(
            db=db,
            username="target_victim",
            result="RATE_LIMITED",
            response_time_ms=12.5,
            ip_address="192.168.1.100"
        )
        assert attempt.id is not None
        assert attempt.result == "RATE_LIMITED"
        assert attempt.response_time_ms == 12.5

        attempts = crud.get_login_attempts(db, username="target_victim")
        assert len(attempts) >= 1
        assert attempts[0].username == "target_victim"
    finally:
        db.close()

def test_experiment_crud_and_new_fields():
    db = SessionLocal()
    try:
        now = datetime.datetime.utcnow()
        exp = crud.create_experiment(
            db=db,
            mode="PROTECTED",
            experiment_label="B",
            start_time=now,
            end_time=now + datetime.timedelta(seconds=5),
            total_attempts=25,
            successful=False,
            attempts_per_second=5.0,
            time_to_block_ms=350.2,
            time_to_detect_ms=120.0,
            blocked_requests=22,
            wordlist_used="common_passwords.txt",
            target_username="admin",
            rate_limit_enabled=True,
            lockout_enabled=True,
            detection_enabled=False,
            rate_limit_rpm=60,
            lockout_threshold=3,
            lockout_duration_sec=30
        )
        assert exp.id is not None
        assert exp.experiment_label == "B"
        assert exp.time_to_block_ms == 350.2
        assert exp.time_to_detect_ms == 120.0
        assert exp.blocked_requests == 22
        assert exp.rate_limit_enabled is True

        # Update experiment
        updated = crud.update_experiment(db, exp.id, blocked_requests=24, successful=True)
        assert updated.blocked_requests == 24
        assert updated.successful is True

        # Get experiment
        fetched = crud.get_experiment(db, exp.id)
        assert fetched.id == exp.id

        # Delete experiment
        deleted = crud.delete_experiment(db, exp.id)
        assert deleted is True
        assert crud.get_experiment(db, exp.id) is None
    finally:
        db.close()

def test_security_event_crud():
    db = SessionLocal()
    try:
        ev = crud.create_security_event(
            db=db,
            event_type="ATTACK_DETECTED",
            ip_address="10.10.10.5",
            severity="CRITICAL",
            description="Brute force velocity exceeded threshold: 10 attempts in 30s",
            username="admin"
        )
        assert ev.id is not None
        assert ev.event_type == "ATTACK_DETECTED"
        assert ev.severity == "CRITICAL"

        events = crud.get_security_events(db, event_type="ATTACK_DETECTED")
        assert len(events) >= 1
    finally:
        db.close()

def test_ab_test_group_and_summary():
    db = SessionLocal()
    try:
        # Create group
        group = crud.create_ab_test_group(
            db=db,
            name="Rate Limiter vs Lockout Comparative Study",
            description="Evaluating security hardening between rate limiting and account lockout"
        )
        assert group.id is not None
        assert group.name == "Rate Limiter vs Lockout Comparative Study"

        # Create two experiments
        now = datetime.datetime.utcnow()
        exp_a = crud.create_experiment(
            db=db,
            mode="VULNERABLE",
            experiment_label="A",
            start_time=now,
            end_time=now + datetime.timedelta(seconds=2),
            total_attempts=50,
            successful=True,
            attempts_per_second=25.0,
            time_to_block_ms=None,
            time_to_detect_ms=None,
            blocked_requests=0,
            wordlist_used="common_passwords.txt",
            target_username="admin",
            rate_limit_enabled=False,
            lockout_enabled=False,
            detection_enabled=False
        )

        exp_b = crud.create_experiment(
            db=db,
            mode="PROTECTED",
            experiment_label="B",
            start_time=now,
            end_time=now + datetime.timedelta(seconds=1),
            total_attempts=5,
            successful=False,
            attempts_per_second=5.0,
            time_to_block_ms=210.0,
            time_to_detect_ms=80.0,
            blocked_requests=4,
            wordlist_used="common_passwords.txt",
            target_username="admin",
            rate_limit_enabled=True,
            lockout_enabled=True,
            detection_enabled=True
        )

        # Add experiments to group
        crud.add_experiment_to_group(db, group.id, exp_a.id)
        crud.add_experiment_to_group(db, group.id, exp_b.id)

        # Get experiments by group
        group_exps = crud.get_experiments_by_ab_group(db, group.id)
        assert len(group_exps) == 2
        exp_ids = [e.id for e in group_exps]
        assert exp_a.id in exp_ids
        assert exp_b.id in exp_ids

        # Get AB group summary
        summary = crud.get_ab_group_summary(db, group.id)
        assert summary["group_id"] == group.id
        assert summary["total_experiments"] == 2
        assert len(summary["experiments"]) == 2
        assert summary["experiments"][0]["experiment_label"] in ["A", "B"]
        assert summary["experiments"][1]["experiment_label"] in ["A", "B"]
    finally:
        db.close()

def test_offline_hash_demo_crud():
    db = SessionLocal()
    try:
        demo = crud.create_offline_demo_result(
            db=db,
            algorithm="md5",
            password_tested="p***d",
            cracked=True,
            time_ms=0.15,
            iterations_tried=4
        )
        assert demo.id is not None
        assert demo.algorithm == "md5"
        assert demo.cracked is True

        demos = crud.get_offline_demo_results(db)
        assert len(demos) >= 1
    finally:
        db.close()

def test_delete_all_logs():
    db = SessionLocal()
    try:
        # Insert a sample log first
        crud.create_login_attempt(db, "temp_user", "FAIL", 1.0, "127.0.0.1")
        crud.create_security_event(db, "LOGIN_FAIL", "127.0.0.1", "LOW", "Failed test attempt", "temp_user")

        del_stats = crud.delete_all_logs(db)
        assert "deleted_login_attempts" in del_stats
        assert "deleted_security_events" in del_stats
        assert "deleted_offline_demos" in del_stats
        assert del_stats["total_deleted"] >= 2

        # Check tables are empty
        assert crud.count_login_attempts(db) == 0
        assert crud.count_security_events(db) == 0
    finally:
        db.close()

def test_get_db_dependency():
    gen = get_db()
    db = next(gen)
    assert db is not None
    try:
        # Check active session
        assert db.is_active
    finally:
        try:
            next(gen)
        except StopIteration:
            pass
