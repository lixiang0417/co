from pathlib import Path
import re

from docx import Document
from docx.shared import Pt


ROOT = Path(".").resolve()
src = next(
    p
    for p in (ROOT / "output/doc").glob("*.docx")
    if p.name.startswith("邱明_") and "特色功能" in p.name
)
out = ROOT / "output/doc/邱明_毕业论文_参考文献引用修订版.docx"

doc = Document(src)


def p_text(paragraph):
    return "".join(run.text for run in paragraph.runs)


def set_run_font(run, name="宋体", size=10.5, superscript=None, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", name)
    run.font.size = Pt(size)
    if superscript is not None:
        run.font.superscript = superscript
    if bold is not None:
        run.bold = bold


def clear_para(paragraph):
    for run in paragraph.runs:
        run.text = ""
    if not paragraph.runs:
        paragraph.add_run("")


def set_para_text(paragraph, text, size=10.5, line_spacing=20, space_before=0, space_after=0):
    clear_para(paragraph)
    paragraph.runs[0].text = text
    set_run_font(paragraph.runs[0], size=size)
    paragraph.paragraph_format.line_spacing = Pt(line_spacing)
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)


def find_para(prefix, start=0):
    for i, paragraph in enumerate(doc.paragraphs[start:], start):
        if p_text(paragraph).strip().startswith(prefix):
            return i, paragraph
    raise ValueError(prefix)


def find_exact_last(text):
    for i in range(len(doc.paragraphs) - 1, -1, -1):
        if p_text(doc.paragraphs[i]).strip() == text:
            return i, doc.paragraphs[i]
    raise ValueError(text)


def remove_existing_citations_until(ref_idx):
    pattern = re.compile(r"(?:\[\d+\])+")
    for paragraph in doc.paragraphs[:ref_idx]:
        for run in paragraph.runs:
            if run.text:
                run.text = pattern.sub("", run.text)


def append_citation(paragraph, cites):
    text = p_text(paragraph).rstrip()
    # Avoid citation after a dangling space left by earlier cleanup.
    clear_para(paragraph)
    paragraph.runs[0].text = text
    set_run_font(paragraph.runs[0], size=10.5)
    run = paragraph.add_run("".join(f"[{num}]" for num in cites))
    set_run_font(run, size=10.5, superscript=True)


def cite(prefix, cites, start=0):
    _, paragraph = find_para(prefix, start)
    append_citation(paragraph, cites)


ref_idx, ref_title = find_exact_last("参考文献")
remove_existing_citations_until(ref_idx)

# Insert new superscript citations. The numbering follows the first-use order.
cite("大语言模型的发展为售前导购提供", [1, 2], start=100)
cite("从技术研究看", [1, 2], start=100)
cite("从发展趋势看", [3, 4, 5, 6, 7, 8], start=100)
cite("微信小程序是系统面向客户", [9], start=120)
cite("商家 Web 后台采用 Vue 3", [10, 11], start=120)
cite("RAG 的作用是让模型回答", [1, 2, 4, 5], start=130)
cite("Redis 或内存缓存用于优化", [12, 13], start=130)
cite("客户端需要支持首次登录注册", [9], start=145)
cite("AI 服务需要根据真实商品数据", [1, 2, 3, 5, 6], start=150)
cite("系统总体架构采用分层设计", [10, 11, 13], start=160)
cite("AI 服务模块负责检索增强", [1, 2, 4], start=170)
cite("微信小程序端主要由商品页面", [9, 12], start=275)
cite("商家 Web 后台基于 Vue 3", [10, 11], start=285)
cite("检索增强生成过程先根据最近会话", [1, 2, 4, 5, 6], start=300)
cite("兼容性测试主要关注小程序端", [12, 13], start=315)

new_refs = [
    "[1] 王鑫林,李岩,马超凡,等. 检索增强生成（RAG）综述：方法与应用[J/OL]. 计算机科学:1-28[2026-04-30]. https://link.cnki.net/urlid/50.1075.tp.20260317.1842.019.",
    "[2] 袁乐,刘绍华,王禹,等. 大语言模型检索增强生成优化技术研究综述[J]. 计算机学报,2026,49(02):383-422.",
    "[3] 竹倩叶. 基于大语言模型的垂直领域对话系统的设计与实现[D]. 北京邮电大学,2025. DOI:10.26969/d.cnki.gbydu.2025.001852.",
    "[4] 鞠炜刚,汪鹏,王佳. 基于大语言模型和RAG的持续交付智能问答系统[J]. 计算机技术与发展,2025,35(02):107-114. DOI:10.20165/j.cnki.ISSN1673-629X.2024.0347.",
    "[5] 韩悦青. 基于检索增强生成的污水处理大模型研究及问答数字人实现[D]. 北方工业大学,2025. DOI:10.26926/d.cnki.gbfgu.2025.000187.",
    "[6] 肖立勇. 面向林业长文档集的大型语言模型问答方法研究[D]. 重庆工商大学,2025. DOI:10.27713/d.cnki.gcqgs.2025.000421.",
    "[7] Muhetaer M,Yusupu A,Yifan W,et al. Medical QA dialogue datasets in RAG systems performance evaluation and ChatGPT optimization[J]. Scientific Reports,2025,15(1):44467. DOI:10.1038/s41598-025-28015-4.",
    "[8] Haider S A,Prabha S,Gomez-Cabello C A,et al. An AI-powered RAG Conversational Agent for Enhancing Patient Recall of Surgical Consultations: A Proof-of-concept Study[J/OL]. Aesthetic Surgery Journal,2026. DOI:10.1093/asj/sjag065.",
    "[9] 傅伟,涂刚,张贤龙. 基于微信小程序的电子商城设计与实现[J]. 电脑编程技巧与维护,2020,(03):60-62. DOI:10.16184/j.cnki.comprg.2020.03.022.",
    "[10] 闫娇娇. 基于Think PHP+Vue商城管理系统的设计与实现[J]. 电脑知识与技术,2023,19(34):59-62. DOI:10.14004/j.cnki.ckt.2023.1834.",
    "[11] 赵媛. 基于Vue的Web系统前端性能优化分析[J]. 电脑编程技巧与维护,2024,(09):44-46. DOI:10.16184/j.cnki.comprg.2024.09.040.",
    "[12] 刘骞. 面向高并发场景的Web前端缓存优化策略与实践应用[J]. 信息与电脑,2026,38(09):115-117.",
    "[13] 王欢,李民,邓秀辉,等. 基于Redis缓存数据库和Nginx负载均衡技术的购物网站性能优化[J]. 软件导刊,2022,21(08):114-119.",
]

# Remove old reference entries below the reference title until acknowledgements.
ref_idx, ref_title = find_exact_last("参考文献")
end_idx, end_para = find_para("谢辞", ref_idx)
parent = doc.paragraphs[0]._p.getparent()
for paragraph in list(doc.paragraphs[ref_idx + 1 : end_idx]):
    parent.remove(paragraph._p)

for ref in new_refs:
    paragraph = end_para.insert_paragraph_before(ref)
    set_para_text(paragraph, ref, size=9, line_spacing=17, space_before=3, space_after=0)

doc.save(out)
print(out)
