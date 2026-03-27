from __future__ import annotations

import re
from typing import Any

DOMAIN_TERMS = [
    "客厅",
    "卧室",
    "走廊",
    "玄关",
    "卫生间",
    "主灯",
    "灯",
    "开关",
    "智能开关",
    "传感器",
    "人体感应",
    "照度",
    "窗帘",
    "电机",
    "零火",
    "零火线",
    "单火",
    "双火",
    "布线",
    "安装",
    "预算",
    "报价",
    "方案",
    "联动",
    "zigbee",
    "蓝牙",
    "米家",
    "aqara",
    "yeelight",
]
STOPWORDS = {"我", "想", "要", "做", "的", "和", "了", "吗", "呢", "请问", "一下", "可以", "这个", "那个", "多少", "左右", "方案", "报价"}


def normalize_text(text: str | None) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip()).lower()


def extract_keywords(text: str) -> list[str]:
    normalized = normalize_text(text)
    found = []
    for term in DOMAIN_TERMS:
        if normalize_text(term) in normalized and term not in found:
            found.append(term)

    latin_parts = re.findall(r"[a-zA-Z0-9_-]{2,}", normalized)
    for item in latin_parts:
        if item not in found:
            found.append(item)

    chinese_parts = re.findall(r"[\u4e00-\u9fff]{2,8}", normalized)
    for item in chinese_parts:
        if item in STOPWORDS:
            continue
        if item not in found:
            found.append(item)

    return found[:20]


def score_text(text: str, keywords: list[str]) -> int:
    normalized = normalize_text(text)
    if not normalized:
        return 0
    score = 0
    for keyword in keywords:
        keyword_norm = normalize_text(keyword)
        if keyword_norm and keyword_norm in normalized:
            score += 3 if len(keyword_norm) >= 3 else 1
    return score


def rank_faq_docs(query: str, docs: list[dict[str, Any]], top_k: int = 4) -> list[dict[str, Any]]:
    keywords = extract_keywords(query)
    scored = []
    for doc in docs:
        haystack = " ".join(
            [
                str(doc.get("title", "")),
                str(doc.get("content", "")),
                " ".join([str(item) for item in doc.get("tags", [])]),
            ]
        )
        score = score_text(haystack, keywords)
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:top_k]]


def rank_catalog(query: str, catalog: list[dict[str, Any]], top_k: int = 6) -> list[dict[str, Any]]:
    keywords = extract_keywords(query)
    scored: list[tuple[int, dict[str, Any]]] = []
    for product in catalog:
        sku_text = []
        for sku in product.get("skus", []):
            sku_text.append(str(sku.get("sku_code", "")))
            spec = sku.get("spec") or {}
            if isinstance(spec, dict):
                sku_text.extend([f"{k}:{v}" for k, v in spec.items()])
        haystack = " ".join(
            [
                str(product.get("name", "")),
                str(product.get("model", "")),
                str(product.get("description", "")),
                str(product.get("brand", {}).get("name", "")),
                str(product.get("category", {}).get("name", "")),
                " ".join(sku_text),
            ]
        )
        score = score_text(haystack, keywords)
        if score > 0:
            scored.append((score, product))
    scored.sort(key=lambda item: item[0], reverse=True)
    ranked = [item[1] for item in scored[:top_k]]
    if ranked:
        return ranked
    return catalog[:top_k]
