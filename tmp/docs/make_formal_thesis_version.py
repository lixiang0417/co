from pathlib import Path
import re

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


BASE = Path(__file__).resolve().parents[2]
SRC = next(
    p
    for p in (BASE / "output/doc").glob("*.docx")
    if not p.name.startswith("~$")
    and "\u6280\u672f\u80cc\u666f\u4e0e\u7279\u8272\u6d41\u7a0b\u5f3a\u5316\u7248" in p.name
)
OUT = BASE / "output/doc/\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u6b63\u5f0f\u7248.docx"


doc = Document(SRC)


def p_text(paragraph):
    return "".join(run.text for run in paragraph.runs).strip()


def set_run_font(run, east="宋体", latin="Times New Roman", size=12, bold=False, superscript=None):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    if superscript is not None:
        run.font.superscript = superscript
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)


def clear_keep_ppr(paragraph):
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def write_paragraph(paragraph, text, cites=None, size=12):
    clear_keep_ppr(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=size)
    if cites:
        cite = paragraph.add_run("".join(f"[{num}]" for num in cites))
        set_run_font(cite, size=size, superscript=True)


def find_by_contains(snippet):
    for paragraph in doc.paragraphs:
        if snippet in p_text(paragraph):
            return paragraph
    raise ValueError(snippet)


def replace_contains(snippet, text, cites=None, size=12):
    write_paragraph(find_by_contains(snippet), text, cites=cites, size=size)


replacements = [
    (
        "能够满足毕业设计演示和智能家居售前服务数字化的基本需求",
        "本文围绕需求分析、系统设计、系统实现与系统测试展开，重点说明多端协同架构、核心数据模型、无缝接管流程、意向方案卡片流程、AI 方案体检流程和关键接口实现方式。测试结果表明，系统能够完成注册登录、商品查询、AI 流式对话、人工接管、推荐卡片展示、方案体检、主动报价生成和商家审核等流程，能够满足智能家居售前服务数字化的基本需求。系统仍可在移动端体验、报价规则精细化和部署监控方面继续完善。",
        None,
    ),
    (
        "当前项目所面向的智能家居导购场景",
        "本文所面向的智能家居导购场景具有较典型的软件开发实践价值。前端既包含微信小程序，也包含商家 Web 后台；后端需要处理登录注册、商品查询、会话消息、工单、报价单、缓存和 SSE 流式推送；AI 服务需要完成 RAG 检索、回复生成和报价建议。系统并非单纯展示页面，也并非简单调用大模型接口，而是把客户咨询、AI 推荐、人工介入和报价审核组织为一条业务链路。",
        None,
    ),
    (
        "从论文价值看，系统把人机协同落到可演示的功能上",
        "从论文价值看，本课题将人机协同落实为可验证的系统功能。客户可在小程序端完成咨询、查看图文方案清单、理解方案体检评分与安装风险，商家可在后台完成会话接管、人工回复和报价审核。该设计能够较直观地体现系统特色，避免论文只停留在文字描述或静态界面展示层面。",
        None,
    ),
    (
        "本文研究内容围绕当前代码仓库中的完整系统展开",
        "本文研究内容围绕所实现的完整系统展开，重点分析系统如何把客户侧、商家侧、业务后端和 AI 服务组织成协同工作流程。客户侧主要完成注册登录、商品浏览、会话咨询、流式回复展示、推荐卡片查看和报价单查看。商家侧主要完成商品管理、会话监控、人工接管、工单处理、报价审核和知识库维护。业务后端负责统一身份认证、路由控制、数据持久化、SSE 推送、缓存和 AI 服务代理。",
        None,
    ),
    (
        "论文题目中的人机协同具有可演示的系统支撑",
        "系统流程从客户咨询开始，经过 AI 理解、商品检索、流式回复、人工接管、意向报价和商家审核，最终形成可以被客户查看的报价单。该流程覆盖了智能家居售前服务中的关键节点，也让论文题目中的人机协同具有可验证的系统支撑。",
        None,
    ),
    (
        "当前项目把模型、控制器、服务、路由和工具函数分层组织",
        "可维护性要求各模块边界清晰。系统实现将模型、控制器、服务、路由和工具函数分层组织，小程序和商家 Web 也分别维护自己的 API 和页面逻辑。可扩展性要求后续可以接入更强的大模型、更完整的商品库、更细的报价规则和更复杂的订单流程。",
        None,
    ),
    (
        "完整演示时形成连续业务闭环",
        "AI 服务模块负责检索增强、提示词构造、模型调用、结果解析、意向方案数据生成和安装风险提示。数据管理模块负责维护商家、用户、商品、SKU、商品图片、会话、消息、工单、报价、订单等核心数据。各模块之间通过明确接口交互，使系统既能独立开发调试，也能在完整运行时形成连续业务闭环。",
        [1, 2, 4],
    ),
    (
        "这个字段是无缝接管流程的关键状态开关",
        "新增的 is_human_taken_over 字段位于 conversations 表，用于表示当前会话是否已经被商家人工接管。该字段默认值为 false，商家点击接管按钮后改为 true。后端发送消息前会检查该字段，如果为 true，则不再调用 AI 服务。该字段是无缝接管流程的关键状态开关。",
        None,
    ),
    (
        "使特色功能能够被演示、被测试",
        "从工程实现看，关键流程围绕三类数据展开。会话状态用于判断是否接管，SSE 事件用于保持多端实时同步，quote_data 结构化数据用于连接 AI 输出和报价业务。系统没有把 AI 作为孤立聊天窗口，而是把 AI 回复、商品数据、报价数据和人工消息放进同一条流程中，使特色功能能够被验证、被测试，也能在数据库中留下可追踪记录。",
        None,
    ),
    (
        "无缝接管还提升了答辩演示效果",
        "无缝接管流程可通过客户侧会话页面与商家后台协同验证。客户发送咨询消息后，AI 先进行流式回复；商家在后台确认需要人工介入时点击接管按钮，后续客户消息不再触发 AI 服务，而是等待商家人工回复。客户侧不需要重新进入页面，也不会出现明显的流程中断，从而体现 AI 服务与人工服务在同一会话中的平滑切换。",
        None,
    ),
    (
        "这个状态设计让 AI 静音具备明确条件",
        "is_human_taken_over 字段相当于会话级开关。它不是简单的界面标记，而是影响后端消息流向的业务状态。字段为 false 时，客户消息进入 AI 服务，系统生成流式回复；字段为 true 时，后端直接短路 AI 调用，避免 AI 与人工同时回复造成口径冲突。该状态设计让 AI 静音具备明确条件，也让人工接管可以被数据库记录和测试验证。",
        None,
    ),
    (
        "这个处理方式比单纯前端本地追加更可靠",
        "SSE 在该流程中承担实时同步作用。商家回复写入 messages 表后，后端立即向订阅该会话的小程序端广播 staff_message 事件，小程序收到事件后追加到聊天列表。由于消息先持久化再推送，系统既能保证页面实时性，也能保证刷新页面后仍能恢复完整聊天记录。该处理方式比单纯前端追加更可靠。",
        None,
    ),
    (
        "这个设计避免 AI 直接替商家承诺最终价格",
        "意向报价不是最终成交价，而是客户主动表达兴趣后的草稿数据。客户点击生成报价并查看详情后，后端根据会话和 SKU 创建 draft 报价单，商家仍可以在后台审核、调整数量、补充施工费用或修改备注。该设计避免 AI 直接替商家承诺最终价格，同时让客户意向能够被系统记录，形成从咨询到报价的业务闭环。",
        None,
    ),
    (
        "对于论文答辩而言，方案体检能直观展示系统",
        "该特色功能增强了系统的专业性。AI 不仅给出推荐结果，还解释推荐原因、方案缺口和落地前需要确认的条件。客户获得更完整的方案判断，商家获得更明确的沟通线索。方案体检能够展示系统并非简单调用大模型，而是将大模型输出与智能家居行业规则结合起来，形成具有业务辨识度的功能。",
        None,
    ),
    (
        "避免正式演示时出现空白图片",
        "登录模块通过本地会话信息和后端认证接口维护用户状态。用户首次进入系统时可以完成注册登录，后续页面通过 getSession 获取 token、merchantId 和用户信息。首页与商品列表会根据 merchant_id 获取商品和分类，图片工具会对无效图片地址进行兜底处理，避免因无效图片地址影响商品展示完整性。",
        None,
    ),
    (
        "AI 打字机占位",
        "聊天页发送消息时优先调用流式接口，页面先追加本地客户消息，再显示 AI 流式回复占位。若收到 delta 事件，页面逐步拼接回复；若收到 persisted 事件，页面用数据库中的 AI 消息替换占位内容；若收到 human_takeover 事件，页面移除 AI 占位并等待人工消息。会话事件 SSE 会持续监听 staff_message 和接管状态，使无缝接管在客户侧保持连续体验。AI 方案体检结果由前端根据推荐商品实时计算，不依赖额外页面跳转。",
        None,
    ),
    (
        "从而实现电脑后台回复、手机端实时显示",
        "会话详情页新增接管此会话按钮，点击后调用 setConversationHumanTakeover 接口。页面会展示人工接管中标签，并定时刷新消息，方便商家观察客户后续输入。人工回复仍然通过原有 createConversationMessage 接口写入 messages 表，但后端会把 staff 消息广播给小程序端，从而实现商家后台回复、客户侧实时显示。",
        None,
    ),
    (
        "保证演示流程不中断",
        "AI 服务的核心是根据真实数据生成可落地回复。service.py 会读取会话、商品、FAQ 和 RAG 结果，构造模型提示词并解析 JSON 输出。若模型不可用或结果异常，系统会使用规则兜底生成推荐清单，保证核心推荐流程具备稳定性。",
        None,
    ),
    (
        "接管流程测试在电脑端打开商家会话详情页",
        "接管流程测试在商家后台打开会话详情页，在客户小程序端打开聊天页。商家点击接管此会话后，数据库字段 is_human_taken_over 更新为 1。客户再次发送消息时，后端返回 human_takeover 事件，不调用 AI 服务。商家发送人工回复后，小程序通过会话事件 SSE 收到 staff_message 并追加到聊天列表。",
        None,
    ),
    (
        "保证演示流程有稳定结果",
        "AI 结果测试关注回复是否基于真实商品、推荐清单是否包含互补设备、方案体检是否能识别网关、开关、灯具和传感器等关键设备，以及复杂问题是否倾向人工审核。由于系统引入 RAG 检索和规则兜底，即使大模型接口临时不可用，系统也能根据商品库生成基础推荐和安装提示，保证测试流程具备稳定结果。",
        None,
    ),
    (
        "具备可演示性",
        "测试结果表明，系统主要功能能够正常运行，新增的无缝人工接管、意向方案卡片和 AI 方案体检流程具备可用性和可验证性。系统仍需在真实部署环境中继续观察并发连接、长连接稳定性和大模型响应质量，但系统实现已经满足本文功能验证与论文论证需求。",
        None,
    ),
    (
        "本文基于当前项目代码",
        "本文基于系统实际开发过程，设计并实现了一套面向智能家居售前服务的人机协同 AI 导购小程序系统。系统以微信小程序作为客户入口，以 Vue 商家后台作为业务工作台，以 Node.js 后端和 FastAPI AI 服务作为核心支撑，结合 MySQL、Redis 和 ChromaDB 完成商品、会话、工单、报价和知识检索数据管理。",
        None,
    ),
    (
        "老师对软件开发类论文",
        "本论文和系统开发工作能够完成，离不开指导教师在选题、系统设计、论文结构和格式规范方面的耐心指导。指导教师对软件开发类论文的章节要求、系统实现描述和测试验证提出了许多具体建议，使本文能够从功能描述逐步完善为较完整的工程实践论文。",
        None,
    ),
    (
        "最终形成了当前版本",
        "同时感谢同学和家人在开发与调试过程中给予的帮助。系统涉及小程序、Web 后台、业务后端、AI 服务和数据库等多个部分，开发过程中对接口联调、流式回复、图片展示、报价生成和文档排版等问题进行了持续修正和验证。后续仍需继续学习软件工程、人工智能应用和系统部署相关知识，不断提升系统的稳定性和实用价值。",
        None,
    ),
]


for snippet, text, cites in replacements:
    replace_contains(snippet, text, cites=cites)


plain_replacements = {
    "AI 不只回复文字": "AI 不仅回复文字",
    "系统重点不只是完成聊天功能": "系统重点不仅是完成聊天功能",
    "价值不只在于": "价值不仅在于",
    "系统并不只让 AI 自动回复，也不只把客户转给人工": "系统并非仅让 AI 自动回复，也并非仅将客户转给人工",
    "客户看到的不只是商品清单": "客户看到的不仅是商品清单",
    "当前项目": "本文系统",
    "可演示的系统支撑": "可验证的系统支撑",
    "本地环境中更容易启动": "开发环境中保持可启动性",
}

for paragraph in doc.paragraphs:
    text = p_text(paragraph)
    updated = text
    for old, new in plain_replacements.items():
        updated = updated.replace(old, new)
    if updated != text:
        # These replacements only target paragraphs without citation restructuring.
        write_paragraph(paragraph, updated)


replace_contains(
    "RAG 嵌入函数使用纯 Python 哈希向量兜底，使 AI 服务在开发环境中保持可启动性",
    "检索增强生成过程先根据最近会话消息计算查询文本，再从 FAQ、商品目录和向量知识库中筛选相关内容。商品检索优先关注名称、型号、描述、品牌和分类，报价推荐则强调 SKU、价格、库存和互补品类。为了减少环境依赖问题，RAG 嵌入函数使用纯 Python 哈希向量兜底，使 AI 服务在开发环境中保持可启动性。",
    cites=[1, 2, 4, 5, 6],
)


doc.save(OUT)
print(OUT)
