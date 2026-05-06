from __future__ import annotations

import re
from pathlib import Path

import fitz
import win32com.client as win32
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


DOWNLOAD = Path("D:/Download")
ROOT = Path(__file__).resolve().parents[2]
INPUT_DOCX = DOWNLOAD / "\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u89c4\u8303\u5b8c\u5584\u7248.docx"
OUTPUT_DOCX = DOWNLOAD / "\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u9898\u76ee\u6392\u7248\u89c4\u8303\u7248.docx"
OUTPUT_DOC = DOWNLOAD / "\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u9898\u76ee\u6392\u7248\u89c4\u8303\u7248.doc"
OUTPUT_PDF = DOWNLOAD / "\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u9898\u76ee\u6392\u7248\u89c4\u8303\u7248.pdf"
PREVIEW_DIR = ROOT / "output" / "doc" / "preview_qiuming_title_format"

NEW_CN_TITLE = "\u4eba\u673a\u534f\u540c\u7684\u667a\u80fd\u5bb6\u5c45\u5b9a\u5236\u5c0f\u7a0b\u5e8f\u7cfb\u7edf"
NEW_EN_TITLE = "Human-Machine Collaborative Smart Home Customization Mini Program System"
EVEN_HEADER = "\u798f\u5dde\u5927\u5b66\u81f3\u8bda\u5b66\u9662\u672c\u79d1\u751f\u6bd5\u4e1a\u8bbe\u8ba1(\u8bba\u6587)"

OLD_TITLE_PATTERNS = [
    "\u57fa\u4e8e\u4eba\u673a\u534f\u540c\u4e0e\u68c0\u7d22\u589e\u5f3a\u751f\u6210\u7684\u667a\u80fd\u5bb6\u5c45AI\u5bfc\u8d2d\u7cfb\u7edf\u8bbe\u8ba1\u4e0e\u5b9e\u73b0",
    "\u57fa\u4e8e\u4eba\u673a\u534f\u540c\u4e0e\u68c0\u7d22\u589e\u5f3a\u751f\u6210\u7684\u667a\u80fd\u5bb6\u5c45 AI \u5bfc\u8d2d\u7cfb\u7edf\u8bbe\u8ba1\u4e0e\u5b9e\u73b0",
]

TOC_LABELS = [
    "\u7b2c1\u7ae0 \u7eea\u8bba",
    "1.1 \u7814\u7a76\u80cc\u666f",
    "1.2 \u56fd\u5185\u5916\u7814\u7a76\u73b0\u72b6\u4e0e\u53d1\u5c55\u8d8b\u52bf",
    "1.3 \u7814\u7a76\u610f\u4e49",
    "1.4 \u7814\u7a76\u5185\u5bb9",
    "1.5 \u8bba\u6587\u7ec4\u7ec7",
    "\u7b2c2\u7ae0 \u6280\u672f\u80cc\u666f\u4ecb\u7ecd",
    "2.1 \u5fae\u4fe1\u5c0f\u7a0b\u5e8f\u4e0e\u6d41\u5f0f\u4ea4\u4e92\u6280\u672f",
    "2.2 Vue 3 \u4e0e Element Plus",
    "2.3 Node.js\u3001Express \u4e0e Sequelize",
    "2.4 FastAPI\u3001RAG \u4e0e\u5927\u6a21\u578b\u63a5\u53e3",
    "2.5 MySQL\u3001Redis \u4e0e ChromaDB",
    "2.6 \u672c\u7ae0\u5c0f\u7ed3",
    "\u7b2c3\u7ae0 \u7cfb\u7edf\u9700\u6c42\u5206\u6790",
    "3.1 \u7cfb\u7edf\u6982\u8ff0",
    "3.2 \u529f\u80fd\u9700\u6c42\u5206\u6790",
    "3.3 \u975e\u529f\u80fd\u9700\u6c42\u5206\u6790",
    "3.4 \u672c\u7ae0\u5c0f\u7ed3",
    "\u7b2c4\u7ae0 \u7cfb\u7edf\u8bbe\u8ba1",
    "4.1 \u603b\u4f53\u67b6\u6784\u8bbe\u8ba1",
    "4.2 \u529f\u80fd\u6a21\u5757\u8bbe\u8ba1",
    "4.3 \u6570\u636e\u5e93\u8bbe\u8ba1",
    "4.4 \u5173\u952e\u6d41\u7a0b\u8bbe\u8ba1",
    "4.5 \u672c\u7ae0\u5c0f\u7ed3",
    "\u7b2c5\u7ae0 \u7cfb\u7edf\u5b9e\u73b0",
    "5.1 \u5fae\u4fe1\u5c0f\u7a0b\u5e8f\u7aef\u5b9e\u73b0",
    "5.2 \u5546\u5bb6 Web \u540e\u53f0\u5b9e\u73b0",
    "5.3 \u4e1a\u52a1\u540e\u7aef\u5b9e\u73b0",
    "5.4 AI \u670d\u52a1\u5b9e\u73b0",
    "5.5 \u672c\u7ae0\u5c0f\u7ed3",
    "\u7b2c6\u7ae0 \u7cfb\u7edf\u6d4b\u8bd5",
    "6.1 \u6d4b\u8bd5\u73af\u5883\u4e0e\u65b9\u6cd5",
    "6.2 \u529f\u80fd\u6d4b\u8bd5",
    "6.3 AI \u7ed3\u679c\u6d4b\u8bd5",
    "6.4 \u517c\u5bb9\u6027\u4e0e\u6027\u80fd\u5206\u6790",
    "6.5 \u672c\u7ae0\u5c0f\u7ed3",
    "\u7ed3\u8bba",
    "\u53c2\u8003\u6587\u732e",
    "\u8c22\u8f9e",
    "\u9644\u5f551 \u5173\u952e\u6a21\u5757\u8bf4\u660e",
]


def set_run_font(run, name: str, size: float, bold: bool | None = None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_spacing(paragraph, line_pt: float, before_pt: float = 0, after_pt: float = 0):
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(line_pt)
    paragraph.paragraph_format.space_before = Pt(before_pt)
    paragraph.paragraph_format.space_after = Pt(after_pt)


def clear_and_set(paragraph, text: str, font_name: str, size: float, bold: bool | None = None):
    paragraph.clear()
    run = paragraph.add_run(text)
    set_run_font(run, font_name, size, bold)
    return run


def format_body_paragraph(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.first_line_indent = Cm(0.74)
    paragraph.paragraph_format.left_indent = Cm(0)
    paragraph.paragraph_format.right_indent = Cm(0)
    set_spacing(paragraph, 20, 0, 0)
    for run in paragraph.runs:
        name = "Times New Roman" if re.search(r"[A-Za-z0-9_/.-]", run.text) else "\u5b8b\u4f53"
        set_run_font(run, name, 12, run.bold)


def format_heading(paragraph, level: int, page_break_before: bool = False):
    if level == 1:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = None
        paragraph.paragraph_format.left_indent = Cm(0)
        paragraph.paragraph_format.page_break_before = page_break_before
        set_spacing(paragraph, 36, 20, 20)
        size = 18
    elif level == 2:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = None
        paragraph.paragraph_format.left_indent = Cm(0)
        set_spacing(paragraph, 24, 20, 20)
        size = 16
    else:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = None
        paragraph.paragraph_format.left_indent = Cm(0.74)
        set_spacing(paragraph, 20, 20, 20)
        size = 15 if level == 3 else 12
    for run in paragraph.runs:
        set_run_font(run, "\u9ed1\u4f53", size, False)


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


def enable_even_odd_headers(doc: Document):
    settings = doc.settings._element
    if not settings.xpath("./w:evenAndOddHeaders"):
        settings.append(OxmlElement("w:evenAndOddHeaders"))


def format_headers(doc: Document):
    enable_even_odd_headers(doc)
    for idx, section in enumerate(doc.sections):
        section.top_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.bottom_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
        section.header_distance = Cm(1.5)
        section.footer_distance = Cm(1.75)
        if idx < 2:
            for header in (section.header, section.even_page_header, section.first_page_header):
                for paragraph in header.paragraphs:
                    paragraph.clear()
            continue
        for header, text in ((section.header, NEW_CN_TITLE), (section.even_page_header, EVEN_HEADER)):
            p = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            clear_and_set(p, text, "\u5b8b\u4f53", 10.5, False)
        for paragraph in section.first_page_header.paragraphs:
            paragraph.clear()


def format_document(doc: Document):
    format_headers(doc)
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue

        if text.startswith("\u9898    \u76ee\uff1a"):
            clear_and_set(paragraph, "\u9898    \u76ee\uff1a    " + NEW_CN_TITLE, "\u9ed1\u4f53", 16, False)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue

        if text in OLD_TITLE_PATTERNS or text == NEW_CN_TITLE:
            clear_and_set(paragraph, NEW_CN_TITLE, "\u9ed1\u4f53", 18, False)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_spacing(paragraph, 36, 20, 20)
            continue

        if text.startswith("Design and Implementation of a Human-Machine"):
            clear_and_set(paragraph, NEW_EN_TITLE, "Arial Black", 15, False)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.page_break_before = True
            set_spacing(paragraph, 36, 20, 20)
            continue

        if text == "\u6458\u8981":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_spacing(paragraph, 24, 20, 20)
            for run in paragraph.runs:
                set_run_font(run, "\u9ed1\u4f53", 14, False)
            continue

        if text == "Abstract":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_spacing(paragraph, 24, 20, 20)
            for run in paragraph.runs:
                set_run_font(run, "Arial Black", 14, False)
            continue

        if text == "\u76ee    \u5f55":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.page_break_before = True
            set_spacing(paragraph, 36, 20, 20)
            for run in paragraph.runs:
                set_run_font(run, "\u9ed1\u4f53", 18, False)
            continue

        if re.fullmatch(r"\u7b2c\d+\u7ae0 .+", text) or text in {"\u7ed3\u8bba", "\u53c2\u8003\u6587\u732e", "\u8c22\u8f9e"} or text.startswith("\u9644\u5f551"):
            must_start_page = text in {"\u7ed3\u8bba", "\u53c2\u8003\u6587\u732e", "\u8c22\u8f9e"} or text.startswith("\u9644\u5f551")
            format_heading(paragraph, 1, page_break_before=must_start_page)
            continue

        if re.fullmatch(r"\d+\.\d+ .+", text):
            format_heading(paragraph, 2)
            continue

        if re.fullmatch(r"\d+\.\d+\.\d+ .+", text):
            format_heading(paragraph, 3)
            continue

        if text.startswith("\u5173\u952e\u8bcd"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = None
            set_spacing(paragraph, 20, 0, 0)
            for run in paragraph.runs:
                set_run_font(run, "\u9ed1\u4f53", 12, False)
            continue

        if text.startswith("Key words"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = None
            set_spacing(paragraph, 20, 0, 0)
            for run in paragraph.runs:
                set_run_font(run, "Arial Black", 12, False)
            continue

        if re.match(r"^\[\d+\]\s", text):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = None
            set_spacing(paragraph, 17, 3, 0)
            for run in paragraph.runs:
                set_run_font(run, "\u5b8b\u4f53", 10.5, run.bold)
            continue

        if re.match(r"^(\u56fe|\u8868) \d+-\d+", text):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = None
            set_spacing(paragraph, 20, 0, 0)
            for run in paragraph.runs:
                set_run_font(run, "\u5b8b\u4f53", 10.5, False)
            continue

        if "\t" in text and (text.split("\t")[0].strip() in TOC_LABELS):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = None
            set_spacing(paragraph, 20, 0, 0)
            for run in paragraph.runs:
                set_run_font(run, "\u5b8b\u4f53", 12, run.bold)
            continue

        if text == "\u72ec\u521b\u6027\u58f0\u660e":
            paragraph.paragraph_format.page_break_before = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_run_font(run, "\u9ed1\u4f53", 18, True)
            continue

        if text in {"\u798f\u5dde\u5927\u5b66\u81f3\u8bda\u5b66\u9662", "\u672c\u79d1\u751f\u6bd5\u4e1a\u8bbe\u8ba1\uff08\u8bba\u6587\uff09", "\u5173\u4e8e\u8bba\u6587\u4f7f\u7528\u6388\u6743\u7684\u8bf4\u660e"}:
            continue

        # Abstract body and main body both use small-four Song with fixed 20 pt line spacing.
        format_body_paragraph(paragraph)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table)
        for row in table.rows:
            for cell in row.cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.first_line_indent = None
                    set_spacing(p, 20, 0, 0)
                    for run in p.runs:
                        set_run_font(run, "\u5b8b\u4f53", 10.5, run.bold)


def compute_heading_pages(docx_path: Path) -> dict[str, int]:
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    pages: dict[str, int] = {}
    try:
        document = word.Documents.Open(str(docx_path))
        try:
            document.Repaginate()
        except Exception:
            pass
        for paragraph in document.Paragraphs:
            text = paragraph.Range.Text.replace("\r", "").replace("\x07", "").strip()
            if text in TOC_LABELS and "\t" not in text and text not in pages:
                # wdActiveEndAdjustedPageNumber = 1 gives the displayed page number within the current section.
                pages[text] = int(paragraph.Range.Information(1))
        document.Close(False)
    finally:
        try:
            word.Quit()
        except Exception:
            pass
    return pages


def update_static_toc(doc: Document, pages: dict[str, int]):
    toc_start = None
    body_start = None
    for idx, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip() == "\u76ee    \u5f55":
            toc_start = idx
        elif toc_start is not None and paragraph.text.strip() == "\u7b2c1\u7ae0 \u7eea\u8bba" and paragraph.style.name.startswith("Heading"):
            body_start = idx
            break
    if toc_start is None or body_start is None:
        return
    for paragraph in doc.paragraphs[toc_start + 1 : body_start]:
        text = paragraph.text.strip()
        if "\t" not in text:
            continue
        label = text.split("\t")[0].strip()
        if label not in pages:
            continue
        paragraph.clear()
        run = paragraph.add_run(label)
        set_run_font(run, "\u5b8b\u4f53", 12)
        paragraph.add_run("\t")
        run = paragraph.add_run(str(pages[label]))
        set_run_font(run, "Times New Roman", 12)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = None
        set_spacing(paragraph, 20, 0, 0)


def save_as_doc_and_pdf(docx_path: Path, doc_path: Path, pdf_path: Path):
    word = win32.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        document = word.Documents.Open(str(docx_path))
        try:
            document.Fields.Update()
            document.Repaginate()
        except Exception:
            pass
        document.Save()
        document.SaveAs2(str(doc_path), FileFormat=0)
        document.ExportAsFixedFormat(str(pdf_path), ExportFormat=17)
        document.Close(False)
    finally:
        try:
            word.Quit()
        except Exception:
            pass


def render_preview(pdf_path: Path):
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for old in PREVIEW_DIR.glob("page_*.png"):
        old.unlink()
    pdf = fitz.open(str(pdf_path))
    for page_num in [1, 3, 4, 5, 8, 12, 30, 32, min(pdf.page_count, 40)]:
        if 1 <= page_num <= pdf.page_count:
            pix = pdf.load_page(page_num - 1).get_pixmap(matrix=fitz.Matrix(1.4, 1.4), alpha=False)
            pix.save(str(PREVIEW_DIR / f"page_{page_num}.png"))
    pdf.close()


def main():
    doc = Document(str(INPUT_DOCX))
    format_document(doc)
    doc.save(str(OUTPUT_DOCX))

    pages = compute_heading_pages(OUTPUT_DOCX)
    doc = Document(str(OUTPUT_DOCX))
    update_static_toc(doc, pages)
    format_document(doc)
    doc.save(str(OUTPUT_DOCX))

    save_as_doc_and_pdf(OUTPUT_DOCX, OUTPUT_DOC, OUTPUT_PDF)
    render_preview(OUTPUT_PDF)
    print(OUTPUT_DOCX)
    print(OUTPUT_DOC)
    print(OUTPUT_PDF)
    print("toc_pages", pages)


if __name__ == "__main__":
    main()
