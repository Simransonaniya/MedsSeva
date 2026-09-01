import logging
from functools import lru_cache
from typing import List

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Lazy-loaded singleton wrapper around sentence-transformers.
    The model is loaded once per process, not per request."""

    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            from sentence_transformers import SentenceTransformer

            logger.info("Loading embedding model: %s", settings.EMBEDDING_MODEL)
            cls._model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return cls._model

    @classmethod
    def encode(cls, texts: List[str]) -> List[List[float]]:
        model = cls.get_model()
        embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings.tolist()


@lru_cache
def get_embedding_model() -> EmbeddingModel:
    return EmbeddingModel()
