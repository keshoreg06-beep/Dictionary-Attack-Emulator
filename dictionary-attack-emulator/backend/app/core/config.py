import os
from pathlib import Path
from dataclasses import dataclass

BASE_DIR = Path(__file__).resolve().parent.parent.parent

@dataclass
class ExperimentConfig:
    """Configurable defenses and telemetry settings per experiment."""
    rate_limit_enabled: bool = True
    lockout_enabled: bool = True
    detection_enabled: bool = True
    rate_limit_rpm: int = 10          # requests per minute
    lockout_threshold: int = 5        # failures before account locks
    lockout_duration_sec: int = 300   # duration in seconds locked
    detection_threshold_rps: float = 5.0
    detection_min_attempts: int = 20

# Mutable global active configuration updated per experiment
active_config: ExperimentConfig = ExperimentConfig()


def get_default_experiment_config() -> ExperimentConfig:
    return ExperimentConfig(
        rate_limit_enabled=True,
        lockout_enabled=True,
        detection_enabled=True,
        rate_limit_rpm=10,
        lockout_threshold=5,
        lockout_duration_sec=300,
        detection_threshold_rps=5.0,
        detection_min_attempts=20,
    )


def reset_active_config() -> ExperimentConfig:
    global active_config
    active_config = get_default_experiment_config()
    return active_config

class GlobalConfig:
    """Global system and path configurations."""
    PROJECT_NAME: str = "Dictionary Attack Emulator"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-key-change-in-production-cyber-lab-2024")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Paths
    BASE_DIR: Path = BASE_DIR
    DB_DIR: Path = BASE_DIR / "database"
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'database' / 'security_emulator.db'}"
    )
    WORDLISTS_DIR: Path = BASE_DIR / "wordlists"
    DEFAULT_WORDLIST: Path = WORDLISTS_DIR / "common_passwords.txt"

    # Default Target Credentials
    DEFAULT_TARGET_USERNAME: str = "admin"
    DEFAULT_TARGET_PASSWORD: str = "letmein"

settings = GlobalConfig()
