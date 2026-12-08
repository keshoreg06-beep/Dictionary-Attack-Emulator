import datetime
import time
from datetime import timedelta
from typing import Optional, Any, Dict
from app.core.config import ExperimentConfig, active_config

def is_locked(user: Any, config: Optional[ExperimentConfig] = None) -> bool:
    """
    Checks if a user account is locked.
    1. Check config.lockout_enabled first; if False, return False.
    2. Check user.locked_until > now.
    """
    cfg = config or active_config
    if not cfg.lockout_enabled:
        return False

    if not user or not getattr(user, "locked_until", None):
        return False

    now = datetime.datetime.now(datetime.timezone.utc)
    locked_until = user.locked_until
    if locked_until.tzinfo is None:
        locked_until = locked_until.replace(tzinfo=datetime.timezone.utc)

    return locked_until > now

def should_lock(failed_attempts: int, config: Optional[ExperimentConfig] = None) -> bool:
    """Returns True if failed_attempts reaches or exceeds lockout_threshold."""
    cfg = config or active_config
    return failed_attempts >= cfg.lockout_threshold

def get_lock_until(config: Optional[ExperimentConfig] = None) -> datetime.datetime:
    """Calculates lock expiration timestamp based on lockout_duration_sec."""
    cfg = config or active_config
    return datetime.datetime.now(datetime.timezone.utc) + timedelta(seconds=cfg.lockout_duration_sec)

def get_lockout_remaining(user: Any) -> int:
    """Returns remaining lockout cooldown in seconds (0 if not locked)."""
    if not user or not getattr(user, "locked_until", None):
        return 0

    now = datetime.datetime.now(datetime.timezone.utc)
    locked_until = user.locked_until
    if locked_until.tzinfo is None:
        locked_until = locked_until.replace(tzinfo=datetime.timezone.utc)

    if locked_until > now:
        return int((locked_until - now).total_seconds())
    return 0


# ==========================================
# Object wrapper for backwards compatibility
# ==========================================
class LockoutManager:
    def __init__(self, max_failures: int = 5, lockout_seconds: int = 300, enabled: bool = True):
        self.max_failures = max_failures
        self.lockout_seconds = lockout_seconds
        self._enabled = bool(enabled)
        active_config.lockout_enabled = bool(enabled)
        self._memory_failed: Dict[str, int] = {}
        self._memory_locked_until: Dict[str, float] = {}
        self._blocked_count: int = 0

    @property
    def enabled(self) -> bool:
        return bool(active_config.lockout_enabled)

    @enabled.setter
    def enabled(self, val: bool):
        self._enabled = bool(val)
        active_config.lockout_enabled = bool(val)

    @property
    def blocked_count(self) -> int:
        return self._blocked_count

    @blocked_count.setter
    def blocked_count(self, val: int):
        self._blocked_count = val

    def check(self, username: str) -> tuple[bool, dict]:
        now = time.time()
        # In-memory tracking check
        if username in self._memory_locked_until:
            if now < self._memory_locked_until[username]:
                rem = max(1, int(self._memory_locked_until[username] - now))
                return True, {
                    "locked": True,
                    "remaining_seconds": rem,
                    "failed_attempts": self._memory_failed.get(username, 0),
                    "max_failures": self.max_failures,
                    "lockout_seconds": self.lockout_seconds,
                    "enabled": self.enabled
                }
            else:
                del self._memory_locked_until[username]
                self._memory_failed[username] = 0

        # Also check DB user if available
        from app.database.database import SessionLocal
        from app.database import crud
        db = SessionLocal()
        try:
            user = crud.get_user_by_username(db, username)
            if user:
                locked = is_locked(user)
                rem = get_lockout_remaining(user)
                return locked, {
                    "locked": locked,
                    "remaining_seconds": rem,
                    "failed_attempts": user.failed_attempts,
                    "max_failures": self.max_failures,
                    "lockout_seconds": self.lockout_seconds,
                    "enabled": self.enabled
                }
        except Exception:
            pass
        finally:
            db.close()

        attempts = self._memory_failed.get(username, 0)
        return False, {
            "locked": False,
            "remaining_seconds": 0,
            "failed_attempts": attempts,
            "max_failures": self.max_failures,
            "enabled": self.enabled
        }

    def record_failure(self, username: str) -> bool:
        if not self.enabled:
            return False

        attempts = self._memory_failed.get(username, 0) + 1
        self._memory_failed[username] = attempts

        if attempts >= self.max_failures:
            self._memory_locked_until[username] = time.time() + self.lockout_seconds
            return True
        return False

    def record_success(self, username: str):
        self._memory_failed[username] = 0
        if username in self._memory_locked_until:
            del self._memory_locked_until[username]

    def configure(self, enabled: bool = None, max_failures: int = None, lockout_seconds: int = None):
        if enabled is not None:
            self.enabled = enabled
            active_config.lockout_enabled = enabled
        if max_failures is not None:
            self.max_failures = max_failures
            active_config.lockout_threshold = max_failures
        if lockout_seconds is not None:
            self.lockout_seconds = lockout_seconds
            active_config.lockout_duration_sec = lockout_seconds

    def reset(self):
        self._memory_failed.clear()
        self._memory_locked_until.clear()

    def get_status(self) -> dict:
        return {
            "enabled": self.enabled,
            "max_failures": self.max_failures,
            "lockout_seconds": self.lockout_seconds,
            "blocked_count": len(self._memory_locked_until)
        }

lockout_manager = LockoutManager()
