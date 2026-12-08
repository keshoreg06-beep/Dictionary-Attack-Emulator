from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional
from app.core.config import ExperimentConfig, active_config

# Global IP request log: ip -> list of request datetimes
ip_request_log: Dict[str, List[datetime]] = {}

def is_rate_limited(ip: str, config: Optional[ExperimentConfig] = None) -> bool:
    """
    Checks whether an IP has reached or exceeded rate_limit_rpm within the last 60s.
    If rate_limit_enabled is False, returns False.
    If allowed, records request timestamp in sliding window and returns False.
    If limit reached, returns True.
    """
    cfg = config or active_config
    if not cfg.rate_limit_enabled:
        return False

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=60)

    if ip not in ip_request_log:
        ip_request_log[ip] = []

    # Drop timestamps older than 60 seconds (sliding window)
    ip_request_log[ip] = [t for t in ip_request_log[ip] if t > cutoff]

    if len(ip_request_log[ip]) >= cfg.rate_limit_rpm:
        return True

    ip_request_log[ip].append(now)
    return False

def get_rate_limit_status(ip: str, config: Optional[ExperimentConfig] = None) -> dict:
    """
    Returns rate limit metrics for the given IP:
    {count, limit, window_seconds, remaining, enabled}
    """
    cfg = config or active_config
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=60)

    if ip not in ip_request_log:
        ip_request_log[ip] = []

    ip_request_log[ip] = [t for t in ip_request_log[ip] if t > cutoff]
    count = len(ip_request_log[ip])
    limit = cfg.rate_limit_rpm
    remaining = max(0, limit - count)

    return {
        "count": count,
        "limit": limit,
        "window_seconds": 60,
        "remaining": remaining,
        "enabled": cfg.rate_limit_enabled
    }

def reset_rate_limit(ip: Optional[str] = None):
    """Resets rate limit records for a specific IP or all IPs."""
    if ip:
        ip_request_log.pop(ip, None)
    else:
        ip_request_log.clear()


# ==========================================
# Object wrapper for backwards compatibility
# ==========================================
class RateLimiter:
    def __init__(self, max_requests: int = 10, window_seconds: int = 60, enabled: bool = True):
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._enabled = enabled
        active_config.rate_limit_enabled = enabled

    @property
    def enabled(self) -> bool:
        return bool(active_config.rate_limit_enabled)

    @enabled.setter
    def enabled(self, val: bool):
        self._enabled = bool(val)
        active_config.rate_limit_enabled = bool(val)

    @property
    def max_requests(self) -> int:
        return self._max_requests

    @max_requests.setter
    def max_requests(self, val: int):
        self._max_requests = val
        active_config.rate_limit_rpm = val

    @property
    def window_seconds(self) -> int:
        return self._window_seconds

    @property
    def blocked_count(self) -> int:
        return sum(1 for ip, reqs in ip_request_log.items() if len(reqs) >= self.max_requests)

    def check(self, client_ip: str) -> tuple[bool, dict]:
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(seconds=self.window_seconds)

        if client_ip not in ip_request_log:
            ip_request_log[client_ip] = []

        ip_request_log[client_ip] = [t for t in ip_request_log[client_ip] if t > cutoff]
        count = len(ip_request_log[client_ip])

        if not self.enabled:
            return True, {"allowed": True, "remaining": self.max_requests, "reset_in": 0, "enabled": False}

        if count >= self.max_requests:
            return False, {"allowed": False, "remaining": 0, "reset_in": self.window_seconds, "enabled": True}

        return True, {
            "allowed": True,
            "remaining": self.max_requests - count,
            "reset_in": self.window_seconds,
            "enabled": True
        }

    def record_attempt(self, client_ip: str):
        if client_ip not in ip_request_log:
            ip_request_log[client_ip] = []
        ip_request_log[client_ip].append(datetime.now(timezone.utc))

    def configure(self, enabled: bool = None, max_requests: int = None, window_seconds: int = None):
        if enabled is not None:
            self.enabled = enabled
        if max_requests is not None:
            self.max_requests = max_requests
        if window_seconds is not None:
            self._window_seconds = window_seconds

    def reset(self):
        reset_rate_limit()

    def get_status(self) -> dict:
        return {
            "enabled": self.enabled,
            "max_requests": self.max_requests,
            "window_seconds": self.window_seconds,
            "tracked_ips": len(ip_request_log),
            "blocked_count": self.blocked_count
        }

rate_limiter = RateLimiter()
