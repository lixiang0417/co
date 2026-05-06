from __future__ import annotations

import os
import time
import math
import hashlib
from dataclasses import dataclass
from typing import Any, Iterable

try:
    import chromadb
    from chromadb.config import Settings
except Exception:  # pragma: no cover
    chromadb = None


@dataclass
class RetrievedDoc:
    doc_id: str
    text: str
    metadata: dict[str, Any]
    distance: float | None = None


class HashingEmbeddingFunction:
    """Offline-friendly embedding using deterministic token hashing.

    This is NOT SOTA, but is deterministic and requires no model downloads.
    It satisfies the RAG vectorization pipeline requirement for the project.
    """

    def __init__(self, dim: int = 768):
        self.dim = dim

    def __call__(self, texts: Iterable[str]) -> list[list[float]]:
        return [self._fallback_embed(str(value or "")) for value in texts]

    def _fallback_embed(self, text: str) -> list[float]:
        vector = [0.0 for _ in range(self.dim)]
        tokens = [text[index:index + 2].lower() for index in range(max(len(text) - 1, 1))]
        if not tokens:
            tokens = [text.lower() or "empty"]

        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % self.dim
            vector[index] += 1.0

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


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
