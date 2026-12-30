"""
infrastructure/embedding.py — GoF: Singleton
Copied from monolith. Unchanged.
"""

import threading

from api.infrastructure.clients import get_redis_client

_embedding_model = None
_st_util = None

REDISEARCH_AVAILABLE: bool = False

try:
    from redis.commands.search.field import TextField, VectorField
    from redis.commands.search.index_definition import IndexDefinition, IndexType
    from redis.commands.search.query import Query  # noqa: F401
    REDISEARCH_AVAILABLE = True
except ImportError:
    pass


def get_embedding_model():
    return _embedding_model


def get_st_util():
    return _st_util


def is_redisearch_available() -> bool:
    return REDISEARCH_AVAILABLE


def _load_embedding_model_bg() -> None:
    global _embedding_model, _st_util
    try:
        from sentence_transformers import SentenceTransformer, util as ST_util
        print("Starting background load of SentenceTransformer model...")
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        _st_util = ST_util
        print("SentenceTransformer model loaded successfully in background thread.")
    except Exception as exc:
        print(
            f"Warning: Failed to load sentence_transformers ({exc}). "
            "Semantic caching will be disabled."
        )
        _embedding_model = None
        _st_util = None


def setup_redis_index() -> None:
    global REDISEARCH_AVAILABLE
    if not REDISEARCH_AVAILABLE:
        print("Info: RediSearch Python bindings not found. Vector search disabled.")
        return

    redis_client = get_redis_client()
    try:
        redis_client.ft("chat_idx").info()
        print("RediSearch index 'chat_idx' already exists.")
    except Exception:
        try:
            schema = (
                TextField("prompt"),
                TextField("response"),
                TextField("model"),
                VectorField(
                    "embedding",
                    "FLAT",
                    {"TYPE": "FLOAT32", "DIM": 384, "DISTANCE_METRIC": "COSINE"},
                ),
            )
            definition = IndexDefinition(prefix=["chat:"], index_type=IndexType.HASH)
            redis_client.ft("chat_idx").create_index(fields=schema, definition=definition)
            print("RediSearch index 'chat_idx' created successfully.")
        except Exception as exc:
            print(
                f"Warning: RediSearch index creation failed ({exc}). "
                "Disabling vector search."
            )
            REDISEARCH_AVAILABLE = False


threading.Thread(target=_load_embedding_model_bg, daemon=True).start()
setup_redis_index()
