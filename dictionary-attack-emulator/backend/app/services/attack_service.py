import asyncio
from typing import List, Optional, Dict, Any
from fastapi import WebSocket
from app.attack.engine import DictionaryAttackEngine
from app.attack.wordlist import load_wordlist, parse_custom_words
from app.core.rate_limiter import rate_limiter
from app.core.lockout import lockout_manager
from app.core.detection import ids
from app.core.security import verify_password
from app.database.database import SessionLocal
from app.database import crud
from app.services.logging_service import logging_service

class AttackService:
    def __init__(self):
        self.active_engine: Optional[DictionaryAttackEngine] = None
        self.active_websockets: List[WebSocket] = []
        self.last_summary: Optional[Dict[str, Any]] = None
        self.recent_events: List[Dict[str, Any]] = []

    async def register_websocket(self, websocket: WebSocket):
        await websocket.accept()
        self.active_websockets.append(websocket)

    def unregister_websocket(self, websocket: WebSocket):
        if websocket in self.active_websockets:
            self.active_websockets.remove(websocket)

    async def broadcast_event(self, event: Dict[str, Any]):
        self.recent_events.append(event)
        if len(self.recent_events) > 100:
            self.recent_events.pop(0)

        dead_sockets = []
        for ws in self.active_websockets:
            try:
                await ws.send_json(event)
            except Exception:
                dead_sockets.append(ws)
        for dead in dead_sockets:
            self.unregister_websocket(dead)

    def direct_authenticate(self, username: str, candidate_pass: str, client_ip: str) -> Dict[str, Any]:
        """
        In-process direct authentication through the same defense pipeline as /api/auth/login.
        Prevents single-worker HTTP starvation during intense attacks.
        """
        # 1. Rate Limiting Check
        allowed, rl_info = rate_limiter.check(client_ip)
        if not allowed:
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=candidate_pass,
                status="RATE_LIMITED",
                http_status=429,
                defense_trigger="RateLimiter",
                details=f"Rate limit exceeded. Reset in {rl_info.get('reset_in')}s"
            )
            return {
                "status": "RATE_LIMITED",
                "http_status": 429,
                "defense_trigger": "RateLimiter",
                "message": f"Too Many Requests. Blocked by Rate Limiter. Reset in {rl_info.get('reset_in')}s"
            }

        # 2. Account Lockout Check
        is_locked, lock_info = lockout_manager.check(username)
        if is_locked:
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=candidate_pass,
                status="LOCKED_OUT",
                http_status=423,
                defense_trigger="AccountLockout",
                details=f"Account locked. {lock_info.get('remaining_seconds')}s remaining"
            )
            return {
                "status": "LOCKED_OUT",
                "http_status": 423,
                "defense_trigger": "AccountLockout",
                "message": f"Account is locked. Cooldown remaining: {lock_info.get('remaining_seconds')}s"
            }

        # 3. Intrusion Detection System Inspection
        is_ids_blocked, ids_info = ids.inspect(client_ip, username)
        if is_ids_blocked:
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=candidate_pass,
                status="IDS_BLOCKED",
                http_status=403,
                defense_trigger="IntrusionDetection",
                details=ids_info.get("reason", "IDS quarantine")
            )
            return {
                "status": "IDS_BLOCKED",
                "http_status": 403,
                "defense_trigger": "IntrusionDetection",
                "message": "Blocked by Intrusion Detection System quarantine"
            }

        # Record attempt with rate limiter
        rate_limiter.record_attempt(client_ip)

        # 4. Credential Verification
        db = SessionLocal()
        try:
            target_user = crud.get_target_user(db, username)
            is_valid = False
            if target_user:
                is_valid = verify_password(candidate_pass, target_user.password_hash)
        finally:
            db.close()

        if is_valid:
            lockout_manager.record_success(username)
            ids.record_attempt(client_ip, username, is_success=True)
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=candidate_pass,
                status="SUCCESS",
                http_status=200,
                defense_trigger=None,
                details="Authentication successful"
            )
            return {
                "status": "SUCCESS",
                "http_status": 200,
                "message": "Password matched! Authentication succeeded."
            }
        else:
            lockout_manager.record_failure(username)
            ids.record_attempt(client_ip, username, is_success=False)
            logging_service.log_attempt(
                ip_address=client_ip,
                username=username,
                password_attempted=candidate_pass,
                status="FAILED",
                http_status=401,
                defense_trigger=None,
                details="Invalid password"
            )
            return {
                "status": "FAILED",
                "http_status": 401,
                "message": "Invalid credentials."
            }

    async def start_attack(
        self,
        username: str = "admin",
        target_url: str = "http://127.0.0.1:8000/api/auth/login",
        words: Optional[List[str]] = None,
        custom_words: Optional[str] = None,
        delay_ms: int = 50,
        stop_on_success: bool = True,
        use_direct_pipeline: bool = True
    ) -> dict:
        if self.active_engine and self.active_engine.is_running:
            return {"status": "error", "message": "An attack is already running."}

        wordlist_candidates = []
        if custom_words:
            wordlist_candidates = parse_custom_words(custom_words)
        elif words:
            wordlist_candidates = words
        else:
            wordlist_candidates = load_wordlist()

        self.active_engine = DictionaryAttackEngine(
            target_url=target_url,
            username=username,
            wordlist=wordlist_candidates,
            delay_ms=delay_ms,
            stop_on_success=stop_on_success
        )

        async def on_attempt(event: dict):
            await self.broadcast_event({"type": "ATTEMPT", "data": event})

        # Run attack in async background task
        async def run_task():
            summary = await self.active_engine.execute(
                on_attempt=on_attempt,
                direct_auth_fn=self.direct_authenticate if use_direct_pipeline else None
            )
            self.last_summary = summary
            await self.broadcast_event({"type": "COMPLETED", "data": summary})

        asyncio.create_task(run_task())

        return {
            "status": "started",
            "target_user": username,
            "total_candidates": len(wordlist_candidates),
            "delay_ms": delay_ms
        }

    def stop_attack(self) -> dict:
        if self.active_engine and self.active_engine.is_running:
            self.active_engine.stop()
            return {"status": "stopped", "message": "Attack stopped by user."}
        return {"status": "idle", "message": "No attack currently running."}

    def get_status(self) -> dict:
        is_running = self.active_engine.is_running if self.active_engine else False
        progress = self.active_engine.current_attempt if self.active_engine else 0
        total = len(self.active_engine.wordlist) if self.active_engine else 0

        return {
            "is_running": is_running,
            "current_attempt": progress,
            "total_candidates": total,
            "last_summary": self.last_summary,
            "recent_events": self.recent_events[-20:]
        }

attack_service = AttackService()
