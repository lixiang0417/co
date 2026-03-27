from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import get_settings

DEFAULT_FAQ_DOCS = [
    {
        "id": "faq-zero-fire",
        "title": "零火线与单火开关说明",
        "content": "如果用户不确定开关盒是否有零线，优先推荐支持单火方案的智能开关；但最终是否需要改线、是否能稳定驱动灯具，仍要以现场布线和灯具兼容性为准。用户一旦追问最终报价、施工复杂度或户型级方案，建议转人工设计师。",
        "tags": ["零火线", "单火", "布线", "安装"],
    },
    {
        "id": "faq-sensor-scene",
        "title": "走廊人体感应联动建议",
        "content": "走廊、玄关、卫生间等区域，优先考虑人体传感器 + 灯具联动方案；夜间可叠加照度条件，减少误触发。若用户关注误报、延时、安装角度，可建议人工上门勘测。",
        "tags": ["人体感应", "走廊", "联动", "照度"],
    },
    {
        "id": "faq-living-room",
        "title": "客厅主灯智能化建议",
        "content": "客厅主灯常见做法是智能吸顶灯搭配智能开关，兼顾 App、语音、场景联动与物理按键使用体验。若用户已有灯具，也可按现有灯具 + 智能开关方案评估。",
        "tags": ["客厅", "主灯", "吸顶灯", "开关"],
    },
    {
        "id": "faq-budget",
        "title": "预算和基础报价说明",
        "content": "预算明确时，应先给用户基础方案和估算金额，再提示施工、轨道、布线、安装费需以现场为准。若用户预算很紧或需求跨多个空间，应让 AI 先给基础组合，再建议人工细化。",
        "tags": ["预算", "报价", "估算", "安装费"],
    },
    {
        "id": "faq-handoff",
        "title": "何时转人工",
        "content": "以下情况建议转人工：用户要求最终报价、户型复杂、需要安装改线评估、不确定零火线、需要多房间全屋场景联动、AI 置信度不足。",
        "tags": ["转人工", "报价", "复杂户型", "零火线"],
    },
]


def load_merchant_docs(merchant_id: int) -> list[dict[str, Any]]:
    settings = get_settings()
    knowledge_dir = settings.knowledge_dir
    knowledge_dir.mkdir(parents=True, exist_ok=True)

    candidate_paths = [
        knowledge_dir / f"merchant_{merchant_id}_faq.json",
        knowledge_dir / f"merchant-{merchant_id}-faq.json",
        knowledge_dir / "default_faq.json",
    ]

    for path in candidate_paths:
        if path.exists():
            try:
                docs = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(docs, list):
                    return docs
            except Exception:
                continue

    return DEFAULT_FAQ_DOCS
