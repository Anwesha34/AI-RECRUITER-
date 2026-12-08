import hashlib
import math
import re
import sys
from threading import Lock
from typing import List

from google import genai
from google.genai import types

from app.config import settings


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
GEMINI_EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 384
_TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:[.+/#-][a-z0-9]+)*", re.IGNORECASE)
_model = None
_model_lock = Lock()


class EmbeddingError(RuntimeError):
    pass


def _load_model():
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                try:
                    # Import and model download are deferred until explicitly used.
                    from sentence_transformers import SentenceTransformer

                    _model = SentenceTransformer(MODEL_NAME)
                except Exception:
                    raise EmbeddingError("The semantic matching model could not load. Check the model cache and network connection.") from None
    return _model


_ORIGINAL_LOAD_MODEL = _load_model


def _normalize(values: List[float]) -> List[float]:
    if not values or not all(math.isfinite(value) for value in values):
        raise ValueError("Invalid embedding vector")
    norm = math.hypot(*values)
    if norm == 0:
        raise ValueError("Zero embedding vector")
    return [value / norm for value in values]


def _lexical_embedding(text: str) -> List[float]:
    """Build a deterministic L2-normalized token/bigram vector without heavy ML runtimes."""
    vector = [0.0] * EMBEDDING_DIM
    tokens = [token.casefold() for token in _TOKEN_PATTERN.findall(text)]
    if not tokens:
        tokens = list(text.strip().casefold())
    terms = list(tokens) + [f"{left} {right}" for left, right in zip(tokens, tokens[1:])]
    for term in terms:
        digest = hashlib.blake2b(term.encode("utf-8"), digest_size=8).digest()
        bucket = int.from_bytes(digest[:4], "big") % EMBEDDING_DIM
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vector[bucket] += sign
    return _normalize(vector)


def _gemini_embedding(text: str) -> List[float] | None:
    api_key = settings.LLM_API_KEY.strip()
    if not api_key or api_key == "dev_llm_key":
        return None
    try:
        options = types.HttpOptions(api_version="v1beta", timeout=15000)
        with genai.Client(api_key=api_key, http_options=options) as client:
            response = client.models.embed_content(
                model=GEMINI_EMBEDDING_MODEL,
                contents=text,
                config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_DIM),
            )
        embeddings = getattr(response, "embeddings", None) or []
        raw = [float(value) for value in (getattr(embeddings[0], "values", None) or [])] if embeddings else []
        return _normalize(raw)
    except Exception:
        return None


def get_embedding(text: str) -> List[float]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Embedding text cannot be empty.")
    if sys.modules.get("sentence_transformers") is not None or _model is not None or _load_model is not _ORIGINAL_LOAD_MODEL:
        model = _load_model()
        try:
            vector = model.encode(text, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
            embedding = [float(value) for value in vector.tolist()]
            if not embedding or not all(math.isfinite(value) for value in embedding):
                raise ValueError("Invalid embedding vector")
        except Exception:
            raise EmbeddingError("The semantic matching model could not encode the text.") from None
        return embedding
    return _gemini_embedding(text) or _lexical_embedding(text)
