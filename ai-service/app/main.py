from __future__ import annotations

import json
import time

from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .config import get_settings
from .llm_client import ArkClient
from .repository import get_conversation, get_ticket
from .schemas import QuoteSuggestionRequest, ReplyRequest
from .service import generate_quote_suggestion, generate_reply
from .indexing import reindex_merchant, rag_query

settings = get_settings()
client = ArkClient()
app = FastAPI(title="Smart Home AI Service", version="1.2.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "service": "smart-home-ai-python-service",
        "env": settings.app_env,
        "provider": settings.llm_provider,
        "chat_model": settings.ark_chat_model,
        "image_model": settings.ark_image_model,
        "has_api_key": bool(settings.ark_api_key),
        "chat_base_url": settings.ark_chat_base_url,
        "image_base_url": settings.ark_image_base_url,
        "chat_endpoint": client._chat_endpoint_url(),
        "image_endpoint": client._image_endpoint_url(),
    }


@app.get("/api/ai/provider-check")
def provider_check() -> dict:
    return client.provider_check()


@app.get("/api/ai/provider-check-image")
def provider_check_image() -> dict:
    return client.image_check()


@app.post("/api/ai/reply")
def ai_reply(payload: ReplyRequest) -> dict:
    conversation = get_conversation(payload.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="conversation_id 不存在")
    result = generate_reply(payload.conversation_id, payload.top_k)
    return result.model_dump()


def _sse_event(event: str, data: dict) -> str:
    body = json.dumps(jsonable_encoder(data), ensure_ascii=True)
    return f"event: {event}\ndata: {body}\n\n"


def _chunk_text(text: str, size: int = 8) -> list[str]:
    clean_text = text or ""
    return [clean_text[index:index + size] for index in range(0, len(clean_text), size)] or [""]


@app.post("/api/ai/reply/stream")
def ai_reply_stream(payload: ReplyRequest) -> StreamingResponse:
    conversation = get_conversation(payload.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="conversation_id 不存在")

    def event_generator():
        try:
            yield _sse_event("thinking", {"conversation_id": payload.conversation_id})
            result = generate_reply(payload.conversation_id, payload.top_k)
            result_data = result.model_dump()
            for chunk in _chunk_text(result.assistant_reply):
                yield _sse_event("delta", {"content": chunk})
                time.sleep(0.02)
            yield _sse_event("final", result_data)
            yield _sse_event("done", {"ok": True})
        except Exception as exc:
            yield _sse_event("error", {"message": str(exc)})
            yield _sse_event("done", {"ok": False})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/ai/quote-suggestion")
def ai_quote_suggestion(payload: QuoteSuggestionRequest) -> dict:
    if not payload.conversation_id and not payload.ticket_id and not payload.user_id:
        raise HTTPException(status_code=400, detail="conversation_id、ticket_id、user_id 至少提供一个")

    if payload.conversation_id:
        conversation = get_conversation(payload.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="conversation_id 不存在")

    if payload.ticket_id:
        ticket = get_ticket(payload.ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="ticket_id 不存在")

    result = generate_quote_suggestion(
        merchant_id=payload.merchant_id,
        conversation_id=payload.conversation_id,
        ticket_id=payload.ticket_id,
        user_id=payload.user_id,
        budget=payload.budget,
        top_k=payload.top_k,
    )
    return result.model_dump()


@app.post("/api/kb/reindex")
def kb_reindex(payload: dict) -> dict:
    """Rebuild vector index for a merchant.

    Body: {"merchant_id": 1, "reset": false}
    """
    merchant_id = int(payload.get("merchant_id") or 0)
    if merchant_id <= 0:
        raise HTTPException(status_code=400, detail="merchant_id 必填")
    reset = bool(payload.get("reset"))
    return reindex_merchant(merchant_id, reset=reset)


@app.get("/api/kb/query")
def kb_query(merchant_id: int, q: str, top_k: int = 6) -> dict:
    if merchant_id <= 0:
        raise HTTPException(status_code=400, detail="merchant_id 必填")
    docs = rag_query(merchant_id, q, top_k=max(1, min(int(top_k), 20)))
    return {"ok": True, "merchant_id": merchant_id, "q": q, "docs": docs}
