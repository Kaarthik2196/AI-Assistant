"""
infrastructure/clients.py — GoF: Singleton
Copied from monolith. Unchanged.
"""

import os
import redis
import razorpay
from google import genai
from dotenv import load_dotenv

load_dotenv()

# ── Gemini Client (Singleton) ─────────────────────────────────────────────────
_GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")
_gemini_client: genai.Client | None = None

if not _GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY environment variable not set.")
else:
    _gemini_client = genai.Client(api_key=_GEMINI_API_KEY)


def get_gemini_client() -> genai.Client | None:
    """Return the shared Gemini client instance (or None if unconfigured)."""
    return _gemini_client


# ── Redis Client (Singleton) ──────────────────────────────────────────────────
_REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
_REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
_redis_client: redis.Redis = redis.Redis(
    host=_REDIS_HOST, port=_REDIS_PORT, db=0, decode_responses=True
)


def get_redis_client() -> redis.Redis:
    """Return the shared Redis client instance."""
    return _redis_client


# ── Razorpay Client (Singleton — kept for completeness, not used by chat) ─────
_RAZORPAY_KEY_ID: str | None = os.getenv("RAZORPAY_KEY_ID")
_RAZORPAY_KEY_SECRET: str | None = os.getenv("RAZORPAY_KEY_SECRET")
_razorpay_client: razorpay.Client | None = None

if _RAZORPAY_KEY_ID and _RAZORPAY_KEY_SECRET:
    _razorpay_client = razorpay.Client(auth=(_RAZORPAY_KEY_ID, _RAZORPAY_KEY_SECRET))


def get_razorpay_client() -> razorpay.Client | None:
    return _razorpay_client


def get_razorpay_key_id() -> str | None:
    return _RAZORPAY_KEY_ID
