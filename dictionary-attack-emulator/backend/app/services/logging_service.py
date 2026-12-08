from typing import List, Dict, Optional
from datetime import datetime
from collections import deque
from app.database.database import SessionLocal
from app.database import crud

class LoggingService:
    def __init__(self, max_memory_logs: int = 200):
        self.memory_logs: deque = deque(maxlen=max_memory_logs)

    def log_attempt(
        self,
        ip_address: str,
        username: str,
        password_attempted: str,
        status: str,
        http_status: int,
        latency_ms: float = 0.0,
        defense_trigger: Optional[str] = None,
        details: Optional[str] = None
    ) -> dict:
        log_entry = {
            "timestamp": datetime.utcnow(),
            "ip_address": ip_address,
            "username": username,
            "password_attempted": password_attempted,
            "status": status,
            "http_status": http_status,
            "latency_ms": round(latency_ms, 2),
            "defense_trigger": defense_trigger,
            "details": details
        }
        
        # In-memory buffer
        self.memory_logs.appendleft(log_entry)

        # Database persistence
        db = SessionLocal()
        try:
            crud.create_audit_log(db, log_entry)
        except Exception as e:
            print(f"Error persisting audit log: {e}")
        finally:
            db.close()

        return log_entry

    def get_recent_memory_logs(self, limit: int = 50) -> List[dict]:
        return list(self.memory_logs)[:limit]

    def clear(self):
        self.memory_logs.clear()
        db = SessionLocal()
        try:
            crud.clear_all_audit_logs(db)
        finally:
            db.close()

logging_service = LoggingService()
