from __future__ import annotations

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import math
import re
import shutil
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.shared import Pt, Cm
from docx.text.paragraph import Paragraph


SRC = Path(r"C:\Users\ausa\Desktop\论文yyyy\212206031_邱明_人机协同的智能家居定制小程序系统_摘要重写清理版.docx")
OUT = SRC.with_name("212206031_邱明_人机协同的智能家居定制小程序系统_图表引用代码完善版.docx")
PDF = OUT.with_suffix(".pdf")
TMP = Path(r"D:\Download\smart-home-ai-reviewed-package-web-card-ui\smart-home-ai-reviewed-package\tmp\docs\generated_diagrams")

DPI = 300
FONT_PATH = Path(r"C:\Windows\Fonts\simsun.ttc")
BOLD_FONT_PATH = Path(r"C:\Windows\Fonts\simhei.ttf")
BLACK = (38, 43, 48)
BLUE = (221, 237, 250)
YELLOW = (255, 238, 190)
GREEN = (221, 244, 224)
PINK = (250, 224, 226)
CYAN = (223, 247, 244)
GRAY = (244, 246, 248)


def cm_to_px(cm: float) -> int:
    return int(round(cm / 2.54 * DPI))


FONT_5 = ImageFont.truetype(str(FONT_PATH), int(round(10.5 / 72 * DPI)))
FONT_5_BOLD = ImageFont.truetype(str(BOLD_FONT_PATH), int(round(10.5 / 72 * DPI)))


def save_image(img: Image.Image, fmt: str) -> bytes:
    buffer = BytesIO()
    if fmt.upper() == "JPEG":
        img.convert("RGB").save(buffer, format="JPEG", quality=96, dpi=(DPI, DPI))
    else:
        img.save(buffer, format="PNG", dpi=(DPI, DPI))
    return buffer.getvalue()


def canvas(width_cm: float, height_cm: float) -> Image.Image:
    return Image.new("RGB", (cm_to_px(width_cm), cm_to_px(height_cm)), "white")


def text_bbox(draw: ImageDraw.ImageDraw, text: str, font=FONT_5) -> tuple[int, int, int, int]:
    return draw.textbbox((0, 0), text, font=font)


def draw_center_text(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, font=FONT_5, fill=BLACK):
    lines = str(text).split("\n")
    line_heights = []
    widths = []
    for line in lines:
        b = text_bbox(draw, line, font)
        widths.append(b[2] - b[0])
        line_heights.append(b[3] - b[1])
    gap = int(FONT_5.size * 0.25)
    total_h = sum(line_heights) + gap * (len(lines) - 1)
    x1, y1, x2, y2 = box
    y = y1 + (y2 - y1 - total_h) / 2
    for line, w, h in zip(lines, widths, line_heights):
        draw.text((x1 + (x2 - x1 - w) / 2, y), line, font=font, fill=fill)
        y += h + gap


def rect(draw, box, text="", fill="white", width=4, font=FONT_5):
    draw.rectangle(box, outline=BLACK, width=width, fill=fill)
    if text:
        draw_center_text(draw, box, text, font=font)


def round_rect(draw, box, text="", fill="white", radius=24, width=4, font=FONT_5):
    draw.rounded_rectangle(box, radius=radius, outline=BLACK, width=width, fill=fill)
    if text:
        draw_center_text(draw, box, text, font=font)


def ellipse(draw, box, text="", width=4, font=FONT_5, underline=False):
    draw.ellipse(box, outline=BLACK, width=width, fill="white")
    if text:
        draw_center_text(draw, box, text, font=font)
        if underline:
            b = text_bbox(draw, text, font)
            cx = (box[0] + box[2]) / 2
            cy = (box[1] + box[3]) / 2
            tw = b[2] - b[0]
            th = b[3] - b[1]
            y = cy + th * 0.42
            draw.line((cx - tw / 2, y, cx + tw / 2, y), fill=BLACK, width=2)


def diamond(draw, center, size, text="", width=4, font=FONT_5):
    x, y = center
    w, h = size
    pts = [(x, y - h // 2), (x + w // 2, y), (x, y + h // 2), (x - w // 2, y)]
    draw.polygon(pts, outline=BLACK, fill="white")
    draw.line(pts + [pts[0]], fill=BLACK, width=width)
    if text:
        draw_center_text(draw, (x - w // 2, y - h // 2, x + w // 2, y + h // 2), text, font=font)


def line(draw, start, end, width=4):
    draw.line((start[0], start[1], end[0], end[1]), fill=BLACK, width=width)


def arrow(draw, start, end, width=4):
    line(draw, start, end, width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = int(FONT_5.size * 0.45)
    p1 = (end[0] - size * math.cos(angle - math.pi / 6), end[1] - size * math.sin(angle - math.pi / 6))
    p2 = (end[0] - size * math.cos(angle + math.pi / 6), end[1] - size * math.sin(angle + math.pi / 6))
    draw.polygon([end, p1, p2], fill=BLACK)


def cardinal(draw, xy, text):
    draw.text(xy, text, font=FONT_5, fill=BLACK)


def attr(draw, center, text, underline=False, w=230, h=78):
    x, y = center
    ellipse(draw, (x - w // 2, y - h // 2, x + w // 2, y + h // 2), text, underline=underline)


def draw_fig_3_1() -> bytes:
    img = canvas(13.2, 7.33)
    d = ImageDraw.Draw(img)
    w, h = img.size
    rect(d, (w * 0.34, h * 0.38, w * 0.66, h * 0.56), "智能家居定制\n小程序系统", fill=PINK, font=FONT_5_BOLD)
    nodes = [
        ((w * 0.05, h * 0.15, w * 0.27, h * 0.30), "客户\n小程序端", BLUE),
        ((w * 0.73, h * 0.15, w * 0.95, h * 0.30), "商家\nWeb 后台", YELLOW),
        ((w * 0.05, h * 0.68, w * 0.28, h * 0.83), "AI 服务\nRAG 与模型", CYAN),
        ((w * 0.72, h * 0.68, w * 0.95, h * 0.83), "数据库\nMySQL Redis", GREEN),
        ((w * 0.39, h * 0.72, w * 0.61, h * 0.87), "业务后端\nNode.js", GRAY),
    ]
    for box, text, fill in nodes:
        rect(d, tuple(map(int, box)), text, fill=fill)
    arrows = [
        ((w * 0.27, h * 0.23), (w * 0.34, h * 0.43)),
        ((w * 0.73, h * 0.23), (w * 0.66, h * 0.43)),
        ((w * 0.28, h * 0.75), (w * 0.39, h * 0.78)),
        ((w * 0.72, h * 0.75), (w * 0.61, h * 0.78)),
        ((w * 0.50, h * 0.72), (w * 0.50, h * 0.56)),
    ]
    for s, e in arrows:
        arrow(d, tuple(map(int, s)), tuple(map(int, e)))
    d.text((int(w * 0.06), int(h * 0.36)), "浏览商品、发起咨询、查看方案", font=FONT_5, fill=BLACK)
    d.text((int(w * 0.62), int(h * 0.36)), "维护商品、监控会话、审核报价", font=FONT_5, fill=BLACK)
    return save_image(img, "JPEG")


def draw_fig_4_1() -> bytes:
    img = canvas(14.61, 9.04)
    d = ImageDraw.Draw(img)
    w, h = img.size
    layers = [
        ("展示层", ["微信小程序", "商家 Web 后台", "AI 导购交互", "报价查看"], BLUE),
        ("接口层", ["Express 路由", "鉴权中间件", "SSE 流式接口", "缓存接口"], YELLOW),
        ("业务层", ["用户与商品", "会话与消息", "人工接管", "报价审核"], PINK),
        ("AI 服务层", ["FastAPI", "RAG 检索", "Ark 大模型", "方案体检"], CYAN),
        ("数据层", ["MySQL", "Redis", "ChromaDB", "图片资源"], GREEN),
    ]
    top = int(h * 0.06)
    row_h = int(h * 0.145)
    gap = int(h * 0.018)
    for idx, (label, items, fill) in enumerate(layers):
        y1 = top + idx * (row_h + gap)
        y2 = y1 + row_h
        rect(d, (int(w * 0.02), y1, int(w * 0.14), y2), label, fill=fill, font=FONT_5_BOLD)
        rect(d, (int(w * 0.17), y1, int(w * 0.97), y2), "", fill=fill)
        item_w = int(w * 0.18)
        for j, item in enumerate(items):
            x1 = int(w * 0.20 + j * w * 0.19)
            rect(d, (x1, y1 + 22, x1 + item_w, y2 - 22), item, fill="white")
        if idx < len(layers) - 1:
            arrow(d, (int(w * 0.57), y2 + 4), (int(w * 0.57), y2 + gap - 6), width=3)
    d.text((int(w * 0.28), int(h * 0.94)), "数据流向：客户请求 -> 接口层 -> 业务处理 -> AI 检索生成 -> 数据存储与返回", font=FONT_5, fill=BLACK)
    return save_image(img, "PNG")


def draw_fig_4_2() -> bytes:
    img = canvas(13.2, 5.06)
    d = ImageDraw.Draw(img)
    w, h = img.size
    rect(d, (int(w * 0.33), int(h * 0.06), int(w * 0.67), int(h * 0.18)), "人机协同智能家居定制小程序系统", fill=PINK, font=FONT_5_BOLD)
    groups = [
        ("客户服务", ["注册登录", "商品浏览", "智能对话"], BLUE),
        ("商家后台", ["商品管理", "会话监控", "报价审核"], YELLOW),
        ("AI 协同", ["流式回复", "RAG 推荐", "方案体检"], CYAN),
        ("业务后端", ["权限校验", "SSE 推送", "缓存加速"], GREEN),
        ("数据管理", ["会话消息", "报价订单", "知识片段"], GRAY),
    ]
    top_y = int(h * 0.30)
    box_w = int(w * 0.16)
    start_x = int(w * 0.04)
    step = int(w * 0.19)
    for i, (g, subs, fill) in enumerate(groups):
        x1 = start_x + i * step
        rect(d, (x1, top_y, x1 + box_w, top_y + int(h * 0.12)), g, fill=fill, font=FONT_5_BOLD)
        line(d, (x1 + box_w // 2, int(h * 0.18)), (x1 + box_w // 2, top_y), width=3)
        for j, sub in enumerate(subs):
            y1 = top_y + int(h * 0.18) + j * int(h * 0.15)
            rect(d, (x1, y1, x1 + box_w, y1 + int(h * 0.10)), sub, fill="white", width=3)
            line(d, (x1 + box_w // 2, top_y + int(h * 0.12)), (x1 + box_w // 2, y1), width=2)
    line(d, (int(w * 0.50), int(h * 0.18)), (start_x + 4 * step + box_w // 2, int(h * 0.18)), width=3)
    line(d, (start_x + box_w // 2, int(h * 0.18)), (int(w * 0.50), int(h * 0.18)), width=3)
    return save_image(img, "JPEG")


def draw_er_user_conversation() -> bytes:
    img = canvas(14.61, 8.4)
    d = ImageDraw.Draw(img)
    w, h = img.size
    user = (int(w * 0.08), int(h * 0.38), int(w * 0.22), int(h * 0.52))
    conv = (int(w * 0.43), int(h * 0.18), int(w * 0.57), int(h * 0.32))
    msg = (int(w * 0.43), int(h * 0.62), int(w * 0.57), int(h * 0.76))
    staff = (int(w * 0.74), int(h * 0.18), int(w * 0.88), int(h * 0.32))
    ai = (int(w * 0.74), int(h * 0.62), int(w * 0.88), int(h * 0.76))
    for b, t in [(user, "用户"), (conv, "会话"), (msg, "消息"), (staff, "商家员工"), (ai, "AI 服务")]:
        rect(d, b, t)
    diamond(d, (int(w * 0.33), int(h * 0.45)), (160, 100), "发起")
    line(d, (user[2], (user[1] + user[3]) // 2), (int(w * 0.33) - 80, int(h * 0.45)))
    line(d, (int(w * 0.33) + 80, int(h * 0.45)), (conv[0], (conv[1] + conv[3]) // 2))
    cardinal(d, (int(w * 0.235), int(h * 0.39)), "1")
    cardinal(d, (int(w * 0.395), int(h * 0.36)), "n")
    diamond(d, (int(w * 0.50), int(h * 0.47)), (160, 100), "包含")
    line(d, ((conv[0] + conv[2]) // 2, conv[3]), (int(w * 0.50), int(h * 0.47) - 50))
    line(d, (int(w * 0.50), int(h * 0.47) + 50), ((msg[0] + msg[2]) // 2, msg[1]))
    cardinal(d, (int(w * 0.51), int(h * 0.34)), "1")
    cardinal(d, (int(w * 0.51), int(h * 0.58)), "n")
    diamond(d, (int(w * 0.66), int(h * 0.25)), (160, 100), "接管")
    line(d, (conv[2], (conv[1] + conv[3]) // 2), (int(w * 0.66) - 80, int(h * 0.25)))
    line(d, (int(w * 0.66) + 80, int(h * 0.25)), (staff[0], (staff[1] + staff[3]) // 2))
    cardinal(d, (int(w * 0.59), int(h * 0.19)), "n")
    cardinal(d, (int(w * 0.71), int(h * 0.19)), "1")
    diamond(d, (int(w * 0.66), int(h * 0.69)), (160, 100), "回复")
    line(d, (msg[2], (msg[1] + msg[3]) // 2), (int(w * 0.66) - 80, int(h * 0.69)))
    line(d, (int(w * 0.66) + 80, int(h * 0.69)), (ai[0], (ai[1] + ai[3]) // 2))
    cardinal(d, (int(w * 0.59), int(h * 0.63)), "n")
    cardinal(d, (int(w * 0.71), int(h * 0.63)), "1")
    for c, t, pk in [
        ((w * 0.07, h * 0.18), "用户ID", True), ((w * 0.09, h * 0.27), "昵称", False), ((w * 0.08, h * 0.64), "手机号", False), ((w * 0.19, h * 0.68), "角色", False),
        ((w * 0.37, h * 0.08), "会话ID", True), ((w * 0.50, h * 0.07), "状态", False), ((w * 0.62, h * 0.08), "接管标记", False), ((w * 0.37, h * 0.37), "摘要", False),
        ((w * 0.35, h * 0.83), "消息ID", True), ((w * 0.50, h * 0.90), "发送方", False), ((w * 0.64, h * 0.83), "内容", False),
        ((w * 0.90, h * 0.09), "员工ID", True), ((w * 0.94, h * 0.24), "姓名", False),
        ((w * 0.91, h * 0.64), "服务名", False), ((w * 0.94, h * 0.79), "模型接口", False),
    ]:
        attr(d, (int(c[0]), int(c[1])), t, underline=pk)
    return save_image(img, "PNG")


def draw_er_product_quote() -> bytes:
    img = canvas(14.61, 8.4)
    d = ImageDraw.Draw(img)
    w, h = img.size
    product = (int(w * 0.08), int(h * 0.35), int(w * 0.22), int(h * 0.49))
    sku = (int(w * 0.39), int(h * 0.18), int(w * 0.53), int(h * 0.32))
    image = (int(w * 0.39), int(h * 0.58), int(w * 0.53), int(h * 0.72))
    conv = (int(w * 0.69), int(h * 0.15), int(w * 0.83), int(h * 0.29))
    quote = (int(w * 0.69), int(h * 0.42), int(w * 0.83), int(h * 0.56))
    item = (int(w * 0.69), int(h * 0.70), int(w * 0.83), int(h * 0.84))
    for b, t in [(product, "商品"), (sku, "SKU"), (image, "商品图片"), (conv, "会话"), (quote, "报价单"), (item, "报价明细")]:
        rect(d, b, t)
    diamond(d, (int(w * 0.31), int(h * 0.25)), (150, 95), "拥有")
    line(d, (product[2], int(h * 0.42)), (int(w * 0.31) - 75, int(h * 0.25)))
    line(d, (int(w * 0.31) + 75, int(h * 0.25)), (sku[0], int(h * 0.25)))
    cardinal(d, (int(w * 0.24), int(h * 0.30)), "1")
    cardinal(d, (int(w * 0.36), int(h * 0.19)), "n")
    diamond(d, (int(w * 0.31), int(h * 0.65)), (150, 95), "展示")
    line(d, (product[2], int(h * 0.42)), (int(w * 0.31) - 75, int(h * 0.65)))
    line(d, (int(w * 0.31) + 75, int(h * 0.65)), (image[0], int(h * 0.65)))
    cardinal(d, (int(w * 0.24), int(h * 0.50)), "1")
    cardinal(d, (int(w * 0.36), int(h * 0.58)), "n")
    diamond(d, (int(w * 0.61), int(h * 0.27)), (150, 95), "推荐")
    line(d, (sku[2], int(h * 0.25)), (int(w * 0.61) - 75, int(h * 0.27)))
    line(d, (int(w * 0.61) + 75, int(h * 0.27)), (conv[0], int(h * 0.22)))
    cardinal(d, (int(w * 0.54), int(h * 0.19)), "n")
    cardinal(d, (int(w * 0.65), int(h * 0.17)), "1")
    diamond(d, (int(w * 0.76), int(h * 0.35)), (150, 95), "生成")
    line(d, (int(w * 0.76), conv[3]), (int(w * 0.76), int(h * 0.35) - 48))
    line(d, (int(w * 0.76), int(h * 0.35) + 48), (int(w * 0.76), quote[1]))
    cardinal(d, (int(w * 0.77), int(h * 0.31)), "1")
    cardinal(d, (int(w * 0.77), int(h * 0.38)), "n")
    diamond(d, (int(w * 0.76), int(h * 0.63)), (150, 95), "包含")
    line(d, (int(w * 0.76), quote[3]), (int(w * 0.76), int(h * 0.63) - 48))
    line(d, (int(w * 0.76), int(h * 0.63) + 48), (int(w * 0.76), item[1]))
    cardinal(d, (int(w * 0.77), int(h * 0.56)), "1")
    cardinal(d, (int(w * 0.77), int(h * 0.66)), "n")
    diamond(d, (int(w * 0.58), int(h * 0.77)), (150, 95), "对应")
    line(d, (item[0], int(h * 0.77)), (int(w * 0.58) + 75, int(h * 0.77)))
    line(d, (int(w * 0.58) - 75, int(h * 0.77)), (int(w * 0.46), sku[3]))
    cardinal(d, (int(w * 0.63), int(h * 0.72)), "n")
    cardinal(d, (int(w * 0.49), int(h * 0.66)), "1")
    for c, t, pk in [
        ((w * 0.07, h * 0.16), "商品ID", True), ((w * 0.07, h * 0.25), "名称", False), ((w * 0.07, h * 0.58), "品牌", False), ((w * 0.15, h * 0.70), "分类", False),
        ((w * 0.42, h * 0.06), "SKU_ID", True), ((w * 0.53, h * 0.07), "规格", False), ((w * 0.58, h * 0.18), "价格", False), ((w * 0.55, h * 0.35), "库存", False),
        ((w * 0.39, h * 0.82), "图片ID", True), ((w * 0.50, h * 0.91), "图片地址", False), ((w * 0.57, h * 0.62), "排序", False),
        ((w * 0.89, h * 0.13), "会话ID", True), ((w * 0.93, h * 0.26), "用户ID", False),
        ((w * 0.93, h * 0.43), "报价ID", True), ((w * 0.93, h * 0.54), "总金额", False),
        ((w * 0.92, h * 0.72), "明细ID", True), ((w * 0.92, h * 0.84), "数量", False),
    ]:
        attr(d, (int(c[0]), int(c[1])), t, underline=pk)
    return save_image(img, "PNG")


def draw_er_order_loop() -> bytes:
    img = canvas(14.61, 8.4)
    d = ImageDraw.Draw(img)
    w, h = img.size
    conv = (int(w * 0.08), int(h * 0.18), int(w * 0.22), int(h * 0.32))
    ticket = (int(w * 0.39), int(h * 0.18), int(w * 0.53), int(h * 0.32))
    quote = (int(w * 0.69), int(h * 0.18), int(w * 0.83), int(h * 0.32))
    qitem = (int(w * 0.69), int(h * 0.57), int(w * 0.83), int(h * 0.71))
    order = (int(w * 0.39), int(h * 0.57), int(w * 0.53), int(h * 0.71))
    oitem = (int(w * 0.08), int(h * 0.57), int(w * 0.22), int(h * 0.71))
    for b, t in [(conv, "会话"), (ticket, "工单"), (quote, "报价单"), (qitem, "报价明细"), (order, "订单"), (oitem, "订单明细")]:
        rect(d, b, t)
    relationships = [
        (conv, ticket, (int(w * 0.305), int(h * 0.25)), "转化", "1", "n"),
        (ticket, quote, (int(w * 0.61), int(h * 0.25)), "生成", "1", "n"),
        (quote, qitem, (int(w * 0.76), int(h * 0.45)), "包含", "1", "n"),
        (quote, order, (int(w * 0.61), int(h * 0.54)), "确认", "1", "1"),
        (order, oitem, (int(w * 0.305), int(h * 0.64)), "包含", "1", "n"),
    ]
    for left, right, center, rel, c1, c2 in relationships:
        diamond(d, center, (150, 95), rel)
    line(d, (conv[2], int(h * 0.25)), (int(w * 0.305) - 75, int(h * 0.25)))
    line(d, (int(w * 0.305) + 75, int(h * 0.25)), (ticket[0], int(h * 0.25)))
    cardinal(d, (int(w * 0.24), int(h * 0.19)), "1"); cardinal(d, (int(w * 0.36), int(h * 0.19)), "n")
    line(d, (ticket[2], int(h * 0.25)), (int(w * 0.61) - 75, int(h * 0.25)))
    line(d, (int(w * 0.61) + 75, int(h * 0.25)), (quote[0], int(h * 0.25)))
    cardinal(d, (int(w * 0.54), int(h * 0.19)), "1"); cardinal(d, (int(w * 0.66), int(h * 0.19)), "n")
    line(d, (int(w * 0.76), quote[3]), (int(w * 0.76), int(h * 0.45) - 48))
    line(d, (int(w * 0.76), int(h * 0.45) + 48), (int(w * 0.76), qitem[1]))
    cardinal(d, (int(w * 0.77), int(h * 0.33)), "1"); cardinal(d, (int(w * 0.77), int(h * 0.52)), "n")
    line(d, (quote[0], quote[3]), (int(w * 0.61) + 75, int(h * 0.54)))
    line(d, (int(w * 0.61) - 75, int(h * 0.54)), (order[2], order[1]))
    cardinal(d, (int(w * 0.66), int(h * 0.39)), "1"); cardinal(d, (int(w * 0.54), int(h * 0.49)), "1")
    line(d, (order[0], int(h * 0.64)), (int(w * 0.305) + 75, int(h * 0.64)))
    line(d, (int(w * 0.305) - 75, int(h * 0.64)), (oitem[2], int(h * 0.64)))
    cardinal(d, (int(w * 0.35), int(h * 0.58)), "1"); cardinal(d, (int(w * 0.23), int(h * 0.58)), "n")
    for c, t, pk in [
        ((w * 0.06, h * 0.08), "会话ID", True), ((w * 0.20, h * 0.08), "接管状态", False),
        ((w * 0.39, h * 0.08), "工单ID", True), ((w * 0.52, h * 0.08), "处理状态", False),
        ((w * 0.72, h * 0.08), "报价ID", True), ((w * 0.86, h * 0.08), "总金额", False),
        ((w * 0.93, h * 0.56), "明细ID", True), ((w * 0.93, h * 0.72), "单价", False),
        ((w * 0.52, h * 0.82), "订单号", True), ((w * 0.39, h * 0.82), "订单状态", False),
        ((w * 0.07, h * 0.82), "订单项ID", True), ((w * 0.20, h * 0.82), "数量", False),
    ]:
        attr(d, (int(c[0]), int(c[1])), t, underline=pk)
    return save_image(img, "PNG")


def draw_flow_takeover() -> bytes:
    img = canvas(14.61, 6.21)
    d = ImageDraw.Draw(img)
    w, h = img.size
    y = int(h * 0.35)
    boxes = [
        (int(w * 0.04), "客户发送需求"),
        (int(w * 0.24), "后端保存消息"),
        (int(w * 0.44), "检查接管状态"),
        (int(w * 0.64), "商家人工回复"),
        (int(w * 0.82), "SSE 推送小程序"),
    ]
    for x, text in boxes:
        round_rect(d, (x, y, x + int(w * 0.15), y + int(h * 0.18)), text, fill=BLUE)
    for i in range(len(boxes) - 1):
        arrow(d, (boxes[i][0] + int(w * 0.15), y + int(h * 0.09)), (boxes[i + 1][0], y + int(h * 0.09)))
    diamond(d, (int(w * 0.515), int(h * 0.70)), (190, 110), "已接管?")
    line(d, (int(w * 0.515), y + int(h * 0.18)), (int(w * 0.515), int(h * 0.70) - 55))
    arrow(d, (int(w * 0.60), int(h * 0.70)), (int(w * 0.66), y + int(h * 0.18)))
    round_rect(d, (int(w * 0.36), int(h * 0.78), int(w * 0.52), int(h * 0.94)), "未接管则\n调用 AI 服务", fill=CYAN)
    arrow(d, (int(w * 0.47), int(h * 0.75)), (int(w * 0.44), int(h * 0.78)))
    cardinal(d, (int(w * 0.60), int(h * 0.64)), "是")
    cardinal(d, (int(w * 0.45), int(h * 0.72)), "否")
    return save_image(img, "PNG")


def draw_flow_quote_card() -> bytes:
    img = canvas(14.61, 6.21)
    d = ImageDraw.Draw(img)
    w, h = img.size
    labels = [
        "用户输入\n预算和场景",
        "RAG 检索\n商品与知识",
        "AI 生成\nquote_data",
        "小程序解析\n方案卡片",
        "生成报价\n写入数据库",
        "商家审核\n完善报价",
    ]
    x0 = int(w * 0.03)
    step = int(w * 0.16)
    y = int(h * 0.36)
    for i, label in enumerate(labels):
        x = x0 + i * step
        round_rect(d, (x, y, x + int(w * 0.13), y + int(h * 0.20)), label, fill=[BLUE, CYAN, YELLOW, GREEN, PINK, GRAY][i])
        if i < len(labels) - 1:
            arrow(d, (x + int(w * 0.13), y + int(h * 0.10)), (x0 + (i + 1) * step, y + int(h * 0.10)))
    d.text((int(w * 0.09), int(h * 0.16)), "特色：AI 回复不只停留在文字层面，而是转换为可展示、可确认、可审核的业务数据", font=FONT_5, fill=BLACK)
    return save_image(img, "PNG")


def generated_images() -> list[bytes]:
    return [
        draw_fig_3_1(),
        draw_fig_4_1(),
        draw_fig_4_2(),
        draw_er_user_conversation(),
        draw_er_product_quote(),
        draw_er_order_loop(),
        draw_flow_takeover(),
        draw_flow_quote_card(),
    ]


def set_run_font(run, east="宋体", west="Times New Roman", size=12, bold=False):
    run.font.name = west
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east)
    run._element.rPr.rFonts.set(qn("w:ascii"), west)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), west)
    run.font.size = Pt(size)
    run.bold = bold


def clear_para(p: Paragraph):
    for run in list(p.runs):
        p._p.remove(run._r)


def set_para_text(p: Paragraph, text: str, east="宋体", west="Times New Roman", size=12, bold=False):
    clear_para(p)
    run = p.add_run(text)
    set_run_font(run, east, west, size, bold)


def set_body_format(p: Paragraph):
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.first_line_indent = Pt(24)
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(20)


def set_caption_format(p: Paragraph):
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = p.paragraph_format
    fmt.first_line_indent = Pt(0)
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(17)
    for run in p.runs:
        set_run_font(run, "宋体", "Times New Roman", 10.5, False)


FIGURE_CAPTIONS = {
    "图 3-1": "图 3-1 系统概况图",
    "图 4-1": "图 4-1 系统总体架构图",
    "图 4-2": "图 4-2 系统总功能图",
    "图 4-3": "图 4-3 用户会话与无缝接管 ER 图",
    "图 4-4": "图 4-4 商品推荐与意向报价 ER 图",
    "图 4-5": "图 4-5 工单报价与订单闭环 ER 图",
    "图 4-6": "图 4-6 无缝接管关键流程图",
    "图 4-7": "图 4-7 意向报价卡片关键流程图",
}

TABLE_CAPTIONS = {
    "表 3-1": "表 3-1 系统主要用例说明",
    "表 4-1": "表 4-1 merchants 商家表",
    "表 4-2": "表 4-2 users 用户表",
    "表 4-3": "表 4-3 user_addresses 用户地址表",
    "表 4-4": "表 4-4 brands 品牌表",
    "表 4-5": "表 4-5 categories 品类表",
    "表 4-6": "表 4-6 products 商品表",
    "表 4-7": "表 4-7 skus 规格表",
    "表 4-8": "表 4-8 product_images 商品图片表",
    "表 4-9": "表 4-9 conversations 会话表",
    "表 4-10": "表 4-10 messages 消息表",
    "表 4-11": "表 4-11 tickets 工单表",
    "表 4-12": "表 4-12 quotes 报价单表",
    "表 4-13": "表 4-13 quote_items 报价明细表",
    "表 4-14": "表 4-14 orders 订单表",
    "表 4-15": "表 4-15 order_items 订单明细表",
    "表 6-1": "表 6-1 关键功能测试结果",
}

FIGURE_REFERENCES = {
    "图 3-1": "系统概况如图 3-1 所示。",
    "图 4-1": "系统总体架构和主要数据流向如图 4-1 所示。",
    "图 4-2": "系统总功能模块划分如图 4-2 所示。",
    "图 4-3": "用户、会话、消息和人工接管之间的联系如图 4-3 所示。",
    "图 4-4": "商品推荐与意向报价相关实体关系如图 4-4 所示。",
    "图 4-5": "工单、报价和订单闭环实体关系如图 4-5 所示。",
    "图 4-6": "无缝接管关键流程如图 4-6 所示。",
    "图 4-7": "意向报价卡片生成流程如图 4-7 所示。",
}


def normalize_captions(doc: Document):
    for p in doc.paragraphs:
        text = p.text.strip()
        for prefix, caption in FIGURE_CAPTIONS.items():
            if text.startswith(prefix):
                set_para_text(p, caption, size=10.5)
                set_caption_format(p)
        for prefix, caption in TABLE_CAPTIONS.items():
            if text.startswith(prefix):
                set_para_text(p, caption, size=10.5)
                set_caption_format(p)


def append_sentence_once(p: Paragraph, sentence: str):
    if sentence in p.text:
        return
    text = p.text.strip()
    if not text:
        set_para_text(p, sentence)
    else:
        suffix = "" if text.endswith(("。", "！", "？", "；")) else "。"
        set_para_text(p, f"{text}{suffix}{sentence}")
    set_body_format(p)


def add_figure_references(doc: Document):
    paragraphs = doc.paragraphs
    for idx, p in enumerate(paragraphs):
        text = p.text.strip()
        matched = next((prefix for prefix in FIGURE_CAPTIONS if text.startswith(prefix)), None)
        if not matched:
            continue
        sentence = FIGURE_REFERENCES[matched]
        for j in range(idx - 1, -1, -1):
            prior = paragraphs[j]
            prior_text = prior.text.strip()
            if not prior_text:
                continue
            if prior_text.startswith("图 "):
                continue
            append_sentence_once(prior, sentence)
            break


def add_table_references(doc: Document):
    paragraphs = doc.paragraphs
    for idx, p in enumerate(paragraphs):
        text = p.text.strip()
        matched = next((prefix for prefix in sorted(TABLE_CAPTIONS, key=len, reverse=True) if text.startswith(prefix)), None)
        if not matched:
            continue
        if matched == "表 3-1":
            sentence = "系统主要用例说明如表 3-1 所示。"
        elif matched == "表 6-1":
            sentence = "关键功能测试结果如表 6-1 所示。"
        else:
            sentence = f"{TABLE_CAPTIONS[matched].split(' ', 2)[-1]}的字段结构如{matched}所示。"
        for j in range(idx - 1, -1, -1):
            prior = paragraphs[j]
            prior_text = prior.text.strip()
            if not prior_text:
                continue
            if prior_text.startswith("表 "):
                continue
            append_sentence_once(prior, sentence)
            break


def replace_images(doc: Document):
    imgs = generated_images()
    for index, (shape, blob) in enumerate(zip(doc.inline_shapes, imgs), start=1):
        blip = shape._inline.xpath(".//a:blip")[0]
        rid = blip.get(qn("r:embed"))
        part = doc.part.related_parts[rid]
        part._blob = blob


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "bottom", "insideH"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:color"), "000000")
    for edge in ("left", "right", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "nil")


def format_tables(doc: Document):
    for idx, table in enumerate(doc.tables):
        if idx == 0:
            continue
        set_table_borders(table)
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                    p.paragraph_format.line_spacing = Pt(17)
                    for run in p.runs:
                        set_run_font(run, "宋体", "Times New Roman", 10.5)


def insert_paragraph_after(paragraph: Paragraph, text: str = "") -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    result = Paragraph(new_p, paragraph._parent)
    if text:
        result.add_run(text)
    return result


def add_code_paragraph(after: Paragraph, caption: str, code: str) -> Paragraph:
    cap = insert_paragraph_after(after, caption)
    set_para_text(cap, caption, "宋体", "Times New Roman", 10.5, False)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Pt(0)
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    cap.paragraph_format.line_spacing = Pt(17)

    p = insert_paragraph_after(cap)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.right_indent = Cm(0.3)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p.paragraph_format.line_spacing = Pt(14)
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), "F5F5F5")
    p._p.get_or_add_pPr().append(shading)
    run = p.add_run()
    set_run_font(run, "宋体", "Courier New", 9)
    lines = code.strip("\n").splitlines()
    for i, line_text in enumerate(lines):
        if i:
            run.add_break()
        run.add_text(line_text.rstrip())
    return p


def find_paragraph(doc: Document, startswith: str) -> Paragraph | None:
    for p in doc.paragraphs:
        if p.text.strip().startswith(startswith):
            return p
    return None


CODE_SNIPPETS = [
    (
        "5.1.3",
        "代码 5-1 小程序解析 quote_data 并生成方案卡片的关键代码",
        r"""
function parseQuoteData(content) {
  const value = String(content || '');
  const match = value.match(/<quote_data>([\s\S]*?)<\/quote_data>/);
  if (!match) {
    return { displayContent: value, quoteDataItems: [] };
  }
  return {
    displayContent: value.replace(match[0], '').trim(),
    quoteDataItems: normalizeQuoteDataItems(JSON.parse(match[1]))
  };
}
""",
    ),
    (
        "5.1.3",
        "代码 5-2 小程序一键生成意向报价的关键代码",
        r"""
await request({
  url: `/mp/conversations/${this.data.conversationId}/intent-quote`,
  method: 'POST',
  data: {
    items: items.map((item) => ({
      sku_id: item.sku_id,
      quantity: item.quantity
    }))
  }
});
""",
    ),
    (
        "5.2.2",
        "代码 5-3 商家后台接管会话并发送人工回复的关键代码",
        r"""
await setConversationHumanTakeover(conversationId.value, {
  is_human_taken_over: true
});
await createConversationMessage(conversationId.value, {
  sender: 'staff',
  content: replyForm.content,
  meta: { source: 'web_console', staff_id: session?.user_id }
});
""",
    ),
    (
        "5.3.2",
        "代码 5-4 后端根据接管状态决定是否调用 AI 的关键代码",
        r"""
const human_takeover = Boolean(conversation.is_human_taken_over);
const ai_flow = skip_ai || human_takeover
  ? null
  : await maybeRunAiFlow(conversation_id);
return { ...toPlain(detail), ai_flow, human_takeover };
""",
    ),
    (
        "5.3.2",
        "代码 5-5 SSE 推送会话事件的关键代码",
        r"""
function broadcastConversationEvent(conversationId, event, data = {}) {
  const clients = conversationClients.get(String(conversationId));
  if (!clients || clients.size === 0) return;
  for (const client of Array.from(clients)) {
    sendSse(client, event, data);
  }
}
""",
    ),
    (
        "5.4.1",
        "代码 5-6 AI 服务执行 RAG 检索的关键代码",
        r"""
matched_faq = rank_faq_docs(question_text, faq_docs, top_k=min(4, limit))
matched_catalog = rank_catalog(question_text, catalog, top_k=limit)
rag_docs = rag_query(int(conversation["merchant_id"]), question_text, top_k=min(limit, 8))
payload = {
    "conversation": conversation,
    "retrieved_faq": matched_faq,
    "retrieved_catalog": matched_catalog,
    "retrieved_rag": rag_docs,
}
""",
    ),
    (
        "5.4.2",
        "代码 5-7 AI 回复追加 quote_data 标签的关键代码",
        r"""
def _with_quote_data_tag(reply, items, catalog):
    clean_reply = _strip_quote_data_tags(reply)
    tag = _quote_data_tag(items, catalog)
    return f"{clean_reply}\n{tag}" if tag else clean_reply
""",
    ),
]


def add_code_snippets(doc: Document):
    inserted_for_heading: dict[str, Paragraph] = {}
    for heading, caption, code in CODE_SNIPPETS:
        base = inserted_for_heading.get(heading) or find_paragraph(doc, heading)
        if base is None:
            continue
        inserted = add_code_paragraph(base, caption, code)
        inserted_for_heading[heading] = inserted


def export_with_word(docx_path: Path, pdf_path: Path):
    import win32com.client as win32
    word = None
    document = None
    try:
        word = win32.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        document = word.Documents.Open(str(docx_path))
        for toc in document.TablesOfContents:
            toc.Update()
        document.SaveAs2(str(docx_path), FileFormat=16)
        document.ExportAsFixedFormat(str(pdf_path), 17)
        document.Close(False)
        document = None
    finally:
        if document is not None:
            try:
                document.Close(False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass


def format_toc(doc: Document):
    for p in doc.paragraphs:
        if p.style and p.style.name.lower().startswith("toc"):
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(20)
            for run in p.runs:
                set_run_font(run, "宋体", "Times New Roman", 12)


def main():
    if not SRC.exists():
        raise FileNotFoundError(SRC)
    TMP.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC, OUT)
    doc = Document(OUT)
    replace_images(doc)
    normalize_captions(doc)
    add_figure_references(doc)
    add_table_references(doc)
    format_tables(doc)
    add_code_snippets(doc)
    doc.save(OUT)
    export_with_word(OUT, PDF)
    doc = Document(OUT)
    format_toc(doc)
    normalize_captions(doc)
    format_tables(doc)
    doc.save(OUT)
    export_with_word(OUT, PDF)
    print("output_docx", OUT)
    print("output_pdf", PDF)


if __name__ == "__main__":
    main()
