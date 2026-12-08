# Dictionary Attack Emulator - Backend API

FastAPI backend service for simulating online and offline dictionary attacks, evaluating security defenses (Rate Limiting, Account Lockout, Intrusion Detection Systems), and recording security audit telemetry.

## Architecture & Features

1. **Authentication & Target Endpoint (`/api/auth/login`)**:
   - Realistic authentication target with bcrypt hashing.
   - Defenses pipeline:
     - **Rate Limiter**: Configurable sliding window limit per client IP (HTTP 429).
     - **Account Lockout**: Locks target account upon N consecutive failures for X seconds cooldown (HTTP 423).
     - **Intrusion Detection System (IDS)**: Analyzes request velocity, flags burst patterns, and can quarantine malicious IPs (HTTP 403).
   - `/api/auth/defenses`: Dynamic toggle switchboard for all defenses.
   - `/api/auth/reset`: Clears active lockouts and rate limit windows.
   - `/api/auth/target-user`: Updates target username and password in database.

2. **Attack Simulation Engine (`/api/attack`)**:
   - Asynchronous dictionary attack executor with configurable delays (fast burst vs stealthy drip).
   - Real-time WebSocket streaming (`/api/attack/ws`) for the hacker terminal.
   - Metrics tracking: total attempts, duration, attempts per second (RPS), cracked status, mitigation rate.

3. **A/B Experiment Matrix (`/api/experiments`)**:
   - Automated 4-quadrant benchmark matrix comparing Baseline (No Defenses) vs Rate Limiting vs Lockout vs Full Stack.
   - Historical persistence in SQLite database.

4. **Offline Hash Cracking Lab (`/api/offline`)**:
   - Offline cracking for MD5, SHA-1, SHA-256, SHA-512, and bcrypt.
   - Cryptographic salting demonstration showing why salts thwart dictionary and rainbow table lookups.

5. **Security Audit Logs (`/api/logs`)**:
   - Complete audit trail with filtering by status and username, pagination, and statistics breakdown.

## Running the Server

```powershell
# From dictionary-attack-emulator/backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Running Automated Tests

```powershell
python -m pytest tests/test_backend.py -v
```
