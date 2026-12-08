import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    Float,
    ForeignKey,
    Text
)
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    failed_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)

    def is_locked(self) -> bool:
        if self.locked_until and self.locked_until > datetime.datetime.utcnow():
            return True
        return False


class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True, nullable=False)
    result = Column(String(50), nullable=False)  # "SUCCESS", "FAIL", "RATE_LIMITED", "LOCKED"
    response_time_ms = Column(Float, default=0.0, nullable=False)
    ip_address = Column(String(50), nullable=False)
    experiment_id = Column(Integer, ForeignKey("experiments.id", ondelete="SET NULL"), nullable=True, index=True)

    experiment = relationship("Experiment", back_populates="login_attempts")


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String(50), default="PROTECTED", nullable=False)  # "VULNERABLE" | "PROTECTED"
    experiment_label = Column(String(50), default="A", nullable=False)  # "A", "B", "C", "D"
    start_time = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    end_time = Column(DateTime, nullable=True)
    total_attempts = Column(Integer, default=0, nullable=False)
    successful = Column(Boolean, default=False, nullable=False)
    attempts_per_second = Column(Float, nullable=True)
    time_to_block_ms = Column(Float, nullable=True)
    time_to_detect_ms = Column(Float, nullable=True)
    blocked_requests = Column(Integer, default=0, nullable=False)
    wordlist_used = Column(String(255), default="common_passwords.txt", nullable=False)
    target_username = Column(String(100), default="admin", nullable=False)
    ab_group_id = Column(String(100), nullable=True, index=True)

    # Configurable defense parameters stored per experiment for reproducible comparisons
    rate_limit_enabled = Column(Boolean, default=False, nullable=False)
    lockout_enabled = Column(Boolean, default=False, nullable=False)
    detection_enabled = Column(Boolean, default=False, nullable=False)
    rate_limit_rpm = Column(Integer, default=60, nullable=False)
    lockout_threshold = Column(Integer, default=3, nullable=False)
    lockout_duration_sec = Column(Integer, default=30, nullable=False)

    login_attempts = relationship("LoginAttempt", back_populates="experiment", cascade="all, delete-orphan")


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), index=True, nullable=False)  # "LOGIN_FAIL" | "RATE_LIMIT" | "ACCOUNT_LOCK" | "ATTACK_DETECTED"
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True, nullable=False)
    ip_address = Column(String(50), nullable=False)
    severity = Column(String(20), default="LOW", nullable=False)  # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    description = Column(Text, nullable=False)
    username = Column(String(100), index=True, nullable=False)
    experiment_id = Column(Integer, nullable=True, index=True)


class ABTestGroup(Base):
    __tablename__ = "ab_test_groups"

    id = Column(String(100), primary_key=True, index=True)  # UUID or custom identifier
    name = Column(String(150), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    description = Column(Text, default="", nullable=False)
    experiment_ids = Column(Text, default="", nullable=False)  # Comma-separated experiment IDs, e.g. "1,2,3,4"


class OfflineHashDemo(Base):
    __tablename__ = "offline_hash_demos"

    id = Column(Integer, primary_key=True, index=True)
    run_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    algorithm = Column(String(50), nullable=False)  # "md5" | "sha1" | "bcrypt" | "argon2"
    password_tested = Column(String(100), nullable=False)  # Store masked/demo value only
    cracked = Column(Boolean, default=False, nullable=False)
    time_ms = Column(Float, default=0.0, nullable=False)
    iterations_tried = Column(Integer, default=0, nullable=False)


# Backwards compatibility aliases for existing codebase services
TargetUser = User
SecurityAuditLog = SecurityEvent
ExperimentLog = Experiment
