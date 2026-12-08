from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from app.offline.hash_demo import (
    compute_hash,
    crack_hash_offline,
    run_salt_comparison_demo,
    SUPPORTED_ALGORITHMS
)
from app.attack.wordlist import load_wordlist, parse_custom_words

router = APIRouter()

class CrackHashRequest(BaseModel):
    target_hash: str
    algorithm: str = "md5"
    salt: Optional[str] = None
    custom_words: Optional[str] = None
    max_attempts: int = 50000

class GenerateHashRequest(BaseModel):
    plain_text: str
    algorithm: str = "md5"
    salt: Optional[str] = None

class SaltDemoRequest(BaseModel):
    password: str = "letmein"

@router.get("/algorithms")
def get_algorithms():
    return {"algorithms": SUPPORTED_ALGORITHMS}

@router.get("/samples")
def get_sample_hashes():
    return {
        "samples": [
            {
                "label": "MD5 of 'password'",
                "algorithm": "md5",
                "hash": compute_hash("password", "md5"),
                "expected": "password"
            },
            {
                "label": "MD5 of '123456'",
                "algorithm": "md5",
                "hash": compute_hash("123456", "md5"),
                "expected": "123456"
            },
            {
                "label": "SHA-256 of 'letmein'",
                "algorithm": "sha256",
                "hash": compute_hash("letmein", "sha256"),
                "expected": "letmein"
            },
            {
                "label": "SHA-1 of 'dragon'",
                "algorithm": "sha1",
                "hash": compute_hash("dragon", "sha1"),
                "expected": "dragon"
            }
        ]
    }

@router.post("/generate")
def generate_hash(payload: GenerateHashRequest):
    generated = compute_hash(
        text=payload.plain_text,
        algorithm=payload.algorithm,
        salt=payload.salt
    )
    return {
        "plain_text": payload.plain_text,
        "algorithm": payload.algorithm,
        "salt": payload.salt,
        "hash": generated
    }

@router.post("/crack")
def crack_hash(payload: CrackHashRequest):
    if payload.custom_words:
        words = parse_custom_words(payload.custom_words)
    else:
        words = load_wordlist()

    result = crack_hash_offline(
        target_hash=payload.target_hash,
        algorithm=payload.algorithm,
        wordlist=words,
        salt=payload.salt,
        max_attempts=payload.max_attempts
    )
    return result

@router.post("/salt-demo")
def compare_salts(payload: SaltDemoRequest):
    words = load_wordlist()
    return run_salt_comparison_demo(password=payload.password, wordlist=words)
