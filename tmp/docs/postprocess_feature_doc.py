from pathlib import Path

from docx import Document
from docx.shared import Pt


path = next(
    p
    for p in Path("output/doc").glob("*.docx")
    if p.name.startswith("邱明_") and "架构图" in p.name
)
doc = Document(path)


def text(p):
    return "".join(run.text for run in p.runs).strip()


def set_font(run, name="宋体", size=10.5, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_text(p, value, size=10.5, bold=None):
    for run in p.runs:
        run.text = ""
    if not p.runs:
        p.add_run("")
    p.runs[0].text = value
    set_font(p.runs[0], size=size, bold=bold)
    p.paragraph_format.line_spacing = Pt(20)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)


def replace_prefix(prefix, value, *, start=0, once=False, size=10.5, bold=None):
    hits = 0
    for p in doc.paragraphs[start:]:
        if text(p).startswith(prefix):
            set_text(p, value, size=size, bold=bold)
            hits += 1
            if once:
                break
    if hits == 0:
        raise ValueError(prefix)


replace_prefix(
    "6.2.3 意向报价流程测试",
    "6.2.3 意向方案与体检流程测试",
    size=12,
    bold=True,
)
replace_prefix(
    "测试结果表明，系统主要功能能够正常运行",
    "测试结果表明，系统主要功能能够正常运行，新增的无缝人工接管、意向方案卡片和 AI 方案体检流程具备可演示性。系统仍需在真实部署环境中继续观察并发连接、长连接稳定性和大模型响应质量，但当前实现已经满足毕业设计展示与论文论证需求。",
)
replace_prefix(
    "本文基于当前项目代码",
    "本文基于当前项目代码，设计并实现了一套面向智能家居售前服务的人机协同 AI 导购小程序系统。系统以微信小程序作为客户入口，以 Vue 商家后台作为业务工作台，以 Node.js 后端和 FastAPI AI 服务作为核心支撑，结合 MySQL、Redis 和 ChromaDB 完成商品、会话、工单、报价和知识检索数据管理。系统能够支持客户登录注册、商品浏览、AI 流式对话、人工接管、AI 方案体检、意向报价生成和商家审核等主要流程。",
    start=320,
)

doc.save(path)
print(path)
