<div align="center">

# 🛡️ Dictionary Attack Password Emulator
### with Adaptive Authentication Defense

A locally isolated, full-stack security lab that **measures** how well rate limiting, account lockout and attack detection stop dictionary attacks, and why password-hashing choice decides your fate after a breach.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=nextdotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3.45-003B57?logo=sqlite&logoColor=white)
![Scope](https://img.shields.io/badge/scope-localhost%20only-success)
![Course](https://img.shields.io/badge/VIT-BCSE308P-blue)

</div>

---

> **Academic project.** Built for the Computer Networks Laboratory (BCSE308P, Slot F1+TF1) at VIT Vellore. All traffic goes to a server the student runs on their own machine (`127.0.0.1`). It uses only accounts created inside the app and a small, publicly documented list of common passwords. **Do not point it at systems you do not own.**

## 📖 Overview

Most security courses explain dictionary attacks in theory. Real tools such as Hydra or Burp Intruder are built for real targets and give no controlled, comparable measurements.

This project turns the problem into an **experiment**. Run the *same* attacker against four different server defense configurations, change one variable at a time, and get quantitative, reproducible results: block rate, time-to-lockout, time-to-detection and latency overhead.

An **Offline Hash Lab** extends this to the case where defenses no longer matter because the password database has leaked. It shows why MD5 falls in microseconds while Argon2id does not.

## ✨ Key Features

| Area | What it does |
|---|---|
| 🔬 **A/B experiment framework** | Four configs (A–D) run under identical conditions; every parameter is stored with the results for reproducibility |
| 🧪 **Sequential auth probe runner** | Async `httpx` client submits a 50-entry credential test dataset to `/api/login`, recording status code, latency and timestamp per probe |
| 🚦 **Rate limiting** | Sliding-window limiter, returns `429` (default 10 req/min) |
| 🔒 **Account lockout** | Temporary lockout after N consecutive failures, returns `423` (default 5 fails / 300 s) |
| 👁️ **Attack detection** | Behavioral heuristic on req/s and failure count, returns `403` |
| 📡 **Live monitor** | WebSocket stream pushes every probe to the dashboard as it happens |
| 📊 **Defense Effectiveness Matrix** | Auto-generated cross-config comparison from stored data |
| 🔐 **Offline Hash Lab** | Dictionary hash cracker, hash generator, and salted vs unsalted comparison |
| ⏱️ **Hash benchmark** | MD5 / SHA-1 / bcrypt / Argon2id speed comparison |
| 📜 **Security logs** | Every probe, lockout and detection event persisted in SQLite |

## 🖼️ Screenshots

### Offline Hash Cracking & Salting Lab
Simulate dictionary lookups against leaked hashes with no network throttling, and see why salting defeats rainbow tables.

![Offline Hash Cracking & Salting Lab](docs/screenshots/offline-hash-lab.png)

### Salted vs Unsalted Hashes
An unsalted hash is identical for every user who picks the same password, so one precomputed lookup breaks them all. A random per-user salt changes the digest completely, and a standard wordlist lookup fails.

![Salted vs Unsalted comparison](docs/screenshots/salted-vs-unsalted.png)

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph FE["Next.js 14 Frontend :3000"]
        UI["Dashboard · Attack Launcher · Live Monitor<br/>A/B Matrix · Analytics · Offline Hash Lab · Logs"]
    end

    subgraph BE["FastAPI Backend :8000"]
        RUN["Experiment Runner<br/>(httpx async)"]
        MW["Defense Middleware<br/>Rate Limit → Lockout → Detection"]
        LOGIN["/api/login"]
        HASH["Hash Benchmark &<br/>Offline Hash Lab"]
        WS["WebSocket stream"]
    end

    DB[("SQLite<br/>SQLAlchemy ORM")]

    UI -- "REST" --> BE
    WS -- "live probe events" --> UI
    RUN -- "HTTP POST probes" --> MW --> LOGIN
    RUN --> WS
    BE --> DB
```

### Defense request flow

```mermaid
flowchart TD
    A[Incoming login request] --> B{Rate limit<br/>exceeded?}
    B -- yes --> R429[429 Too Many Requests]
    B -- no --> C{Account<br/>locked?}
    C -- yes --> R423[423 Locked]
    C -- no --> D{Attack<br/>detected?}
    D -- yes --> R403[403 Forbidden]
    D -- no --> E{Credentials<br/>valid?}
    E -- yes --> R200[200 OK + JWT]
    E -- no --> F[Increment fail counter] --> R401[401 Unauthorized]
```

Which layers are active depends on the selected config. Config A skips all of them.

## 🧪 Experiment Configurations

| Config | Defenses active | Password storage |
|:--:|---|---|
| **A** | None (baseline) | MD5 |
| **B** | Rate limiting only | MD5 |
| **C** | Account lockout only | MD5 |
| **D** | Rate limiting + lockout + detection | bcrypt |

All thresholds (requests/min, lockout threshold, lockout duration, detection threshold) are configurable per experiment.

## 📈 Results

20 sessions (5 per config) × 50 probes = **1,000 probe attempts**.

| Config | Mean blocked | Block rate | Auth succeeded? | Mean latency |
|:--:|:--:|:--:|:--:|:--:|
| A, No defense | 0 / 50 | 0 % | ✅ Yes (probe 4) | 12.1 ms |
| B, Rate limit | 40 / 50 | 80 % | ✅ Yes (probe 4, before limit) | 11.9 ms |
| C, Lockout | 44.8 / 50 | 89.6 % | ❌ No (locked at probe 5) | 12.3 ms |
| D, All defenses | 45.2 / 50 | **90.4 %** | ❌ No | 48.6 ms (bcrypt) |

**Takeaways**
- Account lockout is the single most effective defense. With lockout set to 5, the account locks before the correct password at position 4 is reached.
- Rate limiting alone slows an attacker but does not stop a patient one.
- Config D adds only 0.8 pp over lockout alone, but gives defense-in-depth at about 36 ms login overhead.

### Offline hash benchmark (1,000 iterations)

| Algorithm | Hashes / second | vs MD5 | Verdict |
|---|--:|--:|---|
| MD5 | ~47,619,000 | 1× | ❌ Broken |
| SHA-1 | ~41,667,000 | 1.1× | ❌ Deprecated |
| bcrypt (cost 12) | ~49.8 | ~957× slower | ✅ Recommended |
| Argon2id (m = 64 MB) | ~25.8 | ~1,843× slower | ✅ Preferred |

> Numbers are from a single test machine. Absolute values will differ on your hardware; the ratios are what matter.

## 🧰 Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.11, FastAPI, Uvicorn, httpx, SQLAlchemy 2.0, Alembic, python-jose |
| **Security** | hashlib (MD5/SHA-1), passlib + bcrypt, argon2-cffi |
| **Frontend** | Next.js 14 (App Router), React 18, Recharts, TanStack Table, Tailwind CSS, React Hook Form |
| **Database** | SQLite 3 |

## 🚀 Getting Started

> ⚠️ Adjust folder names and entry points below to match your repository layout.

### Prerequisites
- Python 3.11+
- Node.js 20+

### 1. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
API docs are available at `http://localhost:8000/docs`.

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

### 3. Run an experiment
1. Go to **Attack Launcher** and choose a config (A–D).
2. Set the defense parameters, or keep the defaults.
3. Start the experiment and watch it in **Live Monitor**.
4. Compare configs in **A/B Matrix Test** and **Analytics & Comparison**.
5. Try the **Offline Hash Lab** to see cracking and salting in action.

## 🔌 API Reference

| Method | Endpoint | Description |
|:--:|---|---|
| `POST` | `/api/login` | Authentication endpoint under test |
| `POST` | `/api/experiments/start` | Start an experiment with a config and parameters |
| `GET` | `/api/experiments` | List all sessions with summary metrics |
| `GET` | `/api/experiments/{id}` | Full results for one session |
| `GET` | `/api/matrix` | Defense Effectiveness Matrix |
| `POST` | `/api/benchmark/hash` | Run the offline hash benchmark |
| `GET` | `/api/benchmark/results` | Benchmark history |
| `WS` | `/ws/experiments/{id}` | Live probe event stream |
| `POST` | `/api/users/create` | Create a test user |
| `POST` | `/api/users/reset/{id}` | Reset lockout state and fail count |

## 🗄️ Database Schema

`users` · `experiments` · `probe_attempts` · `lockout_events` · `detection_events` · `hash_benchmarks`

`experiments` is the parent table. Probe attempts, lockout events and detection events reference it by foreign key.

## ⚠️ Limitations

- Single target account per experiment. Multi-account credential stuffing is not modelled.
- Fixed 100 ms probe interval, with no distributed or botnet-style traffic.
- 50-entry dataset, enough to demonstrate defenses but not a real-world campaign.
- No IP reputation, geolocation or CAPTCHA.

## 🔭 Future Work

- [ ] Multi-account credential stuffing simulation
- [ ] CAPTCHA layer as Config E
- [ ] IP-based rate limiting and blocklisting
- [ ] Distributed probe runners
- [ ] ML-based anomaly detection
- [ ] Wider parameter-sensitivity analysis

## 📚 Selected References

1. OWASP, *Top 10 2021, A07: Identification and Authentication Failures*
2. NIST SP 800-63B, *Digital Identity Guidelines*
3. A. Biryukov, D. Dinu, D. Khovratovich, *Argon2: New Generation of Memory-Hard Functions*, IEEE EuroS&P 2016
4. N. Provos, D. Mazières, *A Future-Adaptable Password Scheme*, USENIX 1999
5. J. Bonneau, *The Science of Guessing*, IEEE S&P 2012

## 👥 Team

**Team 11**, Computer Networks Laboratory (BCSE308P), VIT Vellore

| Name | Register No. |
|---|---|
| Keshore G | 24BCE0266 |
| Aradhya Saraf Jain | 24BCT0018 |

**Faculty:** Dr. Suresh A

## 📄 License

Released for educational use. Add a `LICENSE` file (for example MIT) if you want others to reuse the code.
