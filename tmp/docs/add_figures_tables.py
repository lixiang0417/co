from __future__ import annotations

import math
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
INPUT_DOCX = ROOT / "output" / "doc" / "attachment2_modified.docx"
OUTPUT_DOCX = ROOT / "output" / "doc" / "attachment2_with_figures_tables_fixed.docx"
FIG_DIR = ROOT / "output" / "doc" / "figures"
SQL_FILE = ROOT / "database" / "init.sql"
FONT_PATH = Path(r"C:\Windows\Fonts\simsun.ttc")


TABLE_DESCRIPTIONS = {
    "merchants": "商家基础信息表，保存商家名称、联系人、地址和启用状态。",
    "users": "用户信息表，统一保存客户、员工和管理员账号。",
    "user_addresses": "客户安装地址表，保存用户常用安装或收货地址。",
    "brands": "品牌表，保存商家维护的设备品牌。",
    "categories": "品类表，保存商品分类及父子分类关系。",
    "products": "产品 SPU 表，保存商品级名称、型号、描述和状态。",
    "skus": "SKU 表，保存产品规格、价格、库存和销售状态。",
    "product_images": "产品图片表，保存商品展示图片及排序。",
    "conversations": "会话表，保存客户咨询主记录和会话状态。",
    "messages": "消息表，保存客户、AI、顾问和系统消息。",
    "tickets": "工单表，保存转人工后的处理记录。",
    "quotes": "报价单表，保存 AI 草稿和人工审核后的报价结果。",
    "quote_items": "报价单明细表，保存报价中每个 SKU 的数量和金额。",
    "orders": "订单表，保存由报价转化后的订单主记录。",
    "order_items": "订单明细表，保存订单中每个 SKU 的数量和金额。",
}

FIELD_DESCRIPTIONS = {
    "id": "主键编号",
    "merchant_id": "商家编号",
    "name": "名称",
    "contact_name": "联系人姓名",
    "contact_phone": "联系电话",
    "address": "地址",
    "status": "业务状态",
    "created_at": "创建时间",
    "updated_at": "更新时间",
    "role": "用户角色",
    "nickname": "用户昵称",
    "phone": "手机号",
    "wechat_openid": "微信小程序 OpenID",
    "avatar_url": "头像地址",
    "user_id": "客户编号",
    "province": "省份",
    "city": "城市",
    "district": "区县",
    "detail": "详细地址",
    "is_default": "是否默认地址",
    "parent_id": "父级分类编号",
    "brand_id": "品牌编号",
    "category_id": "品类编号",
    "model": "产品型号",
    "description": "产品描述",
    "product_id": "产品编号",
    "sku_code": "SKU 编码",
    "spec": "规格参数",
    "price": "销售价格",
    "stock": "库存数量",
    "url": "图片地址",
    "sort_no": "排序号",
    "summary": "会话摘要",
    "conversation_id": "会话编号",
    "sender": "发送方",
    "content": "消息内容",
    "meta": "消息扩展信息",
    "assigned_to": "分配员工编号",
    "reason": "转人工原因",
    "payload": "工单扩展数据",
    "ticket_id": "工单编号",
    "total_amount": "总金额",
    "remark": "备注",
    "quote_id": "报价单编号",
    "sku_id": "SKU 编号",
    "quantity": "数量",
    "unit_price": "单价",
    "line_amount": "行金额",
    "order_no": "订单编号",
    "order_id": "订单编号",
}


def simsun(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    # Use the TTC Songti font for all diagram text. Some Windows simsunb.ttf
    # builds do not contain full Chinese glyphs and render titles as boxes.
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
    fill: str = "#12352f",
    line_gap: int = 8,
) -> None:
    x1, y1, x2, y2 = box
    lines: list[str] = []
    for part in text.split("\n"):
        lines.extend(wrap_text(draw, part, font, x2 - x1 - 36))
    heights = [text_size(draw, line, font)[1] for line in lines]
    total_h = sum(heights) + line_gap * max(len(lines) - 1, 0)
    y = y1 + (y2 - y1 - total_h) // 2
    for line, h in zip(lines, heights):
        w, _ = text_size(draw, line, font)
        draw.text((x1 + (x2 - x1 - w) // 2, y), line, font=font, fill=fill)
        y += h + line_gap


def draw_round_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    body: str,
    fill: str = "#ffffff",
    outline: str = "#0f766e",
) -> None:
    draw.rounded_rectangle(box, radius=28, fill=fill, outline=outline, width=3)
    x1, y1, x2, y2 = box
    title_font = simsun(42, bold=True)
    body_font = simsun(34)
    draw_centered_text(draw, (x1 + 20, y1 + 16, x2 - 20, y1 + 72), title, title_font)
    draw.line((x1 + 24, y1 + 84, x2 - 24, y1 + 84), fill="#dbe8e3", width=2)
    draw_centered_text(draw, (x1 + 24, y1 + 96, x2 - 24, y2 - 18), body, body_font, fill="#344054")


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], fill: str = "#475467", width: int = 4) -> None:
    draw.line((start[0], start[1], end[0], end[1]), fill=fill, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 18
    left = (end[0] - length * math.cos(angle - math.pi / 6), end[1] - length * math.sin(angle - math.pi / 6))
    right = (end[0] - length * math.cos(angle + math.pi / 6), end[1] - length * math.sin(angle + math.pi / 6))
    draw.polygon([end, left, right], fill=fill)


def make_architecture_diagram(path: Path) -> None:
    image = Image.new("RGB", (1800, 1180), "#fbfffd")
    draw = ImageDraw.Draw(image)
    font = simsun(36)
    title_font = simsun(48, bold=True)
    draw.text((70, 46), "系统框架图", font=title_font, fill="#12352f")
    draw.text((70, 110), "系统采用小程序、Web 后台、业务后端、AI 服务和数据层协同工作的分层结构。", font=font, fill="#475467")

    boxes = {
        "mini": (80, 210, 500, 420),
        "web": (80, 520, 500, 730),
        "backend": (660, 300, 1140, 640),
        "ai": (1300, 210, 1720, 490),
        "data": (1300, 600, 1720, 890),
        "cache": (660, 760, 1140, 960),
    }
    draw_round_box(draw, boxes["mini"], "微信小程序端", "用户登录\n商品浏览\nAI 咨询\n报价查看", "#ffffff", "#0f766e")
    draw_round_box(draw, boxes["web"], "商家 Web 后台", "工作台\n商品管理\n会话处理\n工单与报价审核", "#ffffff", "#0f766e")
    draw_round_box(draw, boxes["backend"], "Node.js 业务后端", "Express 路由\nJWT 权限控制\n商品、会话、工单、报价服务\nSSE 流式代理", "#eefbf6", "#0f766e")
    draw_round_box(draw, boxes["ai"], "FastAPI AI 服务", "RAG 检索\n提示词组织\n火山方舟模型调用\n回复与报价建议", "#fffaf0", "#b45309")
    draw_round_box(draw, boxes["data"], "数据存储层", "MySQL 业务数据库\nChromaDB 向量索引\n商品、消息、工单、报价数据", "#f7fbff", "#2563eb")
    draw_round_box(draw, boxes["cache"], "缓存与异步扩展层", "Redis 或内存缓存\n商品分类缓存\n订单削峰填谷扩展点", "#ffffff", "#64748b")

    arrow(draw, (500, 315), (660, 405))
    arrow(draw, (500, 625), (660, 535))
    arrow(draw, (1140, 420), (1300, 350))
    arrow(draw, (1140, 540), (1300, 720))
    arrow(draw, (900, 640), (900, 760))
    arrow(draw, (1300, 800), (1140, 860))
    arrow(draw, (1300, 365), (1140, 365))

    label_font = simsun(30)
    for pos, text in [
        ((545, 340), "HTTP/API"),
        ((1165, 325), "AI 接口"),
        ((1180, 680), "SQL/索引"),
        ((930, 690), "缓存读取"),
        ((1160, 385), "SSE 返回"),
    ]:
        draw.text(pos, text, font=label_font, fill="#475467")

    image.save(path, dpi=(300, 300))


def entity_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    lines: list[str],
    fill: str = "#ffffff",
    outline: str = "#0f766e",
) -> None:
    draw.rounded_rectangle(box, radius=18, fill=fill, outline=outline, width=3)
    x1, y1, x2, y2 = box
    title_font = simsun(36, bold=True)
    line_font = simsun(30)
    draw_centered_text(draw, (x1 + 10, y1 + 8, x2 - 10, y1 + 48), title, title_font)
    draw.line((x1 + 16, y1 + 58, x2 - 16, y1 + 58), fill="#dbe8e3", width=2)
    y = y1 + 70
    for line in lines:
        draw.text((x1 + 18, y), line, font=line_font, fill="#344054")
        y += 36


def make_er_diagram(path: Path) -> None:
    image = Image.new("RGB", (2100, 2400), "#fbfffd")
    draw = ImageDraw.Draw(image)
    title_font = simsun(48, bold=True)
    draw.text((70, 48), "数据库 ER 实例图", font=title_font, fill="#12352f")
    draw.text((70, 112), "图中展示系统主要实体及一对多关系，PK 表示主键，FK 表示外键。", font=simsun(34), fill="#475467")

    boxes = {
        "merchants": (70, 210, 410, 390),
        "users": (620, 210, 960, 430),
        "addresses": (1180, 210, 1520, 390),
        "brands": (70, 560, 410, 740),
        "categories": (520, 560, 860, 770),
        "products": (970, 540, 1350, 790),
        "skus": (1510, 540, 1900, 760),
        "images": (1510, 850, 1900, 1030),
        "conversations": (70, 1040, 470, 1270),
        "messages": (620, 1040, 960, 1230),
        "tickets": (1120, 1040, 1500, 1270),
        "quotes": (70, 1490, 470, 1740),
        "quote_items": (620, 1490, 1000, 1700),
        "orders": (1120, 1490, 1500, 1740),
        "order_items": (1580, 1490, 1980, 1700),
    }

    entity_box(draw, boxes["merchants"], "merchants 商家", ["PK id", "name", "contact_phone", "status"], "#eefbf6")
    entity_box(draw, boxes["users"], "users 用户", ["PK id", "FK merchant_id", "role", "wechat_openid", "phone"], "#eefbf6")
    entity_box(draw, boxes["addresses"], "user_addresses 地址", ["PK id", "FK user_id", "province/city", "detail"], "#ffffff")
    entity_box(draw, boxes["brands"], "brands 品牌", ["PK id", "FK merchant_id", "name"], "#ffffff")
    entity_box(draw, boxes["categories"], "categories 品类", ["PK id", "FK merchant_id", "FK parent_id", "name"], "#ffffff")
    entity_box(draw, boxes["products"], "products 产品", ["PK id", "FK merchant_id", "FK brand_id", "FK category_id", "name/model"], "#fffaf0", "#b45309")
    entity_box(draw, boxes["skus"], "skus SKU", ["PK id", "FK product_id", "sku_code", "price/stock"], "#fffaf0", "#b45309")
    entity_box(draw, boxes["images"], "product_images 图片", ["PK id", "FK product_id", "url", "sort_no"], "#ffffff")
    entity_box(draw, boxes["conversations"], "conversations 会话", ["PK id", "FK merchant_id", "FK user_id", "status", "summary"], "#f7fbff", "#2563eb")
    entity_box(draw, boxes["messages"], "messages 消息", ["PK id", "FK conversation_id", "sender", "content"], "#ffffff")
    entity_box(draw, boxes["tickets"], "tickets 工单", ["PK id", "FK conversation_id", "FK merchant_id", "FK assigned_to", "status"], "#ffffff")
    entity_box(draw, boxes["quotes"], "quotes 报价单", ["PK id", "FK merchant_id", "FK user_id", "FK conversation_id", "FK ticket_id"], "#fffaf0", "#b45309")
    entity_box(draw, boxes["quote_items"], "quote_items 报价明细", ["PK id", "FK quote_id", "FK sku_id", "quantity", "line_amount"], "#ffffff")
    entity_box(draw, boxes["orders"], "orders 订单", ["PK id", "FK merchant_id", "FK user_id", "FK quote_id", "order_no"], "#ffffff")
    entity_box(draw, boxes["order_items"], "order_items 订单明细", ["PK id", "FK order_id", "FK sku_id", "quantity", "line_amount"], "#ffffff")

    relationships = [
        ("merchants", "users", "1:N"),
        ("users", "addresses", "1:N"),
        ("merchants", "brands", "1:N"),
        ("merchants", "categories", "1:N"),
        ("brands", "products", "1:N"),
        ("categories", "products", "1:N"),
        ("products", "skus", "1:N"),
        ("products", "images", "1:N"),
        ("merchants", "conversations", "1:N"),
        ("users", "conversations", "1:N"),
        ("conversations", "messages", "1:N"),
        ("conversations", "tickets", "1:N"),
        ("conversations", "quotes", "1:N"),
        ("tickets", "quotes", "1:N"),
        ("quotes", "quote_items", "1:N"),
        ("skus", "quote_items", "1:N"),
        ("quotes", "orders", "1:N"),
        ("orders", "order_items", "1:N"),
        ("skus", "order_items", "1:N"),
    ]
    centers = {k: ((v[0] + v[2]) // 2, (v[1] + v[3]) // 2) for k, v in boxes.items()}
    label_font = simsun(28)
    for left, right, label in relationships:
        start = centers[left]
        end = centers[right]
        arrow(draw, start, end, fill="#64748b", width=3)
        mid = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2)
        draw.rounded_rectangle((mid[0] - 36, mid[1] - 20, mid[0] + 36, mid[1] + 20), radius=10, fill="#ffffff", outline="#cbd5e1", width=1)
        draw_centered_text(draw, (mid[0] - 36, mid[1] - 20, mid[0] + 36, mid[1] + 20), label, label_font, fill="#475467")

    image.save(path, dpi=(300, 300))


def split_sql_columns(body: str) -> list[str]:
    lines = []
    current = ""
    depth = 0
    quote = False
    for char in body:
        if char == "'" and (not current or current[-1] != "\\"):
            quote = not quote
        if not quote:
            if char == "(":
                depth += 1
            elif char == ")":
                depth = max(depth - 1, 0)
            elif char == "," and depth == 0:
                if current.strip():
                    lines.append(current.strip())
                current = ""
                continue
        current += char
    if current.strip():
        lines.append(current.strip())
    return [line.replace("\n", " ").strip() for line in lines]


def parse_schema() -> list[dict]:
    sql = SQL_FILE.read_text(encoding="utf-8")
    tables = []
    for match in re.finditer(r"CREATE TABLE (\w+) \((.*?)\) ENGINE=InnoDB;", sql, re.S):
        table_name = match.group(1)
        body = match.group(2)
        fk_map: dict[str, str] = {}
        unique_fields: set[str] = set()
        for cm in re.finditer(r"CONSTRAINT\s+\w+\s+FOREIGN KEY \((\w+)\) REFERENCES (\w+)\((\w+)\)", body):
            fk_map[cm.group(1)] = f"FK->{cm.group(2)}.{cm.group(3)}"
        for um in re.finditer(r"UNIQUE KEY\s+\w+\s+\(([^)]+)\)", body):
            for field in um.group(1).split(","):
                unique_fields.add(field.strip().strip("`"))

        fields = []
        for item in split_sql_columns(body):
            if item.startswith(("KEY ", "UNIQUE KEY", "FULLTEXT KEY", "CONSTRAINT")):
                continue
            field_match = re.match(r"^(\w+)\s+(.+?)(?=\s+(?:PRIMARY|NOT|NULL|DEFAULT|COMMENT|AUTO_INCREMENT|ON\s+UPDATE)|$)", item)
            if not field_match:
                continue
            field = field_match.group(1)
            dtype = field_match.group(2).strip()
            key_parts = []
            if "PRIMARY KEY" in item:
                key_parts.append("PK")
            if "AUTO_INCREMENT" in item:
                key_parts.append("AUTO")
            if field in fk_map:
                key_parts.append(fk_map[field])
            if field in unique_fields:
                key_parts.append("UNIQUE")
            nullable = "否" if "NOT NULL" in item or "PRIMARY KEY" in item else "是"
            default_match = re.search(r"DEFAULT\s+((?:'[^']*')|[^\s,]+)", item)
            default = default_match.group(1).strip("'") if default_match else "-"
            comment_match = re.search(r"COMMENT\s+'([^']*)'", item)
            comment = comment_match.group(1) if comment_match else FIELD_DESCRIPTIONS.get(field, "")
            fields.append(
                {
                    "field": field,
                    "type": dtype,
                    "key": "；".join(key_parts) if key_parts else "-",
                    "nullable": nullable,
                    "default": default,
                    "comment": comment or "-",
                }
            )
        tables.append({"name": table_name, "description": TABLE_DESCRIPTIONS.get(table_name, ""), "fields": fields})
    return tables


def set_run_font(run, size: float = 10.5, bold: bool = False) -> None:
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    run.bold = bold


def set_paragraph_font(paragraph, size: float = 10.5, bold: bool = False) -> None:
    for run in paragraph.runs:
        set_run_font(run, size, bold)


def move_after(cursor, element):
    cursor.addnext(element)
    return element


def add_blank_after(doc: Document, cursor):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    return move_after(cursor, p._p)


def add_paragraph_after(doc: Document, cursor, text: str, align=None, bold: bool = False):
    p = doc.add_paragraph()
    p.add_run(text)
    set_paragraph_font(p, 10.5, bold)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    return move_after(cursor, p._p), p


def add_picture_after(doc: Document, cursor, image_path: Path, width_inches: float):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    return move_after(cursor, p._p), p


def add_figure(doc: Document, cursor, image_path: Path, caption: str, width_inches: float):
    cursor = add_blank_after(doc, cursor)
    cursor, _ = add_picture_after(doc, cursor, image_path, width_inches)
    cursor, caption_para = add_paragraph_after(doc, cursor, caption, WD_ALIGN_PARAGRAPH.CENTER)
    set_paragraph_font(caption_para, 10.5)
    cursor = add_blank_after(doc, cursor)
    return cursor


def set_cell_text(cell, text: str, bold: bool = False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(str(text))
    set_run_font(run, 10.5, bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_table_borders(table):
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


def add_table_after(doc: Document, cursor, caption: str, headers: list[str], rows: list[list[str]]):
    cursor = add_blank_after(doc, cursor)
    cursor, caption_para = add_paragraph_after(doc, cursor, caption, WD_ALIGN_PARAGRAPH.CENTER)
    set_paragraph_font(caption_para, 10.5)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for idx, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[idx], header, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value)
    for row in table.rows:
        row.height_rule = None
    set_table_borders(table)
    cursor = move_after(cursor, table._tbl)
    cursor = add_blank_after(doc, cursor)
    return cursor


def find_paragraph(doc: Document, startswith: str):
    for paragraph in doc.paragraphs:
        if paragraph.text.strip().startswith(startswith):
            return paragraph
    raise ValueError(f"paragraph not found: {startswith}")


def build_document() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    arch_path = FIG_DIR / "system_architecture.png"
    er_path = FIG_DIR / "database_er.png"
    make_architecture_diagram(arch_path)
    make_er_diagram(er_path)

    doc = Document(INPUT_DOCX)
    arch_anchor = find_paragraph(doc, "系统总体架构采用")
    er_anchor = find_paragraph(doc, "数据库实体关系围绕")
    table_anchor = find_paragraph(doc, "系统的核心数据表包括")

    add_figure(doc, arch_anchor._p, arch_path, "图4-1 系统框架图", 5.9)
    add_figure(doc, er_anchor._p, er_path, "图4-2 数据库 ER 实例图", 6.2)

    cursor = table_anchor._p
    cursor, intro = add_paragraph_after(
        doc,
        cursor,
        "根据系统数据库初始化脚本和 Sequelize 模型关系，系统数据库表结构如下。表中列出各数据表的业务含义、字段类型、键约束、是否允许为空、默认值和字段说明，用于支撑商品浏览、AI 会话、工单处理、报价审核和订单扩展等功能。",
    )
    intro.paragraph_format.first_line_indent = Pt(21)

    schema = parse_schema()
    overview_rows = []
    for table in schema:
        rels = []
        for field in table["fields"]:
            if "FK->" in field["key"]:
                rels.append(f'{field["field"]}{field["key"].replace("FK->", "->")}')
        overview_rows.append([table["name"], table["description"], "；".join(rels) if rels else "-"])
    cursor = add_table_after(doc, cursor, "表4-1 数据库表结构总览", ["表名", "表说明", "主要关联"], overview_rows)

    headers = ["字段名", "数据类型", "键约束", "允许空", "默认值", "说明"]
    for idx, table in enumerate(schema, start=2):
        rows = [
            [field["field"], field["type"], field["key"], field["nullable"], field["default"], field["comment"]]
            for field in table["fields"]
        ]
        cursor = add_table_after(doc, cursor, f'表4-{idx} {table["name"]} 表结构', headers, rows)

    # Ensure added document text uses Songti 5 in tables and captions. Existing body remains untouched.
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)


if __name__ == "__main__":
    build_document()
    print(OUTPUT_DOCX)
