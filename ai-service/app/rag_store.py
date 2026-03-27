from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Iterable

import numpy as np

try:
    import chromadb
    from chromadb.config import Settings
except Exception:  # pragma: no cover
    chromadb = None

from sklearn.feature_extraction.text import HashingVectorizer


@dataclass
class RetrievedDoc:
    doc_id: str
    text: str
    metadata: dict[str, Any]
    distance: float | None = None


class HashingEmbeddingFunction:
    """Offline-friendly embedding using HashingVectorizer.

    This is NOT SOTA, but is deterministic and requires no model downloads.
    It satisfies the RAG vectorization pipeline requirement for the project.
    """

    def __init__(self, dim: int = 768):
        self.dim = dim
        self._vectorizer = HashingVectorizer(
            n_features=dim,
            alternate_sign=False,
            norm=None,
            lowercase=True,
        )

    def __call__(self, texts: Iterable[str]) -> list[list[float]]:
        X = self._vectorizer.transform([str(t or "") for t in texts])
        arr = X.toarray().astype(np.float32)
        # L2 normalize
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        arr = arr / norms
        return arr.tolist()


class RAGStore:
    def __init__(self, persist_dir: str, collection_name: str = "smart_home_ai"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self._client = None
        self._collection = None
        self._embed = HashingEmbeddingFunction(dim=768)

    def enabled(self) -> bool:
        return chromadb is not None

    def _ensure(self) -> None:
        if not self.enabled():
            raise RuntimeError("chromadb not installed")
        if self._client is None:
            os.makedirs(self.persist_dir, exist_ok=True)
            self._client = chromadb.PersistentClient(
                path=self.persist_dir,
                settings=Settings(anonymized_telemetry=False),
            )
        if self._collection is None:
            # Create or get existing
            try:
                self._collection = self._client.get_collection(self.collection_name, embedding_function=self._embed)
            except Exception:
                self._collection = self._client.create_collection(self.collection_name, embedding_function=self._embed)

    def upsert(self, ids: list[str], documents: list[str], metadatas: list[dict[str, Any]] | None = None) -> None:
        self._ensure()
        metadatas = metadatas or [{} for _ in ids]
        self._collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

    def delete(self, ids: list[str]) -> None:
        self._ensure()
        self._collection.delete(ids=ids)

    def reset(self) -> None:
        self._ensure()
        # Delete and recreate
        self._client.delete_collection(self.collection_name)
        self._collection = None
        self._ensure()

    def query(self, query_text: str, top_k: int = 6, where: dict[str, Any] | None = None) -> list[RetrievedDoc]:
        self._ensure()
        t0 = time.time()
        res = self._collection.query(
            query_texts=[query_text],
            n_results=max(1, int(top_k)),
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        docs = []
        ids = (res.get("ids") or [[]])[0]
        documents = (res.get("documents") or [[]])[0]
        metadatas = (res.get("metadatas") or [[]])[0]
        distances = (res.get("distances") or [[]])[0]
        for i, doc_id in enumerate(ids):
            docs.append(
                RetrievedDoc(
                    doc_id=str(doc_id),
                    text=str(documents[i] if i < len(documents) else ""),
                    metadata=dict(metadatas[i] if i < len(metadatas) else {}),
                    distance=float(distances[i]) if i < len(distances) and distances[i] is not None else None,
                )
            )
        # Store latency for debug
        for d in docs:
            d.metadata.setdefault("rag_latency_ms", round((time.time() - t0) * 1000, 2))
        return docs
