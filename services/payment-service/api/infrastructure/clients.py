"""
infrastructure/clients.py — GoF: Singleton (payment service variant)
Only Razorpay client is active. Gemini/Redis kept for completeness.
"""

import os
import redis
import razorpay
from dotenv import load_dotenv

load_dotenv()

_RAZORPAY_KEY_ID: str | None = os.getenv("RAZORPAY_KEY_ID")
_RAZORPAY_KEY_SECRET: str | None = os.getenv("RAZORPAY_KEY_SECRET")
_razorpay_client: razorpay.Client | None = None

if not _RAZORPAY_KEY_ID or not _RAZORPAY_KEY_SECRET:
    print("Warning: RAZORPAY_KEY_ID or RAZORPAY_KEY_SECRET not set.")
else:
    _razorpay_client = razorpay.Client(auth=(_RAZORPAY_KEY_ID, _RAZORPAY_KEY_SECRET))


def get_razorpay_client() -> razorpay.Client | None:
    return _razorpay_client


def get_razorpay_key_id() -> str | None:
    return _RAZORPAY_KEY_ID


_REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
_REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
_redis_client: redis.Redis = redis.Redis(
    host=_REDIS_HOST, port=_REDIS_PORT, db=0, decode_responses=True
)


def get_redis_client() -> redis.Redis:
    return _redis_client
