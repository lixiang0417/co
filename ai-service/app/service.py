from __future__ import annotations

import math
from typing import Any

from .config import get_settings
from .knowledge import load_merchant_docs
from .llm_client import ArkClient
from .prompts import (
    build_quote_system_prompt,
    build_quote_user_prompt,
    build_reply_system_prompt,
    build_reply_user_prompt,
)
from .repository import get_catalog_snapshot, get_conversation, get_ticket, get_user
from .retrieval import rank_catalog, rank_faq_docs
from .indexing import rag_query
from .schemas import AiReplyResult, QuoteSuggestionResult, SuggestedItem, ReferenceItem
from .utils import extract_first_json_object


client = ArkClient()




def _normalize_references(values: Any) -> list[ReferenceItem]:
    refs: list[ReferenceItem] = []
    if not isinstance(values, list):
        return refs
    for item in values:
        if isinstance(item, ReferenceItem):
            refs.append(item)
        elif isinstance(item, str):
            # Allow plain string references (e.g., faq ids) and normalize to object.
            refs.append(ReferenceItem(type="reference", title=item, id=item, extra={}))
        elif isinstance(item, dict):
            refs.append(
                ReferenceItem(
                    type=str(item.get("type") or "reference"),
                    title=str(item.get("title") or item.get("name") or item.get("id") or ""),
                    id=(str(item.get("id")) if item.get("id") is not None else None),
                    extra={k: v for k, v in item.items() if k not in {"type", "title", "name", "id"}},
                )
            )
        elif isinstance(item, str):
            refs.append(ReferenceItem(type="reference", title=item, id=item))
    return refs


def _build_quote_from_recommended_items(
    recommendation_items: list[SuggestedItem] | list[dict[str, Any]] | None,
    matched_catalog: list[dict[str, Any]],
    *,
    raw_text: str = "",
    llm_attempted: bool = False,
    llm_request_id: str = "",
    provider: str = "fallback",
    model: str = "fallback-rule",
    usage: dict[str, Any] | None = None,
    latency_ms: float | None = None,
    debug: dict[str, Any] | None = None,
) -> QuoteSuggestionResult | None:
    if not recommendation_items:
        return None

    catalog_lookup: dict[int, dict[str, Any]] = {}
    for product in matched_catalog:
        for sku in product.get("skus") or []:
            sku_id = sku.get("sku_id")
            if sku_id:
                catalog_lookup[int(sku_id)] = {"product": product, "sku": sku}

    items: list[SuggestedItem] = []
    refs: list[ReferenceItem] = []
    for item in recommendation_items:
        if isinstance(item, SuggestedItem):
            sku_id = int(item.sku_id)
            quantity = max(int(item.quantity or 1), 1)
            reason = str(item.reason or "")
        elif isinstance(item, dict) and item.get("sku_id"):
            sku_id = int(item["sku_id"])
            quantity = max(int(item.get("quantity") or 1), 1)
            reason = str(item.get("reason") or "")
        else:
            continue
        catalog_entry = catalog_lookup.get(sku_id)
        price = None
        if catalog_entry:
            price = float(catalog_entry["sku"].get("price") or 0)
            refs.append(ReferenceItem(type="product", title=str(catalog_entry["product"].get("name") or sku_id), id=str(sku_id)))
        items.append(SuggestedItem(sku_id=sku_id, quantity=quantity, reason=reason, price=price))

    if not items:
        return None

    return QuoteSuggestionResult(
        summary="基于对话推荐生成的初步报价草稿",
        remark="AI 已根据当前对话生成初步清单，价格为商品库标价，实际以现场布线与安装条件为准。",
        explanation="此草稿直接基于 AI 对话中的推荐 SKU 生成，便于商家在 Web 端继续审核和调整。",
        confidence=0.72 if llm_attempted else 0.45,
        items=items,
        references=refs,
        provider=provider,
        model=model,
        usage=usage or {},
        latency_ms=latency_ms,
        retrieved_context={"catalog": matched_catalog},
        raw_text=raw_text,
        llm_attempted=llm_attempted,
        llm_request_id=llm_request_id,
        debug=debug or {},
    )

def _limit_top_k(top_k: int | None) -> int:
    settings = get_settings()
    if top_k is None:
        return settings.default_top_k
    return max(1, min(int(top_k), 20))


def _safe_confidence(value: Any, default: float = 0.5) -> float:
    try:
        number = float(value)
    except Exception:
        return default
    if math.isnan(number):
        return default
    return max(0.0, min(number, 1.0))


def _fallback_reply(
    conversation: dict[str, Any],
    faq_docs: list[dict[str, Any]],
    catalog: list[dict[str, Any]],
    *,
    reason: str = "",
    raw_text: str = "",
    llm_attempted: bool = False,
    llm_request_id: str = "",
    debug: dict[str, Any] | None = None,
) -> AiReplyResult:
    messages = conversation.get("messages") or []
    latest_user_message = next((m for m in reversed(messages) if m.get("sender") == "user"), {})
    text = str(latest_user_message.get("content") or "")

    should_handoff = any(
        keyword in text for keyword in ["报价", "预算", "多少钱", "零火", "零火线", "布线", "安装", "全屋", "户型"]
    )
    recommended_items: list[SuggestedItem] = []
    references: list[dict[str, Any]] = []
    product_lines: list[str] = []

    if catalog:
        for product in catalog[:3]:
            references.append({"type": "product", "title": product.get("name")})
            first_sku = (product.get("skus") or [{}])[0]
            if first_sku.get("sku_id"):
                price = float(first_sku.get("price") or 0)
                recommended_items.append(
                    SuggestedItem(
                        sku_id=int(first_sku["sku_id"]),
                        quantity=1,
                        reason=f"可先作为基础候选：{product.get('name')}",
                        price=price,
                    )
                )
                product_lines.append(f"{product.get('name')}（¥{price:.0f}起）")

    for doc in faq_docs[:2]:
        references.append({"type": "faq", "title": doc.get("title")})

    if product_lines:
        reply = f"结合当前商品库，先建议你看 {'、'.join(product_lines[:3])}，我可以按你的空间和预算继续整理成初步报价。"
    else:
        reply = "我先按数据库里可用的智能家居商品为你做基础推荐，再根据预算整理初步报价。"

    if should_handoff:
        reply = "你这个需求涉及报价或布线判断。我先按数据库商品给你整理基础方案，同时建议转人工设计师进一步确认。"

    return AiReplyResult(
        assistant_reply=reply,
        summary=conversation.get("summary") or "用户咨询智能家居基础方案",
        intent="handoff" if should_handoff else "recommend",
        confidence=0.45,
        should_handoff=should_handoff,
        handoff_reason="涉及最终报价或安装条件判断" if should_handoff else "",
        recommended_items=recommended_items[:3],
        references=references,
        model="fallback-rule",
        provider="fallback" if not llm_attempted else "ark+fallback",
        retrieved_context={"faq_docs": faq_docs, "catalog": catalog},
        raw_text=raw_text,
        llm_attempted=llm_attempted,
        llm_request_id=llm_request_id,
        fallback_reason=reason,
        debug=debug or {},
    )


def generate_reply(conversation_id: int, top_k: int | None = None) -> AiReplyResult:
    conversation = get_conversation(conversation_id)
    if not conversation:
        raise ValueError("会话不存在")

    limit = _limit_top_k(top_k)
    faq_docs = load_merchant_docs(int(conversation["merchant_id"]))
    catalog = get_catalog_snapshot(int(conversation["merchant_id"]), limit=200)

    last_messages = conversation.get("messages") or []
    question_text = "\n".join([str(item.get("content") or "") for item in last_messages[-6:]])
    matched_faq = rank_faq_docs(question_text, faq_docs, top_k=min(4, limit))
    matched_catalog = rank_catalog(question_text, catalog, top_k=limit)

    # Vector RAG (Chroma). If the index is not built yet, this may return empty.
    rag_docs = rag_query(int(conversation["merchant_id"]), question_text, top_k=min(limit, 8))

    payload = {
        "conversation": {
            "id": conversation.get("id"),
            "merchant_id": conversation.get("merchant_id"),
            "merchant_name": conversation.get("merchant_name"),
            "status": conversation.get("status"),
            "summary": conversation.get("summary"),
            "customer": conversation.get("customer"),
            "messages": conversation.get("messages")[-12:],
        },
        "retrieved_faq": matched_faq,
        "retrieved_catalog": matched_catalog,
        "retrieved_rag": rag_docs,
    }

    if not client.available:
        return _fallback_reply(conversation, matched_faq, matched_catalog, reason="ARK_API_KEY 未配置")

    try:
        response = client.chat_json(
            system_prompt=build_reply_system_prompt(),
            user_prompt=build_reply_user_prompt(payload),
            user_id=f"conversation_{conversation_id}",
            max_tokens=get_settings().ark_reply_max_tokens,
        )
    except Exception as exc:
        return _fallback_reply(
            conversation,
            matched_faq,
            matched_catalog,
            reason=str(exc),
            llm_attempted=True,
            debug={"stage": "chat_json"},
        )

    raw_text = response.get("content", "")
    parsed = extract_first_json_object(raw_text)
    if not isinstance(parsed, dict):
        return _fallback_reply(
            conversation,
            matched_faq,
            matched_catalog,
            reason="模型返回内容不是有效 JSON",
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            debug={"raw_message": response.get("raw_message", {})},
        )

    items: list[SuggestedItem] = []
    for item in parsed.get("recommended_items") or []:
        if not item or not item.get("sku_id"):
            continue
        items.append(
            SuggestedItem(
                sku_id=int(item["sku_id"]),
                quantity=max(int(item.get("quantity") or 1), 1),
                reason=str(item.get("reason") or ""),
            )
        )

    references = parsed.get("references") or []
    result = AiReplyResult(
        assistant_reply=str(parsed.get("assistant_reply") or ""),
        summary=str(parsed.get("summary") or conversation.get("summary") or ""),
        intent=str(parsed.get("intent") or "recommend"),
        confidence=_safe_confidence(parsed.get("confidence"), 0.65),
        should_handoff=bool(parsed.get("should_handoff")),
        handoff_reason=str(parsed.get("handoff_reason") or ""),
        recommended_items=items,
        references=_normalize_references(references),
        provider="ark",
        model=response.get("model", get_settings().ark_chat_model),
        usage=response.get("usage", {}),
        latency_ms=response.get("latency_ms"),
        retrieved_context={"faq_docs": matched_faq, "catalog": matched_catalog},
        raw_text=str(raw_text),
        llm_attempted=True,
        llm_request_id=str(response.get("request_id") or ""),
        debug={"raw_message": response.get("raw_message", {})},
    )
    if not result.assistant_reply:
        return _fallback_reply(
            conversation,
            matched_faq,
            matched_catalog,
            reason="模型返回 JSON 中 assistant_reply 为空",
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            debug={"raw_message": response.get("raw_message", {})},
        )
    return result


def _fallback_quote(
    merchant_id: int,
    catalog: list[dict[str, Any]],
    matched_catalog: list[dict[str, Any]],
    budget: float | None,
    *,
    reason: str = "",
    raw_text: str = "",
    llm_attempted: bool = False,
    llm_request_id: str = "",
    debug: dict[str, Any] | None = None,
) -> QuoteSuggestionResult:
    candidates = matched_catalog or catalog[:3]
    items: list[SuggestedItem] = []
    references: list[dict[str, Any]] = []
    for product in candidates[:3]:
        first_sku = (product.get("skus") or [{}])[0]
        if not first_sku.get("sku_id"):
            continue
        quantity = 1
        if "开关" in str(product.get("name", "")):
            quantity = 2
        items.append(
            SuggestedItem(
                sku_id=int(first_sku["sku_id"]),
                quantity=quantity,
                reason=f"基础推荐：{product.get('name')}",
                price=float(first_sku.get("price") or 0),
            )
        )
        references.append({"type": "product", "title": product.get("name")})

    return QuoteSuggestionResult(
        summary="基于当前需求生成的基础报价建议",
        remark="先按基础方案估算，实际以现场布线、安装条件和辅材费用为准。",
        explanation="当前使用规则兜底生成了基础组合，适合作为人工报价前的初稿。",
        confidence=0.4,
        items=items,
        references=references,
        provider="fallback" if not llm_attempted else "ark+fallback",
        model="fallback-rule",
        retrieved_context={"catalog": matched_catalog},
        raw_text=raw_text,
        llm_attempted=llm_attempted,
        llm_request_id=llm_request_id,
        fallback_reason=reason,
        debug=debug or {},
    )


def generate_quote_suggestion(
    *,
    merchant_id: int,
    conversation_id: int | None = None,
    ticket_id: int | None = None,
    user_id: int | None = None,
    budget: float | None = None,
    top_k: int | None = None,
) -> QuoteSuggestionResult:
    conversation = get_conversation(conversation_id) if conversation_id else None
    ticket = get_ticket(ticket_id) if ticket_id else None
    user = get_user(user_id) if user_id else None

    effective_merchant_id = merchant_id
    if conversation:
        effective_merchant_id = int(conversation["merchant_id"])
    elif ticket:
        effective_merchant_id = int(ticket["merchant_id"])

    faq_docs = load_merchant_docs(effective_merchant_id)
    catalog = get_catalog_snapshot(effective_merchant_id, limit=200)

    query_parts = []
    if conversation:
        query_parts.append(str(conversation.get("summary") or ""))
        query_parts.extend([str(item.get("content") or "") for item in (conversation.get("messages") or [])[-6:]])
    if ticket:
        query_parts.append(str(ticket.get("reason") or ""))
        query_parts.append(str(ticket.get("payload") or ""))
    if budget is not None:
        query_parts.append(f"预算{budget}")

    query_text = "\n".join([part for part in query_parts if part])
    limit = _limit_top_k(top_k)
    matched_faq = rank_faq_docs(query_text, faq_docs, top_k=min(4, limit))
    matched_catalog = rank_catalog(query_text, catalog, top_k=limit)

    rag_docs = rag_query(effective_merchant_id, query_text, top_k=min(limit, 8))

    payload = {
        "merchant_id": effective_merchant_id,
        "conversation": conversation,
        "ticket": ticket,
        "customer": user or (conversation.get("customer") if conversation else None),
        "budget": budget,
        "retrieved_faq": matched_faq,
        "retrieved_catalog": matched_catalog,
        "retrieved_rag": rag_docs,
    }

    if conversation:
        for message in reversed(conversation.get("messages") or []):
            meta = message.get("meta") if isinstance(message.get("meta"), dict) else {}
            recommended = meta.get("recommended_items") if isinstance(meta, dict) else None
            heuristic = _build_quote_from_recommended_items(
                recommended,
                matched_catalog,
                debug={"stage": "conversation_meta_recommended_items"},
            )
            if heuristic:
                return heuristic

    if not client.available:
        return _fallback_quote(effective_merchant_id, catalog, matched_catalog, budget, reason="ARK_API_KEY 未配置")

    try:
        response = client.chat_json(
            system_prompt=build_quote_system_prompt(),
            user_prompt=build_quote_user_prompt(payload),
            user_id=(f"conversation_{conversation_id}" if conversation_id else f"merchant_{effective_merchant_id}"),
            max_tokens=get_settings().ark_quote_max_tokens,
        )
    except Exception as exc:
        return _fallback_quote(
            effective_merchant_id,
            catalog,
            matched_catalog,
            budget,
            reason=str(exc),
            llm_attempted=True,
            debug={"stage": "chat_json"},
        )

    raw_text = response.get("content", "")
    parsed = extract_first_json_object(raw_text)
    if not isinstance(parsed, dict):
        return _fallback_quote(
            effective_merchant_id,
            catalog,
            matched_catalog,
            budget,
            reason="模型返回内容不是有效 JSON",
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            debug={"raw_message": response.get("raw_message", {})},
        )

    items: list[SuggestedItem] = []
    for item in parsed.get("items") or []:
        if not item or not item.get("sku_id"):
            continue
        items.append(
            SuggestedItem(
                sku_id=int(item["sku_id"]),
                quantity=max(int(item.get("quantity") or 1), 1),
                reason=str(item.get("reason") or ""),
            )
        )

    references = parsed.get("references") or []
    result = QuoteSuggestionResult(
        summary=str(parsed.get("summary") or "AI 基于会话生成了初步报价建议"),
        remark=str(parsed.get("remark") or "先按基础方案估算，实际以现场布线与安装条件为准。"),
        explanation=str(parsed.get("explanation") or ""),
        confidence=_safe_confidence(parsed.get("confidence"), 0.65),
        items=items,
        references=_normalize_references(references),
        provider="ark",
        model=response.get("model", get_settings().ark_chat_model),
        usage=response.get("usage", {}),
        latency_ms=response.get("latency_ms"),
        retrieved_context={"faq_docs": matched_faq, "catalog": matched_catalog},
        raw_text=str(raw_text),
        llm_attempted=True,
        llm_request_id=str(response.get("request_id") or ""),
        debug={"raw_message": response.get("raw_message", {})},
    )
    if not result.items:
        heuristic = _build_quote_from_recommended_items(
            parsed.get("recommended_items") or [],
            matched_catalog,
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            provider="ark",
            model=response.get("model", get_settings().ark_chat_model),
            usage=response.get("usage", {}),
            latency_ms=response.get("latency_ms"),
            debug={"raw_message": response.get("raw_message", {}), "stage": "recommended_items_fallback"},
        )
        if heuristic:
            return heuristic
        return _fallback_quote(
            effective_merchant_id,
            catalog,
            matched_catalog,
            budget,
            reason="模型返回 JSON 中 items 为空",
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            debug={"raw_message": response.get("raw_message", {})},
        )
    return result
