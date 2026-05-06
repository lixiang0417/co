from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


BASE = Path(__file__).resolve().parents[2]
SRC = next(
    p
    for p in (BASE / "output/doc").glob("*.docx")
    if not p.name.startswith("~$") and "\u683c\u5f0f\u4f18\u5316\u7248" in p.name
)
OUT = BASE / "output/doc/\u90b1\u660e_\u6bd5\u4e1a\u8bba\u6587_\u7b2c2\u7ae0\u6280\u672f\u80cc\u666f\u6269\u5199\u7248.docx"

doc = Document(SRC)


def p_text(paragraph):
    return "".join(run.text for run in paragraph.runs).strip()


def find_exact(value, start=0):
    for index, paragraph in enumerate(doc.paragraphs[start:], start):
        if p_text(paragraph) == value:
            return index
    raise ValueError(value)


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)
    paragraph._p = paragraph._element = None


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


def set_body_style(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = paragraph.paragraph_format
    fmt.first_line_indent = Pt(24)
    fmt.left_indent = Pt(0)
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(20)


def add_body_before(anchor, text, cites=None):
    paragraph = anchor.insert_paragraph_before()
    set_body_style(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=12)
    if cites:
        cite_run = paragraph.add_run("".join(f"[{num}]" for num in cites))
        set_run_font(cite_run, size=12, superscript=True)
    return paragraph


sections = [
    (
        "2.1 微信小程序与流式交互技术",
        "2.2 Vue 3 与 Element Plus",
        [
            (
                "微信小程序是系统面向客户的主要入口，具有使用门槛低、传播路径短、移动端适配好和账号体系统一等优点。智能家居售前咨询常发生在门店、样板房、社群或客户碎片化浏览过程中，客户不需要安装独立应用，就能进入商品列表、AI 咨询页和报价详情页。小程序的页面生命周期、网络请求、缓存存储和组件机制较为完整，适合承载商品浏览、聊天交互、方案卡片展示和报价查看等轻量业务。",
                [9],
            ),
            (
                "在本系统中，小程序端承担注册登录、商品列表、分类筛选、商品详情、聊天会话、推荐卡片、方案体检和报价查看等功能。它的优势不只是入口轻，还体现在客户体验连续。客户可以从商品页面进入会话，也可以在 AI 回复中直接看到图文方案清单，再进入报价详情页。这样的链路减少了客户在多个页面和多个应用之间跳转的成本，使售前沟通更接近真实门店顾问的服务节奏。",
                None,
            ),
            (
                "AI 回复采用流式交互后，用户不需要等待完整文本生成完成才能看到结果。系统通过 Server-Sent Events 接收后端推送的 delta 片段，小程序页面逐步拼接内容，形成打字机式输出。SSE 属于单向事件推送，协议结构简单，适合 AI 文本生成、人工回复广播和状态提示等场景。相比一次性返回完整回答，流式交互能够提升等待过程中的反馈感，也能让异常中断更容易被前端识别和处理。",
                [12],
            ),
            (
                "无缝接管功能同样复用 SSE 事件通道。商家后台发送人工消息后，后端把 staff_message 事件推送给小程序端，小程序无需频繁轮询也能得到最新回复。这个设计的优点是交互延迟较低，接口职责清晰，客户侧聊天体验保持连续。对于毕业设计演示而言，手机端和电脑端能够同时展示状态变化，技术效果直观，也能突出人机协同这一主题。",
                None,
            ),
        ],
    ),
    (
        "2.2 Vue 3 与 Element Plus",
        "2.3 Node.js、Express 与 Sequelize",
        [
            (
                "商家 Web 后台采用 Vue 3 构建，界面组件基于 Element Plus。Vue 3 的组合式 API 便于把会话详情、AI 建议、接管状态、工单弹窗和报价审核等逻辑拆分为清晰的响应式状态。对于后台管理系统而言，这种写法能够提高页面代码的可维护性，使数据请求、表单状态、按钮权限和弹窗逻辑不再混在同一个大函数中。",
                [10, 11],
            ),
            (
                "Element Plus 提供表格、按钮、标签、弹窗、表单、分页和消息提示等后台常用组件，能够快速形成稳定统一的业务操作界面。它的优点在于组件成熟、交互风格一致、表单校验和表格展示能力较完整，适合商品管理、会话监控、工单处理和报价审核等场景。商家使用后台时不需要学习复杂操作，可以通过标签、按钮和弹窗完成核心业务。",
                None,
            ),
            (
                "在本系统中，商家后台不是简单的数据展示页面，而是人机协同的控制台。会话详情页会定时拉取最新消息，并提供接管按钮、AI 建议生成、人工回复、转工单和审核报价等操作。商家可以在同一页面观察 AI 回复质量，也可以在需要时接管会话，减少在多个系统之间切换造成的信息断裂。Vue 的响应式更新机制能够及时反映接管状态、消息列表和报价状态变化。",
                None,
            ),
            (
                "从工程实现看，Vue 3 还便于把页面拆分为可复用模块。商品管理、知识库管理、会话详情和报价审核虽然业务不同，但都需要列表查询、详情展示、表单提交和状态反馈。前端采用统一的请求封装和组件风格后，可以降低重复开发成本，也方便后续增加在线客服排班、消息已读状态和报价规则配置等功能。",
                [11],
            ),
        ],
    ),
    (
        "2.3 Node.js、Express 与 Sequelize",
        "2.4 FastAPI、RAG 与大模型接口",
        [
            (
                "业务后端采用 Node.js 与 Express。Node.js 采用事件驱动和非阻塞 I/O 模型，适合处理接口请求、消息推送和外部服务调用等高并发但计算量不重的业务。智能家居导购系统需要同时支撑小程序请求、商家后台请求、SSE 长连接和 AI 服务转发，Node.js 能够以较低的开发成本完成这些网络型任务。",
                None,
            ),
            (
                "Express 的优势在于路由结构简洁，中间件机制灵活。系统通过 mp.routes.js 和 web.routes.js 区分小程序端与商家端接口，再通过 auth 中间件校验 JWT、客户端类型和用户角色。这样的设计可以避免小程序客户访问商家后台接口，也可以保证商家只能操作自己所属商家的会话、商品和报价。权限判断集中在中间件和服务层中，后续维护更清楚。",
                None,
            ),
            (
                "Sequelize 用于实现模型定义和数据库访问。项目中已经建立 merchants、users、products、skus、conversations、messages、tickets、quotes、orders 等模型，并通过模型关联表达一对多和多对多关系。ORM 的优点是把数据库表结构映射为代码对象，减少重复 SQL 编写，也便于在模型层统一维护字段类型、默认值和关联关系。",
                None,
            ),
            (
                "新增的 is_human_taken_over 字段写入 Conversation 模型后，接口层、服务层和数据库层能够共享同一个接管状态。客户发送消息时，后端先保存消息，再判断该字段是否为 true。若已经接管，系统直接跳过 AI 服务并等待商家回复。这个流程体现了后端分层设计的优点，业务规则集中在 conversation.service.js 中，控制器只负责接收请求和返回结果，模型只负责数据持久化。",
                None,
            ),
        ],
    ),
    (
        "2.4 FastAPI、RAG 与大模型接口",
        "2.5 MySQL、Redis 与 ChromaDB",
        [
            (
                "AI 服务采用 FastAPI 实现，主要提供 AI 回复、流式回复、报价建议和知识库重建接口。FastAPI 具备类型声明清晰、接口组织直观和异步支持较好的特点，适合把模型调用、检索增强、提示词构造和结果解析拆分为独立模块。将 AI 服务从业务后端中拆出后，系统结构更加清楚，业务接口和模型推理可以分别启动、测试和扩展。",
                None,
            ),
            (
                "RAG 的作用是让模型回答尽量依赖真实业务数据。系统在生成回复前，会读取会话历史、商品目录、FAQ 文档和向量检索片段，再把这些内容组织进提示词。这样做的优点是能够降低模型虚构商品、价格不准确和回答脱离业务场景的风险，使 AI 回复更接近商家真实商品库和安装经验。对于智能家居售前场景，RAG 能把自然语言咨询与商品、SKU、安装规则连接起来。",
                [1, 2, 4, 5],
            ),
            (
                "系统通过商品表和 SKU 表获取价格、库存、规格和适用场景，通过商品图片表补充展示图，通过 FAQ 和知识片段补充安装规则与常见问题。AI 回复返回后，后端会把推荐 SKU、图片路径、安装提示和推荐原因写入消息元数据，小程序再渲染为图文方案卡和 AI 方案体检结果。这个流程的优点是让 AI 输出不只停留在文字层面，而是可以进入报价、审核和交易闭环。",
                [3, 6],
            ),
            (
                "大模型接口在本系统中承担需求理解、导购回复和方案组织任务。为了提高稳定性，AI 服务还加入规则兜底逻辑，当模型接口不可用或返回格式异常时，系统仍能根据商品库生成基础推荐和安装提示。这样的设计可以降低演示和本地部署的不确定性，也说明 AI 功能不应完全依赖单次模型输出，而应与业务规则、结构化数据和异常处理共同工作。",
                None,
            ),
        ],
    ),
    (
        "2.5 MySQL、Redis 与 ChromaDB",
        "2.6 本章小结",
        [
            (
                "MySQL 是系统的核心业务数据库，负责保存商家、用户、商品、SKU、商品图片、会话、消息、工单、报价和订单等结构化数据。关系型数据库的优点是事务能力稳定、数据关系清晰、查询条件明确，适合保存需要长期追踪和审计的业务记录。对于软件开发类论文而言，数据库设计不仅要列出表结构，还需要说明业务约束，比如会话必须关联商家和客户，消息必须关联会话，报价明细必须关联报价单与 SKU。",
                None,
            ),
            (
                "Redis 或内存缓存用于优化商品和分类等高频访问数据。智能家居商品列表在小程序首页和分类页中访问频繁，如果每次都直接查询数据库，容易造成重复读取。缓存的优点是读写速度快，可以把短时间内反复访问的数据放在内存中，减少数据库压力，提高页面响应速度。系统在商品列表和分类接口中加入缓存策略后，更适合正式演示和后续并发访问优化。",
                [12, 13],
            ),
            (
                "ChromaDB 用于保存知识片段向量索引，帮助 AI 服务检索商家私有资料。与 MySQL 保存结构化业务数据不同，向量库更适合保存 FAQ、安装说明、商品知识和历史经验等半结构化文本。它的优势在于可以按语义相似度检索内容，即使客户表达方式与资料标题不完全一致，也有机会找到相关知识片段。这样能够提高 AI 回复的针对性，也能让商家知识沉淀真正参与导购过程。",
                [1, 2],
            ),
            (
                "当前代码还加入了纯 Python 哈希嵌入兜底，使本地环境缺少部分科学计算依赖时，AI 服务仍能启动。这个设计虽然不等同于正式向量模型，但它提高了开发和答辩环境的可用性。系统在正式部署时可以替换为更高质量的嵌入模型，在本地演示时则可以保持基本检索能力，体现了稳定性与可扩展性的平衡。",
                None,
            ),
        ],
    ),
    (
        "2.6 本章小结",
        "第3章 系统需求分析",
        [
            (
                "本章介绍了系统涉及的主要技术，并说明这些技术在项目中的实际优点。微信小程序提供轻量客户入口和移动端交互能力，SSE 改善 AI 回复等待体验并支持人工消息实时推送；Vue 3 与 Element Plus 提高商家后台的开发效率、交互一致性和可维护性；Node.js、Express 与 Sequelize 负责业务接口、权限校验、数据持久化和服务分层。",
                None,
            ),
            (
                "FastAPI、RAG 和大模型接口共同支撑智能回复、意向方案卡片和 AI 方案体检，使系统具备从自然语言理解到结构化推荐数据生成的能力；MySQL、Redis 和 ChromaDB 分别承担业务数据存储、高频数据缓存和知识语义检索任务。上述技术不是孤立堆叠，而是围绕人机协同售前服务这一目标形成组合，为后续需求分析、系统设计和实现章节提供技术基础。",
                None,
            ),
        ],
    ),
]


def replace_section(heading, next_heading, paragraphs):
    heading_index = find_exact(heading)
    next_index = find_exact(next_heading, heading_index + 1)
    for paragraph in list(doc.paragraphs[heading_index + 1 : next_index]):
        remove_paragraph(paragraph)
    anchor = doc.paragraphs[find_exact(next_heading, heading_index + 1)]
    for text, cites in paragraphs:
        add_body_before(anchor, text, cites)


for heading, next_heading, paragraphs in reversed(sections):
    replace_section(heading, next_heading, paragraphs)

doc.save(OUT)
print(OUT)
