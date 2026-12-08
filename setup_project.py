import os

# Project root directory
PROJECT_NAME = "dictionary-attack-emulator"

FILES = {
    # ------------------ BACKEND FILES ------------------
    "backend/requirements.txt": """fastapi>=0.100.0
uvicorn>=0.22.0
pydantic>=2.0.0
sqlalchemy>=2.0.0
passlib[bcrypt]>=1.7.4
python-jose>=3.3.0
""",

    "backend/README.md": """# Dictionary Attack Emulator - Backend
FastAPI backend service for simulating dictionary attacks and security mechanisms.
""",

    "backend/wordlists/common_passwords.txt": """12456
password
12345678
qwerty
abc123
admin
welcome
letmein
""",

    "backend/app/main.py": """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, attack, experiments, logs, dashboard, offline

app = FastAPI(
    title="Dictionary Attack Emulator API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(attack.router, prefix="/api/attack", tags=["Attack"])
app.include_router(experiments.router, prefix="/api/experiments", tags=["Experiments"])
app.include_router(logs.router, prefix="/api/logs", tags=["Logs"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(offline.router, prefix="/api/offline", tags=["Offline Demo"])

@app.get("/")
def read_root():
    return {"status": "online", "message": "Dictionary Attack Emulator Backend API"}
""",

    "backend/app/core/config.py": """class Settings:
    PROJECT_NAME: str = "Dictionary Attack Emulator"
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()
""",

    "backend/app/core/security.py": """from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
""",

    "backend/app/core/rate_limiter.py": """from typing import Dict
import time

class RateLimiter:
    def __init__(self, max_requests: int = 5, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, list] = {}

    def is_allowed(self, client_ip: str) -> bool:
        now = time.time()
        if client_ip not in self.requests:
            self.requests[client_ip] = []
        
        # Filter older requests outside the window
        self.requests[client_ip] = [t for t in self.requests[client_ip] if now - t < self.window_seconds]
        
        if len(self.requests[client_ip]) >= self.max_requests:
            return False
            
        self.requests[client_ip].append(now)
        return True

rate_limiter = RateLimiter()
""",

    "backend/app/core/lockout.py": """from typing import Dict
import time

class LockoutManager:
    def __init__(self, max_failures: int = 3, lockout_seconds: int = 30):
        self.max_failures = max_failures
        self.lockout_seconds = lockout_seconds
        self.failed_attempts: Dict[str, int] = {}
        self.lockout_until: Dict[str, float] = {}

    def is_locked_out(self, username: str) -> bool:
        now = time.time()
        if username in self.lockout_until:
            if now < self.lockout_until[username]:
                return True
            else:
                # Lockout expired
                del self.lockout_until[username]
                self.failed_attempts[username] = 0
        return False

    def record_failure(self, username: str):
        attempts = self.failed_attempts.get(username, 0) + 1
        self.failed_attempts[username] = attempts
        if attempts >= self.max_failures:
            self.lockout_until[username] = time.time() + self.lockout_seconds

    def record_success(self, username: str):
        self.failed_attempts[username] = 0
        if username in self.lockout_until:
            del self.lockout_until[username]

lockout_manager = LockoutManager()
""",

    "backend/app/core/detection.py": """class IntrusionDetectionSystem:
    def __init__(self, threshold: int = 10):
        self.threshold = threshold
        self.suspicious_activity_counter = 0

    def analyze_request(self, attempt_info: dict) -> bool:
        # Placeholder IDS detection logic
        if attempt_info.get("is_failed"):
            self.suspicious_activity_counter += 1
        
        return self.suspicious_activity_counter > self.threshold

ids = IntrusionDetectionSystem()
""",

    "backend/app/api/auth.py": """from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
def login():
    return {"message": "Login endpoint placeholder"}
""",

    "backend/app/api/attack.py": """from fastapi import APIRouter

router = APIRouter()

@router.post("/start")
def start_attack():
    return {"status": "Attack execution initiated"}
""",

    "backend/app/api/experiments.py": """from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_experiments():
    return {"experiments": []}
""",

    "backend/app/api/logs.py": """from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_logs():
    return {"logs": []}
""",

    "backend/app/api/dashboard.py": """from fastapi import APIRouter

router = APIRouter()

@router.get("/summary")
def get_dashboard_summary():
    return {"total_attacks": 0, "success_rate": 0.0, "blocked_requests": 0}
""",

    "backend/app/api/offline.py": """from fastapi import APIRouter

router = APIRouter()

@router.post("/crack")
def crack_hash_offline():
    return {"message": "Offline hash cracking demo endpoint"}
""",

    "backend/app/attack/engine.py": """class DictionaryAttackEngine:
    def __init__(self, target_url: str, wordlist_path: str):
        self.target_url = target_url
        self.wordlist_path = wordlist_path

    def run(self):
        return {"status": "completed", "attempts": 0, "found": False}
""",

    "backend/app/attack/wordlist.py": """def load_wordlist(filepath: str) -> list[str]:
    try:
        with open(filepath, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []
""",

    "backend/app/attack/metrics.py": """class MetricsCollector:
    def __init__(self):
        self.total_requests = 0
        self.successful_logins = 0
        self.blocked_requests = 0
        self.start_time = None
        self.end_time = None
""",

    "backend/app/offline/hash_demo.py": """import hashlib

def crack_md5_hash(target_hash: str, wordlist: list[str]) -> str | None:
    for word in wordlist:
        if hashlib.md5(word.encode()).hexdigest() == target_hash:
            return word
    return None
""",

    "backend/app/database/database.py": """# Database configuration setup
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./emulator.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
""",

    "backend/app/database/models.py": """from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float
from .database import Base
import datetime

class ExperimentLog(Base):
    __tablename__ = "experiment_logs"

    id = Column(Integer, primary_key=True, index=True)
    experiment_name = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    attempts = Column(Integer)
    successful = Column(Boolean)
    duration_seconds = Column(Float)
""",

    "backend/app/database/crud.py": """# CRUD Operations placeholder
""",

    "backend/app/services/attack_service.py": """# Attack execution orchestrator
""",

    "backend/app/services/logging_service.py": """# System logger service
""",

    "backend/app/services/experiment_service.py": """# A/B Experiment manager service
""",

    # ------------------ FRONTEND FILES ------------------
    "frontend/services/api.ts": """const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function fetchDashboardSummary() {
  const res = await fetch(`${API_BASE_URL}/dashboard/summary`);
  return res.json();
}
""",

    "frontend/app/page.tsx": """import DashboardCard from "@/components/DashboardCard";

export default function DashboardPage() {
  return (
    <main className="p-8 space-y-6">
      <h1 className="text-3xl font-bold">Dictionary Attack Emulator Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <DashboardCard title="Total Attacks" value="0" />
        <DashboardCard title="Success Rate" value="0%" />
        <DashboardCard title="Blocked Requests" value="0" />
      </div>
    </main>
  );
}
""",

    "frontend/app/attack/page.tsx": """export default function AttackConfigPage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">Attack Configuration</h1>
      <p>Configure dictionary attack parameters and target endpoints here.</p>
    </main>
  );
}
""",

    "frontend/app/monitor/page.tsx": """import AttackMonitor from "@/components/AttackMonitor";

export default function MonitorPage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">Live Attack Monitor</h1>
      <AttackMonitor />
    </main>
  );
}
""",

    "frontend/app/ab-test/page.tsx": """import ExperimentMatrix from "@/components/ExperimentMatrix";

export default function ABTestRunnerPage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">A/B Test Runner</h1>
      <ExperimentMatrix />
    </main>
  );
}
""",

    "frontend/app/comparison/page.tsx": """import MetricsTable from "@/components/MetricsTable";

export default function ComparisonPage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">Results & Analytics Comparison</h1>
      <MetricsTable />
    </main>
  );
}
""",

    "frontend/app/offline/page.tsx": """export default function OfflinePage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">Offline Hash Cracking Demo</h1>
      <p>Test dictionary attacks on pre-computed hash lists offline.</p>
    </main>
  );
}
""",

    "frontend/app/logs/page.tsx": """import LogTable from "@/components/LogTable";

export default function LogsPage() {
  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold mb-4">Security Logs</h1>
      <LogTable />
    </main>
  );
}
""",

    "frontend/components/DashboardCard.tsx": """export default function DashboardCard({ title, value }: { title: string; value: string }) {
  return (
    <div className="p-4 border rounded-lg shadow-sm bg-card text-card-foreground">
      <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
      <p className="text-2xl font-bold mt-2">{value}</p>
    </div>
  );
}
""",

    "frontend/components/AttackMonitor.tsx": """export default function AttackMonitor() {
  return (
    <div className="p-4 border rounded-lg bg-zinc-900 text-green-400 font-mono h-64 overflow-y-auto">
      <p>[SYSTEM] Ready for attack initialization...</p>
    </div>
  );
}
""",

    "frontend/components/AttackChart.tsx": """export default function AttackChart() {
  return <div className="p-4 border rounded-lg">Attack Chart Visualizer Placeholder</div>;
}
""",

    "frontend/components/SecurityStatus.tsx": """export default function SecurityStatus() {
  return <div className="p-4 border rounded-lg">Security Defense Status: Active</div>;
}
""",

    "frontend/components/LogTable.tsx": """export default function LogTable() {
  return (
    <div className="border rounded-lg overflow-hidden">
      <table className="w-full text-left text-sm">
        <thead className="bg-muted border-b">
          <tr>
            <th className="p-2">Timestamp</th>
            <th className="p-2">IP Address</th>
            <th className="p-2">Attempt</th>
            <th className="p-2">Status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td className="p-2 col-span-4 text-center text-muted-foreground">No logs recorded yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}
""",

    "frontend/components/DefenseTogglePanel.tsx": """export default function DefenseTogglePanel() {
  return <div className="p-4 border rounded-lg">Defense Toggles (Rate Limiter / Lockout / IDS)</div>;
}
""",

    "frontend/components/ExperimentMatrix.tsx": """export default function ExperimentMatrix() {
  return <div className="p-4 border rounded-lg">A/B Configuration & Experiment Matrix</div>;
}
""",

    "frontend/components/MetricsTable.tsx": """export default function MetricsTable() {
  return <div className="p-4 border rounded-lg">Comparative Performance Metrics</div>;
}
"""
}

def create_project():
    print(f"Creating project directory: {PROJECT_NAME}")
    os.makedirs(PROJECT_NAME, exist_ok=True)
    
    for rel_path, content in FILES.items():
        full_path = os.path.join(PROJECT_NAME, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  Created: {rel_path}")

    print("\nProject structure generated successfully!")

if __name__ == "__main__":
    create_project()