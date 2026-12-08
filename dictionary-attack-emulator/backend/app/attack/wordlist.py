import os
from pathlib import Path
from typing import List, Optional
from app.core.config import settings

WORDLISTS_DIR = Path(settings.BASE_DIR) / "wordlists"
WORDLISTS_DIR.mkdir(parents=True, exist_ok=True)

FALLBACK_WORDS = [
    "123456", "password", "123456789", "12345678", "12345", "1234567",
    "1234567890", "qwerty", "abc123", "111111", "password1", "iloveyou",
    "admin", "welcome", "monkey", "dragon", "master", "sunshine",
    "princess", "letmein", "654321", "superman", "hello", "charlie"
]

def load_wordlist(filename: str = "common_passwords.txt") -> List[str]:
    """
    Reads words from backend/wordlists/{filename}, strips whitespace, and skips empty lines.
    Supports either just the filename or a full path.
    """
    path = Path(filename)
    if not path.is_absolute():
        path = WORDLISTS_DIR / filename

    try:
        if path.exists():
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                words = [line.strip() for line in f if line.strip() and not line.startswith("#")]
                return words if words else FALLBACK_WORDS
    except Exception as e:
        print(f"Failed to read wordlist at {path}: {e}")

    # Fallback to default common_passwords.txt if custom filename not found
    default_path = WORDLISTS_DIR / "common_passwords.txt"
    if default_path.exists() and path != default_path:
        return load_wordlist("common_passwords.txt")

    return FALLBACK_WORDS

def list_wordlists() -> List[str]:
    """Lists available wordlist filenames in backend/wordlists directory."""
    try:
        if WORDLISTS_DIR.exists():
            return [f.name for f in WORDLISTS_DIR.glob("*.txt")]
    except Exception as e:
        print(f"Error listing wordlists: {e}")
    return ["common_passwords.txt"]

def parse_custom_words(raw_text: str) -> List[str]:
    """Parses newline, comma, or space-separated candidates into a deduplicated list."""
    import re
    tokens = re.split(r"[\r\n,;\t]+", raw_text)
    words = [t.strip() for t in tokens if t.strip()]
    return list(dict.fromkeys(words))

def get_wordlist_info(filename: str = "common_passwords.txt") -> dict:
    """Returns metadata summary of wordlist."""
    words = load_wordlist(filename)
    return {
        "filename": filename,
        "available_wordlists": list_wordlists(),
        "total_words": len(words),
        "sample": words[:10]
    }
