from __future__ import annotations

import json
import time
import uuid
from typing import Any

import requests

from .config import get_settings


class ArkClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._chat_json_mode_supported: bool | None = None

    @property
    def provider_name(self) -> str:
        return self.settings.llm_provider or "ark"

    @property
    def available(self) -> bool:
        return bool(self.settings.ark_api_key)

    def _chat_endpoint_url(self) -> str:
        base = (self.settings.ark_chat_base_url or "").rstrip('/')
        if base.endswith('/chat/completions'):
            return base
        return f"{base}/chat/completions"

    def _image_endpoint_url(self) -> str:
        base = (self.settings.ark_image_base_url or "").rstrip('/')
        if base.endswith('/online/images/generations'):
            return base
        return f"{base}/online/images/generations"

    def _normalize_content(self, content: Any) -> str:
        if content is None:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    if item.get('type') == 'text':
                        parts.append(str(item.get('text') or ''))
                    else:
                        text = item.get('text') or item.get('content') or item.get('value')
                        if text:
                            parts.append(str(text))
            return ''.join(parts)
        if isinstance(content, dict):
            text = content.get('text') or content.get('content') or content.get('value')
            if text:
                return str(text)
            return json.dumps(content, ensure_ascii=False)
        return str(content)

    def _headers(self, request_id: str) -> dict[str, str]:
        return {
            'Authorization': f'Bearer {self.settings.ark_api_key}',
            'Content-Type': 'application/json',
            'X-Request-Id': request_id,
        }

    def _post_with_retries(self, endpoint: str, payload: dict[str, Any], request_id: str, timeout: int | None = None) -> requests.Response:
        last_response: requests.Response | None = None
        for attempt in range(self.settings.ark_max_retries + 1):
            started_at = time.perf_counter()
            response = requests.post(endpoint, json=payload, headers=self._headers(request_id), timeout=timeout or self.settings.http_timeout)
            latency_ms = round((time.perf_counter() - started_at) * 1000, 2)
            setattr(response, '_latency_ms', latency_ms)
            last_response = response
            if self.settings.llm_debug_log:
                print(f"[ARK] endpoint={endpoint} status={response.status_code} attempt={attempt + 1} latency_ms={latency_ms} request_id={request_id}")
            if response.status_code != 429:
                return response
            if attempt >= self.settings.ark_max_retries:
                return response
            time.sleep(min(1.5 * (attempt + 1), 3))
        assert last_response is not None
        return last_response

    def _build_chat_payload(self, *, system_prompt: str, user_prompt: str, use_json_mode: bool, max_tokens: int | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            'model': self.settings.ark_chat_model,
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            'temperature': self.settings.ark_temperature,
            'max_tokens': max_tokens or self.settings.ark_max_tokens,
            'stream': False,
        }
        if use_json_mode:
            payload['response_format'] = {'type': 'json_object'}
        return payload

    def chat_json(self, *, system_prompt: str, user_prompt: str, user_id: str | None = None, max_tokens: int | None = None, timeout: int | None = None) -> dict[str, Any]:
        del user_id
        if not self.available:
            raise RuntimeError('ARK_API_KEY 未配置')

        request_id = str(uuid.uuid4())
        endpoint = self._chat_endpoint_url()
        use_json_mode = self.settings.llm_json_mode if self._chat_json_mode_supported is not False else False
        payload = self._build_chat_payload(system_prompt=system_prompt, user_prompt=user_prompt, use_json_mode=use_json_mode, max_tokens=max_tokens)
        response = self._post_with_retries(endpoint, payload, request_id, timeout=timeout)
        if response.status_code >= 400 and 'response_format' in payload:
            self._chat_json_mode_supported = False
            response = self._post_with_retries(endpoint, self._build_chat_payload(system_prompt=system_prompt, user_prompt=user_prompt, use_json_mode=False, max_tokens=max_tokens), request_id, timeout=timeout)
        elif response.ok and 'response_format' in payload:
            self._chat_json_mode_supported = True

        latency_ms = getattr(response, '_latency_ms', None)
        if not response.ok:
            body_preview = response.text[:800]
            provider_request_id = ''
            try:
                data = response.json()
                if isinstance(data, dict):
                    provider_request_id = str(data.get('request_id') or data.get('id') or data.get('requestId') or '')
            except Exception:
                provider_request_id = ''
            raise RuntimeError(
                f'Ark chat 调用失败: status={response.status_code}, request_id={provider_request_id or request_id}, body={body_preview}'
            )

        data = response.json()
        message = ((data.get('choices') or [{}])[0].get('message') if isinstance(data, dict) else {}) or {}
        normalized_content = self._normalize_content(message.get('content', ''))
        normalized_reasoning = self._normalize_content(message.get('reasoning_content', ''))
        return {
            'content': normalized_content,
            'reasoning_content': normalized_reasoning,
            'usage': data.get('usage', {}),
            'request_id': data.get('request_id') or data.get('id') or data.get('requestId') or request_id,
            'model': data.get('model', self.settings.ark_chat_model),
            'latency_ms': latency_ms,
            'raw_message': message,
            'raw_response': data,
            'provider': self.provider_name,
            'endpoint': endpoint,
        }

    def image_check(self) -> dict[str, Any]:
        if not self.available:
            return {
                'ok': False,
                'provider': self.provider_name,
                'model': self.settings.ark_image_model,
                'llm_attempted': False,
                'llm_request_id': '',
                'usage': {},
                'latency_ms': None,
                'raw_text': '',
                'parsed': None,
                'fallback_reason': 'ARK_API_KEY 未配置',
                'debug': {'endpoint': self._image_endpoint_url()},
            }
        request_id = str(uuid.uuid4())
        endpoint = self._image_endpoint_url()
        payload: dict[str, Any] = {
            'model': self.settings.ark_image_model,
            'prompt': self.settings.seedream_check_prompt,
            'size': '1024x1024',
            'response_format': 'url',
        }
        response = self._post_with_retries(endpoint, payload, request_id)
        latency_ms = getattr(response, '_latency_ms', None)
        if not response.ok:
            return {
                'ok': False,
                'provider': f'{self.provider_name}+failed',
                'model': self.settings.ark_image_model,
                'llm_attempted': True,
                'llm_request_id': request_id,
                'usage': {},
                'latency_ms': latency_ms,
                'raw_text': response.text[:800],
                'parsed': None,
                'fallback_reason': f'Ark image 调用失败: status={response.status_code}, request_id={request_id}, body={response.text[:800]}',
                'debug': {'endpoint': endpoint},
            }
        data = response.json()
        return {
            'ok': True,
            'provider': self.provider_name,
            'model': self.settings.ark_image_model,
            'llm_attempted': True,
            'llm_request_id': request_id,
            'usage': {},
            'latency_ms': latency_ms,
            'raw_text': json.dumps(data, ensure_ascii=False),
            'parsed': data,
            'fallback_reason': '',
            'debug': {'endpoint': endpoint},
        }

    def provider_check(self) -> dict[str, Any]:
        endpoint = self._chat_endpoint_url()
        if not self.available:
            return {
                'ok': False,
                'provider': self.provider_name,
                'model': self.settings.ark_chat_model,
                'llm_attempted': False,
                'llm_request_id': '',
                'usage': {},
                'latency_ms': None,
                'raw_text': '',
                'parsed': None,
                'fallback_reason': 'ARK_API_KEY 未配置',
                'debug': {'endpoint': endpoint},
            }
        try:
            result = self.chat_json(
                system_prompt='你是一个接口连通性检测助手。请仅返回 JSON。',
                user_prompt='请返回 {"ok": true, "source": "ark-chat", "note": "ping"} 这样的 JSON。',
                user_id='provider-check-chat',
            )
            parsed = None
            try:
                parsed = json.loads(result.get('content') or '{}')
            except Exception:
                parsed = None
            return {
                'ok': True,
                'provider': self.provider_name,
                'model': result.get('model', self.settings.ark_chat_model),
                'llm_attempted': True,
                'llm_request_id': str(result.get('request_id') or ''),
                'usage': result.get('usage', {}),
                'latency_ms': result.get('latency_ms'),
                'raw_text': result.get('content', ''),
                'parsed': parsed,
                'fallback_reason': '',
                'debug': {'raw_message': result.get('raw_message', {}), 'endpoint': result.get('endpoint', endpoint)},
            }
        except Exception as exc:
            return {
                'ok': False,
                'provider': f'{self.provider_name}+failed',
                'model': self.settings.ark_chat_model,
                'llm_attempted': True,
                'llm_request_id': '',
                'usage': {},
                'latency_ms': None,
                'raw_text': '',
                'parsed': None,
                'fallback_reason': str(exc),
                'debug': {'endpoint': endpoint},
            }
