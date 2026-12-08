import urllib.request
import json
import time

def test_url(url, desc):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        res = urllib.request.urlopen(req)
        print(f"[OK] {desc} ({url}): HTTP {res.status}")
        return res
    except Exception as e:
        print(f"[FAIL] {desc} ({url}): {e}")
        return None

print("=== TESTING FRONTEND ROUTES ===")
test_url("http://localhost:3000/", "Dashboard Page")
test_url("http://localhost:3000/attack", "Attack Configuration Page")
test_url("http://localhost:3000/monitor", "Live Monitor Page")
test_url("http://localhost:3000/ab-test", "A/B Matrix Page")
test_url("http://localhost:3000/comparison", "Comparison Analytics Page")
test_url("http://localhost:3000/offline", "Offline Lab Page")
test_url("http://localhost:3000/logs", "Security Logs Page")

print("\n=== TESTING BACKEND SIMULATION PIPELINE ===")
# 1. Update defenses: Rate limiter ON, Lockout ON
req_def = urllib.request.Request(
    "http://127.0.0.1:8000/api/auth/defenses",
    data=json.dumps({"rate_limiter_enabled": True, "rate_limit_max": 4, "lockout_enabled": True, "lockout_max_failures": 3}).encode(),
    headers={"Content-Type": "application/json"}
)
res_def = urllib.request.urlopen(req_def)
print(f"[OK] Configured Defenses: HTTP {res_def.status}")

# 2. Run an attack
req_att = urllib.request.Request(
    "http://127.0.0.1:8000/api/attack/start",
    data=json.dumps({"username": "admin", "custom_words": "wrong1\nwrong2\nwrong3\nletmein\nadmin"}).encode(),
    headers={"Content-Type": "application/json"}
)
res_att = urllib.request.urlopen(req_att)
print(f"[OK] Launched Attack: HTTP {res_att.status} -> {res_att.read().decode()}")

time.sleep(1)

# 3. Check Attack Status
res_st = urllib.request.urlopen("http://127.0.0.1:8000/api/attack/status")
print(f"[OK] Attack Status: {res_st.read().decode()[:120]}...")

# 4. Check Security Logs
res_logs = urllib.request.urlopen("http://127.0.0.1:8000/api/logs/?limit=5")
logs_data = json.loads(res_logs.read().decode())
print(f"[OK] Audit Logs Count: {logs_data.get('total')}")

# 5. Offline Crack
req_crack = urllib.request.Request(
    "http://127.0.0.1:8000/api/offline/crack",
    data=json.dumps({"target_hash": "5f4dcc3b5aa765d61d8327deb882cf99", "algorithm": "md5"}).encode(),
    headers={"Content-Type": "application/json"}
)
res_crack = urllib.request.urlopen(req_crack)
print(f"[OK] Offline Crack: {res_crack.read().decode()}")

# 6. Salt Demo
req_salt = urllib.request.Request(
    "http://127.0.0.1:8000/api/offline/salt-demo",
    data=json.dumps({"password": "letmein"}).encode(),
    headers={"Content-Type": "application/json"}
)
res_salt = urllib.request.urlopen(req_salt)
print(f"[OK] Salt Comparison Demo: {res_salt.read().decode()}")
