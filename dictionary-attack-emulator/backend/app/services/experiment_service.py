import json
import asyncio
from typing import List, Dict, Any
from app.core.rate_limiter import rate_limiter
from app.core.lockout import lockout_manager
from app.core.detection import ids
from app.attack.engine import DictionaryAttackEngine
from app.attack.wordlist import load_wordlist
from app.database.database import SessionLocal
from app.database import crud
from app.services.attack_service import attack_service

class ExperimentService:
    def __init__(self):
        self.is_running = False

    async def run_ab_matrix_suite(
        self,
        experiment_name: str = "A/B Defense Benchmark",
        target_username: str = "admin",
        custom_wordlist: List[str] = None
    ) -> Dict[str, Any]:
        """
        Executes a 4-quadrant benchmark matrix:
        1. Baseline (No Defenses)
        2. Rate Limiting Active
        3. Account Lockout Active
        4. Full Defense Stack (Rate Limiting + Lockout + IDS)
        """
        if self.is_running:
            return {"status": "error", "message": "An experiment suite is already running"}

        self.is_running = True
        words = custom_wordlist or load_wordlist()[:25]  # Standardized test batch
        
        scenarios = [
            {
                "name": "Baseline (No Defenses)",
                "rate_limiter": False,
                "lockout": False,
                "ids": False
            },
            {
                "name": "Rate Limiting Active",
                "rate_limiter": True,
                "lockout": False,
                "ids": False
            },
            {
                "name": "Account Lockout Active",
                "rate_limiter": False,
                "lockout": True,
                "ids": False
            },
            {
                "name": "Full Defense Stack",
                "rate_limiter": True,
                "lockout": True,
                "ids": True
            }
        ]

        results = []

        try:
            for sc in scenarios:
                # 1. Apply Defense State
                rate_limiter.configure(enabled=sc["rate_limiter"])
                lockout_manager.configure(enabled=sc["lockout"])
                ids.configure(enabled=sc["ids"])

                # 2. Reset Defense Memories
                rate_limiter.reset()
                lockout_manager.reset()
                ids.reset()

                # 3. Create and execute engine
                engine = DictionaryAttackEngine(
                    username=target_username,
                    wordlist=words,
                    delay_ms=20,
                    stop_on_success=True
                )

                summary = await engine.execute(
                    direct_auth_fn=attack_service.direct_authenticate
                )

                # 4. Save to Database
                db = SessionLocal()
                try:
                    exp_entry = {
                        "experiment_name": f"{experiment_name} - {sc['name']}",
                        "scenario": sc["name"],
                        "total_attempts": summary["total_requests"],
                        "successful_intrusion": summary["is_cracked"],
                        "cracked_password": summary.get("cracked_password"),
                        "duration_seconds": summary["duration_seconds"],
                        "attempts_per_second": summary["attempts_per_second"],
                        "blocked_rate_limited": summary["blocked_rate_limit"],
                        "blocked_lockout": summary["blocked_lockout"],
                        "blocked_ids": summary["blocked_ids"],
                        "defense_config": json.dumps(sc)
                    }
                    saved = crud.create_experiment_log(db, exp_entry)
                    exp_entry["id"] = saved.id
                    exp_entry["timestamp"] = str(saved.start_time or saved.end_time)
                    results.append(exp_entry)
                finally:
                    db.close()

                await asyncio.sleep(0.2)

        finally:
            self.is_running = False

        return {
            "status": "completed",
            "suite_name": experiment_name,
            "total_scenarios": len(scenarios),
            "results": results
        }

experiment_service = ExperimentService()
