import logging
from typing import List, Optional

from app.ai.embeddings import get_embedding_model
from app.core.config import settings

logger = logging.getLogger(__name__)


class RAGService:
    """Retrieval-augmented generation over the health knowledge base.
    Vector store is ChromaDB (local, persistent) — swap-able behind this class."""

    _client = None
    _collection = None

    def _ensure_client(self):
        if RAGService._client is None:
            import chromadb

            RAGService._client = chromadb.PersistentClient(path=settings.VECTOR_DB_PATH)
            RAGService._collection = RAGService._client.get_or_create_collection(
                name="health_knowledge"
            )
        return RAGService._collection

    def is_ready(self) -> bool:
        try:
            collection = self._ensure_client()
            return collection.count() > 0
        except Exception as exc:  # noqa: BLE001
            logger.warning("RAG store not ready: %s", exc)
            return False

    def add_documents(self, ids: List[str], texts: List[str], metadatas: List[dict]) -> None:
        collection = self._ensure_client()
        embeddings = get_embedding_model().encode(texts)
        collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)

    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[str]:
        if not settings.RAG_ENABLED:
            return []
        top_k = top_k or settings.RAG_TOP_K
        try:
            collection = self._ensure_client()
            if collection.count() == 0:
                return []
            query_embedding = get_embedding_model().encode([query])[0]
            results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
            documents = results.get("documents", [[]])[0]
            return documents
        except Exception as exc:  # noqa: BLE001
            logger.error("RAG retrieval failed: %s", exc)
            return []


rag_service = RAGService()
