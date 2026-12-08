import time
from dataclasses import dataclass
from typing import Optional, Dict, List
from app.core.config import ExperimentConfig, active_config

@dataclass
class DetectionResult:
    """Intrusion detection analysis result."""
    detected: bool
    severity: str        # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    reason: str
    triggered_at_ms: float

def detect_attack(
    attempts_per_second: float,
    total_attempts: int,
    config: Optional[ExperimentConfig] = None
) -> DetectionResult:
    """
    Analyzes attempt velocity and volume against detection thresholds:
    - If not config.detection_enabled: returns detected=False
    - detected if rps > config.detection_threshold_rps OR total > config.detection_min_attempts
    - severity: "HIGH" if both conditions, "MEDIUM" if one, "LOW" otherwise
    """
    cfg = config or active_config
    triggered_ms = round(time.time() * 1000, 2)

    if not cfg.detection_enabled:
        return DetectionResult(
            detected=False,
            severity="LOW",
            reason="Intrusion Detection System is disabled in current experiment configuration.",
            triggered_at_ms=triggered_ms
        )

    rps_exceeded = attempts_per_second > cfg.detection_threshold_rps
    total_exceeded = total_attempts > cfg.detection_min_attempts

    if rps_exceeded and total_exceeded:
        return DetectionResult(
            detected=True,
            severity="HIGH",
            reason=f"High-velocity brute force confirmed: {attempts_per_second:.1f} req/s (> {cfg.detection_threshold_rps}) and {total_attempts} attempts (> {cfg.detection_min_attempts}).",
            triggered_at_ms=triggered_ms
        )
    elif rps_exceeded:
        return DetectionResult(
            detected=True,
            severity="MEDIUM",
            reason=f"Velocity threshold breached: {attempts_per_second:.1f} req/s exceeds limit of {cfg.detection_threshold_rps} req/s.",
            triggered_at_ms=triggered_ms
        )
    elif total_exceeded:
        return DetectionResult(
            detected=True,
            severity="MEDIUM",
            reason=f"Volume threshold breached: {total_attempts} attempts exceeds baseline limit of {cfg.detection_min_attempts}.",
            triggered_at_ms=triggered_ms
        )

    return DetectionResult(
        detected=False,
        severity="LOW",
        reason="Normal traffic profile within safety thresholds.",
        triggered_at_ms=triggered_ms
    )


# ==========================================
# Object wrapper for backwards compatibility
# ==========================================
class IntrusionDetectionSystem:
    def __init__(self, threshold: int = 20, window_seconds: int = 60, enabled: bool = True, auto_block: bool = False):
        self.threshold = threshold
        self.window_seconds = window_seconds
        self._enabled = bool(enabled)
        active_config.detection_enabled = bool(enabled)
        self.auto_block = auto_block
        self._ip_failures: Dict[str, List[float]] = {}
        self._blocked_ips: Dict[str, float] = {}
        self.alerts_generated = 0
        self.blocked_count = 0

    @property
    def enabled(self) -> bool:
        return bool(active_config.detection_enabled)

    @enabled.setter
    def enabled(self, val: bool):
        self._enabled = bool(val)
        active_config.detection_enabled = bool(val)

    def inspect(self, client_ip: str, username: str, attempt_number: int = None) -> tuple[bool, dict]:
        if not self.enabled:
            return False, {"blocked": False, "status": "IDS_DISABLED"}

        now = time.time()
        if client_ip in self._blocked_ips:
            if now < self._blocked_ips[client_ip]:
                return True, {"blocked": True, "status": "IP_BLOCKED_BY_IDS", "reason": "Quarantined by IDS"}
            else:
                del self._blocked_ips[client_ip]

        return False, {"blocked": False, "status": "INSPECTED"}

    def record_attempt(self, client_ip: str, username: str, is_success: bool) -> dict:
        if not self.enabled:
            return {"alert": False}

        now = time.time()
        if not is_success:
            if client_ip not in self._ip_failures:
                self._ip_failures[client_ip] = []
            self._ip_failures[client_ip].append(now)

            # Keep window
            self._ip_failures[client_ip] = [t for t in self._ip_failures[client_ip] if now - t < self.window_seconds]
            if len(self._ip_failures[client_ip]) >= self.threshold:
                self.alerts_generated += 1
                if self.auto_block:
                    self._blocked_ips[client_ip] = now + (self.window_seconds * 2)
                    self.blocked_count += 1
                return {"alert": True, "blocked": self.auto_block}

        return {"alert": False}

    def configure(self, enabled: bool = None, threshold: int = None, **kwargs):
        if enabled is not None:
            self.enabled = enabled
            active_config.detection_enabled = enabled
        if threshold is not None:
            self.threshold = threshold
            active_config.detection_min_attempts = threshold

    def reset(self):
        self._ip_failures.clear()
        self._blocked_ips.clear()
        self.alerts_generated = 0
        self.blocked_count = 0

    def get_status(self) -> dict:
        return {
            "enabled": self.enabled,
            "threshold": self.threshold,
            "alerts_generated": self.alerts_generated,
            "blocked_count": self.blocked_count
        }

ids = IntrusionDetectionSystem()
