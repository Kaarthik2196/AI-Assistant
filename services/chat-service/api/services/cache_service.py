"""
services/cache_service.py — GoF: Facade
Copied from monolith. Unchanged.
"""

import json
import uuid
import hashlib

import numpy as np

from api.infrastructure.clients import get_redis_client
from api.infrastructure.embedding import get_embedding_model, is_redisearch_available


class CacheService:
    def __init__(self) -> None:
        self._redis = get_redis_client()

    def lookup(self, message: str) -> tuple[str | None, bytes | None]:
        if not self._redis or not message:
            return None, None
        try:
            model = get_embedding_model()
            if model and is_redisearch_available():
                return self._semantic_lookup(message, model)
            else:
                return self._exact_lookup(message)
        except Exception as exc:
            print(f"Redis cache lookup error: {exc}")
        return None, None

    def store(
        self,
        message: str,
        response: str,
        model_name: str,
        user_email: str,
        embedding_bytes: bytes | None = None,
    ) -> None:
        if not self._redis:
            return
        try:
            chat_id = str(uuid.uuid4())
            self._write_to_cache(message, response, model_name, chat_id, embedding_bytes)
            self._append_history(user_email, chat_id, message, response, model_name)
        except Exception as exc:
            print(f"Redis store error: {exc}")

    def store_research(self, query: str, report: str, user_email: str) -> None:
        if not self._redis:
            return
        try:
            record = json.dumps({
                "id": str(uuid.uuid4()),
                "prompt": f"[Deep Research] {query}",
                "response": report,
                "model": "deep-research",
                "type": "deep_research",
            })
            self._redis.lpush(f"chat_history:{user_email}", record)
        except Exception as exc:
            print(f"Redis research history save error: {exc}")

    def get_history(self, user_email: str) -> list[dict]:
        try:
            records = self._redis.lrange(f"chat_history:{user_email}", 0, -1)
            return [json.loads(r) for r in records]
        except Exception as exc:
            print(f"Error fetching chat history from Redis: {exc}")
            return []

    def _semantic_lookup(self, message: str, model) -> tuple[str | None, bytes | None]:
        from redis.commands.search.query import Query
        embedding_np = model.encode(message).astype(np.float32)
        embedding_bytes = embedding_np.tobytes()
        query = (
            Query("*=>[KNN 1 @embedding $vec AS score]")
            .sort_by("score")
            .return_fields("prompt", "response", "score")
            .dialect(2)
        )
        results = self._redis.ft("chat_idx").search(
            query, query_params={"vec": embedding_bytes}
        )
        if results.docs:
            best = results.docs[0]
            if float(best.score) <= 0.15:
                print(f"Semantic Cache Hit! Distance: {float(best.score):.4f}")
                return best.response, embedding_bytes
        return None, embedding_bytes

    def _exact_lookup(self, message: str) -> tuple[str | None, None]:
        cache_key = f"cache:{hashlib.md5(message.encode()).hexdigest()}"
        cached = self._redis.get(cache_key)
        if cached:
            print("Exact Cache Hit!")
            return cached, None
        return None, None

    def _write_to_cache(
        self,
        message: str,
        response: str,
        model_name: str,
        chat_id: str,
        embedding_bytes: bytes | None,
    ) -> None:
        if is_redisearch_available() and embedding_bytes is not None:
            self._redis.hset(
                f"chat:{chat_id}",
                mapping={
                    "prompt": message,
                    "response": response,
                    "model": model_name,
                    "embedding": embedding_bytes,
                },
            )
        else:
            cache_key = f"cache:{hashlib.md5(message.encode()).hexdigest()}"
            self._redis.setex(cache_key, 3600, response)

    def _append_history(
        self, user_email: str, chat_id: str, message: str, response: str, model_name: str,
    ) -> None:
        record = json.dumps({
            "id": chat_id,
            "prompt": message,
            "response": response,
            "model": model_name,
        })
        self._redis.lpush(f"chat_history:{user_email}", record)
