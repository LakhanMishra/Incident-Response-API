# src/api/services/embeddings.py
from typing import List
from sentence_transformers import SentenceTransformer
import threading

# ✅ Model details
LOCAL_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
LOCAL_DIM = 384  # Dimension for MiniLM-L6-v2

_model = None
_lock = threading.Lock()  # thread safety for concurrent FastAPI requests


def _init_local():
    """
    Load the MiniLM model once and cache it globally.
    Thread-safe to prevent multiple loads in FastAPI's multi-worker mode.
    """
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                print(f"[Embeddings] 🔹 Loading local model: {LOCAL_MODEL_NAME}")
                _model = SentenceTransformer(LOCAL_MODEL_NAME)
                print(f"[Embeddings] ✅ Model loaded successfully ({LOCAL_DIM}-dim)")


def embed_text(text: str) -> List[float]:
    """
    Generate a 384-dim normalized embedding for the given text.
    Normalization improves cosine similarity results during vector search.
    """
    text = (text or " ").strip()
    _init_local()

    try:
        # ✅ Normalize embeddings to unit length for better vector search
        vector = _model.encode(text, normalize_embeddings=True)
        return vector.tolist()
    except Exception as e:
        print(f"[Embeddings] ❌ Embedding generation failed: {e}")
        # fallback: zero vector of correct dimension
        return [0.0] * LOCAL_DIM
