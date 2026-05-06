from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


out_dir = Path("output/doc/figures_feature_arch")
out_dir.mkdir(parents=True, exist_ok=True)
out = out_dir / "system_architecture_feature.png"

W, H = 2300, 1500
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

font_heiti = "C:/Windows/Fonts/simhei.ttf"
font_song = "C:/Windows/Fonts/simsunb.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


F_TITLE = font(font_heiti, 54)
F_LAYER = font(font_heiti, 38)
F_BOX = font(font_heiti, 31)
F_SMALL = font(font_heiti, 25)
F_SIDE = font(font_heiti, 34)
F_NOTE = font(font_heiti, 23)

palette = {
    "display": "#eaf4ff",
    "api": "#ffd58f",
    "biz": "#f7d6db",
    "ai": "#c9f3ee",
    "data": "#ffe2ad",
    "db": "#c9d8ff",
    "infra": "#bfe7ff",
    "side_green": "#afe0a0",
    "side_red": "#ee8589",
    "white": "#ffffff",
    "border": "#d2d7df",
    "text": "#111827",
    "arrow": "#506070",
}


def text_size(text, f):
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def draw_center_text(rect, text, f, fill=palette["text"], spacing=8):
    x1, y1, x2, y2 = rect
    lines = text.split("\n")
    sizes = [text_size(line, f) for line in lines]
    total_h = sum(h for _, h in sizes) + spacing * (len(lines) - 1)
    y = y1 + (y2 - y1 - total_h) / 2
    for line, (tw, th) in zip(lines, sizes):
        d.text((x1 + (x2 - x1 - tw) / 2, y), line, font=f, fill=fill)
        y += th + spacing


def round_rect(rect, fill, outline=None, radius=8, width=2):
    d.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline or palette["border"], width=width)


def box(rect, text, fill=palette["white"], f=F_BOX, radius=8):
    round_rect(rect, fill, palette["border"], radius=radius, width=2)
    draw_center_text(rect, text, f)


def arrow(p1, p2, width=4):
    d.line([p1, p2], fill=palette["arrow"], width=width)
    x1, y1 = p1
    x2, y2 = p2
    import math

    angle = math.atan2(y2 - y1, x2 - x1)
    size = 16
    pts = []
    for a in [angle + math.pi * 0.84, angle - math.pi * 0.84]:
        pts.append((x2 + size * math.cos(a), y2 + size * math.sin(a)))
    d.polygon([p2, *pts], fill=palette["arrow"])


title = "人机协同的智能家居定制小程序系统 | 系统架构图"
tw, _ = text_size(title, F_TITLE)
d.text(((W - tw) / 2, 24), title, font=F_TITLE, fill=palette["text"])

left_label_x = 60
content_x1, content_x2 = 300, 2020
side_x1, side_x2 = 2045, 2160
rows = [
    ("展示层", 150, 280, palette["display"]),
    ("API 接口层", 340, 470, palette["api"]),
    ("业务服务层", 520, 760, palette["biz"]),
    ("AI 智能服务层", 810, 1020, palette["ai"]),
    ("数据层", 1070, 1200, palette["data"]),
    ("数据库", 1250, 1390, palette["db"]),
    ("基础设施", 1435, 1490, palette["infra"]),
]

for name, y1, y2, color in rows:
    draw_center_text((left_label_x, y1, 255, y2), name, F_LAYER)
    round_rect((content_x1, y1, content_x2, y2), color, None, radius=0, width=0)

for rect, text in [
    ((390, 175, 710, 255), "微信小程序\n客户咨询与方案查看"),
    ((820, 175, 1140, 255), "商家 Web 后台\n会话监控与人工接管"),
    ((1250, 175, 1570, 255), "AI 导购交互\n流式回复与方案卡"),
    ((1680, 175, 1960, 255), "报价与订单页面\n客户确认与商家审核"),
]:
    box(rect, text, f=F_SMALL)

for rect, text in [
    ((380, 365, 760, 445), "REST API 网关"),
    ((835, 365, 1215, 445), "JWT 鉴权与角色校验"),
    ((1290, 365, 1670, 445), "SSE 流式事件通道"),
    ((1745, 365, 1970, 445), "缓存接口"),
]:
    box(rect, text)

for rect, text in [
    ((380, 555, 670, 625), "用户注册登录"),
    ((705, 555, 995, 625), "商品与 SKU 管理"),
    ((1030, 555, 1320, 625), "会话与消息服务"),
    ((1355, 555, 1645, 625), "无缝人工接管"),
    ((380, 660, 670, 730), "意向报价生成"),
    ((705, 660, 995, 730), "工单与报价审核"),
    ((1030, 660, 1320, 730), "订单闭环管理"),
    ((1355, 660, 1645, 730), "图片与文件服务"),
]:
    box(rect, text)

round_rect((1690, 555, 1970, 730), "#87f1e6", palette["border"], radius=0, width=0)
box((1730, 580, 1930, 635), "工具类", f=F_BOX)
box((1730, 660, 1930, 715), "统一响应\n异常处理", f=F_SMALL)

for rect, text in [
    ((380, 850, 665, 925), "RAG 检索增强\n商品库+知识库"),
    ((705, 850, 990, 925), "大模型回复生成\nArk / 兜底规则"),
    ((1030, 850, 1320, 925), "quote_data 结构化\n推荐商品卡片"),
    ((1360, 850, 1650, 925), "AI 方案体检\n评分+亮点+风险"),
    ((1690, 850, 1970, 925), "安装提示生成\n零火线/网关/点位"),
]:
    box(rect, text, f=F_SMALL)
box((545, 955, 925, 1000), "流式输出与人工接管状态协同", fill="#ffffff", f=F_SMALL)
box((1015, 955, 1395, 1000), "检索失败兜底与演示稳定性保障", fill="#ffffff", f=F_SMALL)
box((1485, 955, 1865, 1000), "业务结果回写消息元数据", fill="#ffffff", f=F_SMALL)

for rect, text in [
    ((360, 1095, 590, 1175), "商品缓存"),
    ((650, 1095, 880, 1175), "事务处理"),
    ((940, 1095, 1170, 1175), "会话状态"),
    ((1230, 1095, 1460, 1175), "图片路径"),
    ((1520, 1095, 1750, 1175), "知识片段"),
    ((1810, 1095, 1985, 1175), "日志追踪"),
]:
    box(rect, text)


def cylinder(cx, cy, w, h, text):
    x1, y1, x2, y2 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    d.rectangle((x1, y1 + 22, x2, y2 - 22), fill="#fffceb", outline=palette["border"], width=2)
    d.ellipse((x1, y1, x2, y1 + 44), fill="#fffceb", outline=palette["border"], width=2)
    d.ellipse((x1, y2 - 44, x2, y2), fill="#fffceb", outline=palette["border"], width=2)
    draw_center_text((x1, y1 + 18, x2, y2), text, F_BOX)


cylinder(595, 1320, 330, 105, "MySQL\n业务数据库")
cylinder(1110, 1320, 330, 105, "Redis\n缓存削峰")
cylinder(1625, 1320, 330, 105, "ChromaDB\n向量知识库")

for rect, text in [
    ((380, 1448, 620, 1490), "Node.js 服务"),
    ((725, 1448, 965, 1490), "FastAPI 服务"),
    ((1070, 1448, 1310, 1490), "MySQL 服务"),
    ((1415, 1448, 1655, 1490), "Redis 服务"),
    ((1760, 1448, 2000, 1490), "本地/服务器部署"),
]:
    box(rect, text, f=F_SMALL)

round_rect((side_x1, 150, side_x2, 1020), palette["side_green"], None, radius=0, width=0)
round_rect((2185, 150, 2265, 1390), palette["side_red"], None, radius=0, width=0)
draw_center_text((side_x1, 150, side_x2, 1020), "日志\n记录\n与\n运行\n监控", F_SIDE)
draw_center_text((2185, 150, 2265, 1390), "统\n一\n权\n限\n控\n制", F_SIDE)

for p1, p2 in [
    ((550, 280), (550, 340)),
    ((980, 280), (980, 340)),
    ((1420, 280), (1420, 340)),
    ((1475, 470), (1475, 520)),
    ((1180, 760), (1180, 810)),
    ((1180, 1020), (1180, 1070)),
    ((1110, 1200), (1110, 1250)),
    ((1625, 1200), (1625, 1250)),
    ((595, 1200), (595, 1250)),
]:
    arrow(p1, p2)

round_rect((320, 96, 790, 138), "#fff7ed", "#f59e0b", radius=20, width=2)
draw_center_text((320, 96, 790, 138), "核心特色：无缝接管 + AI 方案体检 + 意向报价卡", F_SMALL, fill="#92400e")
round_rect((1410, 96, 2020, 138), "#ecfeff", "#0f766e", radius=20, width=2)
draw_center_text((1410, 96, 2020, 138), "数据流：客户需求 -> RAG 检索 -> 流式回复 -> 方案卡 -> 报价确认", F_SMALL, fill="#0f766e")

note = "说明：系统采用前后端分离与 AI 服务独立部署结构，客户侧通过小程序完成咨询，商家侧通过 Web 后台接管和审核，AI 服务基于真实商品数据生成可解释方案。"
tw, _ = text_size(note, F_NOTE)
d.text(((W - tw) / 2, 1410), note, font=F_NOTE, fill="#374151")

img.save(out, quality=95)
print(out.resolve())
