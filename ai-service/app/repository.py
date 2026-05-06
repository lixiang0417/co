from __future__ import annotations

from collections import defaultdict
from typing import Any

from .db import fetch_all, fetch_one


def get_conversation(conversation_id: int) -> dict[str, Any] | None:
    conversation = fetch_one(
        """
        SELECT c.id, c.merchant_id, c.user_id, c.status, c.summary, c.created_at, c.updated_at,
               u.nickname AS customer_nickname, u.phone AS customer_phone, u.wechat_openid, u.avatar_url,
               m.name AS merchant_name
        FROM conversations c
        JOIN users u ON u.id = c.user_id
        JOIN merchants m ON m.id = c.merchant_id
        WHERE c.id = %s
        """,
        (conversation_id,),
    )
    if not conversation:
        return None

    messages = fetch_all(
        """
        SELECT id, conversation_id, sender, content, meta, created_at
        FROM messages
        WHERE conversation_id = %s
        ORDER BY id ASC
        """,
        (conversation_id,),
    )

    addresses = fetch_all(
        """
        SELECT id, province, city, district, detail, is_default, created_at
        FROM user_addresses
        WHERE user_id = %s
        ORDER BY is_default DESC, id ASC
        """,
        (conversation["user_id"],),
    )

    conversation["customer"] = {
        "id": conversation["user_id"],
        "nickname": conversation.get("customer_nickname"),
        "phone": conversation.get("customer_phone"),
        "wechat_openid": conversation.get("wechat_openid"),
        "avatar_url": conversation.get("avatar_url"),
        "addresses": addresses,
    }
    conversation["messages"] = messages
    return conversation


def get_ticket(ticket_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT id, conversation_id, merchant_id, assigned_to, status, reason, payload, created_at, updated_at
        FROM tickets
        WHERE id = %s
        """,
        (ticket_id,),
    )


def get_user(user_id: int) -> dict[str, Any] | None:
    user = fetch_one(
        """
        SELECT id, merchant_id, role, nickname, phone, wechat_openid, avatar_url, status, created_at, updated_at
        FROM users
        WHERE id = %s
        """,
        (user_id,),
    )
    if not user:
        return None
    user["addresses"] = fetch_all(
        """
        SELECT id, province, city, district, detail, is_default, created_at
        FROM user_addresses
        WHERE user_id = %s
        ORDER BY is_default DESC, id ASC
        """,
        (user_id,),
    )
    return user


def get_catalog_snapshot(merchant_id: int, limit: int = 200) -> list[dict[str, Any]]:
    rows = fetch_all(
        f"""
        SELECT p.id AS product_id,
               p.name AS product_name,
               p.model,
               p.description,
               (
                   SELECT pi.url
                   FROM product_images pi
                   WHERE pi.product_id = p.id
                   ORDER BY pi.sort_no ASC, pi.id ASC
                   LIMIT 1
               ) AS image_url,
               p.status AS product_status,
               b.id AS brand_id,
               b.name AS brand_name,
               c.id AS category_id,
               c.name AS category_name,
               s.id AS sku_id,
               s.sku_code,
               s.spec,
               s.price,
               s.stock,
               s.status AS sku_status
        FROM products p
        JOIN brands b ON b.id = p.brand_id
        JOIN categories c ON c.id = p.category_id
        JOIN skus s ON s.product_id = p.id
        WHERE p.merchant_id = %s AND p.status = 1 AND s.status = 1
        ORDER BY p.id DESC, s.price ASC, s.id ASC
        LIMIT {int(limit)}
        """,
        (merchant_id,),
    )

    grouped: dict[int, dict[str, Any]] = {}
    for row in rows:
        product_id = int(row["product_id"])
        if product_id not in grouped:
            grouped[product_id] = {
                "product_id": product_id,
                "name": row["product_name"],
                "model": row.get("model"),
                "description": row.get("description"),
                "image_url": row.get("image_url"),
                "brand": {"id": row["brand_id"], "name": row["brand_name"]},
                "category": {"id": row["category_id"], "name": row["category_name"]},
                "skus": [],
            }
        grouped[product_id]["skus"].append(
            {
                "sku_id": row["sku_id"],
                "sku_code": row["sku_code"],
                "spec": row.get("spec") or {},
                "price": row.get("price"),
                "stock": row.get("stock"),
            }
        )
    return list(grouped.values())


def get_skus_by_ids(merchant_id: int, sku_ids: list[int]) -> list[dict[str, Any]]:
    if not sku_ids:
        return []
    placeholders = ",".join(["%s"] * len(sku_ids))
    params: list[Any] = [merchant_id, *sku_ids]
    rows = fetch_all(
        f"""
        SELECT s.id AS sku_id,
               s.sku_code,
               s.spec,
               s.price,
               s.stock,
               p.id AS product_id,
               p.name AS product_name,
               p.model,
               p.description,
               (
                   SELECT pi.url
                   FROM product_images pi
                   WHERE pi.product_id = p.id
                   ORDER BY pi.sort_no ASC, pi.id ASC
                   LIMIT 1
               ) AS image_url,
               b.name AS brand_name,
               c.name AS category_name
        FROM skus s
        JOIN products p ON p.id = s.product_id
        JOIN brands b ON b.id = p.brand_id
        JOIN categories c ON c.id = p.category_id
        WHERE p.merchant_id = %s AND s.id IN ({placeholders})
        ORDER BY FIELD(s.id, {placeholders})
        """,
        tuple(params + sku_ids),
    )
    result: list[dict[str, Any]] = []
    for row in rows:
        result.append(
            {
                "sku_id": row["sku_id"],
                "sku_code": row["sku_code"],
                "spec": row.get("spec") or {},
                "price": row.get("price"),
                "stock": row.get("stock"),
                "product": {
                    "product_id": row["product_id"],
                    "name": row["product_name"],
                    "model": row.get("model"),
                    "description": row.get("description"),
                    "image_url": row.get("image_url"),
                    "brand_name": row.get("brand_name"),
                    "category_name": row.get("category_name"),
                },
            }
        )
    return result
