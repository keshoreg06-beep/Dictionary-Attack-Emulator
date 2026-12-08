import time
from typing import Optional

class MetricsCollector:
    def __init__(self):
        self.reset()

    def reset(self):
        self.total_requests = 0
        self.successful_logins = 0
        self.failed_attempts = 0
        self.blocked_rate_limit = 0
        self.blocked_lockout = 0
        self.blocked_ids = 0
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.cracked_password: Optional[str] = None

    def start(self):
        self.reset()
        self.start_time = time.time()

    def stop(self):
        self.end_time = time.time()

    def record_attempt(self, status: str, http_status: int, password: str = None):
        self.total_requests += 1
        if status == "SUCCESS" or http_status == 200:
            self.successful_logins += 1
            if password:
                self.cracked_password = password
        elif status == "RATE_LIMITED" or http_status == 429:
            self.blocked_rate_limit += 1
        elif status == "LOCKED_OUT" or http_status == 423:
            self.blocked_lockout += 1
        elif status == "IDS_BLOCKED" or http_status == 403:
            self.blocked_ids += 1
        else:
            self.failed_attempts += 1

    @property
    def duration(self) -> float:
        if not self.start_time:
            return 0.0
        end = self.end_time or time.time()
        return round(max(0.001, end - self.start_time), 2)

    @property
    def attempts_per_second(self) -> float:
        dur = self.duration
        if dur <= 0:
            return 0.0
        return round(self.total_requests / dur, 2)

    @property
    def total_blocked(self) -> int:
        return self.blocked_rate_limit + self.blocked_lockout + self.blocked_ids

    def get_summary(self) -> dict:
        total = self.total_requests
        dur = self.duration
        mitigated = self.total_blocked
        
        return {
            "total_requests": total,
            "successful_logins": self.successful_logins,
            "failed_attempts": self.failed_attempts,
            "blocked_rate_limit": self.blocked_rate_limit,
            "blocked_lockout": self.blocked_lockout,
            "blocked_ids": self.blocked_ids,
            "total_blocked": mitigated,
            "duration_seconds": dur,
            "attempts_per_second": self.attempts_per_second,
            "success_rate": round((self.successful_logins / total * 100), 1) if total > 0 else 0.0,
            "mitigation_rate": round((mitigated / total * 100), 1) if total > 0 else 0.0,
            "cracked_password": self.cracked_password,
            "is_cracked": bool(self.successful_logins > 0)
        }
