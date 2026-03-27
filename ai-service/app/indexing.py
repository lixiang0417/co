from __future__ import annotations

import json
from typing import Any

from .config import get_settings
from .knowledge import load_merchant_docs
from .rag_store import RAGStore
from .repository import get_catalog_snapshot


def _product_to_doc(product: dict[str, Any]) -> tuple[str, str, dict[str, Any]]:
    pid = int(product.get("product_id") or 0)
    name = str(product.get("name") or "")
    model = str(product.get("model") or "")
    brand = str((product.get("brand") or {}).get("name") or "")
    category = str((product.get("category") or {}).get("name") or "")
    desc = str(product.get("description") or "")

    sku_lines = []
    for sku in product.get("skus") or []:
        spec = sku.get("spec") or {}
        if isinstance(spec, (dict, list)):
            spec_text = json.dumps(spec, ensure_ascii=False)
        else:
            spec_text = str(spec)
        sku_lines.append(
            f"SKU {sku.get('sku_id')} {sku.get('sku_code')} 价格¥{sku.get('price')} 库存{sku.get('stock')} 规格{spec_text}"
        )

    text = "\n".join(
        [
            f"产品：{name}",
            f"型号：{model}",
            f"品牌：{brand}",
            f"品类：{category}",
            f"描述：{desc}",
            "SKU信息：",
            *sku_lines,
        ]
    )

    meta = {
        "type": "product",
        "product_id": pid,
        "brand": brand,
        "category": category,
    }
    return f"prod:{pid}", text, meta


def _faq_to_doc(doc: dict[str, Any], idx: int) -> tuple[str, str, dict[str, Any]]:
    title = str(doc.get("title") or f"FAQ-{idx}")
    content = str(doc.get("content") or "")
    tags = doc.get("tags") or []
    text = "\n".join([
        f"FAQ标题：{title}",
        f"内容：{content}",
        f"标签：{', '.join([str(t) for t in tags])}",
    ])
    meta = {"type": "faq", "title": title}
    return f"faq:{idx}:{abs(hash(title))%10_000_000}", text, meta


def get_store() -> RAGStore:
    s = get_settings()
    return RAGStore(persist_dir=s.rag_persist_dir, collection_name=s.rag_collection)


def reindex_merchant(merchant_id: int, reset: bool = False) -> dict[str, Any]:
    s = get_settings()
    store = get_store()
    if not s.rag_enabled or not store.enabled():
        return {"ok": False, "reason": "RAG未启用或chromadb未安装"}

    if reset:
        store.reset()

    # Products
    catalog = get_catalog_snapshot(merchant_id, limit=500)
    ids: list[str] = []
    docs: list[str] = []
    metas: list[dict[str, Any]] = []

    for product in catalog:
        doc_id, text, meta = _product_to_doc(product)
        meta["merchant_id"] = merchant_id
        ids.append(doc_id)
        docs.append(text)
        metas.append(meta)

    # FAQs
    faq_docs = load_merchant_docs(merchant_id)
    for i, doc in enumerate(faq_docs[:300]):
        doc_id, text, meta = _faq_to_doc(doc, i)
        meta["merchant_id"] = merchant_id
        ids.append(doc_id)
        docs.append(text)
        metas.append(meta)

    store.upsert(ids=ids, documents=docs, metadatas=metas)

    return {
        "ok": True,
        "merchant_id": merchant_id,
        "indexed": len(ids),
        "products": len(catalog),
        "faqs": min(len(faq_docs), 300),
        "persist_dir": s.rag_persist_dir,
        "collection": s.rag_collection,
    }


def rag_query(merchant_id: int, query: str, top_k: int) -> list[dict[str, Any]]:
    s = get_settings()
    store = get_store()
    if not s.rag_enabled or not store.enabled():
        return []
    docs = store.query(query, top_k=top_k, where={"merchant_id": merchant_id})
    out: list[dict[str, Any]] = []
    for d in docs:
        out.append(
            {
                "id": d.doc_id,
                "text": d.text,
                "metadata": d.metadata,
                "distance": d.distance,
            }
        )
    return out
