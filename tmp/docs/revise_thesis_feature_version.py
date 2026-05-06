from __future__ import annotations

import math
import re
from pathlib import Path

import fitz
import win32com.client as win32
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "output" / "doc"
INPUT_DOCX = DOC_DIR / "毕业论文格式范本-格式规范版.docx"
OUTPUT_DOCX = DOC_DIR / "毕业论文格式范本-特色功能修订版.docx"
OUTPUT_DOC = DOC_DIR / "毕业论文格式范本-特色功能修订版.doc"
OUTPUT_PDF = DOC_DIR / "毕业论文格式范本-特色功能修订版.pdf"
FIG_DIR = DOC_DIR / "figures_feature_version"
PREVIEW_DIR = DOC_DIR / "preview_feature_version"

FONT_PATH = Path(r"C:\Windows\Fonts\simsun.ttc")
HEI_PATH = Path(r"C:\Windows\Fonts\simhei.ttf")
HEADER_ODD = "人机协同的智能家居定制小程序系统"
HEADER_EVEN = "福州大学至诚学院本科生毕业设计(论文)"

CN_TITLE = "基于人机协同与检索增强生成的智能家居 AI 导购系统设计与实现"
EN_TITLE = (
    "Design and Implementation of a Human-Machine Collaborative Smart Home AI "
    "Shopping Guide System Based on Retrieval-Augmented Generation"
)

CN_ABSTRACT = [
    "智能家居行业正在由单品销售转向场景化方案服务，客户咨询时不仅关注设备价格，也关心空间规划、设备兼容、布线条件、联动体验和预算控制。传统售前服务依赖人工经验，容易出现回复慢、口径不统一等问题。围绕这一需求，本文结合当前项目代码，设计并实现了一套面向智能家居商家的 AI 导购小程序系统。系统以微信小程序作为客户入口，以 Vue 3 与 Element Plus 构建商家 Web 后台，以 Node.js、Express 和 Sequelize 承担业务后端，以 FastAPI、RAG 和 Ark 接口提供智能对话与方案生成能力，并通过 MySQL、Redis 和 ChromaDB 管理业务、缓存和检索数据。",
    "系统在商品浏览、会话咨询、流式 AI 回复、工单转接和报价审核基础上突出人机协同特色。其一是无缝劫持式实时人工接管，商家可在后台监控 AI 与客户会话，发现高价值客户或推荐偏离时点击接管按钮，后端将会话标记为人工接管，并通过 SSE 推送人工回复，客户无需切换页面即可继续获得服务。其二是基于 RAG 的意向报价单智能生成卡片，AI 在生成导购回复时同步输出隐藏的 quote_data 数据，小程序解析后展示商品推荐卡片，用户可一键生成真实草稿报价单，推动咨询到审核形成闭环。",
    "本文围绕需求分析、设计、实现与测试展开，重点说明多端协同架构、核心数据模型、无缝接管流程、意向报价流程和接口实现方式。测试结果表明，系统能够完成注册登录、商品查询、AI 流式对话、人工接管、推荐卡片展示、意向报价生成和商家审核等流程，具备业务完整性和实践价值，可为智能家居售前服务数字化提供参考。"
]

EN_ABSTRACT = [
    "The smart home industry is shifting from single product sales to scenario-oriented solution services. Customers no longer ask only about the price of one device. They also care about room planning, device compatibility, wiring conditions, linkage experience and budget control. Traditional presales work relies heavily on manual experience, which may lead to slow responses, inconsistent recommendations and a long quotation preparation cycle. Based on the current project codebase, this paper designs and implements an AI shopping guide mini program system for smart home merchants. The system uses WeChat Mini Program as the customer entrance, Vue 3 and Element Plus as the merchant web console, Node.js with Express and Sequelize as the business backend, and FastAPI with retrieval-augmented generation and the Ark large model interface as the intelligent service layer. MySQL, Redis and ChromaDB are used together to support business storage, cache acceleration and knowledge retrieval.",
    "On the basis of product browsing, conversation consultation, streaming AI replies, ticket handoff and quotation review, the system further highlights two human-machine collaboration features. The first feature is seamless real-time human takeover. Merchants can monitor the conversation between AI and customers in the web console. Once a high-value customer appears or the AI recommendation direction needs correction, the merchant can click the takeover button. The backend marks the conversation as human-taken-over and sends staff replies to the mini program through Server-Sent Events, while the customer continues the conversation without switching pages. The second feature is the RAG-based intent quotation card. When AI generates a shopping guide reply, it also outputs hidden quote_data. The mini program parses the data, renders product recommendation cards and allows the user to create a real draft quotation with one click.",
    "This paper discusses requirement analysis, system design, implementation and testing. It focuses on the multi-end collaborative architecture, core data model, seamless takeover workflow, intent quotation workflow and related API implementation. Test results show that the system can support user registration and login, product query, streaming AI conversation, human takeover, recommendation card rendering, intent quotation generation and merchant review. The project has practical engineering value and provides a useful reference for digital presales services in the smart home field."
]

KEYWORDS_CN = "关键词：智能家居、小程序、检索增强生成、人机协同、无缝接管、意向报价"
KEYWORDS_EN = "Key Words: smart home, mini program, retrieval augmented generation, human-machine collaboration, human takeover, intent quotation"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = HEI_PATH if bold and HEI_PATH.exists() else FONT_PATH
    return ImageFont.truetype(str(path), size=size, index=0)


def text_box(draw: ImageDraw.ImageDraw, text: str, xy: tuple[int, int, int, int], fnt, fill="#1f2937", align="center") -> None:
    x1, y1, x2, y2 = xy
    max_w = x2 - x1 - 20
    lines: list[str] = []
    for raw in str(text).split("\n"):
        current = ""
        for ch in raw:
            test = current + ch
            if draw.textbbox((0, 0), test, font=fnt)[2] <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = ch
        if current:
            lines.append(current)
    line_heights = [draw.textbbox((0, 0), line, font=fnt)[3] - draw.textbbox((0, 0), line, font=fnt)[1] for line in lines]
    total_h = sum(line_heights) + max(len(lines) - 1, 0) * 8
    y = y1 + max(0, (y2 - y1 - total_h) // 2)
    for line, h in zip(lines, line_heights):
        w = draw.textbbox((0, 0), line, font=fnt)[2]
        x = x1 + 12 if align == "left" else x1 + (x2 - x1 - w) // 2
        draw.text((x, y), line, font=fnt, fill=fill)
        y += h + 8


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], fill="#475467", width=4) -> None:
    draw.line((*start, *end), fill=fill, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 18
    left = (end[0] - length * math.cos(angle - math.pi / 6), end[1] - length * math.sin(angle - math.pi / 6))
    right = (end[0] - length * math.cos(angle + math.pi / 6), end[1] - length * math.sin(angle + math.pi / 6))
    draw.polygon([end, left, right], fill=fill)


def draw_layer_box(draw, box, title, items, fill):
    draw.rounded_rectangle(box, radius=24, fill=fill, outline="#0f766e", width=3)
    x1, y1, x2, y2 = box
    text_box(draw, title, (x1 + 20, y1 + 14, x2 - 20, y1 + 72), font(34, True), "#12352f")
    item_w = (x2 - x1 - 80) // len(items)
    for i, item in enumerate(items):
        ix1 = x1 + 30 + i * item_w
        ix2 = ix1 + item_w - 18
        draw.rounded_rectangle((ix1, y1 + 92, ix2, y2 - 22), radius=16, fill="#ffffff", outline="#d0d5dd", width=2)
        text_box(draw, item, (ix1 + 8, y1 + 98, ix2 - 8, y2 - 28), font(25), "#344054")


def create_architecture(path: Path) -> None:
    img = Image.new("RGB", (1800, 1800), "#fbfffd")
    d = ImageDraw.Draw(img)
    text_box(d, "系统总体架构图\nSystem Architecture", (0, 34, 1800, 140), font(46, True), "#12352f")
    layers = [
        ((140, 180, 1660, 430), "用户交互层 Interaction Layer", ["微信小程序\nWeChat Mini Program", "商家后台\nVue 3 + Element Plus"]),
        ((140, 550, 1660, 820), "业务接入层 Business API Layer", ["Node.js + Express\nREST API", "JWT 权限校验\nAuth Middleware", "SSE 事件通道\nAI Stream + Staff Push"]),
        ((140, 950, 1660, 1220), "智能服务层 AI Service Layer", ["FastAPI 服务\nAI Reply API", "RAG 检索增强\nCatalog + FAQ + ChromaDB", "Ark 大模型接口\nquote_data 输出"]),
        ((140, 1350, 1660, 1620), "数据支撑层 Data Layer", ["MySQL\n业务数据", "Redis / Memory Cache\n商品与分类缓存", "ChromaDB\n向量知识库"]),
    ]
    colors = ["#e8f7f1", "#eff8ff", "#fff7ed", "#f8fafc"]
    for idx, (box, title, items) in enumerate(layers):
        draw_layer_box(d, box, title, items, colors[idx])
        if idx < len(layers) - 1:
            arrow(d, ((box[0] + box[2]) // 2, box[3] + 10), ((box[0] + box[2]) // 2, layers[idx + 1][0][1] - 12), "#0f766e", 5)
            text_box(d, "请求、事件与数据流", (960, box[3] + 24, 1320, layers[idx + 1][0][1] - 30), font(22), "#667085")
    img.save(path, dpi=(300, 300))


def entity(draw, box, label):
    draw.rectangle(box, fill="#ffffff", outline="#0f766e", width=4)
    text_box(draw, label, box, font(30, True), "#12352f")


def attr(draw, center, label, pk=False):
    x, y = center
    box = (x - 145, y - 45, x + 145, y + 45)
    draw.ellipse(box, fill="#f8fafc", outline="#98a2b3", width=3)
    text_box(draw, label, box, font(23), "#344054")
    if pk:
        draw.line((x - 78, y + 21, x + 78, y + 21), fill="#344054", width=2)


def relation(draw, center, label):
    x, y = center
    pts = [(x, y - 62), (x + 120, y), (x, y + 62), (x - 120, y)]
    draw.polygon(pts, fill="#fff7ed", outline="#b45309")
    draw.line(pts + [pts[0]], fill="#b45309", width=3)
    text_box(draw, label, (x - 110, y - 48, x + 110, y + 48), font(24, True), "#92400e")


def connect(draw, a, b, label="", offset=(0, 0)):
    draw.line((*a, *b), fill="#475467", width=3)
    if label:
        mx = (a[0] + b[0]) // 2 + offset[0]
        my = (a[1] + b[1]) // 2 + offset[1]
        text_box(draw, label, (mx - 80, my - 26, mx + 80, my + 26), font(22, True), "#0f172a")


def create_er_conversation(path: Path) -> None:
    img = Image.new("RGB", (1800, 1500), "#ffffff")
    d = ImageDraw.Draw(img)
    text_box(d, "用户会话与无缝接管 ER 图\nConversation and Human Takeover ER", (0, 28, 1800, 110), font(40, True), "#12352f")
    boxes = {
        "merchant": (140, 300, 460, 420),
        "staff": (140, 930, 460, 1050),
        "conv": (740, 610, 1060, 730),
        "user": (1340, 300, 1660, 420),
        "msg": (1340, 930, 1660, 1050),
    }
    entity(d, boxes["merchant"], "商家\n(Merchant)")
    entity(d, boxes["staff"], "员工\n(Staff User)")
    entity(d, boxes["conv"], "会话\n(Conversation)")
    entity(d, boxes["user"], "客户\n(Customer User)")
    entity(d, boxes["msg"], "消息\n(Message)")
    for center, label, pk in [
        ((300, 210), "商家编号\nid", True), ((300, 500), "名称\nname", False),
        ((300, 840), "员工编号\nid", True), ((300, 1140), "角色\nrole", False),
        ((900, 510), "会话编号\nid", True), ((900, 820), "接管状态\nis_human_taken_over", False), ((900, 930), "摘要\nsummary", False),
        ((1500, 210), "客户编号\nid", True), ((1500, 500), "昵称\nnickname", False),
        ((1500, 840), "消息编号\nid", True), ((1500, 1140), "内容\ncontent", False), ((1500, 1240), "发送方\nsender", False),
    ]:
        attr(d, center, label, pk)
    relation(d, (600, 365), "拥有\nOwns")
    relation(d, (1200, 365), "发起\nStarts")
    relation(d, (1200, 990), "包含\nContains")
    relation(d, (600, 990), "接管\nTakes over")
    connect(d, (460, 360), (480, 365), "1", (0, -28)); connect(d, (720, 365), (740, 655), "N", (18, 20))
    connect(d, (1340, 360), (1320, 365), "1", (0, -28)); connect(d, (1080, 365), (1060, 655), "N", (-18, 20))
    connect(d, (1060, 690), (1080, 990), "1", (-20, 0)); connect(d, (1320, 990), (1340, 990), "N", (0, -28))
    connect(d, (460, 990), (480, 990), "1", (0, -28))
    # The takeover relation is routed around the conversation attributes so the ER layout stays readable.
    connect(d, (720, 990), (720, 700), "N", (-64, -16)); connect(d, (720, 700), (740, 700))
    img.save(path, dpi=(300, 300))


def create_er_quote(path: Path) -> None:
    img = Image.new("RGB", (1800, 1500), "#ffffff")
    d = ImageDraw.Draw(img)
    text_box(d, "商品推荐与意向报价 ER 图\nProduct Recommendation and Intent Quote ER", (0, 28, 1800, 110), font(40, True), "#12352f")
    boxes = {
        "product": (150, 260, 470, 380),
        "sku": (750, 260, 1070, 380),
        "quote": (750, 910, 1070, 1030),
        "item": (1290, 585, 1610, 705),
        "user": (150, 910, 470, 1030),
    }
    entity(d, boxes["product"], "商品\n(Product)")
    entity(d, boxes["sku"], "规格\n(SKU)")
    entity(d, boxes["quote"], "报价单\n(Quote)")
    entity(d, boxes["item"], "报价明细\n(QuoteItem)")
    entity(d, boxes["user"], "客户\n(User)")
    for center, label, pk in [
        ((310, 170), "商品编号\nid", True), ((310, 470), "名称\nname", False),
        ((910, 170), "规格编号\nid", True), ((1320, 190), "价格\nprice", False), ((1320, 350), "库存\nstock", False),
        ((610, 1185), "报价编号\nid", True), ((910, 1120), "总金额\ntotal_amount", False), ((910, 1220), "状态\nstatus", False),
        ((1450, 495), "明细编号\nid", True), ((1450, 795), "数量\nquantity", False), ((1450, 895), "行金额\nline_amount", False),
        ((310, 820), "客户编号\nid", True), ((310, 1120), "手机号\nphone", False),
    ]:
        attr(d, center, label, pk)
    relation(d, (610, 320), "包含\nHas")
    relation(d, (1180, 650), "组成\nIncludes")
    relation(d, (610, 970), "生成\nCreates")
    relation(d, (610, 650), "选择\nSelects")
    connect(d, (470, 320), (490, 320), "1", (0, -28)); connect(d, (730, 320), (750, 320), "N", (0, -28))
    connect(d, (1070, 320), (1180, 588), "1", (-15, -20)); connect(d, (1290, 650), (1300, 650), "N", (0, -28))
    connect(d, (1070, 970), (1180, 712), "1", (-15, 20)); connect(d, (1290, 650), (1300, 650), "N", (0, 26))
    connect(d, (470, 970), (490, 970), "1", (0, -28)); connect(d, (730, 970), (750, 970), "N", (0, -28))
    connect(d, (750, 360), (610, 588), "M", (-26, -10)); connect(d, (610, 712), (750, 940), "N", (-26, 10))
    img.save(path, dpi=(300, 300))


def create_er_order(path: Path) -> None:
    img = Image.new("RGB", (1800, 1500), "#ffffff")
    d = ImageDraw.Draw(img)
    text_box(d, "工单报价与订单闭环 ER 图\nTicket Quote and Order Closed Loop ER", (0, 28, 1800, 110), font(40, True), "#12352f")
    boxes = {
        "conv": (150, 250, 470, 370),
        "ticket": (750, 250, 1070, 370),
        "quote": (1320, 250, 1640, 370),
        "order": (750, 910, 1070, 1030),
        "order_item": (1320, 910, 1640, 1030),
    }
    entity(d, boxes["conv"], "会话\n(Conversation)")
    entity(d, boxes["ticket"], "工单\n(Ticket)")
    entity(d, boxes["quote"], "报价单\n(Quote)")
    entity(d, boxes["order"], "订单\n(Order)")
    entity(d, boxes["order_item"], "订单明细\n(OrderItem)")
    for center, label, pk in [
        ((310, 160), "会话编号\nid", True), ((310, 460), "状态\nstatus", False),
        ((910, 160), "工单编号\nid", True), ((910, 460), "原因\nreason", False), ((910, 560), "处理状态\nstatus", False),
        ((1480, 160), "报价编号\nid", True), ((1480, 560), "金额\ntotal_amount", False),
        ((620, 820), "订单编号\nid", True), ((910, 1120), "订单号\norder_no", False),
        ((1480, 820), "明细编号\nid", True), ((1480, 1120), "数量\nquantity", False),
    ]:
        attr(d, center, label, pk)
    relation(d, (610, 310), "转入\nHandoff")
    relation(d, (1195, 310), "审核\nReviews")
    relation(d, (1195, 970), "生成\nGenerates")
    relation(d, (1195, 650), "确认\nAccepts")
    connect(d, (470, 310), (490, 310), "1", (0, -28)); connect(d, (730, 310), (750, 310), "N", (0, -28))
    connect(d, (1070, 310), (1090, 310), "1", (0, -28)); connect(d, (1295, 310), (1320, 310), "N", (0, -28))
    connect(d, (1480, 370), (1195, 588), "1", (-20, 0)); connect(d, (970, 910), (1195, 712), "1:1", (20, 0))
    connect(d, (1070, 970), (1090, 970), "1", (0, -28)); connect(d, (1295, 970), (1320, 970), "N", (0, -28))
    img.save(path, dpi=(300, 300))


def flow_box(draw, box, title, body, fill):
    draw.rounded_rectangle(box, radius=22, fill=fill, outline="#0f766e", width=3)
    x1, y1, x2, y2 = box
    text_box(draw, title, (x1 + 12, y1 + 12, x2 - 12, y1 + 70), font(30, True), "#12352f")
    text_box(draw, body, (x1 + 18, y1 + 82, x2 - 18, y2 - 14), font(24), "#344054")


def create_flow_takeover(path: Path) -> None:
    img = Image.new("RGB", (1800, 1300), "#fbfffd")
    d = ImageDraw.Draw(img)
    text_box(d, "无缝接管关键流程\nSeamless Human Takeover Flow", (0, 34, 1800, 120), font(42, True), "#12352f")
    steps = [
        ((90, 250, 430, 470), "客户发起咨询", "小程序写入 user 消息\n建立 SSE 会话事件监听", "#eef6ff"),
        ((520, 250, 860, 470), "AI 流式回复", "后端代理 FastAPI\n持续返回 delta 内容", "#eefbf6"),
        ((950, 250, 1290, 470), "后台监控", "Vue 会话详情页轮询刷新\n商家看到实时上下文", "#fff7ed"),
        ((1380, 250, 1720, 470), "点击接管", "PATCH 接管接口\nis_human_taken_over = true", "#fff1f2"),
        ((520, 760, 860, 980), "AI 静音", "客户再发消息时\n后端跳过 AI 调用", "#f8fafc"),
        ((950, 760, 1290, 980), "人工回复", "商家发送 staff 消息\n服务端广播 SSE", "#f0fdf4"),
        ((1380, 760, 1720, 980), "客户无感接收", "小程序直接追加顾问消息\n聊天不中断", "#eff8ff"),
    ]
    for box, title, body, fill in steps:
        flow_box(d, box, title, body, fill)
    for a, b in [((430, 360), (520, 360)), ((860, 360), (950, 360)), ((1290, 360), (1380, 360)), ((1550, 470), (690, 760)), ((860, 870), (950, 870)), ((1290, 870), (1380, 870))]:
        arrow(d, a, b, "#0f766e", 5)
    img.save(path, dpi=(300, 300))


def create_flow_quote(path: Path) -> None:
    img = Image.new("RGB", (1800, 1300), "#fbfffd")
    d = ImageDraw.Draw(img)
    text_box(d, "意向报价卡片关键流程\nRAG Intent Quote Card Flow", (0, 34, 1800, 120), font(42, True), "#12352f")
    steps = [
        ((90, 250, 430, 470), "客户表达预算", "如 3000 元客厅智能灯光\n形成对话上下文", "#eef6ff"),
        ((520, 250, 860, 470), "RAG 检索", "检索商品、SKU、FAQ\n匹配真实库存和价格", "#eefbf6"),
        ((950, 250, 1290, 470), "AI 生成回复", "assistant_reply 说明方案\nrecommended_items 给 SKU", "#fff7ed"),
        ((1380, 250, 1720, 470), "隐藏数据输出", "追加 quote_data 标签\n仅包含真实 SKU", "#f8fafc"),
        ((520, 760, 860, 980), "小程序解析", "正则提取 JSON\n渲染推荐商品卡片", "#eff8ff"),
        ((950, 760, 1290, 980), "一键生成", "POST intent-quote\n写入 quotes 与 quote_items", "#f0fdf4"),
        ((1380, 760, 1720, 980), "商家审核", "后台继续调整价格数量\n形成正式报价", "#fff1f2"),
    ]
    for box, title, body, fill in steps:
        flow_box(d, box, title, body, fill)
    for a, b in [((430, 360), (520, 360)), ((860, 360), (950, 360)), ((1290, 360), (1380, 360)), ((1550, 470), (690, 760)), ((860, 870), (950, 870)), ((1290, 870), (1380, 870))]:
        arrow(d, a, b, "#0f766e", 5)
    img.save(path, dpi=(300, 300))


def create_figures() -> dict[str, Path]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    paths = {
        "architecture": FIG_DIR / "system_architecture_feature.png",
        "er_conversation": FIG_DIR / "er_conversation_takeover.png",
        "er_quote": FIG_DIR / "er_product_quote.png",
        "er_order": FIG_DIR / "er_ticket_order.png",
        "flow_takeover": FIG_DIR / "flow_human_takeover.png",
        "flow_quote": FIG_DIR / "flow_intent_quote.png",
    }
    create_architecture(paths["architecture"])
    create_er_conversation(paths["er_conversation"])
    create_er_quote(paths["er_quote"])
    create_er_order(paths["er_order"])
    create_flow_takeover(paths["flow_takeover"])
    create_flow_quote(paths["flow_quote"])
    return paths


def set_run_font(run, name: str, size_pt: float, bold: bool = False):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def set_spacing(paragraph, line_pt: float, before_pt: float = 0, after_pt: float = 0):
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(line_pt)
    paragraph.paragraph_format.space_before = Pt(before_pt)
    paragraph.paragraph_format.space_after = Pt(after_pt)


def format_body_paragraph(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.first_line_indent = Cm(0.74)
    set_spacing(paragraph, 20, 0, 0)
    for run in paragraph.runs:
        set_run_font(run, "宋体", 12)


def add_body_paragraph(doc: Document, text: str):
    p = doc.add_paragraph()
    for part in re.split(r"(\[\[\d+\]\])", text):
        if not part:
            continue
        match = re.fullmatch(r"\[\[(\d+)\]\]", part)
        if match:
            run = p.add_run(f"[{match.group(1)}]")
            run.font.superscript = True
        else:
            run = p.add_run(part)
        set_run_font(run, "宋体", 12)
    format_body_paragraph(p)
    return p


def add_heading(doc: Document, text: str, level: int):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, 36, 20, 20)
        for r in p.runs:
            set_run_font(r, "黑体", 18)
    elif level == 2:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(p, 24, 20, 20)
        for r in p.runs:
            set_run_font(r, "黑体", 16)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.74)
        set_spacing(p, 20, 20, 20)
        for r in p.runs:
            set_run_font(r, "黑体", 15)
    return p


def add_caption(doc: Document, text: str):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(p, 20, 0, 0)
    for r in p.runs:
        set_run_font(r, "宋体", 10.5)
    return p


def add_figure(doc: Document, path: Path, caption: str, width_cm: float = 14.8):
    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    add_caption(doc, caption)
    doc.add_paragraph("")


def set_table_borders(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "bottom", "insideH"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "8")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")
    for edge in ("left", "right", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "nil")


def add_simple_table(doc: Document, caption: str, headers: list[str], rows: list[list[str]]):
    doc.add_paragraph("")
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    hdr = table.rows[0].cells
    for index, header in enumerate(headers):
        hdr[index].text = header
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = value
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_spacing(p, 20, 0, 0)
                for r in p.runs:
                    set_run_font(r, "宋体", 10.5)
    doc.add_paragraph("")
    return table


def find_paragraph(doc: Document, text: str):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    raise ValueError(f"paragraph not found: {text}")


def find_body_start_index(doc: Document) -> int:
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == "第1章 绪论":
            return i
    raise ValueError("body start not found")


def remove_body(doc: Document):
    body_start = doc.paragraphs[find_body_start_index(doc)]._p
    body = doc.element.body
    children = list(body)
    start_idx = children.index(body_start)
    end_idx = len(children)
    if children and children[-1].tag == qn("w:sectPr"):
        end_idx -= 1
    for child in children[start_idx:end_idx]:
        body.remove(child)


def replace_paragraph_text(paragraph, text: str):
    paragraph.clear()
    paragraph.add_run(text)


def update_abstract(doc: Document):
    replace_paragraph_text(doc.paragraphs[40], CN_TITLE)
    replace_paragraph_text(doc.paragraphs[41], "摘要")
    for idx, text in zip([42, 43, 44], CN_ABSTRACT):
        replace_paragraph_text(doc.paragraphs[idx], text)
    replace_paragraph_text(doc.paragraphs[46], KEYWORDS_CN)
    replace_paragraph_text(doc.paragraphs[47], EN_TITLE)
    replace_paragraph_text(doc.paragraphs[48], "Abstract")
    for idx, text in zip([49, 50, 51], EN_ABSTRACT):
        replace_paragraph_text(doc.paragraphs[idx], text)
    replace_paragraph_text(doc.paragraphs[54], KEYWORDS_EN)

    for idx in [40]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, 36, 20, 20)
        for r in p.runs:
            set_run_font(r, "黑体", 18)
    for idx in [41]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, 24, 20, 20)
        for r in p.runs:
            set_run_font(r, "黑体", 14)
    for idx in [42, 43, 44]:
        format_body_paragraph(doc.paragraphs[idx])
    for idx in [46]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(p, 20, 0, 0)
        for r in p.runs:
            set_run_font(r, "黑体", 12)
    for idx in [47]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, 36, 20, 20)
        for r in p.runs:
            set_run_font(r, "Arial Black", 15)
    for idx in [48]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, 24, 20, 20)
        for r in p.runs:
            set_run_font(r, "Arial Black", 14)
    for idx in [49, 50, 51]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Pt(24)
        set_spacing(p, 20, 0, 0)
        for r in p.runs:
            set_run_font(r, "Times New Roman", 12)
    for idx in [54]:
        p = doc.paragraphs[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(p, 20, 0, 0)
        for r in p.runs:
            set_run_font(r, "Arial Black", 12)


def add_paragraphs(doc: Document, paragraphs: list[str]):
    for paragraph in paragraphs:
        add_body_paragraph(doc, paragraph)


def build_body(doc: Document, figs: dict[str, Path]):
    add_heading(doc, "第1章 绪论", 1)
    add_heading(doc, "1.1 研究背景", 2)
    add_paragraphs(doc, [
        "智能家居行业近几年保持较快发展，应用场景也从单一设备控制逐渐扩展到全屋联动、场景自动化和家庭能源管理。用户过去购买智能开关、智能灯具或传感器时，更关注设备本身能不能联网、价格是否合适。随着设备种类增加，用户开始关心不同品牌能否协同、开关盒是否有零火线、网关协议是否兼容、安装后是否稳定，以及预算是否能够覆盖后续辅材和人工服务。咨询问题由单点问答变成连续沟通，商家需要在较短时间内理解户型、预算、设备偏好和安装限制。",
        "传统售前服务主要依靠销售人员和设计人员的经验。该模式在低咨询量时能够维持较好效果，但一旦遇到促销活动、集中交房或门店高峰，问题会快速暴露。客户等待时间变长，销售回复口径不一致，设计人员只能在后端补充判断，报价单整理也需要人工反复核对。对于智能家居这种既有产品销售又有安装交付的业务，任何一个环节的信息不准确，都可能影响最终报价、施工安排和客户信任。",
        "大语言模型的发展为售前导购提供了新的技术条件。模型能够理解自然语言，能够把客户描述转化为较清晰的需求摘要，也能够生成较自然的导购回复。但通用模型并不天然掌握商家的真实商品库、SKU 价格、库存情况、安装规则和历史服务经验。如果只把模型作为聊天工具，系统容易出现推荐不存在商品、忽略库存、报价缺少审核等问题。因此，智能导购系统需要把模型能力与真实业务数据连接起来，通过检索增强生成把商品库、FAQ 和知识文档纳入回答依据[[1]]。",
        "当前项目所面向的智能家居导购场景，具有较典型的软件开发实践价值。前端既包含微信小程序，也包含商家 Web 后台；后端需要处理登录注册、商品查询、会话消息、工单、报价单、缓存和 SSE 流式推送；AI 服务需要完成 RAG 检索、回复生成和报价建议。系统不是单纯展示页面，也不是简单调用大模型接口，而是把客户咨询、AI 推荐、人工介入和报价审核组织为一条业务链路。",
        "在最新代码版本中，系统进一步加入两个更能体现人机协同的特色功能。一个是无缝劫持式实时人工接管，商家可以在后台观察 AI 与客户的对话，当发现客户价值较高或 AI 推荐方向需要调整时，直接将会话切换为人工接管状态。另一个是基于 RAG 的意向报价单智能生成卡片，AI 在回复文字之外输出隐藏的 quote_data 数据，小程序解析后展示商品推荐卡片，并支持一键生成真实报价草稿。这两个功能使系统从会说话的导购，进一步发展为能协同人工作业并推动交易闭环的业务系统。",
    ])
    add_heading(doc, "1.2 研究意义", 2)
    add_paragraphs(doc, [
        "从应用角度看，本系统能够帮助智能家居商家降低售前咨询压力。AI 负责处理常见问题、商品初步推荐和需求摘要，人工顾问则在关键时刻接管复杂问题、高价值客户和正式报价。两者不是简单替代关系，而是形成分工协作。客户在小程序端得到连续服务，商家在后台掌握会话上下文和报价数据，沟通成本随之降低。",
        "从技术角度看，本课题把小程序、Web 后台、Node.js 后端、FastAPI AI 服务、MySQL、Redis、ChromaDB 和 SSE 串联在一个较完整的系统中。无缝接管功能体现了实时事件通道、状态控制和多端同步能力，意向报价卡片体现了 RAG 结果与结构化业务数据联动能力。这样的设计能够展示软件开发类论文所需要的需求分析、系统设计、编码实现和测试验证过程。",
        "从论文价值看，系统把人机协同落到可演示的功能上。答辩时可以用手机模拟客户咨询，用电脑后台点击接管并回复，也可以让 AI 推荐一套客厅智能灯光方案后，在小程序端直接生成报价草稿。这种演示能够更直观地说明系统特色，避免论文只停留在文字描述或界面截图层面。"
    ])
    add_heading(doc, "1.3 研究内容", 2)
    add_paragraphs(doc, [
        "本文研究内容围绕当前代码仓库中的完整系统展开，重点分析系统如何把客户侧、商家侧、业务后端和 AI 服务组织成协同工作流程。客户侧主要完成注册登录、商品浏览、会话咨询、流式回复展示、推荐卡片查看和报价单查看。商家侧主要完成商品管理、会话监控、人工接管、工单处理、报价审核和知识库维护。业务后端负责统一身份认证、路由控制、数据持久化、SSE 推送、缓存和 AI 服务代理。",
        "在系统设计部分，本文重点说明总体架构、功能模块、核心数据表和关键流程。总体架构采用前后端分离与 AI 服务独立部署思路，小程序和 Web 后台通过 REST API 与业务后端交互，AI 生成过程通过 SSE 输出流式内容，商品与报价数据存储在 MySQL 中，常用商品分类数据通过 Redis 或内存缓存提高访问效率，知识片段通过 ChromaDB 支持检索增强。",
        "在特色功能部分，本文重点研究无缝人工接管和意向报价卡片两个流程。无缝人工接管通过 conversations 表中的 is_human_taken_over 字段记录状态，商家端调用接管接口后，后端在客户继续发送消息时跳过 AI 服务，并把商家 staff 消息通过 SSE 广播给小程序。意向报价卡片通过 AI 服务在 assistant_reply 中附加 quote_data 标签，小程序正则解析后渲染商品卡片，再调用 intent-quote 接口生成真实 draft 报价单。",
        "在系统实现与测试部分，本文结合代码文件说明各模块的主要实现方式，并通过登录、商品查询、AI 对话、人工接管、推荐卡片、意向报价和报价审核等用例验证系统可用性。测试不仅关注接口能否返回正确数据，也关注多端状态是否同步、AI 回复是否基于真实商品、报价单是否能落库，以及异常情况下系统是否能够给出合理兜底。"
    ])
    add_heading(doc, "1.4 论文组织", 2)
    add_paragraphs(doc, [
        "全文共分为六章。第 1 章介绍研究背景、研究意义、研究内容和论文组织。第 2 章介绍系统使用的关键技术，包括微信小程序、Vue 3、Element Plus、Express、Sequelize、FastAPI、RAG、SSE、MySQL、Redis 和 ChromaDB。第 3 章从客户、商家和 AI 服务三个角度分析系统需求，并说明非功能需求。",
        "第 4 章进行系统设计，给出系统总体架构图、分组 ER 图、核心数据表和关键流程图。第 5 章说明系统实现，重点描述小程序、商家后台、业务后端和 AI 服务的实现方法。第 6 章进行系统测试。最后对全文工作进行总结，分析系统优点、不足和后续改进方向。"
    ])

    add_heading(doc, "第2章 技术背景介绍", 1)
    tech_sections = {
        "2.1 微信小程序与流式交互技术": [
            "微信小程序是系统面向客户的主要入口，具有使用门槛低、传播路径短和适合移动场景的特点。智能家居售前咨询常发生在门店、样板房、社群或客户碎片化浏览过程中，小程序可以让客户快速进入商品列表和 AI 咨询页面，不需要安装独立应用。当前代码中，小程序端负责登录注册、商品列表、分类筛选、商品详情、聊天会话、报价查看等功能[[2]]。",
            "AI 回复采用流式交互后，用户不需要等待完整文本生成完成才能看到结果。系统通过 Server-Sent Events 接收后端推送的 delta 片段，小程序页面逐步拼接内容，形成打字机式输出。相比一次性返回完整回答，流式交互能够明显提升等待过程中的反馈感，也更适合答辩展示。无缝接管功能同样复用 SSE 思路，使商家人工回复能够实时推送到客户页面[[3]]。"
        ],
        "2.2 Vue 3 与 Element Plus": [
            "商家 Web 后台采用 Vue 3 构建，界面组件基于 Element Plus。Vue 3 的组合式 API 便于把会话详情、AI 建议、接管状态、工单弹窗和报价审核等逻辑拆分为清晰的响应式状态[[4]]。Element Plus 提供表格、按钮、标签、弹窗、表单等后台管理常用组件，能够快速形成稳定的业务操作界面[[5]]。",
            "在本系统中，商家后台不是简单的数据展示页面，而是人机协同的控制台。会话详情页会定时拉取最新消息，并提供接管按钮、AI 建议生成、人工回复、转工单和审核报价等操作。商家可以在同一页面观察 AI 回复质量，也可以在需要时接管会话，减少在多个系统之间切换造成的信息断裂。"
        ],
        "2.3 Node.js、Express 与 Sequelize": [
            "业务后端采用 Node.js 与 Express。Node.js 适合构建事件驱动的网络服务，Express 路由结构简洁，适合实现小程序端和商家端两套接口[[6]][[7]]。系统通过 mp.routes.js 和 web.routes.js 区分不同客户端，再通过 auth 中间件校验 JWT、客户端类型和用户角色。这样的设计可以避免小程序客户访问商家后台接口，也可以保证商家只能操作自己所属商家的会话、商品和报价。",
            "Sequelize 用于实现模型定义和数据库访问。项目中已经建立 merchants、users、products、skus、conversations、messages、tickets、quotes、orders 等模型，并通过模型关联表达一对多和多对多关系[[8]]。新增的 is_human_taken_over 字段同样写入 Conversation 模型，使接管状态能够在接口层、服务层和数据库层保持一致。"
        ],
        "2.4 FastAPI、RAG 与大模型接口": [
            "AI 服务采用 FastAPI 实现，主要提供 AI 回复、流式回复、报价建议和知识库重建接口。FastAPI 具备较好的类型声明和接口组织能力，适合把模型调用、检索增强、提示词构造和结果解析拆分为独立模块[[9]]。系统在生成回复前，会读取会话历史、商品目录、FAQ 文档和向量检索片段，再把这些内容组织进提示词。",
            "RAG 的作用是让模型回答尽量依赖真实业务数据。系统通过商品表和 SKU 表获取价格、库存、规格和适用场景，通过 FAQ 和知识片段补充安装规则与常见问题[[1]]。AI 回复返回后，后端会把推荐 SKU 写入消息元数据，并尝试生成报价草稿。最新实现中，AI 服务还会在回复末尾生成 quote_data 标签，方便小程序端把推荐结果渲染成结构化卡片。"
        ],
        "2.5 MySQL、Redis 与 ChromaDB": [
            "MySQL 是系统的核心业务数据库，负责保存商家、用户、商品、会话、消息、工单、报价和订单等结构化数据[[10]]。对于软件开发类论文而言，数据库设计不仅要列出表结构，还需要说明业务约束。比如会话必须关联商家和客户，消息必须关联会话，报价单可以关联会话和工单，报价明细必须关联报价单与 SKU。",
            "Redis 或内存缓存用于优化商品和分类等高频访问数据。智能家居商品列表在小程序首页和分类页中访问频繁，缓存可以减少重复数据库查询[[11]]。ChromaDB 用于保存知识片段向量索引，帮助 AI 服务检索商家私有资料[[12]]。当前代码还加入了纯 Python 哈希嵌入兜底，使本地环境缺少部分科学计算依赖时，AI 服务仍能启动。"
        ],
        "2.6 本章小结": [
            "本章介绍了系统涉及的主要技术。微信小程序提供客户入口，Vue 3 和 Element Plus 支撑商家后台，Node.js、Express 和 Sequelize 负责业务接口与数据库访问，FastAPI 和 RAG 支撑智能回复与报价建议，MySQL、Redis 和 ChromaDB 分别承担结构化数据、缓存和知识检索任务。这些技术共同支撑后续的人机协同流程设计。"
        ],
    }
    for heading, paragraphs in tech_sections.items():
        add_heading(doc, heading, 2)
        add_paragraphs(doc, paragraphs)

    add_heading(doc, "第3章 系统需求分析", 1)
    req_sections = {
        "3.1 系统概述": [
            "系统面向智能家居商家的售前导购场景，主要参与者包括客户、商家员工和 AI 服务。客户通过小程序浏览商品、输入需求、接收 AI 回复和查看报价。商家员工通过 Web 后台维护商品数据、监控客户会话、接管高价值会话、生成或审核报价。AI 服务根据商品库、FAQ、知识库和会话上下文生成导购建议，并在需要时提供意向报价数据。",
            "系统流程从客户咨询开始，经过 AI 理解、商品检索、流式回复、人工接管、意向报价和商家审核，最终形成可以被客户查看的报价单。这个流程覆盖了智能家居售前服务中的关键节点，也让论文题目中的人机协同具有可演示的系统支撑。"
        ],
        "3.2 功能需求分析": [
            "功能需求需要覆盖客户侧、商家侧和 AI 服务侧。客户侧强调使用流畅和结果可理解，商家侧强调业务处理效率和人工控制能力，AI 服务侧强调回复准确性、检索依据和结构化结果输出。三端之间的数据必须保持一致，否则接管状态、消息记录和报价单都会出现断层。"
        ],
        "3.2.1 客户端功能需求": [
            "客户端需要支持首次登录注册、商品浏览、分类查看、商品详情、会话创建、消息发送、流式回复展示、人工回复接收、推荐卡片展示和报价单查看。客户输入需求后，系统应立即显示自己的消息，并通过 SSE 接收 AI 或人工顾问的回复。若 AI 回复中带有 quote_data 数据，小程序需要隐藏原始标签，只展示可读的商品推荐卡片。",
            "客户侧还需要支持一键生成意向报价。该功能不能只在页面上模拟按钮效果，而要调用后端接口写入 quotes 和 quote_items 表。报价生成后，小程序应显示最新报价卡片，客户可以继续进入报价页面查看明细。"
        ],
        "3.2.2 商家端功能需求": [
            "商家端需要支持商品管理、会话列表、会话详情、人工回复、AI 建议生成、人工接管、工单创建、报价审核和知识库重建。会话详情页是本系统的核心工作台，商家可以看到客户消息、AI 回复、会话摘要和最新报价，也可以直接点击接管按钮切换服务模式。",
            "人工接管需求强调实时性与低干扰。商家接管后，客户侧不需要点击转人工，也不需要重新进入页面。后端通过接管状态控制 AI 静音，并把商家 staff 消息推送到小程序，使客户感知到的是服务质量提升，而不是流程中断。"
        ],
        "3.2.3 AI 服务需求": [
            "AI 服务需要根据真实商品数据回答问题，不能虚构不存在的品牌、SKU、价格和库存。系统应优先检索 retrieved_catalog 中的商品信息，再结合 FAQ 和知识片段回答。对于涉及最终报价、布线改造、零火线判断、全屋联动和上门勘测的问题，AI 应降低确定性表达，并建议人工审核。",
            "在意向报价场景中，AI 不仅要生成自然语言回复，还要输出结构化推荐数据。推荐数据以 quote_data 标签附加在 assistant_reply 末尾，其中包含 sku_id、商品名称、价格、数量和推荐原因。小程序端解析后形成商品卡片，后端再根据 sku_id 生成真实报价单。"
        ],
        "3.3 非功能需求分析": [
            "系统非功能需求主要包括可用性、实时性、安全性、可维护性和可扩展性。可用性要求小程序页面简洁，商家后台操作集中，AI 回复能够及时展示。实时性要求 SSE 流式回复和人工消息推送稳定，接管状态切换后能够立即影响后端调用逻辑。安全性要求接口根据 JWT、客户端类型和用户角色进行鉴权。",
            "可维护性要求各模块边界清晰。当前项目把模型、控制器、服务、路由和工具函数分层组织，小程序和商家 Web 也分别维护自己的 API 和页面逻辑。可扩展性要求后续可以接入更强的大模型、更完整的商品库、更细的报价规则和更复杂的订单流程。"
        ],
        "3.4 本章小结": [
            "本章从系统参与者和业务流程出发，分析了客户侧、商家侧、AI 服务侧和非功能需求。需求分析表明，系统重点不只是完成聊天功能，而是要让 AI 推荐、人工接管和报价生成形成连续流程。后续系统设计将围绕这些需求展开。"
        ],
    }
    for heading, paragraphs in req_sections.items():
        add_heading(doc, heading, heading.count(".") + 1 if heading.startswith("3.2.") else 2)
        add_paragraphs(doc, paragraphs)

    add_heading(doc, "第4章 系统设计", 1)
    add_heading(doc, "4.1 总体架构设计", 2)
    add_paragraphs(doc, [
        "系统总体架构采用分层设计。最上层是用户交互层，包括微信小程序和商家 Web 后台。小程序负责客户咨询和报价查看，商家后台负责商品维护、会话监控、人工接管和报价审核。中间层是业务接入层，基于 Node.js、Express 和 Sequelize 实现接口、鉴权、数据持久化、缓存和 SSE 事件推送。智能服务层基于 FastAPI、RAG 和 Ark 大模型接口实现 AI 回复与报价建议。数据支撑层由 MySQL、Redis 或内存缓存、ChromaDB 共同组成。",
        "在数据流向上，客户消息先进入业务后端并写入 MySQL。若会话未被人工接管，后端调用 AI 服务生成流式回复；若会话已经被商家接管，后端跳过 AI 服务，等待商家 staff 消息通过 SSE 推送至小程序。商品、SKU、FAQ 和会话历史会被 AI 服务用于检索增强，推荐结果再回到后端生成报价草稿。该架构既能支持普通 AI 导购，也能支持人工即时干预。"
    ])
    add_figure(doc, figs["architecture"], "图 4-1 系统总体架构图：采用分层设计，小程序、商家后台、业务后端、AI 服务和数据存储按照数据流向协同工作。")

    add_heading(doc, "4.2 功能模块设计", 2)
    add_paragraphs(doc, [
        "系统功能模块可以划分为客户服务模块、商家工作台模块、业务后端模块、AI 服务模块和数据管理模块。客户服务模块负责登录注册、商品浏览、聊天和报价查看。商家工作台模块负责商品管理、会话处理、人工接管、工单处理、报价审核和知识库维护。业务后端模块负责接口路由、身份校验、会话服务、消息服务、报价服务、缓存和 SSE 广播。",
        "AI 服务模块负责检索增强、提示词构造、模型调用、结果解析和意向报价数据生成。数据管理模块负责维护商家、用户、商品、SKU、会话、消息、工单、报价、订单等核心数据。各模块之间通过明确接口交互，使系统既能独立开发调试，也能在完整演示时形成连续业务闭环。"
    ])

    add_heading(doc, "4.3 数据库设计", 2)
    add_paragraphs(doc, [
        "数据库设计围绕智能家居售前业务展开。商家是商品、会话、工单、报价和订单的组织单位；客户是会话和报价的发起对象；商品与 SKU 表保存可推荐和可报价的真实业务数据；会话与消息表记录 AI 和人工顾问的沟通过程；工单、报价和订单表记录从咨询到交易的业务推进过程。",
        "新增的 is_human_taken_over 字段位于 conversations 表，用于表示当前会话是否已经被商家人工接管。该字段默认值为 false，商家点击接管按钮后改为 true。后端发送消息前会检查该字段，如果为 true，则不再调用 AI 服务。这个字段是无缝接管流程的关键状态开关。"
    ])
    add_heading(doc, "4.3.1 数据实体关系设计", 3)
    add_paragraphs(doc, [
        "ER 图按照业务边界拆分为三张，避免把所有实体挤在一张图中造成连线交叉。第一张图描述商家、员工、客户、会话和消息之间的关系，重点体现人工接管状态。第二张图描述商品、SKU、客户、报价单和报价明细之间的关系，重点体现 AI 推荐结果如何转化为报价数据。第三张图描述会话、工单、报价、订单和订单明细之间的闭环关系，体现人工审核与后续交易的衔接。",
        "ER 图中矩形表示实体，椭圆表示属性，菱形表示联系，主键属性使用下划线标注。关系线上标注 1:1、1:N 或 M:N，实体与属性均采用中文加英文对照命名，减少阅读歧义。"
    ])
    add_figure(doc, figs["er_conversation"], "图 4-2 用户会话与无缝接管 ER 图：展示商家、员工、客户、会话和消息之间的 1:N 关系，以及人工接管状态字段。")
    add_figure(doc, figs["er_quote"], "图 4-3 商品推荐与意向报价 ER 图：展示商品、SKU、报价单和报价明细之间的联系，推荐 SKU 可转化为真实报价项。")
    add_figure(doc, figs["er_order"], "图 4-4 工单报价与订单闭环 ER 图：展示会话转工单、工单生成报价、报价确认后生成订单的业务链路。")
    add_heading(doc, "4.3.2 核心数据表设计", 3)
    add_paragraphs(doc, [
        "数据库表格采用逐表说明方式展示，每张数据表先用一段文字说明用途，再给出字段结构。为避免表格过宽，表格只保留字段名、数据类型和业务说明三列。主键、外键、允许空和默认值不单独作为表格列展开，而是在字段说明中概括表达。各表 id 字段均为主键；带有 merchant_id、user_id、conversation_id、product_id、sku_id、quote_id、order_id 等命名的字段通常为外键，用于维持业务数据之间的关联。时间字段 created_at 和 updated_at 默认由数据库维护，状态字段一般设置默认值，用于描述业务流程当前阶段。",
        "本系统数据库围绕商家经营、用户身份、商品目录、智能会话、人工接管、报价生成和订单闭环进行设计。会话表 conversations 的 is_human_taken_over 字段默认值为 0，表示 AI 可以继续参与回复；商家接管后更新为 1，后端据此静音 AI。报价相关表通过 quotes 和 quote_items 表达一张报价单包含多个 SKU 明细，订单相关表通过 orders 和 order_items 表达客户确认后的交易数据。"
    ])
    database_tables = [
        {
            "caption": "表 4-1 merchants 商家表",
            "intro": "商家表用于保存入驻商家的基础资料，是后台管理、商品归属、会话归属和报价归属的上层数据。系统通过 merchant_id 将商品、员工、会话、工单、报价单和订单关联到同一个商家，保证多商家场景下的数据边界清晰。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个商家。"],
                ["name", "VARCHAR(100)", "商家名称，设置唯一约束，避免同名商家重复录入。"],
                ["contact_name", "VARCHAR(50)", "联系人姓名，允许为空，用于售后或运营联系。"],
                ["contact_phone", "VARCHAR(30)", "联系人电话，允许为空，用于后台沟通。"],
                ["address", "VARCHAR(255)", "商家地址，允许为空，记录门店或公司位置。"],
                ["status", "TINYINT", "商家状态，默认 1 表示启用，0 表示禁用。"],
                ["created_at", "DATETIME", "创建时间，默认由数据库写入当前时间。"],
                ["updated_at", "DATETIME", "更新时间，数据变化时由数据库自动更新。"],
            ],
        },
        {
            "caption": "表 4-2 users 用户表",
            "intro": "用户表同时保存客户、小程序用户、商家员工和管理员信息。系统通过 role 字段区分 customer、staff 和 admin，并通过 merchant_id 判断用户是否属于某个商家，从而支撑注册登录、后台权限和人工接管。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个用户。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表；客户可为空，员工通常绑定商家。"],
                ["role", "ENUM", "用户角色，默认 customer，用于区分客户、员工和管理员。"],
                ["nickname", "VARCHAR(50)", "用户昵称，允许为空，小程序端展示使用。"],
                ["phone", "VARCHAR(30)", "手机号，允许为空，可作为联系和注册信息。"],
                ["wechat_openid", "VARCHAR(64)", "微信 openid，允许为空，用于小程序身份绑定。"],
                ["avatar_url", "VARCHAR(255)", "头像地址，允许为空，用于前端展示。"],
                ["status", "TINYINT", "账号状态，默认 1 表示可用。"],
                ["created_at", "DATETIME", "创建时间，默认记录注册或导入时间。"],
                ["updated_at", "DATETIME", "更新时间，用户资料变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-3 user_addresses 用户地址表",
            "intro": "用户地址表用于保存客户的收货地址或安装地址。智能家居服务不仅关注商品本身，还涉及上门安装、布线和区域配送，因此地址信息会影响后续报价确认和订单履约。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一条地址。"],
                ["user_id", "BIGINT UNSIGNED", "外键，关联用户表，表示地址属于哪个客户。"],
                ["province", "VARCHAR(50)", "省份信息，允许为空。"],
                ["city", "VARCHAR(50)", "城市信息，允许为空。"],
                ["district", "VARCHAR(50)", "区县信息，允许为空。"],
                ["detail", "VARCHAR(255)", "详细地址，允许为空，记录门牌和安装位置。"],
                ["is_default", "TINYINT", "是否默认地址，默认 0 表示非默认。"],
                ["created_at", "DATETIME", "创建时间，默认由数据库生成。"],
            ],
        },
        {
            "caption": "表 4-4 brands 品牌表",
            "intro": "品牌表用于记录商家经营的智能家居品牌。商品表通过 brand_id 引用品牌，使小程序筛选、后台维护和 AI 推荐能够按照品牌维度组织商品。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个品牌。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示品牌属于哪个商家。"],
                ["name", "VARCHAR(80)", "品牌名称，同一商家下设置联合唯一约束。"],
                ["created_at", "DATETIME", "创建时间，默认记录品牌录入时间。"],
            ],
        },
        {
            "caption": "表 4-5 categories 品类表",
            "intro": "品类表用于保存商品分类层级，例如智能灯光、智能安防、传感器和网关设备。parent_id 支持父子分类，便于小程序分类浏览，也便于商家后台按品类维护商品。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个品类。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示品类归属。"],
                ["name", "VARCHAR(80)", "品类名称，同一商家下设置联合唯一约束。"],
                ["parent_id", "BIGINT UNSIGNED", "自关联外键，允许为空，用于形成父子分类。"],
                ["created_at", "DATETIME", "创建时间，默认记录品类创建时间。"],
            ],
        },
        {
            "caption": "表 4-6 products 商品表",
            "intro": "商品表保存商品 SPU 层面的信息，是商品展示、RAG 检索和 AI 推荐的基础。商品与商家、品牌、品类建立外键关系，保证推荐结果能够追溯到真实商品。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个商品。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示商品所属商家。"],
                ["brand_id", "BIGINT UNSIGNED", "外键，关联品牌表，用于品牌筛选。"],
                ["category_id", "BIGINT UNSIGNED", "外键，关联品类表，用于分类展示。"],
                ["name", "VARCHAR(120)", "商品名称，参与全文检索。"],
                ["model", "VARCHAR(80)", "商品型号，允许为空。"],
                ["description", "TEXT", "商品描述，允许为空，参与 AI 检索与推荐说明。"],
                ["status", "TINYINT", "商品状态，默认 1 表示上架或可用。"],
                ["created_at", "DATETIME", "创建时间，默认由数据库生成。"],
                ["updated_at", "DATETIME", "更新时间，商品资料变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-7 skus 规格表",
            "intro": "规格表保存商品的具体 SKU 信息，包括编码、规格参数、价格和库存。AI 生成意向报价时不会只推荐商品名称，而是要落到真实 sku_id 上，后端再根据 SKU 生成报价明细。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个 SKU。"],
                ["product_id", "BIGINT UNSIGNED", "外键，关联商品表，表示规格属于哪个商品。"],
                ["sku_code", "VARCHAR(64)", "SKU 编码，设置唯一约束，用于业务识别。"],
                ["spec", "JSON", "规格参数，允许为空，如颜色、协议和开关路数。"],
                ["price", "DECIMAL(10,2)", "销售价格，默认 0.00，报价时作为单价来源。"],
                ["stock", "INT", "库存数量，默认 0，用于判断可推荐性。"],
                ["status", "TINYINT", "规格状态，默认 1 表示可用。"],
                ["created_at", "DATETIME", "创建时间，默认由数据库生成。"],
                ["updated_at", "DATETIME", "更新时间，规格数据变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-8 product_images 商品图片表",
            "intro": "商品图片表用于保存商品展示图地址和排序信息。小程序商品列表、详情页和 AI 推荐卡片都需要图片辅助展示，图片表与商品表一对多关联。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一张图片。"],
                ["product_id", "BIGINT UNSIGNED", "外键，关联商品表，表示图片属于哪个商品。"],
                ["url", "VARCHAR(255)", "图片地址，用于小程序和后台展示。"],
                ["sort_no", "INT", "排序号，默认 0，控制多图展示顺序。"],
                ["created_at", "DATETIME", "创建时间，默认记录图片上传时间。"],
            ],
        },
        {
            "caption": "表 4-9 conversations 会话表",
            "intro": "会话表记录客户与 AI、商家之间的一次咨询过程，是人机协同功能的核心表。新增 is_human_taken_over 字段后，后端可以判断当前会话是否已经由人工接管，并决定是否继续调用 AI 服务。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一次会话。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示会话服务方。"],
                ["user_id", "BIGINT UNSIGNED", "外键，关联客户用户，表示会话发起人。"],
                ["status", "ENUM", "会话状态，默认 active，可变为 handoff 或 closed。"],
                ["is_human_taken_over", "TINYINT(1)", "人工接管标记，默认 0；为 1 时后端静音 AI。"],
                ["summary", "TEXT", "会话摘要，允许为空，可保存 AI 生成的需求概括。"],
                ["created_at", "DATETIME", "创建时间，默认记录会话开始时间。"],
                ["updated_at", "DATETIME", "更新时间，会话状态变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-10 messages 消息表",
            "intro": "消息表保存会话中的每一条聊天内容。sender 字段区分客户、AI、员工和系统消息，meta 字段可保存意图、置信度和检索结果等扩展信息，是流式对话与人工回复回放的依据。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一条消息。"],
                ["conversation_id", "BIGINT UNSIGNED", "外键，关联会话表，表示消息属于哪个会话。"],
                ["sender", "ENUM", "发送方，可取 user、ai、staff 或 system。"],
                ["content", "TEXT", "消息正文，保存客户问题、AI 回复或人工回复。"],
                ["meta", "JSON", "扩展信息，允许为空，可保存意图和检索上下文。"],
                ["created_at", "DATETIME", "创建时间，默认记录消息写入时间。"],
            ],
        },
        {
            "caption": "表 4-11 tickets 工单表",
            "intro": "工单表用于承接需要人工处理的复杂需求，例如报价、户型判断、AI 置信度不足或售后咨询。工单与会话、商家和被分配员工关联，使聊天问题可以进入后台跟进流程。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一个工单。"],
                ["conversation_id", "BIGINT UNSIGNED", "外键，关联会话表，表示工单来源。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示处理方。"],
                ["assigned_to", "BIGINT UNSIGNED", "外键，允许为空，表示分配给哪个员工。"],
                ["status", "ENUM", "工单状态，默认 open，可流转为处理中或已关闭。"],
                ["reason", "VARCHAR(255)", "触发原因，允许为空，如报价或复杂户型。"],
                ["payload", "JSON", "扩展数据，允许为空，可保存需求摘要和 AI 建议。"],
                ["created_at", "DATETIME", "创建时间，默认记录工单生成时间。"],
                ["updated_at", "DATETIME", "更新时间，工单状态变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-12 quotes 报价单表",
            "intro": "报价单表保存报价主数据，是 AI 意向推荐进入交易闭环的关键表。AI 或客户触发生成报价时，系统先写入 draft 状态，商家审核后再调整为发送、接受或拒绝等状态。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一张报价单。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示报价归属。"],
                ["user_id", "BIGINT UNSIGNED", "外键，关联客户用户，表示报价对象。"],
                ["conversation_id", "BIGINT UNSIGNED", "外键，允许为空，关联来源会话。"],
                ["ticket_id", "BIGINT UNSIGNED", "外键，允许为空，关联来源工单。"],
                ["status", "ENUM", "报价状态，默认 draft，可变为 sent、accepted 或 rejected。"],
                ["total_amount", "DECIMAL(12,2)", "报价总金额，默认 0.00，由明细汇总得到。"],
                ["remark", "VARCHAR(255)", "报价备注，允许为空，记录商家说明。"],
                ["created_at", "DATETIME", "创建时间，默认记录报价生成时间。"],
                ["updated_at", "DATETIME", "更新时间，报价调整时自动维护。"],
            ],
        },
        {
            "caption": "表 4-13 quote_items 报价明细表",
            "intro": "报价明细表记录一张报价单中包含的具体 SKU、数量、单价和行金额。它把 AI 推荐结果中的商品卡片转化为可审核、可计算的结构化报价数据。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一条报价明细。"],
                ["quote_id", "BIGINT UNSIGNED", "外键，关联报价单表，表示明细所属报价。"],
                ["sku_id", "BIGINT UNSIGNED", "外键，关联 SKU 表，表示实际报价规格。"],
                ["quantity", "INT", "数量，默认 1，可由 AI 建议或商家调整。"],
                ["unit_price", "DECIMAL(10,2)", "单价，默认 0.00，通常来自 SKU 价格。"],
                ["line_amount", "DECIMAL(12,2)", "行金额，默认 0.00，由单价和数量计算。"],
                ["created_at", "DATETIME", "创建时间，默认记录明细生成时间。"],
            ],
        },
        {
            "caption": "表 4-14 orders 订单表",
            "intro": "订单表保存客户确认报价后的订单主数据，表示咨询和报价已经进入交易阶段。订单可从报价单转化而来，也保留订单号、状态和金额，便于后续付款、配送、安装和完成确认。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一张订单。"],
                ["merchant_id", "BIGINT UNSIGNED", "外键，关联商家表，表示订单归属。"],
                ["user_id", "BIGINT UNSIGNED", "外键，关联客户用户，表示下单人。"],
                ["quote_id", "BIGINT UNSIGNED", "外键，允许为空，关联来源报价单。"],
                ["order_no", "VARCHAR(40)", "订单号，设置唯一约束，用于业务查询。"],
                ["status", "ENUM", "订单状态，默认 pending，可流转为付款、发货、安装和完成等状态。"],
                ["total_amount", "DECIMAL(12,2)", "订单总金额，默认 0.00。"],
                ["created_at", "DATETIME", "创建时间，默认记录订单生成时间。"],
                ["updated_at", "DATETIME", "更新时间，订单状态变化时自动维护。"],
            ],
        },
        {
            "caption": "表 4-15 order_items 订单明细表",
            "intro": "订单明细表保存订单中实际购买的 SKU 明细。它延续报价明细中的商品规格、数量和金额信息，为后续库存扣减、安装交付和订单核对提供依据。",
            "rows": [
                ["id", "BIGINT UNSIGNED", "主键，自增生成，唯一标识一条订单明细。"],
                ["order_id", "BIGINT UNSIGNED", "外键，关联订单表，表示明细所属订单。"],
                ["sku_id", "BIGINT UNSIGNED", "外键，关联 SKU 表，表示实际购买规格。"],
                ["quantity", "INT", "购买数量，默认 1。"],
                ["unit_price", "DECIMAL(10,2)", "成交单价，默认 0.00。"],
                ["line_amount", "DECIMAL(12,2)", "明细金额，默认 0.00。"],
                ["created_at", "DATETIME", "创建时间，默认记录明细生成时间。"],
            ],
        },
    ]
    for item in database_tables:
        add_paragraphs(doc, [item["intro"]])
        add_simple_table(doc, item["caption"], ["字段名", "数据类型", "业务说明"], item["rows"])

    add_heading(doc, "4.4 关键流程设计", 2)
    add_paragraphs(doc, [
        "关键流程设计是本文系统特色的集中体现。系统并不只让 AI 自动回复，也不只把客户转给人工，而是允许商家在 AI 服务过程中主动介入，并让客户侧保持连续体验。另一个流程则把 AI 推荐结果转化为报价卡片和真实报价单，使模型输出不再停留在文本层面。"
    ])
    add_heading(doc, "4.4.1 无缝劫持式实时人工接管流程", 3)
    add_paragraphs(doc, [
        "无缝接管流程由接管状态、后端拦截和 SSE 推送三部分组成。商家在 Vue 后台会话详情页看到 AI 和客户的聊天记录，点击接管按钮后，前端调用 PATCH /web/conversations/:id/human-takeover 接口，后端把 conversations.is_human_taken_over 更新为 true。如果原会话仍处于 active 状态，系统同时将其状态调整为 handoff，表示该会话已经进入人工关注阶段。",
        "客户继续发送消息时，小程序仍然调用原有的 messages/stream 接口。后端先保存客户消息，再检查 is_human_taken_over 字段。如果字段为 true，后端直接返回 human_takeover 事件并结束本次 AI 流，不再调用 Python AI 服务。商家在后台输入人工回复后，addMerchantMessage 会保存 staff 消息，并通过会话事件 SSE 广播给小程序端。客户侧收到 staff_message 后直接追加到聊天列表，从体验上看只是顾问回复接上了 AI 对话。"
    ])
    add_figure(doc, figs["flow_takeover"], "图 4-5 无缝接管关键流程图：商家接管后 AI 被静音，人工消息通过 SSE 推送到小程序端。")
    add_heading(doc, "4.4.2 基于 RAG 的意向报价卡片流程", 3)
    add_paragraphs(doc, [
        "意向报价卡片流程从客户自然语言需求开始。客户提出类似 3000 元左右客厅智能灯光方案的需求后，AI 服务读取会话上下文，并检索商品库、SKU、FAQ 和知识片段。模型生成 assistant_reply 时，会同步生成 recommended_items。服务端会把推荐 SKU 转换为 quote_data 标签，标签中包含 sku_id、商品名称、SKU 编码、价格、数量和推荐原因。",
        "小程序端接收流式 AI 回复时，会使用正则提取 quote_data 标签并隐藏原始 JSON，只向客户展示可读的意向方案清单。客户点击一键生成意向报价后，小程序调用 POST /mp/conversations/:id/intent-quote 接口，后端根据 sku_id 查询真实 SKU 价格，写入 quotes 和 quote_items 表，生成 draft 报价单。商家随后可以在后台审核和调整报价，使 AI 推荐结果真正进入交易流程。"
    ])
    add_figure(doc, figs["flow_quote"], "图 4-6 意向报价卡片关键流程图：AI 推荐数据被小程序解析为卡片，并一键生成真实草稿报价单。")
    add_heading(doc, "4.5 本章小结", 2)
    add_paragraphs(doc, [
        "本章完成系统设计说明。总体架构图展示了多端、多服务和多数据源之间的协同关系；分组 ER 图说明了会话接管、商品报价和订单闭环的核心实体关系；核心数据表以简化方式列出主要字段；关键流程图重点突出无缝人工接管和意向报价卡片两个特色功能。"
    ])

    add_heading(doc, "第5章 系统实现", 1)
    impl_sections = {
        "5.1 微信小程序端实现": ["微信小程序端主要由商品页面、聊天页面、报价页面和登录页面组成。聊天页是本次功能优化的重点，chat.js 增加了 quote_data 解析、意向报价生成和会话事件 SSE 监听。页面收到 AI 回复后，会把隐藏 JSON 从文本中剥离出来，并在聊天气泡下方渲染意向方案清单。"],
        "5.1.1 登录与首页实现": ["登录模块通过本地会话信息和后端认证接口维护用户状态。用户首次进入系统时可以完成注册登录，后续页面通过 getSession 获取 token、merchantId 和用户信息。首页与商品列表会根据 merchant_id 获取商品和分类，图片工具会对无效图片地址进行兜底处理，避免正式演示时出现空白图片。"],
        "5.1.2 商品查询与详情实现": ["商品查询通过小程序端 request 工具访问 /mp/products 和 /mp/products/categories 接口。后端对商品和分类接口加入缓存策略，减少重复查询压力。商品详情页展示商品名称、品牌、分类、规格、价格和图片，为 AI 推荐和意向报价提供可理解的商品基础。"],
        "5.1.3 会话、接管与报价卡片实现": ["聊天页发送消息时优先调用流式接口，页面先追加本地客户消息，再显示 AI 打字机占位。若收到 delta 事件，页面逐步拼接回复；若收到 persisted 事件，页面用数据库中的 AI 消息替换占位内容；若收到 human_takeover 事件，页面移除 AI 占位并等待人工消息。会话事件 SSE 会持续监听 staff_message，商家后台人工回复后，小程序立即追加顾问消息。quote_data 卡片则通过 generateIntentQuote 调用后端生成真实草稿报价单。"],
        "5.2 商家 Web 后台实现": ["商家 Web 后台基于 Vue 3 和 Element Plus 实现，包含仪表盘、商品管理、会话详情、工单管理、报价管理和知识库管理。会话详情页是人机协同的重要入口，页面显示客户信息、会话状态、最新报价、消息时间线、人工回复框和 AI 建议区域。"],
        "5.2.1 工作台与商品管理实现": ["工作台用于展示业务概览，商品管理用于维护产品名称、型号、分类、品牌、SKU、价格和库存。商品数据的准确性直接影响 AI 推荐质量，因为 AI 服务会优先检索数据库中的真实商品。商家维护商品后，可以通过知识库重建接口刷新检索数据，使后续回答更贴近实际商品库。"],
        "5.2.2 会话监控与无缝接管实现": ["会话详情页新增接管此会话按钮，点击后调用 setConversationHumanTakeover 接口。页面会展示人工接管中标签，并定时刷新消息，方便商家观察客户后续输入。人工回复仍然通过原有 createConversationMessage 接口写入 messages 表，但后端会把 staff 消息广播给小程序端，从而实现电脑后台回复、手机端实时显示。"],
        "5.2.3 报价审核与知识库管理实现": ["报价审核模块允许商家查看 AI 生成或客户触发的草稿报价，并根据现场安装、预算和库存调整数量与备注。知识库管理模块用于重建 RAG 索引，使商品文档、FAQ 和私有资料能够参与 AI 检索。这样 AI 生成的意向报价不是孤立结果，而是可以进入人工审核和业务确认流程。"],
        "5.3 业务后端实现": ["业务后端采用控制器、服务、模型和工具函数分层实现。控制器负责接收请求和返回响应，服务层负责业务判断，模型层通过 Sequelize 映射 MySQL 表，工具层负责 SSE、缓存和错误处理。新增接管与意向报价功能都尽量复用已有会话和报价服务，减少重复逻辑。"],
        "5.3.1 路由与权限控制实现": ["后端路由分为小程序端和商家端。小程序端接口要求 client 为 mp 且角色为 customer，商家端接口要求 client 为 web 且角色为 staff 或 admin。接管接口只放在 web 路由下，意向报价接口只放在 mp 路由下，并且都会校验会话归属，避免跨用户或跨商家访问。"],
        "5.3.2 会话、SSE 与报价服务实现": ["conversation.service.js 中的 addCustomerMessage 会保存客户消息并检查 is_human_taken_over。若未接管，则继续调用 AI；若已接管，则跳过 AI。addMerchantMessage 在保存 staff 消息后调用 broadcastConversationEvent，把消息推送给订阅该会话的小程序连接。quote.service.js 新增 generateIntentQuoteFromMiniProgram，根据客户会话和推荐 SKU 生成 draft 报价单。"],
        "5.4 AI 服务实现": ["AI 服务的核心是根据真实数据生成可落地回复。service.py 会读取会话、商品、FAQ 和 RAG 结果，构造模型提示词并解析 JSON 输出。若模型不可用或结果异常，系统会使用规则兜底生成推荐清单，保证演示流程不中断。"],
        "5.4.1 检索增强生成实现": ["检索增强生成过程先根据最近会话消息计算查询文本，再从 FAQ、商品目录和向量知识库中筛选相关内容。商品检索优先关注名称、型号、描述、品牌和分类，报价推荐则强调 SKU、价格、库存和互补品类。为了减少环境依赖问题，RAG 嵌入函数使用纯 Python 哈希向量兜底，使 AI 服务在本地环境中更容易启动。"],
        "5.4.2 回复建议与意向报价数据实现": ["AI 回复要求输出 assistant_reply、summary、intent、confidence、should_handoff、recommended_items 和 references。新增逻辑会根据 recommended_items 和检索到的商品目录拼接 quote_data 标签。该标签不会直接展示给客户，而是由小程序解析为推荐卡片。这样 AI 回复既有人可读文本，也有机器可处理的数据。"],
        "5.5 本章小结": ["本章从小程序、商家后台、业务后端和 AI 服务四个层面说明了系统实现。最新代码已经把无缝人工接管和意向报价卡片做成端到端功能，覆盖数据库字段、接口、SSE 推送、前端按钮、卡片渲染和报价落库。"]
    }
    for heading, paragraphs in impl_sections.items():
        level = 3 if heading.count(".") >= 2 else 2
        add_heading(doc, heading, level)
        add_paragraphs(doc, paragraphs)

    add_heading(doc, "第6章 系统测试", 1)
    test_sections = {
        "6.1 测试环境与方法": ["测试环境包括本地 MySQL 数据库、Node.js 后端、FastAPI AI 服务、Vue 商家后台和微信开发者工具。测试方法采用接口测试、页面操作测试和流程联调相结合的方式。重点验证新增字段是否成功写入数据库、接管接口是否生效、SSE 是否能够推送人工消息、quote_data 是否能够被小程序解析、意向报价是否能够写入真实报价表。"],
        "6.2 功能测试": ["功能测试按照业务流程展开，从客户登录、商品查看、会话创建、AI 流式回复，到商家接管、人工回复、意向报价生成和报价查看逐项验证。测试过程中关注页面状态、数据库记录和接口返回是否一致。"],
        "6.2.1 商品与会话流程测试": ["商品流程测试验证小程序能正常获取商品列表、分类和详情，并能处理无效图片兜底。会话流程测试验证客户发送消息后，messages 表会新增 user 消息，AI 流式回复正常返回 delta 与 persisted 事件，页面能够用数据库消息替换本地占位。"],
        "6.2.2 无缝接管流程测试": ["接管流程测试在电脑端打开商家会话详情页，在手机端打开小程序聊天页。商家点击接管此会话后，数据库字段 is_human_taken_over 更新为 1。客户再次发送消息时，后端返回 human_takeover 事件，不调用 AI 服务。商家发送人工回复后，小程序通过会话事件 SSE 收到 staff_message 并追加到聊天列表。"],
        "6.2.3 意向报价流程测试": ["意向报价测试使用客厅智能灯光等需求触发 AI 推荐。AI 回复中包含 quote_data 标签，小程序隐藏标签并展示意向方案清单。点击一键生成意向报价后，后端根据 sku_id 写入 quotes 和 quote_items 表，并返回 draft 报价单。小程序最新报价卡片随即更新，商家后台可继续审核该报价。"],
        "6.3 AI 结果测试": ["AI 结果测试关注回复是否基于真实商品、推荐清单是否包含互补设备、是否避免同类商品堆叠，以及复杂问题是否倾向人工审核。由于系统引入 RAG 检索和规则兜底，即使大模型接口临时不可用，系统也能根据商品库生成基础推荐，保证演示流程有稳定结果。"],
        "6.4 兼容性与性能分析": ["兼容性测试主要关注小程序端 SSE 分片接收、商家后台构建和 AI 服务启动。性能方面，商品列表和分类接口通过缓存减少数据库压力，AI 回复通过流式输出改善等待体验，人工接管通过状态字段直接短路 AI 调用，能够减少不必要的模型请求。"],
        "6.5 本章小结": ["测试结果表明，系统主要功能能够正常运行，新增的人机接管和意向报价卡片流程具备可演示性。系统仍需在真实部署环境中继续观察并发连接、长连接稳定性和大模型响应质量，但当前实现已经满足毕业设计展示与论文论证需求。"],
    }
    for heading, paragraphs in test_sections.items():
        level = 3 if heading.count(".") >= 2 else 2
        add_heading(doc, heading, level)
        add_paragraphs(doc, paragraphs)
    add_simple_table(doc, "表 6-1 关键功能测试结果", ["测试项", "测试内容", "测试结果"], [
        ["AI 流式对话", "客户发送普通咨询，后端返回 delta 与 persisted 事件。", "通过"],
        ["无缝人工接管", "商家点击接管后客户继续发送消息，AI 不再回复。", "通过"],
        ["人工消息推送", "商家发送 staff 消息，小程序通过 SSE 实时追加。", "通过"],
        ["意向报价卡片", "AI 回复包含 quote_data，小程序解析并渲染卡片。", "通过"],
        ["报价单生成", "点击一键生成意向报价，写入 quotes 与 quote_items。", "通过"],
    ])

    add_heading(doc, "结论", 1)
    add_paragraphs(doc, [
        "本文基于当前项目代码，设计并实现了一套面向智能家居售前服务的人机协同 AI 导购小程序系统。系统以微信小程序作为客户入口，以 Vue 商家后台作为业务工作台，以 Node.js 后端和 FastAPI AI 服务作为核心支撑，结合 MySQL、Redis 和 ChromaDB 完成商品、会话、工单、报价和知识检索数据管理。系统能够支持客户登录注册、商品浏览、AI 流式对话、人工接管、意向报价生成和商家审核等主要流程。",
        "系统的主要特色体现在两个方面。第一，无缝劫持式实时人工接管使商家能够主动介入 AI 会话，通过 is_human_taken_over 字段控制 AI 静音，并通过 SSE 把人工回复实时推送给小程序端。第二，基于 RAG 的意向报价单智能生成卡片使 AI 推荐结果转化为结构化业务数据，客户可以直接在聊天气泡下方查看商品清单并生成真实报价草稿。两个特色共同体现了 AI 与人工顾问协同完成售前服务的设计思路。",
        "系统仍存在可以改进的地方。当前意向报价主要依赖商品 SKU 标价，还没有完整考虑施工费、辅材费、区域差异和促销规则；人工接管的在线状态和消息已读状态也可以继续细化；RAG 知识库可以加入更丰富的安装案例和历史成交方案。后续可继续接入更完善的报价规则引擎、消息队列、在线客服排班和多模型评估机制，使系统更适合真实商用部署。"
    ])

    add_heading(doc, "参考文献", 1)
    refs = [
        "[1] Lewis P, Perez E, Piktus A, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks[C]//Advances in Neural Information Processing Systems. 2020, 33: 9459-9474.",
        "[2] 腾讯. 微信开放文档: 小程序框架[EB/OL]. [2026-04-27]. https://developers.weixin.qq.com/miniprogram/dev/framework/.",
        "[3] MDN Web Docs. Server-sent events[EB/OL]. [2026-04-27]. https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events.",
        "[4] Vue.js Team. Introduction[EB/OL]. [2026-04-27]. https://vuejs.org/guide/introduction.html.",
        "[5] Element Plus Team. Design[EB/OL]. [2026-04-27]. https://element-plus.org/en-US/guide/design.html.",
        "[6] OpenJS Foundation. Node.js Documentation[EB/OL]. [2026-04-27]. https://nodejs.org/api/documentation.html.",
        "[7] Express.js. Express routing[EB/OL]. [2026-04-27]. https://expressjs.com/en/guide/routing.html.",
        "[8] Sequelize. Model Basics[EB/OL]. [2026-04-27]. https://sequelize.org/docs/v6/core-concepts/model-basics/.",
        "[9] FastAPI. FastAPI Documentation[EB/OL]. [2026-04-27]. https://fastapi.tiangolo.com/.",
        "[10] Oracle. MySQL 8.0 Reference Manual[EB/OL]. [2026-04-27]. https://dev.mysql.com/doc/refman/8.0/en/.",
        "[11] Redis. Redis Documentation[EB/OL]. [2026-04-27]. https://redis.io/docs/latest/.",
        "[12] Chroma. Introduction - Chroma Docs[EB/OL]. [2026-04-27]. https://docs.trychroma.com/docs/overview/introduction.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(p, 17, 3, 0)
        for r in p.runs:
            set_run_font(r, "宋体", 10.5)

    add_heading(doc, "谢辞", 1)
    add_paragraphs(doc, [
        "本论文和系统开发工作能够完成，离不开指导教师在选题、系统设计、论文结构和格式规范方面的耐心指导。老师对软件开发类论文的章节要求、系统实现描述和测试验证提出了许多具体建议，使本文能够从单纯功能说明逐步完善为较完整的工程实践论文。",
        "同时感谢同学和家人在开发与调试过程中给予的帮助。系统涉及小程序、Web 后台、业务后端、AI 服务和数据库多个部分，开发过程中遇到过接口联调、流式回复、图片展示、报价生成和文档排版等问题。通过持续修改和验证，最终形成了当前版本。今后仍需继续学习软件工程、人工智能应用和系统部署相关知识，不断提升项目的稳定性和实用价值。"
    ])

    add_heading(doc, "附录1 关键模块说明", 1)
    add_paragraphs(doc, [
        "无缝接管相关代码主要位于 backend/src/models/conversation.js、backend/src/services/conversation.service.js、backend/src/controllers/conversation.controller.js、backend/src/utils/sse.js、frontend/web-merchant/src/views/ConversationDetailView.vue 和 frontend/wechat-miniprogram/pages/chat/chat.js。核心逻辑是写入 is_human_taken_over 状态，并通过 SSE 广播 staff 消息。",
        "意向报价卡片相关代码主要位于 ai-service/app/prompts.py、ai-service/app/service.py、frontend/wechat-miniprogram/pages/chat/chat.js、frontend/wechat-miniprogram/pages/chat/chat.wxml、backend/src/services/quote.service.js 和 backend/src/controllers/quote.controller.js。核心逻辑是生成 quote_data、解析商品卡片并写入草稿报价单。"
    ])


def save_as_doc_and_pdf(docx_path: Path, doc_path: Path, pdf_path: Path):
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        document = word.Documents.Open(str(docx_path))
        document.TrackRevisions = False
        try:
            if document.Revisions.Count:
                document.AcceptAllRevisionsShown()
        except Exception:
            pass

        document.PageSetup.OddAndEvenPagesHeaderFooter = True
        if document.Sections.Count >= 3:
            body_section = document.Sections(3)
            body_section.Headers(1).Range.Text = HEADER_ODD
            body_section.Headers(3).Range.Text = HEADER_EVEN
            for header_index in [1, 3]:
                header = body_section.Headers(header_index)
                header.Range.ParagraphFormat.Alignment = 1
                header.Range.Font.NameFarEast = "宋体"
                header.Range.Font.Name = "Times New Roman"
                header.Range.Font.Size = 10.5

        document.Repaginate()
        if document.TablesOfContents.Count:
            document.TablesOfContents(1).Update()
        document.Fields.Update()
        document.Save()
        document.SaveAs(str(doc_path), FileFormat=0)
        document.ExportAsFixedFormat(str(pdf_path), 17)
        document.Close(False)
    finally:
        try:
            word.Quit()
        except Exception:
            pass


def render_preview(pdf_path: Path):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for old_preview in PREVIEW_DIR.glob("page_*.png"):
        old_preview.unlink()
    pdf = fitz.open(str(pdf_path))
    for page_num in [1, 3, 6, 9, 12, 18, 24, min(pdf.page_count, 35)]:
        if page_num < 1 or page_num > pdf.page_count:
            continue
        page = pdf.load_page(page_num - 1)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), alpha=False)
        pix.save(str(PREVIEW_DIR / f"page_{page_num}.png"))
    pdf.close()


def main():
    figs = create_figures()
    doc = Document(str(INPUT_DOCX))
    update_abstract(doc)
    remove_body(doc)
    build_body(doc, figs)
    doc.save(str(OUTPUT_DOCX))
    save_as_doc_and_pdf(OUTPUT_DOCX, OUTPUT_DOC, OUTPUT_PDF)
    render_preview(OUTPUT_PDF)
    cn_len = sum(len(x.replace(" ", "")) for x in CN_ABSTRACT)
    print(f"Chinese abstract length: {cn_len}")
    print(OUTPUT_DOCX)
    print(OUTPUT_DOC)
    print(OUTPUT_PDF)


if __name__ == "__main__":
    main()
