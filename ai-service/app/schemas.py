from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ReplyRequest(BaseModel):
    conversation_id: int = Field(..., ge=1)
    top_k: int | None = Field(default=None, ge=1, le=20)


class QuoteSuggestionRequest(BaseModel):
    merchant_id: int = Field(..., ge=1)
    conversation_id: int | None = Field(default=None, ge=1)
    ticket_id: int | None = Field(default=None, ge=1)
    user_id: int | None = Field(default=None, ge=1)
    budget: float | None = Field(default=None, ge=0)
    top_k: int | None = Field(default=None, ge=1, le=20)


class SuggestedItem(BaseModel):
    sku_id: int
    quantity: int = 1
    reason: str = ''
    price: float | None = None


class ReferenceItem(BaseModel):
    type: str = "reference"
    title: str = ""
    id: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)


class AiReplyResult(BaseModel):
    assistant_reply: str
    summary: str = ''
    intent: str = 'recommend'
    confidence: float = 0.5
    should_handoff: bool = False
    handoff_reason: str = ''
    recommended_items: list[SuggestedItem] = Field(default_factory=list)
    references: list[ReferenceItem] = Field(default_factory=list)
    provider: str = 'ark'
    model: str = 'Doubao-1.5-vision'
    usage: dict[str, Any] = Field(default_factory=dict)
    latency_ms: float | None = None
    retrieved_context: dict[str, Any] = Field(default_factory=dict)
    raw_text: str = ''
    llm_attempted: bool = False
    llm_request_id: str = ''
    fallback_reason: str = ''
    debug: dict[str, Any] = Field(default_factory=dict)


class QuoteSuggestionResult(BaseModel):
    summary: str
    remark: str
    explanation: str
    confidence: float = 0.5
    items: list[SuggestedItem] = Field(default_factory=list)
    references: list[ReferenceItem] = Field(default_factory=list)
    provider: str = 'ark'
    model: str = 'Doubao-1.5-vision'
    usage: dict[str, Any] = Field(default_factory=dict)
    latency_ms: float | None = None
    retrieved_context: dict[str, Any] = Field(default_factory=dict)
    raw_text: str = ''
    llm_attempted: bool = False
    llm_request_id: str = ''
    fallback_reason: str = ''
    debug: dict[str, Any] = Field(default_factory=dict)
