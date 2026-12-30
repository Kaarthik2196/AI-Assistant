"""
infrastructure/clients.py
─────────────────────────
GoF Pattern: Singleton
─────────────────────────
Each external client (Redis, Gemini, Razorpay) is constructed exactly once at
module-load time and exposed through a getter function.  High-level modules
never import a client constructor directly — they call these getters, satisfying
the Dependency-Inversion Principle (DIP).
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


# ── Razorpay Client (Singleton) ───────────────────────────────────────────────
_RAZORPAY_KEY_ID: str | None = os.getenv("RAZORPAY_KEY_ID")
_RAZORPAY_KEY_SECRET: str | None = os.getenv("RAZORPAY_KEY_SECRET")
_razorpay_client: razorpay.Client | None = None

if not _RAZORPAY_KEY_ID or not _RAZORPAY_KEY_SECRET:
    print("Warning: RAZORPAY_KEY_ID or RAZORPAY_KEY_SECRET not set.")
else:
    _razorpay_client = razorpay.Client(auth=(_RAZORPAY_KEY_ID, _RAZORPAY_KEY_SECRET))


def get_razorpay_client() -> razorpay.Client | None:
    """Return the shared Razorpay client instance (or None if unconfigured)."""
    return _razorpay_client


def get_razorpay_key_id() -> str | None:
    """Return the Razorpay key ID for mock-payment guard checks."""
    return _RAZORPAY_KEY_ID
