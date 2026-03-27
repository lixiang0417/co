from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def _env(primary: str, fallback: str | None = None, default: str = "") -> str:
    value = os.getenv(primary)
    if value is not None and value != "":
        return value
    if fallback:
        value = os.getenv(fallback)
        if value is not None and value != "":
            return value
    return default


def _normalize_chat_base_url(raw: str) -> str:
    value = (raw or "").strip()
    if not value:
        return "https://ark.cn-beijing.volces.com/api/v3"

    lower = value.lower().rstrip("/")
    if "operator.las.cn-beijing.volces.com/api/v1" in lower:
        return "https://ark.cn-beijing.volces.com/api/v3"
    if lower.endswith("/chat/completions"):
        return value[: -len("/chat/completions")]
    return value.rstrip("/")


def _normalize_image_base_url(raw: str) -> str:
    value = (raw or "").strip()
    if not value:
        return "https://operator.las.cn-beijing.volces.com/api/v1"

    lower = value.lower().rstrip("/")
    if lower.endswith("/online/images/generations"):
        return value[: -len("/online/images/generations")]
    return value.rstrip("/")


@dataclass(frozen=True)
class Settings:
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8001"))
    app_env: str = os.getenv("APP_ENV", "development")

    db_host: str = os.getenv("DB_HOST", "127.0.0.1")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_name: str = os.getenv("DB_NAME", "smart_home_ai")
    db_user: str = os.getenv("DB_USER", "root")
    db_password: str = os.getenv("DB_PASSWORD", "MySQL@123456")

    llm_provider: str = _env("LLM_PROVIDER", default="ark")
    ark_api_key: str = _env("ARK_API_KEY", fallback="BIGMODEL_API_KEY")

    # 官方 Chat API: https://ark.cn-beijing.volces.com/api/v3/chat/completions
    ark_chat_base_url: str = _normalize_chat_base_url(
        _env("ARK_CHAT_BASE_URL", fallback="ARK_BASE_URL", default="https://ark.cn-beijing.volces.com/api/v3")
    )
    # Seedream 图片生成沿用当前工程的图片接口配置。
    ark_image_base_url: str = _normalize_image_base_url(
        _env("ARK_IMAGE_BASE_URL", default="https://operator.las.cn-beijing.volces.com/api/v1")
    )

    # Chat model for current conversation + quote generation flow.
    ark_chat_model: str = _env(
        "ARK_CHAT_MODEL",
        fallback="ARK_MODEL",
        default="doubao-seed-2-0-lite-260215",
    )
    # Seedream is an image generation model and uses a different endpoint.
    ark_image_model: str = _env(
        "ARK_IMAGE_MODEL",
        default="doubao-seedream-5-0-lite-260128",
    )

    ark_temperature: float = float(_env("ARK_TEMPERATURE", fallback="BIGMODEL_TEMPERATURE", default="0.2"))
    ark_max_tokens: int = int(_env("ARK_MAX_TOKENS", fallback="BIGMODEL_MAX_TOKENS", default="768"))
    ark_reply_max_tokens: int = int(_env("ARK_REPLY_MAX_TOKENS", default="384"))
    ark_quote_max_tokens: int = int(_env("ARK_QUOTE_MAX_TOKENS", default="512"))
    ark_provider_check_max_tokens: int = int(_env("ARK_PROVIDER_CHECK_MAX_TOKENS", default="128"))
    ark_max_retries: int = int(_env("ARK_MAX_RETRIES", default="1"))
    llm_json_mode: bool = _env("LLM_JSON_MODE", default="false").lower() in {"1", "true", "yes", "on"}
    llm_debug_log: bool = _env("LLM_DEBUG_LOG", default="true").lower() in {"1", "true", "yes", "on"}
    http_timeout: int = int(os.getenv("HTTP_TIMEOUT", "45"))
    default_top_k: int = int(os.getenv("DEFAULT_TOP_K", "6"))

    # RAG / Vector DB (Chroma)
    rag_enabled: bool = _env("RAG_ENABLED", default="true").lower() in {"1", "true", "yes", "on"}
    rag_persist_dir: str = _env("RAG_PERSIST_DIR", default=str(BASE_DIR / "data" / "chroma"))
    rag_collection: str = _env("RAG_COLLECTION", default="smart_home_ai")
    rag_min_score: float = float(_env("RAG_MIN_SCORE", default="0"))
    seedream_check_prompt: str = _env(
        "SEEDREAM_CHECK_PROMPT",
        default="现代智能客厅，暖光灯带，极简风格，高清产品渲染图",
    )

    @property
    def knowledge_dir(self) -> Path:
        return BASE_DIR / "knowledge"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
