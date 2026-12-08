import hashlib
import os
import bcrypt
from datetime import datetime, timezone, timedelta
from typing import Optional
from jose import jwt
from app.core.config import settings

def get_hash_algorithm_name(mode: str) -> str:
    """Returns 'MD5' if mode is 'VULNERABLE', else 'bcrypt'."""
    if str(mode).upper() == "VULNERABLE":
        return "MD5"
    return "bcrypt"

def hash_password(password: str, mode: str = "PROTECTED") -> str:
    """
    Hashes password according to mode:
    - 'VULNERABLE': MD5 via hashlib
    - 'PROTECTED': bcrypt
    """
    m = str(mode).upper()
    if m == "VULNERABLE":
        return hashlib.md5(password.encode("utf-8")).hexdigest()
    
    # PROTECTED mode: bcrypt (truncated to 72 bytes safe limit)
    pwd_bytes = password[:72].encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")

def verify_password(password: str, hashed: str, mode: str = "PROTECTED") -> bool:
    """
    Verifies password against hash based on mode, with auto-detection fallback.
    """
    m = str(mode).upper()
    
    # 1. If explicit VULNERABLE mode or 32-char hex MD5
    if m == "VULNERABLE" or (len(hashed) == 32 and all(c in "0123456789abcdefABCDEF" for c in hashed)):
        md5_computed = hashlib.md5(password.encode("utf-8")).hexdigest()
        if md5_computed.lower() == hashed.lower():
            return True
        if m == "VULNERABLE":
            return False

    # 2. PROTECTED / bcrypt mode
    try:
        pwd_bytes = password[:72].encode("utf-8")
        hash_bytes = hashed.encode("utf-8")
        return bcrypt.checkpw(pwd_bytes, hash_bytes)
    except Exception:
        # Fallback if plaintext match
        return password == hashed

# Backwards compatibility helpers
def get_password_hash(password: str) -> str:
    return hash_password(password, mode="PROTECTED")

def hash_string(text: str, algorithm: str = "sha256", salt: Optional[str] = None) -> str:
    algo = algorithm.lower().strip()
    salted_text = (salt or "") + text
    encoded = salted_text.encode("utf-8")
    
    if algo == "md5":
        return hashlib.md5(encoded).hexdigest()
    elif algo == "sha1":
        return hashlib.sha1(encoded).hexdigest()
    elif algo == "sha256":
        return hashlib.sha256(encoded).hexdigest()
    elif algo == "sha512":
        return hashlib.sha512(encoded).hexdigest()
    elif algo == "bcrypt":
        return hash_password(text, mode="PROTECTED")
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
