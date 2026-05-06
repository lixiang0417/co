from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


BASE = Path(__file__).resolve().parents[2]
SRC = next(
    p
    for p in (BASE / "output/doc").glob("*.docx")
    if not p.name.startswith("~$")
    and "\u53c2\u8003\u6587\u732e\u5f15\u7528\u4fee\u8ba2\u7248" in p.name
)
OUT = BASE / "output/doc/\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u683c\u5f0f\u4f18\u5316\u7248.docx"


doc = Document(SRC)


def text_of(paragraph):
    return "".join(run.text for run in paragraph.runs).strip()


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)
    paragraph._p = paragraph._element = None


def set_run_font(run, east="宋体", latin="Times New Roman", size=None, bold=None):
    run.font.name = latin
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)


def set_paragraph(
    paragraph,
    alignment=None,
    first_indent=None,
    left_indent=None,
    before=0,
    after=0,
    line=20,
    keep_with_next=False,
):
    fmt = paragraph.paragraph_format
    if alignment is not None:
        paragraph.alignment = alignment
    fmt.first_line_indent = Pt(first_indent) if first_indent is not None else None
    fmt.left_indent = Pt(left_indent) if left_indent is not None else Pt(0)
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(line)
    fmt.keep_with_next = keep_with_next


def style_runs(paragraph, east="宋体", latin="Times New Roman", size=12, bold=False):
    for run in paragraph.runs:
        set_run_font(run, east=east, latin=latin, size=size, bold=bold)


def replace_runs(paragraph, parts):
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)
    for text, east, latin, size, bold in parts:
        run = paragraph.add_run(text)
        set_run_font(run, east=east, latin=latin, size=size, bold=bold)


def find_exact(value, start=0):
    for index, paragraph in enumerate(doc.paragraphs[start:], start):
        if text_of(paragraph) == value:
            return index
    raise ValueError(value)


def find_last_exact(value):
    for index in range(len(doc.paragraphs) - 1, -1, -1):
        if text_of(doc.paragraphs[index]) == value:
            return index
    raise ValueError(value)


def is_chapter_heading(text):
    if text in {"结论", "参考文献", "谢辞"}:
        return True
    if text.startswith("附录"):
        return True
    return bool(re.match(r"^第\s*\d+\s*章\s*\S+$", text)) and len(text) <= 30


def is_level1_heading(text):
    return bool(re.match(r"^\d+\.\d+\s+\S+", text))


def is_level2_heading(text):
    return bool(re.match(r"^\d+\.\d+\.\d+\s+\S+", text))


def is_level3_heading(text):
    return bool(re.match(r"^\d+\.\d+\.\d+\.\d+\s+\S+", text))


def has_drawing(paragraph):
    return bool(paragraph._p.xpath(".//w:drawing"))


def normalize_keyword_spacing():
    key_idx = find_exact("Key words: smart home, human-machine collaboration, retrieval-augmented generation, WeChat Mini Program, solution inspection")
    blanks = []
    index = key_idx - 1
    while index >= 0 and text_of(doc.paragraphs[index]) == "":
        blanks.append(index)
        index -= 1
    for index in sorted(blanks[1:], reverse=True):
        remove_paragraph(doc.paragraphs[index])


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    styles = {
        "top": ("single", "8"),
        "bottom": ("single", "8"),
        "insideH": ("single", "4"),
        "left": ("nil", "0"),
        "right": ("nil", "0"),
        "insideV": ("nil", "0"),
    }
    for edge, (value, size) in styles.items():
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), value)
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")


normalize_keyword_spacing()

toc_start = find_exact("目录")
body_start = find_exact("第1章 绪论", toc_start + 1)
ref_start = find_last_exact("参考文献")
ack_start = find_exact("谢辞", ref_start + 1)
appendix_start = find_exact("附录1 关键模块说明", ack_start + 1)

# Chinese abstract
cn_title = doc.paragraphs[find_exact("人机协同的智能家居定制小程序系统")]
set_paragraph(cn_title, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=36, keep_with_next=True)
style_runs(cn_title, east="黑体", latin="Times New Roman", size=18, bold=False)

cn_abs = doc.paragraphs[find_exact("摘要")]
set_paragraph(cn_abs, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=24, keep_with_next=True)
style_runs(cn_abs, east="黑体", latin="Times New Roman", size=14, bold=False)

for paragraph in doc.paragraphs[find_exact("摘要") + 1 : find_exact("关键词：智能家居，人机协同，检索增强生成，微信小程序，方案体检")]:
    if text_of(paragraph):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=24, before=0, after=0, line=20)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=12, bold=False)

cn_keywords = doc.paragraphs[find_exact("关键词：智能家居，人机协同，检索增强生成，微信小程序，方案体检")]
set_paragraph(cn_keywords, WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0, line=20)
replace_runs(
    cn_keywords,
    [
        ("关键词：", "黑体", "Times New Roman", 12, False),
        ("智能家居，人机协同，检索增强生成，微信小程序，方案体检", "宋体", "Times New Roman", 12, False),
    ],
)

# English abstract
en_title_idx = find_exact("Human-Machine Collaborative Smart Home Customization Mini Program System")
en_title = doc.paragraphs[en_title_idx]
set_paragraph(en_title, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=36, keep_with_next=True)
style_runs(en_title, east="Arial Black", latin="Arial Black", size=15, bold=False)

en_abs = doc.paragraphs[find_exact("Abstract", en_title_idx)]
set_paragraph(en_abs, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=24, keep_with_next=True)
style_runs(en_abs, east="Arial Black", latin="Arial Black", size=14, bold=False)

key_idx = find_exact("Key words: smart home, human-machine collaboration, retrieval-augmented generation, WeChat Mini Program, solution inspection")
for paragraph in doc.paragraphs[find_exact("Abstract", en_title_idx) + 1 : key_idx]:
    if text_of(paragraph):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=24, before=0, after=0, line=20)
        style_runs(paragraph, east="Times New Roman", latin="Times New Roman", size=12, bold=False)

en_keywords = doc.paragraphs[key_idx]
set_paragraph(en_keywords, WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0, line=20)
replace_runs(
    en_keywords,
    [
        ("Key words: ", "Arial Black", "Arial Black", 12, False),
        ("smart home, human-machine collaboration, retrieval-augmented generation, WeChat Mini Program, solution inspection", "Times New Roman", "Times New Roman", 12, False),
    ],
)

# Body, captions, references, acknowledgements and appendix. The TOC area is intentionally skipped.
for index, paragraph in enumerate(doc.paragraphs):
    if toc_start <= index < body_start:
        continue
    text = text_of(paragraph)
    if not text:
        continue

    if index < body_start:
        continue

    if is_chapter_heading(text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=36, keep_with_next=True)
        style_runs(paragraph, east="黑体", latin="Times New Roman", size=18, bold=False)
    elif is_level3_heading(text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT, left_indent=24, before=12, after=12, line=20, keep_with_next=True)
        style_runs(paragraph, east="黑体", latin="Times New Roman", size=12, bold=False)
    elif is_level2_heading(text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT, left_indent=24, before=12, after=12, line=20, keep_with_next=True)
        style_runs(paragraph, east="黑体", latin="Times New Roman", size=15, bold=False)
    elif is_level1_heading(text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT, before=12, after=12, line=24, keep_with_next=True)
        style_runs(paragraph, east="黑体", latin="Times New Roman", size=16, bold=False)
    elif re.match(r"^图\s*\d", text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=12, line=17)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=10.5, bold=False)
    elif re.match(r"^表\s*\d", text):
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=6, line=17)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=10.5, bold=False)
    elif ref_start < index < ack_start:
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT, before=3, after=0, line=17)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=10.5, bold=False)
    elif index > appendix_start:
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=24, before=0, after=0, line=20)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=12, bold=False)
    else:
        set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=24, before=0, after=0, line=20)
        style_runs(paragraph, east="宋体", latin="Times New Roman", size=12, bold=False)

for paragraph in doc.paragraphs:
    if has_drawing(paragraph):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt = paragraph.paragraph_format
        fmt.first_line_indent = None
        fmt.left_indent = Pt(0)
        fmt.space_before = Pt(12)
        fmt.space_after = Pt(0)
        # Do not force exact line spacing on image paragraphs; otherwise inline
        # pictures can be visually clipped by Word/WPS.
        fmt.line_spacing_rule = None
        fmt.line_spacing = None

for table in doc.tables:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=0, line=17)
                style_runs(paragraph, east="宋体", latin="Times New Roman", size=10.5, bold=False)

doc.save(OUT)
print(OUT)
