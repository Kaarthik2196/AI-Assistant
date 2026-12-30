"""
infrastructure/embedding.py
───────────────────────────
GoF Pattern: Singleton (module-level state)
───────────────────────────
Manages the SentenceTransformer model (loaded in a daemon background thread to
prevent IIS/FastCGI startup timeouts) and the RediSearch vector index setup.
All access goes through getter functions so consumers depend on abstractions,
not concrete construction details.
"""

import threading

from api.infrastructure.clients import get_redis_client

# ── Module-level singletons ───────────────────────────────────────────────────
_embedding_model = None
_st_util = None

# ── RediSearch availability flag ──────────────────────────────────────────────
REDISEARCH_AVAILABLE: bool = False

try:
    from redis.commands.search.field import TextField, VectorField
    from redis.commands.search.index_definition import IndexDefinition, IndexType
    from redis.commands.search.query import Query  # noqa: F401 — re-exported for cache_service
    REDISEARCH_AVAILABLE = True
except ImportError:
    pass


# ── Public getters ────────────────────────────────────────────────────────────

def get_embedding_model():
    """Return the loaded SentenceTransformer model, or None if unavailable."""
    return _embedding_model


def get_st_util():
    """Return the sentence_transformers util module, or None if unavailable."""
    return _st_util


def is_redisearch_available() -> bool:
    """Return True when the RediSearch index is set up and available."""
    return REDISEARCH_AVAILABLE


# ── Background model loader ───────────────────────────────────────────────────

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


# ── RediSearch index setup ────────────────────────────────────────────────────

def setup_redis_index() -> None:
    """Create the RediSearch vector index if it does not yet exist."""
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


# ── Initialise on first import ────────────────────────────────────────────────
threading.Thread(target=_load_embedding_model_bg, daemon=True).start()
setup_redis_index()
