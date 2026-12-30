"""
infrastructure/clients.py — GoF: Singleton (research service variant)
Only Gemini + Redis clients are needed.
"""

import os
import redis
from google import genai
from dotenv import load_dotenv

load_dotenv()

_GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")
_gemini_client: genai.Client | None = None

if not _GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY environment variable not set.")
else:
    _gemini_client = genai.Client(api_key=_GEMINI_API_KEY)


def get_gemini_client() -> genai.Client | None:
    return _gemini_client


_REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
_REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
_redis_client: redis.Redis = redis.Redis(
    host=_REDIS_HOST, port=_REDIS_PORT, db=0, decode_responses=True
)


def get_redis_client() -> redis.Redis:
    return _redis_client
