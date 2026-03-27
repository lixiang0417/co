from __future__ import annotations

import json
import re
from typing import Any


def _to_text(value: Any) -> str:
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: list[str] = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get('text') or item.get('content') or item.get('value')
                if text:
                    parts.append(str(text))
        return ''.join(parts)
    if isinstance(value, dict):
        text = value.get('text') or value.get('content') or value.get('value')
        if text:
            return str(text)
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def strip_code_fence(text: Any) -> str:
    value = _to_text(text).strip()
    if value.startswith('```'):
        value = re.sub(r'^```[a-zA-Z0-9_-]*\n?', '', value)
        value = re.sub(r'\n?```$', '', value)
    return value.strip()


def extract_first_json_object(text: Any) -> dict[str, Any] | list[Any] | None:
    cleaned = strip_code_fence(text)
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    match = re.search(r'(\{.*\}|\[.*\])', cleaned, re.S)
    if not match:
        return None
    candidate = match.group(1)
    try:
        return json.loads(candidate)
    except Exception:
        return None


def to_pretty_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)
