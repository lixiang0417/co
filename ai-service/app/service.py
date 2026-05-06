from __future__ import annotations

import math
import json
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


def _strip_quote_data_tags(text: str) -> str:
    value = str(text or "")
    while "<quote_data>" in value and "</quote_data>" in value:
        start = value.find("<quote_data>")
        end = value.find("</quote_data>", start)
        if end < 0:
            break
        value = value[:start].rstrip() + value[end + len("</quote_data>"):].lstrip()
    return value.strip()


def _text_has(text: str, keywords: list[str]) -> bool:
    value = str(text or "").lower()
    return any(str(keyword).lower() in value for keyword in keywords)


def _install_tip_for_product(product: dict[str, Any], sku: dict[str, Any]) -> str:
    text = " ".join(
        [
            str(product.get("name") or ""),
            str(product.get("model") or ""),
            str(sku.get("sku_code") or ""),
        ]
    )
    if _text_has(text, ["开关", "墙壁开关", "switch"]):
        return "安装前需确认零火线类型、底盒深度和原开关位数量。"
    if _text_has(text, ["灯", "照明", "吸顶灯", "筒灯", "灯带", "light", "yeelight"]):
        return "需确认灯具尺寸、回路数量和色温亮度是否匹配使用空间。"
    if _text_has(text, ["人体", "传感器", "感应", "sensor"]):
        return "建议提前确认安装高度和感应范围，避免被门帘或柜体遮挡。"
    if _text_has(text, ["网关", "gateway", "hub"]):
        return "网关需放在网络稳定位置，并确认 Zigbee、蓝牙或 Matter 协议兼容。"
    if _text_has(text, ["窗帘", "电机", "curtain"]):
        return "需确认窗帘轨道类型、供电位置和左右开合方式。"
    if _text_has(text, ["摄像", "camera", "门锁", "lock", "安防"]):
        return "需确认安装点位、供电方式和家庭隐私区域设置。"
    return "建议由商家结合户型、点位和网络环境进行最终确认。"


def _quote_data_tag(
    items: list[SuggestedItem] | list[dict[str, Any]] | None,
    catalog: list[dict[str, Any]],
) -> str:
    if not items:
        return ""

    catalog_lookup: dict[int, dict[str, Any]] = {}
    for product in catalog or []:
        for sku in product.get("skus") or []:
            sku_id = sku.get("sku_id")
            if sku_id:
                catalog_lookup[int(sku_id)] = {"product": product, "sku": sku}

    quote_items: list[dict[str, Any]] = []
    for item in items:
        if isinstance(item, SuggestedItem):
            sku_id = int(item.sku_id)
            quantity = max(int(item.quantity or 1), 1)
            reason = str(item.reason or "")
        elif isinstance(item, dict) and item.get("sku_id"):
            sku_id = int(item["sku_id"])
            quantity = max(int(item.get("quantity") or 1), 1)
            reason = str(item.get("reason") or "")
        elif isinstance(item, dict) and item.get("id"):
            sku_id = int(item["id"])
            quantity = max(int(item.get("quantity") or 1), 1)
            reason = str(item.get("reason") or "")
        else:
            continue

        catalog_entry = catalog_lookup.get(sku_id)
        product = catalog_entry["product"] if catalog_entry else {}
        sku = catalog_entry["sku"] if catalog_entry else {}
        price = float(sku.get("price") or 0)
        quote_items.append(
            {
                "id": str(sku_id),
                "sku_id": sku_id,
                "name": product.get("name") or f"SKU {sku_id}",
                "sku_code": sku.get("sku_code") or "",
                "image_url": product.get("image_url") or "",
                "price": price,
                "quantity": quantity,
                "line_amount": round(price * quantity, 2),
                "install_tip": _install_tip_for_product(product, sku),
                "reason": reason,
            }
        )

    if not quote_items:
        return ""

    return f"<quote_data>{json.dumps(quote_items, ensure_ascii=False, separators=(',', ':'))}</quote_data>"


def _with_quote_data_tag(
    reply: str,
    items: list[SuggestedItem] | list[dict[str, Any]] | None,
    catalog: list[dict[str, Any]],
) -> str:
    clean_reply = _strip_quote_data_tags(reply)
    tag = _quote_data_tag(items, catalog)
    return f"{clean_reply}\n{tag}" if tag else clean_reply


def _merge_suggested_items(
    primary_items: list[SuggestedItem],
    fallback_items: list[SuggestedItem],
    *,
    max_items: int = 4,
) -> list[SuggestedItem]:
    merged: list[SuggestedItem] = []
    used_sku_ids: set[int] = set()

    for item in [*primary_items, *fallback_items]:
        sku_id = int(item.sku_id or 0)
        if not sku_id or sku_id in used_sku_ids:
            continue
        merged.append(item)
        used_sku_ids.add(sku_id)
        if len(merged) >= max_items:
            break

    return merged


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


def _catalog_text(product: dict[str, Any]) -> str:
    return " ".join(
        [
            str(product.get("name") or ""),
            str(product.get("model") or ""),
            str(product.get("description") or ""),
            str(product.get("brand", {}).get("name") or ""),
            str(product.get("category", {}).get("name") or ""),
        ]
    )


def _contains_any(text: str, keywords: list[str]) -> bool:
    normalized = str(text or "").lower()
    return any(str(keyword).lower() in normalized for keyword in keywords)


def _iter_catalog_candidates(
    catalog: list[dict[str, Any]],
    matched_catalog: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    seen: set[int] = set()
    for product in [*(matched_catalog or []), *(catalog or [])]:
        product_id = int(product.get("product_id") or 0)
        if product_id and product_id not in seen:
            merged.append(product)
            seen.add(product_id)
    return merged


def _pick_catalog_product(
    candidates: list[dict[str, Any]],
    include: list[str],
    *,
    exclude: list[str] | None = None,
    used_sku_ids: set[int] | None = None,
    used_categories: set[str] | None = None,
) -> dict[str, Any] | None:
    exclude = exclude or []
    used_sku_ids = used_sku_ids or set()
    used_categories = used_categories or set()

    for product in candidates:
        text = _catalog_text(product)
        category_name = str(product.get("category", {}).get("name") or "")
        first_sku = (product.get("skus") or [{}])[0]
        sku_id = int(first_sku.get("sku_id") or 0)
        if not sku_id or sku_id in used_sku_ids:
            continue
        if used_categories and category_name in used_categories:
            continue
        if include and not _contains_any(text, include):
            continue
        if exclude and _contains_any(text, exclude):
            continue
        return product

    if used_categories:
        return _pick_catalog_product(
            candidates,
            include,
            exclude=exclude,
            used_sku_ids=used_sku_ids,
            used_categories=set(),
        )

    return None


def _quantity_for_product(product: dict[str, Any], query_text: str) -> int:
    text = _catalog_text(product)
    if _contains_any(text, ["开关"]):
        return 2 if _contains_any(query_text, ["客厅", "卧室", "全屋", "两房", "三房"]) else 1
    if _contains_any(text, ["人体", "传感器", "感应"]):
        return 1 if _contains_any(query_text, ["走廊", "玄关", "卫生间"]) else 2
    if _contains_any(text, ["灯", "照明", "吸顶灯"]):
        return 1
    if _contains_any(text, ["窗帘", "电机"]):
        return 2 if _contains_any(query_text, ["双开", "两侧", "客厅"]) else 1
    return 1


def _build_scenario_items(
    query_text: str,
    catalog: list[dict[str, Any]],
    matched_catalog: list[dict[str, Any]],
    *,
    max_items: int = 4,
) -> tuple[list[SuggestedItem], list[ReferenceItem]]:
    candidates = _iter_catalog_candidates(catalog, matched_catalog)
    used_sku_ids: set[int] = set()
    used_categories: set[str] = set()
    items: list[SuggestedItem] = []
    refs: list[ReferenceItem] = []

    scenario_rules: list[tuple[list[str], list[str], list[str]]] = []
    if _contains_any(query_text, ["灯", "照明", "吸顶灯", "灯光", "客厅", "卧室", "走廊"]):
        scenario_rules.extend(
            [
                (["吸顶灯", "灯", "照明"], ["摄像机"], ["灯具/照明"]),
                (["开关", "智能开关"], ["摄像机"], ["开关控制"]),
                (["人体", "感应", "传感器"], ["门窗", "温湿度"], ["人体感应"]),
            ]
        )
    if _contains_any(query_text, ["全屋", "联动", "zigbee", "网关", "米家", "matter"]):
        scenario_rules.append((["网关"], ["摄像机"], ["联动网关"]))
    if _contains_any(query_text, ["窗帘", "电机", "遮阳"]):
        scenario_rules.append((["窗帘", "电机"], ["摄像机"], ["窗帘控制"]))
    if _contains_any(query_text, ["安防", "摄像", "看家", "门窗"]):
        scenario_rules.extend(
            [
                (["摄像机", "摄像头"], [], ["安防看护"]),
                (["门窗", "传感器"], ["人体"], ["门窗状态"]),
            ]
        )
    if _contains_any(query_text, ["场景", "面板", "一键"]):
        scenario_rules.append((["场景面板", "面板"], [], ["场景控制"]))

    if not scenario_rules:
        scenario_rules = [
            (["网关"], [], ["联动网关"]),
            (["开关"], [], ["开关控制"]),
            (["灯", "照明", "吸顶灯"], [], ["灯光照明"]),
            (["人体", "感应", "传感器"], ["门窗", "温湿度"], ["自动感应"]),
        ]

    for include, exclude, labels in scenario_rules:
        if len(items) >= max_items:
            break
        product = _pick_catalog_product(
            candidates,
            include,
            exclude=exclude,
            used_sku_ids=used_sku_ids,
            used_categories=used_categories,
        )
        if not product:
            continue
        first_sku = (product.get("skus") or [{}])[0]
        sku_id = int(first_sku.get("sku_id") or 0)
        if not sku_id:
            continue
        quantity = _quantity_for_product(product, query_text)
        label = labels[0] if labels else "基础配置"
        price = float(first_sku.get("price") or 0)
        items.append(
            SuggestedItem(
                sku_id=sku_id,
                quantity=quantity,
                reason=f"{label}：{product.get('name')}",
                price=price,
            )
        )
        refs.append(ReferenceItem(type="product", title=str(product.get("name") or sku_id), id=str(sku_id)))
        used_sku_ids.add(sku_id)
        used_categories.add(str(product.get("category", {}).get("name") or ""))

    if len(items) < min(max_items, 3):
        for product in candidates:
            if len(items) >= max_items:
                break
            first_sku = (product.get("skus") or [{}])[0]
            sku_id = int(first_sku.get("sku_id") or 0)
            category_name = str(product.get("category", {}).get("name") or "")
            if not sku_id or sku_id in used_sku_ids or category_name in used_categories:
                continue
            price = float(first_sku.get("price") or 0)
            items.append(
                SuggestedItem(
                    sku_id=sku_id,
                    quantity=_quantity_for_product(product, query_text),
                    reason=f"补充配置：{product.get('name')}",
                    price=price,
                )
            )
            refs.append(ReferenceItem(type="product", title=str(product.get("name") or sku_id), id=str(sku_id)))
            used_sku_ids.add(sku_id)
            used_categories.add(category_name)

    return items, refs


def _needs_quote_card(query_text: str) -> bool:
    return _contains_any(
        query_text,
        [
            "推荐",
            "方案",
            "清单",
            "报价",
            "预算",
            "多少钱",
            "价格",
            "元",
            "客厅",
            "卧室",
            "全屋",
            "灯",
            "灯光",
            "照明",
            "窗帘",
            "安防",
            "网关",
            "智能家居",
        ],
    )


def _fallback_reply(
    conversation: dict[str, Any],
    faq_docs: list[dict[str, Any]],
    catalog: list[dict[str, Any]],
    *,
    matched_catalog: list[dict[str, Any]] | None = None,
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
    recommended_items, references = _build_scenario_items(
        text,
        catalog,
        matched_catalog or [],
        max_items=4,
    )
    product_lines = []
    for item, ref in zip(recommended_items, references):
        if item.price is not None and item.price > 0:
            product_lines.append(f"{ref.title}，约 ¥{item.price:.0f} 起")
        else:
            product_lines.append(ref.title)

    for doc in faq_docs[:2]:
        references.append(ReferenceItem(type="faq", title=str(doc.get("title") or "")))

    if product_lines:
        reply = f"我先按你的描述整理一版基础清单：{'；'.join(product_lines[:4])}。后续可继续按房间数量、零火线情况和预算细化。"
    else:
        reply = "我先按数据库里可用的智能家居商品为你做基础推荐，再根据预算整理初步报价。"

    if should_handoff:
        if product_lines:
            reply = f"这个需求涉及报价或布线判断。我先整理基础清单：{'；'.join(product_lines[:4])}。建议继续确认空间数量、零火线和安装条件，再由商家审核。"
        else:
            reply = "这个需求涉及报价或布线判断。我先按数据库商品整理基础方案，后续建议确认空间数量、零火线和安装条件，再由商家审核。"

    tag_catalog = _iter_catalog_candidates(catalog, matched_catalog or [])

    return AiReplyResult(
        assistant_reply=_with_quote_data_tag(reply, recommended_items[:4], tag_catalog),
        summary=conversation.get("summary") or "用户咨询智能家居基础方案",
        intent="handoff" if should_handoff else "recommend",
        confidence=0.55 if recommended_items else 0.45,
        should_handoff=should_handoff,
        handoff_reason="涉及最终报价或安装条件判断" if should_handoff else "",
        recommended_items=recommended_items[:4],
        references=references,
        model="fallback-rule",
        provider="fallback" if not llm_attempted else "ark+fallback",
        retrieved_context={"faq_docs": faq_docs, "catalog": matched_catalog or catalog},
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
        return _fallback_reply(
            conversation,
            matched_faq,
            catalog,
            matched_catalog=matched_catalog,
            reason="ARK_API_KEY 未配置",
        )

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
            catalog,
            matched_catalog=matched_catalog,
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
            catalog,
            matched_catalog=matched_catalog,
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

    tag_catalog = _iter_catalog_candidates(catalog, matched_catalog or [])
    references = _normalize_references(parsed.get("references") or [])
    if _needs_quote_card(question_text):
        scenario_items, scenario_references = _build_scenario_items(
            question_text,
            catalog,
            matched_catalog,
            max_items=4,
        )
        items = _merge_suggested_items(items, scenario_items, max_items=4)
        existing_reference_ids = {
            str(ref.id) for ref in references if ref.id is not None
        }
        for ref in scenario_references:
            if ref.id is not None and str(ref.id) in existing_reference_ids:
                continue
            references.append(ref)
            if ref.id is not None:
                existing_reference_ids.add(str(ref.id))

    result = AiReplyResult(
        assistant_reply=_with_quote_data_tag(str(parsed.get("assistant_reply") or ""), items, tag_catalog),
        summary=str(parsed.get("summary") or conversation.get("summary") or ""),
        intent=str(parsed.get("intent") or "recommend"),
        confidence=_safe_confidence(parsed.get("confidence"), 0.65),
        should_handoff=bool(parsed.get("should_handoff")),
        handoff_reason=str(parsed.get("handoff_reason") or ""),
        recommended_items=items,
        references=references,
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
            catalog,
            matched_catalog=matched_catalog,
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
    query_text: str = "",
    reason: str = "",
    raw_text: str = "",
    llm_attempted: bool = False,
    llm_request_id: str = "",
    debug: dict[str, Any] | None = None,
) -> QuoteSuggestionResult:
    items, references = _build_scenario_items(query_text, catalog, matched_catalog, max_items=4)

    return QuoteSuggestionResult(
        summary="基于当前需求生成的场景化报价建议",
        remark="先按基础方案估算，实际以现场布线、安装条件和辅材费用为准。",
        explanation="当前使用规则兜底生成清单，优先组合控制设备、执行设备、感知设备和必要网关，适合作为人工报价前的初稿。",
        confidence=0.52 if items else 0.4,
        items=items,
        references=references,
        provider="fallback" if not llm_attempted else "ark+fallback",
        model="fallback-rule",
        retrieved_context={"catalog": matched_catalog or catalog[:10]},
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
        return _fallback_quote(
            effective_merchant_id,
            catalog,
            matched_catalog,
            budget,
            query_text=query_text,
            reason="ARK_API_KEY 未配置",
        )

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
            query_text=query_text,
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
            query_text=query_text,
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
            query_text=query_text,
            reason="模型返回 JSON 中 items 为空",
            raw_text=str(raw_text),
            llm_attempted=True,
            llm_request_id=str(response.get("request_id") or ""),
            debug={"raw_message": response.get("raw_message", {})},
        )
    return result
