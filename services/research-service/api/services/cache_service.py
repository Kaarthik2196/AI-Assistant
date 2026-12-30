"""
services/cache_service.py — GoF: Facade. Copied from monolith.
"""

import json, uuid, hashlib
import numpy as np

from api.infrastructure.clients import get_redis_client
from api.infrastructure.embedding import get_embedding_model, is_redisearch_available


class CacheService:
    def __init__(self) -> None:
        self._redis = get_redis_client()

    def store_research(self, query: str, report: str, user_email: str) -> None:
        if not self._redis:
            return
        try:
            record = json.dumps({"id": str(uuid.uuid4()), "prompt": f"[Deep Research] {query}", "response": report, "model": "deep-research", "type": "deep_research"})
            self._redis.lpush(f"chat_history:{user_email}", record)
        except Exception as exc:
            print(f"Redis research history save error: {exc}")

    def get_history(self, user_email: str) -> list[dict]:
        try:
            records = self._redis.lrange(f"chat_history:{user_email}", 0, -1)
            return [json.loads(r) for r in records]
        except Exception:
            return []
