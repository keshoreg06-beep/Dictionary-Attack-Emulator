import hashlib
import time
from typing import List, Optional, Dict, Any
from app.core.security import get_password_hash, verify_password

SUPPORTED_ALGORITHMS = ["md5", "sha1", "sha256", "sha512", "bcrypt"]

def compute_hash(text: str, algorithm: str = "md5", salt: Optional[str] = None) -> str:
    algo = algorithm.lower().strip()
    salted = f"{salt}{text}" if salt else text
    
    if algo == "md5":
        return hashlib.md5(salted.encode("utf-8")).hexdigest()
    elif algo == "sha1":
        return hashlib.sha1(salted.encode("utf-8")).hexdigest()
    elif algo == "sha256":
        return hashlib.sha256(salted.encode("utf-8")).hexdigest()
    elif algo == "sha512":
        return hashlib.sha512(salted.encode("utf-8")).hexdigest()
    elif algo == "bcrypt":
        return get_password_hash(text)
    else:
        raise ValueError(f"Unsupported algorithm '{algorithm}'")

def crack_hash_offline(
    target_hash: str,
    algorithm: str = "md5",
    wordlist: Optional[List[str]] = None,
    salt: Optional[str] = None,
    max_attempts: int = 100000
) -> Dict[str, Any]:
    """
    Simulates offline dictionary attack on a password hash.
    Measures search space, hashes per second, and cracked plain text.
    """
    algo = algorithm.lower().strip()
    target = target_hash.strip()
    words = wordlist or []
    
    start_t = time.perf_counter()
    attempts = 0
    found_password = None

    for candidate in words[:max_attempts]:
        attempts += 1
        
        if algo == "bcrypt":
            try:
                if verify_password(candidate, target):
                    found_password = candidate
                    break
            except Exception:
                pass
        else:
            computed = compute_hash(candidate, algo, salt)
            if computed.lower() == target.lower():
                found_password = candidate
                break

    duration = round(max(0.0001, time.perf_counter() - start_t), 4)
    hash_rate = round(attempts / duration, 2) if duration > 0 else attempts

    return {
        "found": found_password is not None,
        "cracked_password": found_password,
        "algorithm": algo,
        "target_hash": target,
        "salt_used": salt,
        "attempts": attempts,
        "total_wordlist_size": len(words),
        "duration_seconds": duration,
        "hashes_per_second": hash_rate
    }

def run_salt_comparison_demo(password: str, wordlist: List[str]) -> Dict[str, Any]:
    """
    Demonstrates the difference in crackability between unsalted and salted hashes.
    """
    # 1. Unsalted MD5
    unsalted_hash = compute_hash(password, "md5")
    unsalted_result = crack_hash_offline(unsalted_hash, "md5", wordlist)

    # 2. Salted MD5 with unknown salt
    random_salt = "s@lt_7x9!"
    salted_hash = compute_hash(password, "md5", salt=random_salt)
    salted_result_no_salt_known = crack_hash_offline(salted_hash, "md5", wordlist)

    return {
        "tested_password": password,
        "unsalted": {
            "hash": unsalted_hash,
            "cracked": unsalted_result["found"],
            "duration": unsalted_result["duration_seconds"],
            "attempts": unsalted_result["attempts"]
        },
        "salted": {
            "salt": random_salt,
            "hash": salted_hash,
            "cracked": salted_result_no_salt_known["found"],
            "duration": salted_result_no_salt_known["duration_seconds"],
            "attempts": salted_result_no_salt_known["attempts"],
            "mitigation_explanation": "Because a unique cryptographic salt was prepended before hashing, standard dictionary/rainbow-table lookups completely failed to find a match."
        }
    }
