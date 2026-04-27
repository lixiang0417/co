from __future__ import annotations

import re
from pathlib import Path

import fitz
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont
import win32com.client as win32


ROOT = Path(__file__).resolve().parents[2]
INPUT_DOCX = ROOT / "output" / "doc" / "attachment2_modified.docx"
OUTPUT_DIR = ROOT / "output" / "doc"
OUTPUT_DOCX = OUTPUT_DIR / "毕业论文格式范本-格式规范版.docx"
OUTPUT_DOC = OUTPUT_DIR / "毕业论文格式范本-格式规范版.doc"
OUTPUT_PDF = OUTPUT_DIR / "毕业论文格式范本-格式规范版.pdf"
PREVIEW_DIR = OUTPUT_DIR / "preview_spec"
FIG_DIR = OUTPUT_DIR / "figures"
FLOW_DIALOG = FIG_DIR / "flow_dialog_handoff.png"
FLOW_QUOTE = FIG_DIR / "flow_quote_review.png"
ARCH_FIG = FIG_DIR / "system_architecture.png"
ER_FIG = FIG_DIR / "database_er.png"
SQL_FILE = ROOT / "database" / "init.sql"
FONT_PATH = Path(r"C:\Windows\Fonts\simsun.ttc")
HEADER_ODD = "人机协同的智能家居定制小程序系统"
HEADER_EVEN = "福州大学至诚学院本科生毕业设计(论文)"


CN_TITLE = "基于人机协同与检索增强生成的智能家居 AI 导购系统设计与实现"
EN_TITLE = "Design and Implementation of a Human-Machine Collaborative Smart Home AI Shopping Guide System Based on Retrieval-Augmented Generation"

CN_ABSTRACT = [
    "智能家居行业正在从单品销售转向场景化服务，客户关注点也由价格询问延伸到空间规划、设备兼容、布线条件、联动策略和预算控制。咨询链路更长，信息更杂，服务速度却要更快。传统售前模式多依赖人工经验，常见问题包括回复口径不统一、接待高峰阶段响应滞后、报价整理周期偏长、复杂需求难以及时衔接设计人员。围绕这一现实问题，本文结合现有项目代码，设计并实现了一套面向智能家居商家的定制化导购小程序系统。系统把客户入口、商家工作台、业务后端和 AI 服务组织为统一流程，使咨询、推荐、转人工、报价审核能够连续流转。",
    "系统以微信小程序作为客户触点，以 Vue 3 和 Element Plus 作为商家 Web 后台界面，以 Node.js 和 Express 承担业务后端，以 FastAPI 承担 AI 服务层，并以 MySQL 和 ChromaDB 共同支撑结构化数据与知识检索。当前代码已实现小程序首次注册与登录、商品浏览、会话创建、SSE 流式 AI 回复、转人工工单、报价草稿生成、人工审核报价、知识库重建索引，以及基于 Redis 或内存方案的缓存扩展。系统在回复生成阶段会结合商品数据、FAQ 文档和历史消息进行检索增强，在复杂问题场景下自动转入人工处理，避免模型脱离真实业务数据给出过度确定的结论。",
    "论文围绕需求分析、系统设计、系统实现和系统测试展开，重点说明多端协同架构、核心数据模型、关键流程和主要实现方式。结果表明，该系统能够较好地连接商品库、会话记录、工单信息和报价数据，适用于智能家居售前咨询与初步方案整理场景，也为软件开发类毕业设计提供了较完整的工程化实现样例。"
]

EN_ABSTRACT = [
    "The smart home industry is moving from single product sales to scenario oriented service, and customer concerns now extend from simple price inquiry to space planning, device compatibility, wiring conditions, linkage strategy and budget control. The consultation chain becomes longer, while the response speed is expected to remain high. Traditional presales work relies heavily on manual experience, which often leads to inconsistent answers, slow response during peak periods, long quotation preparation time and weak coordination for complex requirements. To address these problems, this paper designs and implements a customized smart home shopping guide mini program based on the current project codebase. The system connects the customer entry, merchant console, business backend and AI service into one continuous workflow so that consultation, recommendation, handoff and quotation review can proceed in sequence.",
    "The system uses WeChat Mini Program as the customer interface, Vue 3 with Element Plus as the merchant web console, Node.js with Express as the business backend, and FastAPI as the AI service layer. MySQL stores structured business data and ChromaDB supports retrieval augmented generation. The current codebase already provides first time user registration and login, product browsing, conversation creation, SSE based streaming AI replies, handoff ticket creation, draft quotation generation, manual quotation review, knowledge base reindexing, and cache extension based on Redis or in memory fallback. During reply generation, the system retrieves related product records, FAQ knowledge and conversation history, then combines them with the large model output. When the problem becomes complex, the workflow automatically moves to human service so that the model will not produce overly certain conclusions beyond verified business facts.",
    "This paper discusses the project through requirement analysis, system design, implementation and testing, with emphasis on the multi end collaborative architecture, core data model, key workflows and practical implementation details. The result shows that the system can effectively connect product data, conversation records, ticket information and quotation data. It is suitable for smart home presales consultation and preliminary solution preparation, and it also serves as a relatively complete engineering case for software development oriented graduation projects."
]

KEYWORDS_CN = "关键词：智能家居、小程序、检索增强生成、人机协同、流式对话、报价审核"
KEYWORDS_EN = "Key Words: smart home, mini program, retrieval augmented generation, human machine collaboration, streaming conversation, quotation review"

TABLE_SUMMARIES = {
    "merchants": ("商家基础信息", "users、brands、categories、products、conversations、tickets、quotes、orders"),
    "users": ("用户与员工账号", "merchants、user_addresses、conversations、tickets、quotes、orders"),
    "user_addresses": ("客户收货与安装地址", "users"),
    "brands": ("品牌信息", "merchants、products"),
    "categories": ("商品分类层级", "merchants、categories、products"),
    "products": ("商品主数据", "merchants、brands、categories、skus、product_images"),
    "skus": ("规格级价格与库存", "products、quote_items、order_items"),
    "product_images": ("商品展示图片", "products"),
    "conversations": ("客户咨询会话", "merchants、users、messages、tickets、quotes"),
    "messages": ("会话消息记录", "conversations"),
    "tickets": ("转人工工单", "conversations、merchants、users、quotes"),
    "quotes": ("报价单主表", "merchants、users、conversations、tickets、quote_items、orders"),
    "quote_items": ("报价明细", "quotes、skus"),
    "orders": ("订单主表", "merchants、users、quotes、order_items"),
    "order_items": ("订单明细", "orders、skus"),
}

FIELD_DESCRIPTIONS = {
    "id": "主键编号",
    "merchant_id": "所属商家编号",
    "name": "名称",
    "contact_name": "联系人姓名",
    "contact_phone": "联系人电话",
    "address": "联系地址",
    "status": "状态字段",
    "created_at": "创建时间",
    "updated_at": "更新时间",
    "role": "用户角色",
    "nickname": "显示昵称",
    "phone": "联系电话",
    "wechat_openid": "微信唯一标识",
    "avatar_url": "头像地址",
    "user_id": "客户编号",
    "province": "省份",
    "city": "城市",
    "district": "区县",
    "detail": "详细地址",
    "is_default": "默认地址标记",
    "parent_id": "上级分类编号",
    "brand_id": "品牌编号",
    "category_id": "分类编号",
    "model": "产品型号",
    "description": "产品描述",
    "product_id": "产品编号",
    "sku_code": "规格编码",
    "spec": "规格参数",
    "price": "销售价格",
    "stock": "库存数量",
    "url": "图片地址",
    "sort_no": "排序序号",
    "summary": "会话摘要",
    "conversation_id": "会话编号",
    "sender": "发送方类型",
    "content": "消息内容",
    "meta": "扩展元数据",
    "assigned_to": "分配员工编号",
    "reason": "转人工原因",
    "payload": "工单附加数据",
    "ticket_id": "关联工单编号",
    "total_amount": "总金额",
    "remark": "备注信息",
    "quote_id": "报价单编号",
    "sku_id": "规格编号",
    "quantity": "数量",
    "unit_price": "单价",
    "line_amount": "行金额",
    "order_no": "订单编号",
    "order_id": "订单编号",
}

REFERENCE_LINES = [
    "[1] 中国智能家居产业联盟. 中国智能家居生态发展白皮书 2024[R]. 2024.",
    "[2] Lewis P, Perez E, Piktus A, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks[J]. Advances in Neural Information Processing Systems, 2020, 33: 9459-9474.",
    "[3] 刘知远, 李晓明, 车万翔. 大语言模型研究进展综述[J]. 中文信息学报, 2024, 38: 1-17.",
    "[4] 张华. 微信小程序开发从入门到实战[M]. 北京: 清华大学出版社, 2023.",
    "[5] 李雷. Node.js 后端开发实战[M]. 北京: 电子工业出版社, 2022.",
    "[6] 陈明. 软件系统分析与设计实践[M]. 北京: 机械工业出版社, 2023.",
    "[7] FastAPI. FastAPI Documentation[EB/OL].",
    "[8] Node.js. Node.js Documentation[EB/OL].",
    "[9] Express.js. Express Guide[EB/OL].",
    "[10] Vue.js. Vue.js Documentation[EB/OL].",
    "[11] Sequelize. Sequelize Documentation[EB/OL].",
    "[12] Oracle. MySQL 8.0 Reference Manual[EB/OL].",
    "[13] 火山引擎. 火山方舟开发文档[EB/OL].",
    "[14] 微信开放平台. 微信小程序开发文档[EB/OL].",
]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size=size, index=0)


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for char in text:
        candidate = current + char
        if text_size(draw, candidate, font)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = char
    if current:
        lines.append(current)
    return lines


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: str = "#16352f",
    line_gap: int = 10,
) -> None:
    x1, y1, x2, y2 = box
    lines: list[str] = []
    for part in text.split("\n"):
        lines.extend(wrap_text(draw, part, font, x2 - x1 - 36))
    heights = [text_size(draw, line, font)[1] for line in lines]
    total_h = sum(heights) + line_gap * max(len(lines) - 1, 0)
    y = y1 + max(0, (y2 - y1 - total_h) // 2)
    for line, height in zip(lines, heights):
        width, _ = text_size(draw, line, font)
        draw.text((x1 + (x2 - x1 - width) // 2, y), line, font=font, fill=fill)
        y += height + line_gap


def draw_step_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    body: str,
    fill: str,
    outline: str = "#0f766e",
) -> None:
    draw.rounded_rectangle(box, radius=28, fill=fill, outline=outline, width=4)
    x1, y1, x2, y2 = box
    title_font = get_font(42)
    body_font = get_font(32)
    draw_centered_text(draw, (x1 + 18, y1 + 12, x2 - 18, y1 + 86), title, title_font)
    draw.line((x1 + 24, y1 + 92, x2 - 24, y1 + 92), fill="#d8e5e0", width=2)
    draw_centered_text(draw, (x1 + 24, y1 + 106, x2 - 24, y2 - 22), body, body_font, fill="#374151")


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], fill: str = "#475467", width: int = 5) -> None:
    draw.line((start[0], start[1], end[0], end[1]), fill=fill, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    if dx == 0 and dy == 0:
        return
    import math
    angle = math.atan2(dy, dx)
    length = 20
    left = (end[0] - length * math.cos(angle - math.pi / 6), end[1] - length * math.sin(angle - math.pi / 6))
    right = (end[0] - length * math.cos(angle + math.pi / 6), end[1] - length * math.sin(angle + math.pi / 6))
    draw.polygon([end, left, right], fill=fill)


def create_flow_diagrams() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    create_dialog_flow(FLOW_DIALOG)
    create_quote_flow(FLOW_QUOTE)


def create_dialog_flow(path: Path) -> None:
    image = Image.new("RGB", (1800, 2200), "#fbfffd")
    draw = ImageDraw.Draw(image)
    title_font = get_font(50)
    body_font = get_font(34)
    draw.text((70, 48), "AI 对话与转人工关键流程", font=title_font, fill="#15352f")
    draw.text((70, 118), "流程突出检索增强、流式回复和自动转人工协同处理三个特点。", font=body_font, fill="#475467")

    boxes = [
        (280, 220, 1520, 460, "用户发起咨询", "小程序创建或续接会话\n写入客户消息\n保留最近会话上下文", "#eefbf6"),
        (280, 560, 1520, 800, "业务后端预处理", "校验身份与会话归属\n整理历史消息与商家编号\n转发到 AI 服务", "#ffffff"),
        (280, 900, 1520, 1180, "AI 服务检索与判断", "检索商品库、FAQ 和会话摘要\n生成回复草稿与置信判断\n识别是否涉及正式报价、复杂布线或安装条件", "#fff9ef"),
        (120, 1320, 820, 1620, "普通问题直接回复", "后端通过 SSE 持续推送 delta 内容\n小程序以打字机效果展示\n最终保存 AI 完整回复", "#eef6ff"),
        (980, 1320, 1680, 1620, "复杂问题转人工", "自动更新会话状态为 handoff\n创建工单并写入触发原因\n商家后台接手继续服务", "#fff3f2"),
        (280, 1760, 1520, 2020, "流程特色", "回复不是单次静态结果\n而是数据检索、风险判断、流式展示和人工兜底共同完成的服务闭环", "#f7fbff"),
    ]

    for box in boxes:
        draw_step_box(draw, box[:4], box[4], box[5], box[6])

    arrow(draw, (900, 460), (900, 560))
    arrow(draw, (900, 800), (900, 900))
    arrow(draw, (900, 1180), (470, 1320))
    arrow(draw, (900, 1180), (1330, 1320))
    arrow(draw, (470, 1620), (760, 1760))
    arrow(draw, (1330, 1620), (1040, 1760))

    image.save(path, dpi=(300, 300))


def create_quote_flow(path: Path) -> None:
    image = Image.new("RGB", (1800, 2200), "#fbfffd")
    draw = ImageDraw.Draw(image)
    title_font = get_font(50)
    body_font = get_font(34)
    draw.text((70, 48), "AI 报价草稿与人工审核流程", font=title_font, fill="#15352f")
    draw.text((70, 118), "流程强调 AI 先整理清单，人工再完成价格确认与业务兜底。", font=body_font, fill="#475467")

    boxes = [
        (280, 220, 1520, 460, "需求抽取", "从会话内容读取空间、预算、品类需求\n识别联动场景和安装限制", "#eefbf6"),
        (280, 560, 1520, 800, "候选商品匹配", "结合商品库、SKU 价格与库存\n筛选可组合设备\n避免重复堆叠单一品类", "#ffffff"),
        (280, 900, 1520, 1160, "AI 生成草稿报价", "输出推荐理由、规格组合、数量和参考价格\n形成初步清单结构", "#fff9ef"),
        (280, 1260, 1520, 1520, "后端落库", "生成 quotes 和 quote_items 记录\n计算总金额\n保留会话、工单与报价关联关系", "#eef6ff"),
        (280, 1620, 1520, 1880, "人工审核", "商家在后台调整数量、单价和备注\n必要时补充安装说明\n确认后发送给客户", "#fff3f2"),
        (280, 1980, 1520, 2140, "流程特色", "AI 负责资料整理和方案初筛\n人工负责价格把关和最终业务确认\n效率与可靠性保持平衡", "#f7fbff"),
    ]

    for box in boxes:
        draw_step_box(draw, box[:4], box[4], box[5], box[6])

    arrow(draw, (900, 460), (900, 560))
    arrow(draw, (900, 800), (900, 900))
    arrow(draw, (900, 1160), (900, 1260))
    arrow(draw, (900, 1520), (900, 1620))
    arrow(draw, (900, 1880), (900, 1980))

    image.save(path, dpi=(300, 300))


def set_run_font(run, size: float, bold: bool = False, english: bool = False) -> None:
    run.font.name = "Times New Roman" if english else "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    run.bold = bold


def format_body_paragraph(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.first_line_indent = Cm(0.74)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def add_body_paragraph(doc: Document, style, text: str) -> None:
    paragraph = doc.add_paragraph(style=style)
    run = paragraph.add_run(text)
    set_run_font(run, 12)
    format_body_paragraph(paragraph)


def add_heading(doc: Document, style, text: str) -> None:
    paragraph = doc.add_paragraph(style=style)
    run = paragraph.add_run(text)
    set_run_font(run, 14 if style.name == "Heading 1" else 12, bold=True)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def add_blank_line(doc: Document) -> None:
    paragraph = doc.add_paragraph("")
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def add_page_break(doc: Document) -> None:
    paragraph = doc.add_paragraph()
    paragraph.add_run().add_break(WD_BREAK.PAGE)


def add_figure(doc: Document, image_path: Path, caption: str, width_cm: float) -> None:
    add_blank_line(doc)
    figure_para = doc.add_paragraph()
    figure_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    figure_para.add_run().add_picture(str(image_path), width=Cm(width_cm))
    caption_para = doc.add_paragraph()
    caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_run = caption_para.add_run(caption)
    set_run_font(caption_run, 10.5)
    add_blank_line(doc)


def set_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for name, value, size in [
        ("top", "single", "8"),
        ("bottom", "single", "8"),
        ("insideH", "single", "4"),
        ("left", "nil", "0"),
        ("right", "nil", "0"),
        ("insideV", "nil", "0"),
    ]:
        tag = "w:" + name
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn("w:val"), value)
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")


def fill_cell(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    set_run_font(run, 10.5, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table_caption(doc: Document, caption: str) -> None:
    add_blank_line(doc)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(caption)
    set_run_font(run, 10.5)


def add_database_table(doc: Document, caption: str, headers: list[str], rows: list[list[str]]) -> None:
    add_table_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for index, header in enumerate(headers):
        fill_cell(table.rows[0].cells[index], header, bold=True)
    for row_values in rows:
        row_cells = table.add_row().cells
        for idx, value in enumerate(row_values):
            fill_cell(row_cells[idx], value)
    for row in table.rows:
        row.cells[0].width = Cm(4.0)
        row.cells[1].width = Cm(4.8)
        row.cells[2].width = Cm(7.8)
    set_table_borders(table)
    add_blank_line(doc)


def parse_schema() -> list[dict]:
    sql = SQL_FILE.read_text(encoding="utf-8")
    tables: list[dict] = []
    for match in re.finditer(r"CREATE TABLE (\w+) \((.*?)\) ENGINE=InnoDB;", sql, re.S):
        table_name = match.group(1)
        body = match.group(2)
        rows: list[dict] = []
        for raw_line in body.splitlines():
            line = raw_line.strip().rstrip(",")
            if not line:
                continue
            if line.startswith(("PRIMARY KEY", "KEY ", "UNIQUE KEY", "FULLTEXT KEY", "CONSTRAINT")):
                continue
            field_match = re.match(
                r"^(\w+)\s+(.+?)(?=\s+(?:PRIMARY|NOT|NULL|DEFAULT|COMMENT|AUTO_INCREMENT|ON)|$)",
                line,
            )
            if not field_match:
                continue
            field_name = field_match.group(1)
            dtype = field_match.group(2).strip()
            rows.append(
                {
                    "field": field_name,
                    "type": dtype,
                    "desc": FIELD_DESCRIPTIONS.get(field_name, "业务字段"),
                }
            )
        tables.append({"name": table_name, "rows": rows})
    return tables


def remove_body_from(paragraph) -> None:
    body = paragraph._p.getparent()
    current = paragraph._p
    while current is not None and current.tag != qn("w:sectPr"):
        next_element = current.getnext()
        body.remove(current)
        current = next_element


def find_paragraph(doc: Document, text: str):
    for paragraph in doc.paragraphs:
        if paragraph.text.strip() == text:
            return paragraph
    raise ValueError(f"paragraph not found: {text}")


def find_first_paragraph_startswith(doc: Document, text: str):
    for paragraph in doc.paragraphs:
        if paragraph.text.strip().startswith(text):
            return paragraph
    raise ValueError(f"paragraph not found: {text}")


def find_paragraph_index(doc: Document, text: str) -> int:
    for index, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip() == text:
            return index
    raise ValueError(f"paragraph not found: {text}")


def update_abstract(doc: Document) -> None:
    title_paragraph = find_paragraph(doc, "基于人机协同与检索增强生成的智能家居AI导购系统设计与实现")
    title_paragraph.text = CN_TITLE
    abstract_index = find_paragraph_index(doc, "摘要")
    for paragraph, text in zip(doc.paragraphs[abstract_index + 1 : abstract_index + 4], CN_ABSTRACT):
        paragraph.text = ""
        run = paragraph.add_run(text)
        set_run_font(run, 12)
        format_body_paragraph(paragraph)
    cn_keywords = find_first_paragraph_startswith(doc, "关键词")
    cn_keywords.text = KEYWORDS_CN
    en_title_paragraph = find_paragraph(doc, "Design and Implementation of a Human-Machine Collaborative Smart Home AI Shopping Guide System Based on Retrieval-Augmented Generation")
    en_title_paragraph.text = EN_TITLE
    abstract_en_index = find_paragraph_index(doc, "Abstract")
    for paragraph, text in zip(doc.paragraphs[abstract_en_index + 1 : abstract_en_index + 4], EN_ABSTRACT):
        paragraph.text = ""
        run = paragraph.add_run(text)
        set_run_font(run, 12, english=True)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Pt(24)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
    en_keywords = find_first_paragraph_startswith(doc, "Key Words")
    en_keywords.text = KEYWORDS_EN


def update_headers(doc: Document) -> None:
    for section in doc.sections:
        header = section.header
        if not header.paragraphs:
            paragraph = header.add_paragraph()
        else:
            paragraph = header.paragraphs[0]
        paragraph.text = ""
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(CN_TITLE)
        set_run_font(run, 10.5)


def add_references(doc: Document, h1_style, normal_style) -> None:
    add_page_break(doc)
    add_heading(doc, h1_style, "参考文献")
    for line in REFERENCE_LINES:
        add_body_paragraph(doc, normal_style, line)


def add_acknowledgement(doc: Document, h1_style, normal_style) -> None:
    add_page_break(doc)
    add_heading(doc, h1_style, "谢辞")
    add_body_paragraph(
        doc,
        normal_style,
        "本次毕业设计从需求整理、代码联调到论文撰写经历了较长的打磨过程。指导教师在选题定位、结构安排、系统分析和写作表达等方面给予了持续帮助，使我能够把零散功能逐步整理为完整系统。项目推进过程中，同学和朋友也在测试验证、资料整理和问题排查方面提供了支持。通过这次实践，我更加深刻地理解到软件开发不仅是功能实现，更是需求理解、系统设计、持续验证和细节修正的综合过程。在此向所有给予帮助与鼓励的老师、同学和家人表示诚挚感谢。"
    )


def add_appendix(doc: Document, h1_style, normal_style) -> None:
    add_page_break(doc)
    add_heading(doc, h1_style, "附录1 关键模块说明")
    add_body_paragraph(
        doc,
        normal_style,
        "小程序端的关键模块集中在 login、products、product-detail、chat 和 quotes 页面。login 页面负责首次注册与登录衔接，products 和 product-detail 页面负责商品展示与咨询入口承接，chat 页面负责消息列表、SSE 流式回复展示和最近报价跳转，quotes 页面负责客户端查看报价结果。页面之间通过统一请求方法和本地缓存保持最近会话与最近报价标识，保证用户操作路径连贯。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "业务后端的关键模块包括 auth.service、conversation.service、ticket.service、quote.service、aiProxy.service 和 cache.service。auth.service 负责小程序注册登录与微信身份解析，conversation.service 负责会话和消息处理，ticket.service 负责转人工工单创建与状态同步，quote.service 负责报价主表与明细计算，aiProxy.service 负责与 AI 服务交互并处理流式结果，cache.service 负责 Redis 与内存缓存切换。AI 服务中的 main、service、repository、rag_store 和 llm_client 模块共同完成检索增强生成和报价建议。"
    )


def build_body(doc: Document) -> None:
    body_start = find_paragraph(doc, "第1章 绪论")
    h1_style = body_start.style
    h2_style = find_paragraph(doc, "1.1 研究背景").style
    h3_style = find_paragraph(doc, "3.2.1 客户端功能需求").style
    normal_style = find_first_paragraph_startswith(doc, "智能家居行业近几年保持较快发展").style

    remove_body_from(body_start)

    add_heading(doc, h1_style, "第1章 绪论")
    add_heading(doc, h2_style, "1.1 研究背景")
    add_body_paragraph(
        doc,
        normal_style,
        "智能家居市场近几年保持活跃增长，行业竞争重点也在持续变化。过去商家更强调某个设备本身的参数和单品价格，现在客户更关心整屋场景是否连贯、不同品牌能否配套、布线条件是否满足、后续安装是否方便，预算是否能够在方案调整后保持稳定。咨询内容变得更细，决策周期也明显拉长。面对这样的变化，仅靠销售人员依赖经验逐条回复已经越来越吃力。客户等待时间一长，咨询意愿就会下降，商家的人力成本也会随之上升。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "从当前项目代码所对应的业务流程来看，这种痛点表现得十分直接。用户会先在小程序浏览商品，再进入对话页询问客厅主灯、走廊感应、零火线条件、报价范围和安装建议。一个问题没有结束，新的问题就会继续叠加。单纯依靠人工处理，高峰时段容易出现回复延迟，服务口径也难以完全一致。与此同时，智能家居业务本身又高度依赖真实商品数据。型号、规格、价格、库存和安装条件都不能模糊表达，否则后续报价和交付都会受到影响。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "大语言模型的出现为智能导购带来了新的技术条件。模型可以理解自然语言，也能够在较短时间内整理用户需求，并生成较为连贯的答复文本。问题在于，通用模型并不天然掌握商家自己的商品库和服务规则。如果模型只能基于公共语料作答，它给出的推荐清单和安装判断就很难直接服务真实业务。因此，系统不能只停留在调用模型接口这一层，而要把商品数据、知识文档、会话历史、转人工机制和报价审核流程一起纳入设计。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "基于这样的背景，本文围绕文件夹中的现有代码进行整理和提升，形成了一套面向智能家居定制业务的人机协同小程序系统。系统既要保证客户侧使用轻便，也要保证商家侧处理流程完整。自动回复不能脱离业务事实，人工介入又不能破坏整体效率。论文正是在这一现实问题和工程目标的共同推动下展开。"
    )

    add_heading(doc, h2_style, "1.2 研究意义")
    add_body_paragraph(
        doc,
        normal_style,
        "本课题的实践意义体现在智能家居售前服务流程的优化上。系统把商品浏览、智能咨询、转人工工单和报价审核放到同一条业务链中，让客户能够在一个入口内连续完成需求表达和结果查看。这样做可以减少多轮重复沟通，也能降低商家在高频问答环节上的人工消耗。AI 承担基础咨询，员工专注复杂判断，服务效率和专业度因此得到更平衡的分配。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "从研究层面看，本课题展示了软件工程方法与智能应用技术结合的完整路径。系统并不是单纯的聊天工具，而是一个由客户端、后台端、业务后端、AI 服务和数据库共同支撑的多端协同系统。它把结构化数据和非结构化知识同时纳入业务流程，再通过流式交互、人工兜底和报价审核提高整体可用性。对于软件开发类毕业设计而言，这样的实现既覆盖需求分析、系统设计、编码实现和测试验证，也体现了面向真实业务问题进行系统建模和工程落地的能力。"
    )

    add_heading(doc, h2_style, "1.3 研究内容")
    add_body_paragraph(
        doc,
        normal_style,
        "本文的研究内容围绕当前代码仓库中的系统实现展开，重点不是泛泛讨论智能家居行业，而是把已有项目功能整理为完整的软件开发论文。论文会从业务场景出发，说明客户、商家员工和 AI 服务三类参与者在系统中的角色分工，分析商品查询、会话咨询、转人工和报价审核这些核心业务是怎样串联起来的。通过这一部分内容，可以建立论文后续章节所依赖的问题背景和需求基础。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在系统设计层面，论文会梳理微信小程序、商家 Web 后台、Node.js 业务后端、FastAPI AI 服务、MySQL 数据库和 ChromaDB 知识检索之间的关系，并结合数据库脚本说明实体模型和关键表结构。设计重点不只在于画出架构图，还要说明数据如何在多端之间流动，AI 如何与业务后端交互，人工审核为何要保留在关键节点上。这样可以让系统设计和实际代码实现保持一致。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在实现层面，论文会结合注册登录、商品展示、SSE 流式回复、转人工工单、AI 报价草稿、人工审核报价、知识库重建以及缓存扩展等具体功能，说明各模块如何落地。对应章节将突出当前代码已经体现出的实现路径，而不是把功能写成使用说明。实现描述会覆盖页面交互、接口组织、服务协作和数据落库四个方面，便于清晰展示系统从前端到后端再到 AI 服务的完整工程链条。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在验证层面，论文会结合代码检查结果和关键业务流程测试，分析系统的可用性、稳定性和后续扩展空间。结论部分会归纳本文完成的工作、系统特色、当前不足与改进设想，从而形成一篇结构完整、内容与代码一致的软件开发类毕业论文。"
    )

    add_heading(doc, h2_style, "1.4 论文组织")
    add_body_paragraph(
        doc,
        normal_style,
        "全文共分为六章。第1章说明课题背景、研究意义、研究内容和论文结构。第2章介绍系统实现所依赖的开发技术与智能技术。第3章围绕智能家居导购场景展开需求分析。第4章给出系统架构、模块设计、数据库设计和关键流程设计。第5章结合代码说明系统的主要实现方式。第6章对测试环境、核心功能、AI 结果和兼容性进行分析。最后在结论部分总结全文工作，并提出不足和后续改进方向。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "第2章 技术背景介绍")
    add_heading(doc, h2_style, "2.1 微信小程序开发技术")
    add_body_paragraph(
        doc,
        normal_style,
        "微信小程序是本系统面向客户的主要入口，适合承载高频、碎片化的售前咨询业务。用户无需安装独立应用即可进入系统，路径短，使用成本低，能够更好地匹配智能家居门店和商家线上导购场景。当前项目采用原生小程序开发方式组织页面结构、样式和交互逻辑，页面之间通过路由跳转衔接商品浏览、聊天咨询和报价查看。这样的实现方式清晰直接，也便于在毕业设计中展示前端页面与业务流程之间的对应关系。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在当前代码中，小程序端还承担了登录注册、最近会话缓存、最近报价记录和 SSE 流式消息渲染等职责。登录页通过微信登录能力和后端注册接口完成首次接入，聊天页通过流式请求展示 AI 打字机效果，商品详情页则将商品名称和咨询入口自然连接。客户端实现并不复杂，却直接影响用户是否愿意继续交流，因此其设计重点放在操作路径短、反馈明确和上下文连续这三个方面。"
    )

    add_heading(doc, h2_style, "2.2 Vue 3 与 Element Plus")
    add_body_paragraph(
        doc,
        normal_style,
        "商家后台使用 Vue 3 与 Element Plus 构建。Vue 3 具备清晰的组件化组织方式和响应式数据管理能力，适合搭建工作台、商品管理、会话详情、工单处理和报价编辑等页面。Element Plus 提供了表格、表单、卡片、对话框、分页和时间线等常用组件，可以帮助开发者在较短时间内形成结构完整的后台界面。对于毕业设计项目而言，这种技术组合能够兼顾开发效率和展示效果。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当前代码中的后台页面并不是简单展示数据，而是承担了人工接手和业务确认的核心职责。员工要在会话页查看客户信息与消息上下文，在工单页判断问题复杂度，在报价页调整价格和备注，在知识库页触发索引重建。页面之间的联动较强，信息密度也比客户端更高。Vue 3 与 Element Plus 在这一场景下能够较好地支撑状态更新、条件渲染和复杂表单交互。"
    )

    add_heading(doc, h2_style, "2.3 Express 与 Sequelize")
    add_body_paragraph(
        doc,
        normal_style,
        "业务后端采用 Node.js 运行环境，以 Express 作为接口框架，以 Sequelize 作为关系数据映射工具。Express 结构简洁，适合按路由、中间件和服务层的方式组织业务。Sequelize 则把数据库表映射为模型对象，能够方便描述用户、商品、会话、工单、报价和订单之间的关联关系。两者结合后，可以让接口层、业务层和数据层形成较清晰的边界。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在本系统中，后端不仅负责常规的增删改查，还负责身份校验、会话状态维护、AI 服务代理、SSE 事件转发和缓存处理。随着业务流程变长，单纯堆叠控制器很容易让代码失去条理。Express 与 Sequelize 的分层组织方式使当前项目能够把登录注册、商品管理、消息追加、工单创建和报价生成拆分为独立服务，降低后续修改和排查难度。"
    )

    add_heading(doc, h2_style, "2.4 FastAPI 与 Ark 大模型接口")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 服务采用 FastAPI 独立部署。FastAPI 具备较清晰的接口声明和数据校验方式，适合将模型调用、知识检索和业务判断从主后端中拆分出来。当前项目中，AI 服务负责读取会话数据、检索知识条目、组织提示词、调用模型接口，并输出回复建议与报价建议。这样处理的好处在于，AI 相关逻辑可以单独维护，也便于后续替换模型或增加更多推理步骤。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "与普通聊天服务不同，本系统的 AI 服务已经引入了流式交互接口。当前代码通过 SSE 将思考状态、增量文本和最终结果持续推送给业务后端，再由业务后端转发到小程序端。这个实现方式让用户看到的回复不再是长时间等待后的整段文本，而是逐步生成的动态过程。体验更加自然，系统的协同结构也更完整。"
    )

    add_heading(doc, h2_style, "2.5 MySQL 与 ChromaDB")
    add_body_paragraph(
        doc,
        normal_style,
        "系统同时使用关系数据库和向量数据库。MySQL 负责存储商家、用户、地址、品牌、分类、商品、规格、会话、消息、工单、报价和订单等结构化数据，这些数据具有明确关联关系，适合用关系模型表达。ChromaDB 则负责保存商品文本和 FAQ 文档的向量索引，用来支持检索增强生成。两类数据库承担不同职责，却共同影响系统输出质量。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "如果只有关系数据库，模型很难快速获得与问题最相关的知识片段。如果只有向量数据库，又无法支撑正式报价和业务状态管理。当前项目将两者结合使用，既保证了业务数据的完整性，也为 AI 回复提供了可追溯的知识来源。除此之外，后端还加入了 Redis 与内存缓存切换机制，用于在商品查询和热点数据读取场景下提升响应效率。"
    )

    add_heading(doc, h2_style, "2.6 本章小结")
    add_body_paragraph(
        doc,
        normal_style,
        "本章概括了系统实现所依赖的主要技术。微信小程序负责客户侧访问，Vue 3 与 Element Plus 支撑商家后台，Express 与 Sequelize 负责业务后端，FastAPI 与模型接口负责智能能力，MySQL、ChromaDB 与缓存层共同构成数据基础。技术路线与业务需求之间具有明确对应关系，这为后续需求分析和系统设计提供了基础。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "第3章 系统需求分析")
    add_heading(doc, h2_style, "3.1 系统概述")
    add_body_paragraph(
        doc,
        normal_style,
        "本系统面向智能家居商家的售前导购场景，目标是在客户咨询与商家处理之间构建一条连续、清晰且可追踪的服务链路。系统中的主要参与者包括客户、商家员工和 AI 服务。客户通过小程序浏览商品、发起咨询、接收回复并查看报价。商家员工通过 Web 后台处理复杂问题、审核报价和维护商品。AI 服务则负责在真实商品数据和知识文档支持下生成回复建议与初步清单。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "与普通客服系统相比，本系统更强调方案导向和人机协同。客户并不只是询问某个商品的基础参数，还会提出户型、预算、布线和场景联动等更复杂的问题。系统既要让自动回复足够快，也要保证复杂场景能够及时进入人工处理。需求分析的核心就在于识别哪些步骤适合自动化，哪些节点必须保留人工确认。"
    )

    add_heading(doc, h2_style, "3.2 功能需求分析")
    add_body_paragraph(
        doc,
        normal_style,
        "功能需求分析围绕客户端、商家端和 AI 服务端三个视角展开。三个端侧虽然面对的操作对象不同，但都服务于同一条咨询和报价链路。系统只有在入口清晰、处理中台稳定、智能能力可控的前提下，才能真正形成完整业务闭环。"
    )

    add_heading(doc, h3_style, "3.2.1 客户端功能需求")
    add_body_paragraph(
        doc,
        normal_style,
        "客户端功能需求强调轻量化使用和连续化沟通。用户进入系统后，需要能够完成首次注册登录，快速看到分类商品、推荐商品和最近报价，再根据感兴趣的产品进入详情页或直接发起咨询。由于用户咨询往往不是一次完成，系统还需要保留最近会话和最近报价记录，避免用户每次进入都重新开始。这样能够减少重复表达，也能提升咨询连续性。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在聊天场景中，客户端还应支持流式回复展示。用户发送消息后，系统需要在较短时间内反馈 AI 正在处理的状态，并把增量内容实时呈现出来。这样的设计不仅改善体验，也能减轻等待焦虑。报价生成后，用户还应能够查看清单、金额和备注信息，形成从商品浏览、问题咨询到结果查看的完整路径。"
    )

    add_heading(doc, h3_style, "3.2.2 商家端功能需求")
    add_body_paragraph(
        doc,
        normal_style,
        "商家端功能需求更强调运营效率和人工把关能力。后台需要提供工作台数据概览，让员工进入系统后即可看到待处理会话、待处理工单和待审核报价数量。商品管理模块需要支持品牌、分类、产品、SKU 和图片信息维护，保证前端展示和 AI 推荐所依赖的数据稳定可靠。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "会话处理模块需要展示客户资料、消息上下文和 AI 建议，支持人工回复和转人工协作。工单模块需要记录触发原因和分配对象，避免复杂问题在交接过程中丢失信息。报价模块需要允许员工读取 AI 草稿并进行数量、价格、备注和状态调整。商家端最终承担业务结果确认职责，因此其需求重点不在界面展示，而在处理效率、信息完整和结果可追溯。"
    )

    add_heading(doc, h3_style, "3.2.3 AI 服务需求")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 服务需求体现为数据驱动的自动回复能力。系统需要从历史消息中理解上下文，从商品库和 FAQ 中检索相关知识，再围绕当前问题生成回答建议。对于常见推荐、基础安装说明和产品组合建议，AI 应能够给出较稳定的回复。对于正式报价、复杂布线、户型差异和高风险判断，AI 不应继续做过度推断，而应触发转人工逻辑。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "AI 服务还应支持报价草稿生成和流式交互。回复生成阶段需要输出是否需要转人工等业务字段，报价生成阶段需要输出候选 SKU、数量、参考单价和推荐理由。流式接口则要求服务能够持续返回中间结果，使前端形成逐字展示效果。换言之，AI 服务不仅要会回答问题，还要能接入具体业务流程。"
    )

    add_heading(doc, h2_style, "3.3 非功能需求分析")
    add_body_paragraph(
        doc,
        normal_style,
        "非功能需求主要体现在可用性、可维护性、扩展性和一致性四个方面。可用性要求客户端流程简洁，页面反馈明确，商家后台能够快速定位待办事项。可维护性要求前端、后端和 AI 服务分层清晰，便于后续替换模型、增加业务接口或调整页面。扩展性要求数据库结构和服务设计能够支持更多商家、更多商品和更多知识条目接入。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "一致性则是本系统能否真正落地的重要条件。商品展示的数据、AI 检索的数据、商家审核的数据和数据库落库的数据必须来自统一来源，不能让前端看到一种价格、后台维护另一种价格、AI 又引用第三种描述。除此之外，系统还要考虑流式交互的稳定性和缓存机制的可控性，确保在数据量增加后仍能保持较好的响应表现。"
    )

    add_heading(doc, h2_style, "3.4 本章小结")
    add_body_paragraph(
        doc,
        normal_style,
        "本章从客户端、商家端和 AI 服务端三个角度梳理了系统需求，并补充分析了可用性、可维护性、扩展性和数据一致性要求。需求分析结果表明，该系统并不是一个单一聊天工具，而是围绕咨询、转人工和报价形成闭环的业务系统。后续系统设计将围绕这些需求展开。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "第4章 系统设计")
    add_heading(doc, h2_style, "4.1 总体架构设计")
    add_body_paragraph(
        doc,
        normal_style,
        "系统总体架构采用前后端分离与服务拆分相结合的方式，可划分为微信小程序端、商家 Web 端、Node.js 业务后端、FastAPI AI 服务和数据存储层五个部分。小程序端承担客户访问入口，商家 Web 端承担人工处理与审核入口。业务后端位于中间，负责权限控制、数据校验、接口组织、状态维护和缓存处理。AI 服务从业务后端接收会话上下文，再执行知识检索和模型生成。MySQL 与 ChromaDB 则共同承担数据支撑任务。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "这种架构的特点在于职责边界比较清晰。页面端只负责交互和展示，业务后端负责业务规则与数据一致性，AI 服务负责智能生成和流式输出。系统同时预留了缓存扩展能力，使热点数据能够在 Redis 和内存方案之间切换。这样设计的好处是单个模块发生变化时，不必整体重写其他模块。对于毕业设计项目而言，这种结构也更便于展示完整的软件工程思路。"
    )
    add_figure(doc, ARCH_FIG, "图4-1 系统框架图", 15.8)

    add_heading(doc, h2_style, "4.2 功能模块设计")
    add_body_paragraph(
        doc,
        normal_style,
        "从功能划分来看，系统主要包含用户与鉴权模块、商品管理模块、会话管理模块、工单管理模块、报价管理模块、知识库管理模块和缓存支撑模块。用户与鉴权模块负责区分客户端与商家端身份，并处理首次注册、登录和令牌验证。商品管理模块负责品牌、分类、产品、规格和图片维护。会话管理模块负责消息追加、上下文读取和会话状态更新。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "工单管理模块负责在复杂咨询场景下创建人工处理记录，并将会话与处理对象关联起来。报价管理模块负责 AI 草稿生成、人工调整、金额计算和状态变更。知识库管理模块负责将 FAQ 与商品文本转换为可检索内容。缓存模块则负责高频查询数据的读写优化。模块之间既相互配合，又保持相对独立，这使系统能够在不破坏整体结构的前提下继续增加新功能。"
    )

    add_heading(doc, h2_style, "4.3 数据库设计")
    add_body_paragraph(
        doc,
        normal_style,
        "数据库设计直接决定系统业务是否可持续演进。本系统围绕商家、用户、商品、会话、工单、报价和订单构建关系模型，使咨询记录、商品信息和业务结果能够在同一套数据体系中流转。数据库层不仅服务页面展示，也服务 AI 检索、转人工判断和报价审核，因此设计时既要考虑实体关联，也要考虑后续扩展。"
    )

    add_heading(doc, h3_style, "4.3.1 数据实体关系设计")
    add_body_paragraph(
        doc,
        normal_style,
        "实体关系设计围绕两条主线展开。一条主线从商家出发，连接品牌、分类、产品、会话、工单、报价和订单，体现商家运营与业务处理关系。另一条主线从客户出发，连接地址、会话、报价和订单，体现客户咨询到成交的业务链路。产品部分采用 SPU 与 SKU 分层结构，既能保存产品级介绍，也能保存规格级价格和库存。会话与消息是一对多关系，工单与报价继续挂接在会话后方，这样可以把咨询结果沉淀为后续业务对象。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当前数据关系还体现出人机协同的特点。AI 回复虽然来自服务层，但最终仍然需要通过 messages、tickets 和 quotes 等业务表进行保存和追踪。会话状态从 active 到 handoff 的变化，报价从 draft 到 sent 的变化，都能够通过实体关系被清晰记录。这样的设计使系统不只是在前端展示一段回答，而是把回答真正纳入业务过程。"
    )
    add_figure(doc, ER_FIG, "图4-2 数据库 ER 实例图", 15.5)

    add_heading(doc, h3_style, "4.3.2 核心数据表设计")
    add_body_paragraph(
        doc,
        normal_style,
        "系统的核心数据表包括 merchants、users、user_addresses、brands、categories、products、skus、product_images、conversations、messages、tickets、quotes、quote_items、orders 和 order_items。它们共同支撑商家基础信息、商品主数据、咨询上下文、人工处理链路和报价订单结果。为了让表格展示更加适合论文阅读，本节将键约束、是否允许为空、默认值和补充说明先用文字概括，再用简化表格展示字段、数据类型和业务含义。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "从约束规则看，系统主要采用统一的主键编号作为核心标识，商家编号、客户编号、会话编号、工单编号和报价编号在多张表中承担外键关联作用。默认值主要集中在状态字段、数量字段、金额字段和时间字段，目的是减少业务初始化成本，保证数据创建时就具备完整基础信息。可空字段则主要用于补充联系人、备注、摘要和附加数据，避免在首次咨询阶段就强制要求用户提供过多内容。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "从设计思路看，表结构并不是单纯堆叠。商品相关表强调层级和扩展性，会话相关表强调上下文追踪，工单与报价表强调人工接手后的业务延续，订单表则为后续成交和履约提供预留。这样的数据库设计既能满足当前系统运行，也为后续加入更多商家、更多商品和更多场景规则留下空间。"
    )

    schema = parse_schema()
    overview_rows = []
    for table in schema:
        summary, relation = TABLE_SUMMARIES.get(table["name"], ("业务表", "系统关联"))
        overview_rows.append([table["name"], summary, relation])
    add_database_table(doc, "表4-1 数据库表结构总览", ["表名", "主要用途", "关键关联"], overview_rows)
    for index, table in enumerate(schema, start=2):
        rows = [[row["field"], row["type"], row["desc"]] for row in table["rows"]]
        add_database_table(doc, f"表4-{index} {table['name']} 表结构", ["字段名", "数据类型", "业务含义"], rows)

    add_heading(doc, h2_style, "4.4 关键流程设计")
    add_body_paragraph(
        doc,
        normal_style,
        "关键流程设计是本系统最能体现特色的部分。它不是简单描述页面点击顺序，而是要说明系统如何把用户输入、业务规则、AI 判断和人工处理连接成可落地的服务过程。本节选取 AI 对话与转人工流程、AI 报价草稿与人工审核流程两个最具代表性的场景进行说明。前者体现自动回复与人工兜底的协作逻辑，后者体现智能建议与业务确认的结合方式。"
    )

    add_heading(doc, h3_style, "4.4.1 AI 对话与转人工流程")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 对话与转人工流程从客户发送消息开始。小程序先把消息提交给业务后端，业务后端完成身份校验和会话状态检查后，将最新消息写入数据库，再把历史上下文与商家编号传给 AI 服务。AI 服务读取相关商品信息、FAQ 文档和历史消息摘要，经过检索增强后生成回复建议，同时给出是否需要人工接手的判断结果。对于商品推荐、联动说明和基础预算解释这类常见问题，系统会直接以流式方式把增量内容推送回客户端，用户能够即时看到回复逐步生成。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当问题涉及正式报价、复杂户型、布线条件不明确、安装风险较高或模型置信不足时，系统不会继续停留在自动回复阶段，而是将会话状态更新为 handoff，并创建转人工工单。这样设计的特色在于，转人工不是人工临时发现问题后再补救，而是由系统在回复生成阶段就同步完成风险识别和状态迁移。自动回复效率得到保留，业务可靠性也没有被牺牲。"
    )
    add_figure(doc, FLOW_DIALOG, "图4-3 AI 对话与转人工关键流程图", 15.2)

    add_heading(doc, h3_style, "4.4.2 AI 报价草稿与人工审核流程")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 报价草稿与人工审核流程从需求抽取开始。系统会根据对话内容识别空间类型、预算范围、关注品类和联动场景，再结合商品库中可售 SKU、价格和库存筛选候选设备。AI 服务据此生成初步清单，内容包括推荐规格、数量建议、参考价格和推荐理由。业务后端在收到结果后，将草稿写入报价主表与报价明细表，为后续审核保留结构化基础。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "人工审核阶段，商家员工进入后台读取会话对应的最新报价草稿，结合现场经验、安装条件和促销策略对单价、数量和备注进行修订，最终把报价状态更新为已发送。这一流程的特色不在于让 AI 直接替代员工，而在于让 AI 先完成资料整理和商品筛选，把人工时间集中到最终判断和风险把关上。系统因此形成了 AI 初筛、人工确认、结果可追踪的协同模式。"
    )
    add_figure(doc, FLOW_QUOTE, "图4-4 AI 报价草稿与人工审核流程图", 15.2)

    add_heading(doc, h2_style, "4.5 本章小结")
    add_body_paragraph(
        doc,
        normal_style,
        "本章从总体架构、功能模块、数据库结构和关键流程四个方面给出了系统设计方案。设计结果表明，系统能够在多端访问、业务处理和 AI 服务之间建立清晰分工，并通过实体关系和关键流程把自动化服务与人工审核连接起来。后续系统实现将围绕这一设计基础展开。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "第5章 系统实现")
    add_heading(doc, h2_style, "5.1 微信小程序端实现")
    add_body_paragraph(
        doc,
        normal_style,
        "微信小程序端直接面对客户，是系统体验最直观的部分。实现时既要保证页面简洁，也要保证业务链路完整。当前代码以登录页、首页、分类页、详情页、聊天页和报价页作为主要入口，通过统一请求工具与后端接口通信，再通过本地缓存保存会话和报价标识。页面数量不算多，但功能衔接较紧密，因此实现重点放在路径组织和状态延续上。"
    )

    add_heading(doc, h3_style, "5.1.1 登录与首页实现")
    add_body_paragraph(
        doc,
        normal_style,
        "登录页实现了用户首次注册与后续登录的统一处理。页面优先调用微信登录能力获取临时凭证，再通过后端注册接口或登录接口完成身份建立。若本地开发环境缺少正式微信参数，系统还提供设备级 openid 兜底方案，使项目在开发阶段也能正常运行。这个实现方式兼顾了正式环境和本地调试环境，保证了注册流程的连续性。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "首页负责承接登录后的主要访问入口。页面会读取商品分类、推荐商品、最近会话和最近报价信息，并将商品咨询、会话继续和报价查看自然衔接起来。当前实现还统一了图片地址处理逻辑，对无效图片和本地占位图做了兼容处理，从而避免页面空白和资源异常影响展示效果。首页虽然表现为轻量页面，但它承担了用户是否愿意继续进入系统的关键角色。"
    )

    add_heading(doc, h3_style, "5.1.2 商品查询与详情实现")
    add_body_paragraph(
        doc,
        normal_style,
        "商品查询部分由分类页、分类商品页和详情页共同组成。分类页根据后端返回的分类信息组织浏览入口，分类商品页再根据分类编号加载商品列表，并将图片、规格和价格整理为适合小屏展示的结构。详情页展示商品描述、规格参数和主要图片，同时提供立即咨询入口，使商品浏览与对话发起形成自然过渡。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当前实现还对商品图片路径进行了统一处理。无效外链图片会自动回退到本地占位图，本地资源和远程资源采用同一套格式化逻辑，从而解决小程序页面中部分商品图无法显示的问题。对用户而言，这种处理方式能够保证商品列表和详情页始终有稳定的视觉反馈。对系统而言，则减少了由外部图片资源失效带来的体验波动。"
    )

    add_heading(doc, h3_style, "5.1.3 会话与报价查看实现")
    add_body_paragraph(
        doc,
        normal_style,
        "聊天页是客户端最核心的实现区域。用户发送首条消息时，系统创建新会话并写入首条客户消息。后续消息沿用当前会话编号追加，避免上下文割裂。页面会根据发送方区分客户、AI、顾问和系统消息，并在流式回复过程中动态拼接增量内容，形成更自然的打字机效果。这样一来，AI 回复不再是一次性渲染，而是与用户的等待过程同步展开。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "报价查看页则负责展示客户可见的报价列表和报价详情。页面会读取最近报价标识，使用户在咨询完成后能够快速回到最新报价结果。报价详情中展示清单、数量、金额和备注信息，从而把前面的聊天结果沉淀为可读的业务输出。小程序端通过最近会话和最近报价两类状态，把商品浏览、咨询和结果查看串联为连续体验。"
    )

    add_heading(doc, h2_style, "5.2 商家 Web 后台实现")
    add_body_paragraph(
        doc,
        normal_style,
        "商家 Web 后台承担人工处理、商品维护和结果审核等工作。与客户端相比，后台面对的信息更密集，操作也更强调准确性。当前项目以工作台、商品管理、会话管理、工单处理、报价审核和知识库管理为主要页面，页面之间通过商家身份和会话编号等关键参数进行联动。后台的实现重点不在装饰效果，而在业务信息的聚合和可操作性。"
    )

    add_heading(doc, h3_style, "5.2.1 工作台与商品管理实现")
    add_body_paragraph(
        doc,
        normal_style,
        "工作台页面在员工登录后加载会话总量、待转人工数量、待处理工单数量和待审核报价数量。数据以卡片方式展示，能够帮助员工快速判断当前处理重点。这样的实现方式虽然简单，却能让系统进入即用状态更明显。员工不必逐页查询，也不需要先进入具体模块才知道待办情况。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "商品管理页则围绕品牌、分类、产品、SKU 和图片展开。页面支持关键词筛选、状态筛选和新增编辑操作，保证商品主数据可以持续维护。由于 AI 推荐和报价建议都依赖商品库信息，商品管理模块的稳定性会直接影响系统整体质量。当前实现将商品展示数据和业务数据统一到同一套表结构中，有利于减少前后端信息不一致问题。"
    )

    add_heading(doc, h3_style, "5.2.2 会话处理与工单实现")
    add_body_paragraph(
        doc,
        normal_style,
        "会话处理页展示客户资料、消息时间线、AI 建议和最新报价入口。员工可以查看完整上下文，再决定是直接人工回复，还是继续创建工单。页面中保留了 AI 输出结果，但不会让其自动成为最终答案。员工可以在此基础上补充、更正或改写，从而提升人工处理效率。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当问题需要转人工时，工单页面会保存触发原因、关联会话、分配对象和附加数据。这样做的好处是复杂需求不会因为交接而丢失背景信息。当前代码还会在转人工时同步更新会话状态，使后台工作台能够及时统计待处理任务。会话与工单之间的联动因此形成了清晰的责任流转。"
    )

    add_heading(doc, h3_style, "5.2.3 报价审核与知识库管理实现")
    add_body_paragraph(
        doc,
        normal_style,
        "报价审核页负责承接 AI 草稿结果并转化为可发送报价。页面可以根据会话编号读取最新报价草稿，也可以重新向 AI 服务请求建议清单，再将返回的 SKU、数量和价格信息填入可编辑表单。员工可在当前页面调整数量、单价和备注，并完成状态变更。报价并不是静态展示，而是一个可校正、可追踪的业务对象。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "知识库管理页则提供索引重建入口。商品数据或 FAQ 内容发生变化后，员工可以触发重建操作，让 AI 检索结果及时同步到最新业务信息。这个模块虽然不直接面对客户，却对回复质量影响明显。只有知识库与商品库保持一致，AI 才能尽量减少空泛回答和失真推荐。"
    )

    add_heading(doc, h2_style, "5.3 业务后端实现")
    add_body_paragraph(
        doc,
        normal_style,
        "业务后端位于前端页面和 AI 服务之间，是系统运行的中枢。它负责组织接口、执行业务校验、管理状态变更、维护数据库关系，并将 AI 结果转化为可落地的业务对象。当前实现采用控制器、服务层和模型层的分层方式，把不同职责拆分为可维护的模块。"
    )

    add_heading(doc, h3_style, "5.3.1 路由与权限控制实现")
    add_body_paragraph(
        doc,
        normal_style,
        "后端将接口分为认证接口、小程序接口和商家后台接口三大类。认证接口负责客户登录注册和员工登录，小程序接口负责商品浏览、会话、流式消息和报价查询，后台接口负责商品维护、会话处理、工单和报价管理。路由入口统一挂载在 api 路径下，再通过身份和角色中间件限制访问范围。这样的设计让不同端侧的职责边界更加清楚。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "权限控制并不只体现在页面跳转上，更体现在数据访问边界上。客户只能读取自身会话和报价，员工则只能处理所属商家的业务数据。当前代码中的注册与登录服务还会处理微信身份解析和本地开发兜底逻辑，使系统在正式场景与调试场景下都能正常完成认证流程。权限与认证结合后，系统的接口调用更加安全和稳定。"
    )

    add_heading(doc, h3_style, "5.3.2 会话、工单与报价服务实现")
    add_body_paragraph(
        doc,
        normal_style,
        "会话服务负责创建会话、写入消息、维护更新时间和读取详细上下文。用户发送消息后，服务先完成数据库落库，再决定是否触发 AI 自动回复。工单服务负责校验会话归属、记录触发原因和分配对象，并同步更新会话状态。报价服务则负责生成报价主表、写入报价明细、计算总金额和查询报价详情。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "这些服务的共同特点是都建立在统一模型关系之上。会话、工单和报价不是彼此孤立的记录，而是通过 conversation_id、ticket_id、quote_id 等关键字段串联起来。这样做可以保证用户从咨询进入工单，再从工单进入报价时，所有信息都能被保留下来。服务层由此形成连续的数据链路，而不是分散的接口集合。"
    )

    add_heading(doc, h2_style, "5.4 AI 服务实现")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 服务实现是本系统区别于传统导购系统的关键部分。当前代码并未把模型调用写成单一函数，而是将会话读取、知识检索、提示词组织、流式返回和报价建议拆分为多个模块。这样既便于维护，也有利于后续扩展更多业务判断规则。"
    )

    add_heading(doc, h3_style, "5.4.1 检索增强生成实现")
    add_body_paragraph(
        doc,
        normal_style,
        "检索增强生成的实现过程包括知识装载、向量索引和检索调用三个环节。系统先从数据库中读取商品快照，再从知识目录中读取 FAQ 内容，将文本整理后写入 ChromaDB。用户提问时，服务根据当前消息和历史上下文检索相关片段，再把检索结果与会话内容一并送入模型。这样可以让模型的回答尽量围绕真实商品和真实规则展开。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "当前实现还将知识检索与业务字段判断结合起来。模型输出并不只是自然语言，还会带出是否需要转人工、推荐商品候选和其他结构化信息。检索增强因此不只是为了提高回答流畅度，更是为了让回复能够进入后续业务处理流程。系统由此把语言生成能力和业务规则联系得更紧。"
    )

    add_heading(doc, h3_style, "5.4.2 回复建议与报价建议实现")
    add_body_paragraph(
        doc,
        normal_style,
        "回复建议与报价建议建立在统一会话上下文之上。回复生成逻辑会识别问题是否属于基础推荐、安装说明、预算说明或高风险判断，并给出对应文本与状态建议。流式接口会将 delta 内容分段返回，由业务后端再转发到小程序端，形成打字机式展示效果。整个过程中，用户能够明显感知系统正在持续处理，而不是长时间无反馈。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "报价建议逻辑会进一步抽取场景需求、预算约束和候选品类，再根据商品库和提示词输出较完整的清单结构。当前实现还加入了规则回退方案，当模型输出不足或接口异常时，系统仍能基于已有商品数据返回基础推荐结果。这样做让 AI 服务既具备智能生成能力，也具备工程上的稳定性。"
    )

    add_heading(doc, h2_style, "5.5 本章小结")
    add_body_paragraph(
        doc,
        normal_style,
        "本章结合小程序端、商家后台、业务后端和 AI 服务说明了系统的主要实现过程。实现结果表明，当前代码已经能够支撑用户注册登录、商品浏览、流式对话、转人工工单、报价草稿和人工审核等关键功能，并在多端之间形成较清晰的协作关系。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "第6章 系统测试")
    add_heading(doc, h2_style, "6.1 测试环境与方法")
    add_body_paragraph(
        doc,
        normal_style,
        "系统测试以本地开发环境为基础展开，环境包括微信开发者工具、Node.js、Python 3.12、MySQL 8 和桌面浏览器。测试方法采用静态检查与业务流程验证相结合的方式。一方面，通过脚本检查后端与 AI 服务的基础可运行性。另一方面，围绕商品浏览、用户注册、会话创建、流式回复、转人工工单、报价草稿和报价查看等核心场景进行流程测试。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "这种测试方法更适合毕业设计项目。它不会把重点放在大规模压测上，而是关注系统关键链路能否真实打通，数据状态是否一致，页面与接口之间的衔接是否稳定。测试结果因此既能够支撑论文分析，也能直接反映代码目前的运行状态。"
    )

    add_heading(doc, h2_style, "6.2 功能测试")
    add_body_paragraph(
        doc,
        normal_style,
        "功能测试重点围绕用户最常接触的业务路径展开，包括商品浏览与会话流程、转人工与报价流程两部分。通过这两类测试，可以基本覆盖系统从前端入口到后端落库再到人工处理的关键路径。"
    )

    add_heading(doc, h3_style, "6.2.1 商品与会话流程测试")
    add_body_paragraph(
        doc,
        normal_style,
        "在商品与会话流程测试中，首页能够正常读取分类和推荐商品，分类页与详情页能够展示商品图片、规格和价格信息。首次进入系统的用户可以完成注册登录，随后进入聊天页发起咨询。发送消息后，系统能够创建 conversations 记录并写入 messages 记录，最近会话标识也能够在再次进入页面时继续使用。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "流式回复测试显示，小程序端能够持续接收后端转发的 SSE 事件，并将增量内容动态追加到 AI 消息气泡中。聊天页中的打字机效果和最终结果保存逻辑能够正常协同工作。该测试说明，客户端展示逻辑、后端代理逻辑和 AI 服务流式接口之间已经形成稳定联动。"
    )

    add_heading(doc, h3_style, "6.2.2 转人工与报价流程测试")
    add_body_paragraph(
        doc,
        normal_style,
        "转人工测试围绕复杂咨询场景展开。当用户问题涉及正式报价、布线条件不明确或户型复杂时，AI 服务会返回需要人工接手的状态，后端据此更新会话状态并创建工单。后台工作台随后能够看到新增待处理项，工单页面也能读取触发原因和上下文摘要。整个流程说明，系统能够把高风险场景从自动回复平滑切换到人工处理。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "报价测试表明，系统可以根据 AI 推荐的候选商品生成报价草稿，再由商家后台对数量、单价和备注进行调整。保存后，客户侧能够查看最新报价内容。报价不是临时文本，而是以主表和明细表形式保存，并与会话和工单关联。这一结果说明系统已经具备较完整的业务沉淀能力。"
    )

    add_heading(doc, h2_style, "6.3 AI 结果测试")
    add_body_paragraph(
        doc,
        normal_style,
        "AI 结果测试关注两个方面，一是回答内容是否回到商品库和 FAQ 事实上，二是推荐清单是否具备合理性。当前项目中的 FAQ 涵盖零火线、客厅主灯、走廊人体感应、预算说明和转人工规则等高频问题，商品库则给出品牌、型号、价格和库存信息。系统在生成回复前会执行检索，因此回答能够较多引用当前业务数据，而不是停留在泛化表述上。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "在报价与清单测试中，系统会优先组合互补设备，而不是简单重复同一品类商品。对于风险较高或信息不完整的问题，系统也会主动引导进入人工处理，而不是继续给出肯定性结论。这说明 AI 结果已经具备一定业务约束能力。虽然系统仍有继续优化空间，但当前实现已经能够满足毕业设计原型的基本要求。"
    )

    add_heading(doc, h2_style, "6.4 兼容性与性能分析")
    add_body_paragraph(
        doc,
        normal_style,
        "兼容性方面，小程序页面围绕商品展示、聊天消息和报价详情进行布局，结构相对稳定，适合在主流移动端设备上运行。商家后台采用常见浏览器组件实现，适合桌面端访问。图片资源增加本地占位回退逻辑后，页面展示的稳定性得到改善。流式交互采用 SSE 方案，兼顾实现复杂度和体验效果，也更适合当前多端协同架构。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "性能方面，系统已经将页面层、业务层和 AI 层拆分，并加入 Redis 与内存缓存切换能力，为后续扩展打下基础。当前项目尚未引入完整消息队列来处理更大规模订单削峰场景，但整体结构已经为继续扩展留出接口位置。结合静态检查和实际流程联调结果可以看出，系统在原型阶段已经具备较好的可运行性和可扩展性。"
    )

    add_heading(doc, h2_style, "6.5 本章小结")
    add_body_paragraph(
        doc,
        normal_style,
        "本章从测试环境、功能流程、AI 结果和兼容性性能四个方面总结了系统验证情况。测试结果说明，当前系统能够完成智能家居咨询与报价场景中的主要业务链路，并且在流式交互、人工接手和数据落库方面具备较清晰的实现效果。对于软件开发类毕业设计而言，这样的测试结果已经能够支撑系统可用性与研究价值的论证。"
    )

    add_page_break(doc)
    add_heading(doc, h1_style, "结论")
    add_body_paragraph(
        doc,
        normal_style,
        "本文围绕智能家居商家的售前服务场景，设计并实现了一套人机协同的智能家居定制小程序系统。系统从客户入口出发，将商品浏览、注册登录、会话咨询、流式 AI 回复、转人工工单、报价草稿生成和人工审核报价组织为统一业务链路，并通过微信小程序、商家 Web 后台、Node.js 后端、FastAPI AI 服务、MySQL、ChromaDB 和缓存层实现多端协同。论文完成了需求分析、系统设计、系统实现和测试分析，较完整地展示了一个软件开发类毕业设计从业务问题抽象到工程实现落地的全过程。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "本系统的优点和特色主要体现在三个方面。其一，系统不是把 AI 当作孤立聊天功能，而是把商品库、FAQ、会话记录、工单和报价表全部纳入统一业务闭环。其二，系统实现了流式回复与自动转人工协同，能够在效率和可靠性之间保持平衡。其三，系统把 AI 推荐结果结构化为可审核报价草稿，使智能生成真正进入业务流程，而不是停留在展示层。"
    )
    add_body_paragraph(
        doc,
        normal_style,
        "系统仍然存在一些不足。当前知识库仍以商品文本和预设 FAQ 为主，尚未形成商家自主上传多类型文档并自动切片入库的完整能力。缓存层已经实现，但消息队列在订单削峰和高并发处理中的价值还没有被充分展开。AI 清单质量虽然较之前更稳定，但在更复杂的户型和安装条件下仍需进一步训练与规则优化。后续工作可围绕知识上传自动化、消息队列扩展、报价质量评估、更多商家场景适配和更系统的性能压测继续推进，使系统从毕业设计原型进一步发展为更完整的业务平台。"
    )

    add_references(doc, h1_style, normal_style)
    add_acknowledgement(doc, h1_style, normal_style)
    add_appendix(doc, h1_style, normal_style)


def apply_run_font(paragraph, font_name: str, size: float, bold: bool = False, east_asia: str | None = None) -> None:
    if not paragraph.runs and paragraph.text:
        paragraph.add_run(paragraph.text)
    for run in paragraph.runs:
        run.font.name = font_name
        run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia or font_name)
        run.font.size = Pt(size)
        run.bold = bold


def set_exact_spacing(paragraph, line_pt: float, before_pt: float = 0, after_pt: float = 0) -> None:
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(line_pt)
    paragraph.paragraph_format.space_before = Pt(before_pt)
    paragraph.paragraph_format.space_after = Pt(after_pt)


def apply_cover_format(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        if text.startswith("题"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            apply_run_font(paragraph, "黑体", 16, bold=False, east_asia="黑体")
            set_exact_spacing(paragraph, 24, 0, 0)
        elif any(text.startswith(prefix) for prefix in ["姓", "学", "系", "专", "年", "指导教师"]):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            apply_run_font(paragraph, "宋体", 14, east_asia="宋体")
            set_exact_spacing(paragraph, 20, 0, 0)


def apply_abstract_and_toc_format(doc: Document) -> None:
    title_paragraph = find_paragraph(doc, CN_TITLE)
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_run_font(title_paragraph, "黑体", 18, east_asia="黑体")
    set_exact_spacing(title_paragraph, 36, 20, 20)

    abstract_heading = find_paragraph(doc, "摘要")
    abstract_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_run_font(abstract_heading, "黑体", 14, east_asia="黑体")
    set_exact_spacing(abstract_heading, 24, 20, 20)

    abstract_index = find_paragraph_index(doc, "摘要")
    for paragraph in doc.paragraphs[abstract_index + 1 : abstract_index + 4]:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
        apply_run_font(paragraph, "宋体", 12, east_asia="宋体")
        set_exact_spacing(paragraph, 20, 0, 0)

    cn_keywords = find_first_paragraph_startswith(doc, "关键词")
    cn_keywords.alignment = WD_ALIGN_PARAGRAPH.LEFT
    apply_run_font(cn_keywords, "黑体", 12, east_asia="黑体")
    set_exact_spacing(cn_keywords, 20, 0, 0)

    en_title_paragraph = find_paragraph(doc, EN_TITLE)
    en_title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_run_font(en_title_paragraph, "Arial Black", 15)
    set_exact_spacing(en_title_paragraph, 36, 20, 20)

    abstract_en_heading = find_paragraph(doc, "Abstract")
    abstract_en_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_run_font(abstract_en_heading, "Arial Black", 14)
    set_exact_spacing(abstract_en_heading, 24, 20, 20)

    abstract_en_index = find_paragraph_index(doc, "Abstract")
    for paragraph in doc.paragraphs[abstract_en_index + 1 : abstract_en_index + 4]:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Pt(24)
        apply_run_font(paragraph, "Times New Roman", 12)
        set_exact_spacing(paragraph, 20, 0, 0)

    en_keywords = find_first_paragraph_startswith(doc, "Key Words")
    en_keywords.alignment = WD_ALIGN_PARAGRAPH.LEFT
    apply_run_font(en_keywords, "Arial Black", 12)
    set_exact_spacing(en_keywords, 20, 0, 0)

    toc_title = find_paragraph(doc, "目    录")
    toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_run_font(toc_title, "黑体", 18, east_asia="黑体")
    set_exact_spacing(toc_title, 36, 20, 20)

    for paragraph in doc.paragraphs:
        style_name = paragraph.style.name.lower()
        if style_name.startswith("toc"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            apply_run_font(paragraph, "宋体", 12, east_asia="宋体")
            set_exact_spacing(paragraph, 20, 0, 0)


def apply_body_paragraph_format(doc: Document) -> None:
    in_references = False
    in_ack = False
    in_appendix = False
    body_start_index = find_paragraph_index(doc, "第1章 绪论")

    for paragraph in doc.paragraphs[body_start_index:]:
        text = paragraph.text.strip()
        if not text:
            continue

        if text == "参考文献":
            in_references = True
            in_ack = False
            in_appendix = False
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            apply_run_font(paragraph, "黑体", 18, east_asia="黑体")
            set_exact_spacing(paragraph, 36, 20, 20)
            continue
        if text == "谢辞":
            in_references = False
            in_ack = True
            in_appendix = False
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            apply_run_font(paragraph, "黑体", 18, east_asia="黑体")
            set_exact_spacing(paragraph, 36, 20, 20)
            continue
        if text.startswith("附录1"):
            in_references = False
            in_ack = False
            in_appendix = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            apply_run_font(paragraph, "黑体", 18, east_asia="黑体")
            set_exact_spacing(paragraph, 36, 20, 20)
            continue

        if re.match(r"^第\d+章", text) or text == "结论":
            in_references = False
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Pt(0)
            apply_run_font(paragraph, "黑体", 18, east_asia="黑体")
            set_exact_spacing(paragraph, 36, 20, 20)
            continue

        if re.match(r"^\d+\.\d+\s", text):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Pt(0)
            apply_run_font(paragraph, "黑体", 16, east_asia="黑体")
            set_exact_spacing(paragraph, 24, 20, 20)
            continue

        if re.match(r"^\d+\.\d+\.\d+\s", text):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Cm(0.74)
            apply_run_font(paragraph, "黑体", 15, east_asia="黑体")
            set_exact_spacing(paragraph, 20, 20, 20)
            continue

        if re.match(r"^图\d+-\d+", text) or re.match(r"^表\d+-\d+", text):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Pt(0)
            apply_run_font(paragraph, "宋体", 10.5, east_asia="宋体")
            set_exact_spacing(paragraph, 20, 0, 0)
            continue

        if in_references:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Pt(0)
            apply_run_font(paragraph, "宋体", 10.5, east_asia="宋体")
            set_exact_spacing(paragraph, 17, 3, 0)
            continue

        if in_ack or in_appendix:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.first_line_indent = Cm(0.74)
            paragraph.paragraph_format.left_indent = Pt(0)
            apply_run_font(paragraph, "宋体", 12, east_asia="宋体")
            set_exact_spacing(paragraph, 20, 0, 0)
            continue

        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
        paragraph.paragraph_format.left_indent = Pt(0)
        apply_run_font(paragraph, "宋体", 12, east_asia="宋体")
        set_exact_spacing(paragraph, 20, 0, 0)


def apply_table_format(doc: Document) -> None:
    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table)
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    paragraph.paragraph_format.first_line_indent = Pt(0)
                    paragraph.paragraph_format.left_indent = Pt(0)
                    apply_run_font(paragraph, "宋体", 10.5, east_asia="宋体")
                    set_exact_spacing(paragraph, 20, 0, 0)


def remove_comment_markup(doc: Document) -> None:
    comment_tags = {qn("w:commentRangeStart"), qn("w:commentRangeEnd"), qn("w:commentReference")}
    for element in list(doc.element.iter()):
        if element.tag in comment_tags:
            parent = element.getparent()
            if parent is not None:
                parent.remove(element)


def apply_formatting(doc: Document) -> None:
    apply_cover_format(doc)
    apply_abstract_and_toc_format(doc)
    apply_body_paragraph_format(doc)
    apply_table_format(doc)
    remove_comment_markup(doc)


def save_outputs(docx_path: Path, doc_path: Path, pdf_path: Path) -> None:
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        document = word.Documents.Open(str(docx_path))
        try:
            document.TrackRevisions = False
        except Exception:
            pass
        try:
            if document.Revisions.Count:
                document.AcceptAllRevisionsShown()
        except Exception:
            try:
                document.Revisions.AcceptAll()
            except Exception:
                pass
        wd_header_footer_primary = 1
        wd_header_footer_first_page = 2
        wd_header_footer_even_pages = 3
        wd_align_page_number_center = 1
        wd_align_paragraph_center = 1
        wd_page_number_style_arabic = 0
        wd_page_number_style_uppercase_roman = 1
        wd_line_space_exactly = 4
        wd_section_new_page = 2

        def format_word_paragraph(index: int, font_name: str, size: float, align: int, line_pt: float, before_pt: float, after_pt: float, bold: bool = False, first_line_cm: float = 0, left_cm: float = 0):
            paragraph = document.Paragraphs(index)
            paragraph.Alignment = align
            paragraph.SpaceBefore = before_pt
            paragraph.SpaceAfter = after_pt
            paragraph.LineSpacingRule = wd_line_space_exactly
            paragraph.LineSpacing = line_pt
            paragraph.FirstLineIndent = word.CentimetersToPoints(first_line_cm)
            paragraph.LeftIndent = word.CentimetersToPoints(left_cm)
            paragraph.Range.Font.NameFarEast = font_name
            paragraph.Range.Font.Name = font_name
            paragraph.Range.Font.Size = size
            paragraph.Range.Font.Bold = -1 if bold else 0
            paragraph.Range.HighlightColorIndex = 0

        for idx in [9]:
            format_word_paragraph(idx, "黑体", 16, wd_align_paragraph_center, 24, 0, 0)
        for idx in [13, 15, 17, 19, 21, 23]:
            format_word_paragraph(idx, "宋体", 14, wd_align_paragraph_center, 20, 0, 0)
        format_word_paragraph(41, "黑体", 18, wd_align_paragraph_center, 36, 20, 20)
        format_word_paragraph(42, "黑体", 14, wd_align_paragraph_center, 24, 20, 20)
        for idx in [43, 44, 45]:
            format_word_paragraph(idx, "宋体", 12, 3, 20, 0, 0, first_line_cm=0.74)
        format_word_paragraph(47, "黑体", 12, 0, 20, 0, 0)
        format_word_paragraph(48, "Arial Black", 15, wd_align_paragraph_center, 36, 20, 20)
        format_word_paragraph(49, "Arial Black", 14, wd_align_paragraph_center, 24, 20, 20)
        for idx in [50, 51, 52]:
            format_word_paragraph(idx, "Times New Roman", 12, 3, 20, 0, 0)
            document.Paragraphs(idx).FirstLineIndent = 24
        format_word_paragraph(55, "Arial Black", 12, 0, 20, 0, 0)
        format_word_paragraph(56, "黑体", 18, wd_align_paragraph_center, 36, 20, 20)

        document.PageSetup.OddAndEvenPagesHeaderFooter = True
        for section in document.Sections:
            for index in [wd_header_footer_primary, wd_header_footer_even_pages, wd_header_footer_first_page]:
                section.Headers(index).LinkToPrevious = False
                section.Footers(index).LinkToPrevious = False
                section.Headers(index).Range.Text = ""
                section.Footers(index).Range.Text = ""

        if document.Sections.Count >= 2:
            front_section = document.Sections(2)
            front_section.PageSetup.SectionStart = wd_section_new_page
            for footer in [front_section.Footers(wd_header_footer_primary), front_section.Footers(wd_header_footer_even_pages)]:
                footer.PageNumbers.RestartNumberingAtSection = True
                footer.PageNumbers.StartingNumber = 1
                footer.PageNumbers.NumberStyle = wd_page_number_style_uppercase_roman
                footer.PageNumbers.Add(wd_align_page_number_center)
                footer.Range.ParagraphFormat.Alignment = wd_align_paragraph_center
                footer.Range.Font.NameFarEast = "宋体"
                footer.Range.Font.Name = "Times New Roman"
                footer.Range.Font.Size = 10.5

        if document.Sections.Count >= 3:
            body_section = document.Sections(3)
            body_section.PageSetup.SectionStart = wd_section_new_page
            odd_header = body_section.Headers(wd_header_footer_primary)
            odd_header.Range.Text = HEADER_ODD
            odd_header.Range.ParagraphFormat.Alignment = wd_align_paragraph_center
            odd_header.Range.Font.NameFarEast = "宋体"
            odd_header.Range.Font.Name = "Times New Roman"
            odd_header.Range.Font.Size = 10.5

            even_header = body_section.Headers(wd_header_footer_even_pages)
            even_header.Range.Text = HEADER_EVEN
            even_header.Range.ParagraphFormat.Alignment = wd_align_paragraph_center
            even_header.Range.Font.NameFarEast = "宋体"
            even_header.Range.Font.Name = "Times New Roman"
            even_header.Range.Font.Size = 10.5

            for body_footer in [body_section.Footers(wd_header_footer_primary), body_section.Footers(wd_header_footer_even_pages)]:
                body_footer.PageNumbers.RestartNumberingAtSection = True
                body_footer.PageNumbers.StartingNumber = 1
                body_footer.PageNumbers.NumberStyle = wd_page_number_style_arabic
                body_footer.PageNumbers.Add(wd_align_page_number_center)
                body_footer.Range.ParagraphFormat.Alignment = wd_align_paragraph_center
                body_footer.Range.Font.NameFarEast = "宋体"
                body_footer.Range.Font.Name = "Times New Roman"
                body_footer.Range.Font.Size = 10.5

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


def render_preview(pdf_path: Path) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    pdf = fitz.open(str(pdf_path))
    targets = {"图4-1", "图4-2", "图4-3", "图4-4", "表4-1"}
    found_pages: dict[str, int] = {}
    for page_index in range(pdf.page_count):
        text = pdf.load_page(page_index).get_text("text")
        for target in list(targets):
            if target in text and target not in found_pages:
                found_pages[target] = page_index
    for label, page_index in found_pages.items():
        page = pdf.load_page(page_index)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
        out_name = PREVIEW_DIR / f"{label.replace('-', '_')}_page_{page_index + 1}.png"
        pix.save(str(out_name))
    pdf.close()


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    create_flow_diagrams()
    doc = Document(str(INPUT_DOCX))
    update_abstract(doc)
    build_body(doc)
    apply_formatting(doc)
    doc.save(str(OUTPUT_DOCX))
    save_outputs(OUTPUT_DOCX, OUTPUT_DOC, OUTPUT_PDF)
    render_preview(OUTPUT_PDF)
    abstract_len = sum(len(item.replace(" ", "")) for item in CN_ABSTRACT)
    print(f"Chinese abstract length: {abstract_len}")
    print(OUTPUT_DOCX)
    print(OUTPUT_DOC)
    print(OUTPUT_PDF)


if __name__ == "__main__":
    main()
