import asyncio
import time
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.rate_limiter import RateLimiter
from app.core.lockout import LockoutManager
from app.core.detection import IntrusionDetectionSystem
from app.offline.hash_demo import compute_hash, crack_hash_offline, run_salt_comparison_demo
from app.attack.metrics import MetricsCollector

client = TestClient(app)

def test_direct_authentication_does_not_block_event_loop():
    from app.attack.engine import DictionaryAttackEngine

    async def run_test():
        authentication_finished = False

        def slow_authentication(username, password, client_ip):
            nonlocal authentication_finished
            time.sleep(0.05)
            authentication_finished = True
            return {"status": "FAILED", "http_status": 401, "message": "Invalid credentials"}

        async def check_event_loop_responsiveness():
            await asyncio.sleep(0.005)
            assert not authentication_finished

        engine = DictionaryAttackEngine(wordlist=["incorrect"], delay_ms=0)
        await asyncio.gather(
            engine.execute(direct_auth_fn=slow_authentication),
            check_event_loop_responsiveness()
        )

    asyncio.run(run_test())

def test_defense_updates_are_broadcast_to_live_monitor():
    previous_config = client.get("/api/auth/defenses").json()

    with client.websocket_connect("/api/attack/ws") as websocket:
        assert websocket.receive_json()["type"] == "INIT"
        response = client.post(
            "/api/auth/defenses",
            json={"rate_limiter_enabled": not previous_config["rate_limiter"]["enabled"]}
        )
        assert response.status_code == 200
        update_event = websocket.receive_json()

    assert update_event["type"] == "DEFENSES_UPDATED"
    assert (
        update_event["data"]["defenses"]["rate_limiter"]["enabled"]
        is not previous_config["rate_limiter"]["enabled"]
    )
    client.post(
        "/api/auth/defenses",
        json={"rate_limiter_enabled": previous_config["rate_limiter"]["enabled"]}
    )

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "endpoints" in data

def test_rate_limiter_logic():
    rl = RateLimiter(max_requests=3, window_seconds=10, enabled=True)
    ip = "192.168.1.50"
    
    # First 3 should be allowed
    assert rl.check(ip)[0] is True
    rl.record_attempt(ip)
    assert rl.check(ip)[0] is True
    rl.record_attempt(ip)
    assert rl.check(ip)[0] is True
    rl.record_attempt(ip)
    
    # 4th request must be blocked
    allowed, info = rl.check(ip)
    assert allowed is False
    assert info["remaining"] == 0

def test_lockout_logic():
    lo = LockoutManager(max_failures=2, lockout_seconds=5, enabled=True)
    user = "victim_user"
    
    assert lo.check(user)[0] is False
    lo.record_failure(user)
    assert lo.check(user)[0] is False
    
    # Second failure triggers lockout
    became_locked = lo.record_failure(user)
    assert became_locked is True
    
    # Now check must return locked True
    is_locked, info = lo.check(user)
    assert is_locked is True
    assert info["remaining_seconds"] > 0
    
    # Success clears lockout
    lo.record_success(user)
    assert lo.check(user)[0] is False

def test_ids_detection_logic():
    test_ids = IntrusionDetectionSystem(threshold=3, window_seconds=10, enabled=True, auto_block=True)
    ip = "10.0.0.99"
    
    test_ids.record_attempt(ip, "admin", False)
    test_ids.record_attempt(ip, "admin", False)
    res = test_ids.record_attempt(ip, "admin", False)
    
    assert res["alert"] is True
    assert test_ids.alerts_generated >= 1
    
    # Check inspect flags blocked IP
    is_blocked, details = test_ids.inspect(ip, "admin")
    assert is_blocked is True
    assert details["status"] == "IP_BLOCKED_BY_IDS"

def test_offline_cracking():
    plain = "dragon"
    target_md5 = compute_hash(plain, "md5")
    wordlist = ["123456", "password", "sunshine", "dragon", "letmein"]
    
    result = crack_hash_offline(target_md5, "md5", wordlist)
    assert result["found"] is True
    assert result["cracked_password"] == "dragon"
    assert result["attempts"] == 4

def test_offline_salt_demo():
    result = run_salt_comparison_demo("letmein", ["password", "123456", "letmein"])
    assert result["unsalted"]["cracked"] is True
    assert result["salted"]["cracked"] is False

def test_metrics_collector():
    collector = MetricsCollector()
    collector.start()
    collector.record_attempt("FAILED", 401)
    collector.record_attempt("RATE_LIMITED", 429)
    collector.record_attempt("LOCKED_OUT", 423)
    collector.record_attempt("SUCCESS", 200, "password")
    collector.stop()
    
    summary = collector.get_summary()
    assert summary["total_requests"] == 4
    assert summary["successful_logins"] == 1
    assert summary["blocked_rate_limit"] == 1
    assert summary["blocked_lockout"] == 1
    assert summary["is_cracked"] is True
    assert summary["cracked_password"] == "password"

def test_dashboard_summary_api():
    resp = client.get("/api/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_requests" in data
    assert "defenses" in data
    assert "defense_score" in data

def test_offline_api_endpoints():
    gen_resp = client.post("/api/offline/generate", json={"plain_text": "cyberpass", "algorithm": "sha256"})
    assert gen_resp.status_code == 200
    h = gen_resp.json()["hash"]
    
    crack_resp = client.post("/api/offline/crack", json={"target_hash": h, "algorithm": "sha256", "custom_words": "test,cyberpass,admin"})
    assert crack_resp.status_code == 200
    crack_data = crack_resp.json()
    assert crack_data["found"] is True
    assert crack_data["cracked_password"] == "cyberpass"
