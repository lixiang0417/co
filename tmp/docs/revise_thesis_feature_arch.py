from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(".").resolve()
src = ROOT / "output/doc/qiuming_feature_revision.docx"
out = ROOT / "output/doc/邱明_毕业论文_特色功能与架构图修订版.docx"
fig = ROOT / "output/doc/figures_feature_arch/system_architecture_feature.png"

doc = Document(src)


def set_font(run, name="宋体", size=10.5, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def clear_para(paragraph):
    for run in paragraph.runs:
        run.text = ""
    if not paragraph.runs:
        paragraph.add_run("")


def set_para_text(paragraph, text, *, size=10.5, bold=None, align=None, first_indent=True):
    clear_para(paragraph)
    paragraph.runs[0].text = text
    set_font(paragraph.runs[0], size=size, bold=bold)
    if align is not None:
        paragraph.alignment = align
    if first_indent:
        paragraph.paragraph_format.first_line_indent = Pt(21)
    paragraph.paragraph_format.line_spacing = Pt(20)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def para_text(paragraph):
    return "".join(run.text for run in paragraph.runs).strip()


def find_para(prefix, start=0):
    for i, paragraph in enumerate(doc.paragraphs[start:], start):
        if para_text(paragraph).startswith(prefix):
            return i, paragraph
    raise ValueError(f"paragraph not found: {prefix}")


def replace_prefix(prefix, text, start=0):
    i, paragraph = find_para(prefix, start)
    set_para_text(paragraph, text)
    return i


def insert_body_before(target, text):
    paragraph = target.insert_paragraph_before(text)
    set_para_text(paragraph, text)
    return paragraph


def insert_heading_before(target, text, template_prefix):
    _, template = find_para(template_prefix, 200)
    paragraph = target.insert_paragraph_before(text)
    paragraph.style = template.style
    set_para_text(paragraph, text, size=12, bold=True, first_indent=False)
    return paragraph


# Static TOC: add the new key-flow subsection line.
try:
    toc_idx, toc_target = find_para("4.5 本章小结", 50)
    toc_line = toc_target.insert_paragraph_before("4.4.3 AI 方案体检流程\t24")
    toc_line.style = toc_target.style
    set_para_text(toc_line, "4.4.3 AI 方案体检流程\t24", first_indent=False)
except Exception:
    pass


# Abstract and front matter.
replace_prefix(
    "系统在商品浏览、会话咨询",
    "系统在商品浏览、会话咨询、流式 AI 回复、工单转接和报价审核基础上，重点突出人机协同与业务闭环能力。其一是无缝劫持式实时人工接管，商家可在后台监控 AI 与客户会话，发现高价值客户、复杂安装条件或推荐偏离时点击接管按钮，后端将会话标记为人工接管并静音 AI，后续人工消息通过 SSE 实时推送到小程序。其二是基于 RAG 的意向方案卡片，AI 不只回复文字，还会把真实 SKU、价格、图片和数量组织成结构化数据，客户确认后可主动生成报价单并跳转查看详情。其三是 AI 方案体检功能，系统会对推荐方案进行完整度评分，给出联动亮点、安装风险和单品安装提示，使推荐结果更像可落地的智能家居顾问方案。",
)
replace_prefix(
    "本文围绕需求分析",
    "本文围绕需求分析、系统设计、系统实现与系统测试展开，重点说明多端协同架构、核心数据模型、无缝接管流程、意向方案卡片流程、AI 方案体检流程和关键接口实现方式。测试结果表明，系统能够完成注册登录、商品查询、AI 流式对话、人工接管、推荐卡片展示、方案体检、主动报价生成和商家审核等流程，能够满足毕业设计演示和智能家居售前服务数字化的基本需求。系统仍可在移动端体验、报价规则精细化和部署监控方面继续完善。",
)
replace_prefix(
    "关键词：智能家居",
    "关键词：智能家居，人机协同，检索增强生成，微信小程序，方案体检",
)
replace_prefix(
    "The system highlights two collaborative functions",
    "The system highlights three collaborative functions. First, seamless real-time human takeover allows merchants to monitor conversations, silence the AI when necessary, and reply through the same SSE channel without interrupting the customer experience. Second, the RAG-based intent solution card transforms AI recommendations into structured product data, including SKU, price, image, quantity and reason, so the customer can actively create a real quotation after confirming the plan. Third, the AI solution inspection function evaluates the recommendation with a score, scenario tags, strengths, installation risks and item-level installation tips. This design makes the system different from ordinary chatbots because the AI output is explainable, visual and connected with the quotation workflow.",
)
replace_prefix(
    "Key words: smart home",
    "Key words: smart home, human-machine collaboration, retrieval-augmented generation, WeChat Mini Program, solution inspection",
)


# Chapter 1 updates.
replace_prefix(
    "在最新代码版本中，系统进一步加入",
    "在最新代码版本中，系统进一步加入三个更能体现人机协同的特色功能。一个是无缝劫持式实时人工接管，商家可以在后台观察 AI 与客户的对话，当发现客户价值较高或 AI 推荐方向需要调整时，直接将会话切换为人工接管状态。一个是基于 RAG 的意向方案卡片，AI 根据商品库生成图文清单，客户确认后再主动生成报价单，避免页面出现不必要的初步报价干扰。另一个是 AI 方案体检，系统会根据推荐设备类型判断方案是否具备联动基础、是否需要网关、是否存在零火线、点位、尺寸和安装环境等风险，并在小程序卡片中给出评分、亮点和注意事项。",
)
replace_prefix(
    "从发展趋势看",
    "从发展趋势看，智能导购系统正在由自动问答工具转向人机协同业务系统。AI 适合承担高频咨询、需求摘要、初步推荐、方案体检和安装风险提示，人工顾问则负责复杂户型、最终报价、现场勘测和客户关系维护。本文系统采用无缝人工接管、意向方案卡片和 AI 方案体检三项设计，让 AI 输出能够被客户理解、被人工审核并被业务系统落库，从而增强系统的工程完整性。",
)
replace_prefix(
    "从论文价值看",
    "从论文价值看，系统把人机协同落到可演示的功能上。答辩时可以用手机模拟客户咨询，用电脑后台点击接管并回复，也可以让 AI 推荐一套客厅智能灯光方案后，在小程序端展示图文方案清单、方案体检评分、安装风险提示和生成报价详情。这种演示能够更直观地说明系统特色，避免论文只停留在文字描述或界面截图层面。",
)
replace_prefix(
    "在特色功能部分",
    "在特色功能部分，本文重点研究无缝人工接管、意向方案卡片和 AI 方案体检三个流程。无缝人工接管通过 conversations 表中的 is_human_taken_over 字段记录状态，商家端调用接管接口后，后端在客户继续发送消息时跳过 AI 服务，并把商家 staff 消息通过 SSE 广播给小程序。意向方案卡片通过 AI 服务在 assistant_reply 中附加 quote_data 标签，小程序解析后展示商品图片、价格、数量和推荐原因。AI 方案体检则在推荐卡片基础上生成方案评分、联动标签、方案亮点和安装风险，让客户在生成报价前先理解方案可行性。",
)


# Technical background and requirements.
replace_prefix(
    "RAG 的作用是让模型回答",
    "RAG 的作用是让模型回答尽量依赖真实业务数据。系统通过商品表和 SKU 表获取价格、库存、规格和适用场景，通过商品图片表补充展示图，通过 FAQ 和知识片段补充安装规则与常见问题。AI 回复返回后，后端会把推荐 SKU、图片路径、安装提示和推荐原因写入消息元数据，小程序再渲染为图文方案卡和 AI 方案体检结果。这样能够减少模型虚构商品的风险，也能让客户看到更接近真实售前顾问的解释。",
)
replace_prefix(
    "客户端需要支持首次登录注册",
    "客户端需要支持首次登录注册、商品浏览、分类查看、商品详情、会话创建、消息发送、流式回复展示、人工回复接收、推荐卡片展示、AI 方案体检和报价单查看。客户输入需求后，系统应立即显示自己的消息，并通过 SSE 接收 AI 或人工顾问的回复。若 AI 回复中带有 quote_data 数据，小程序需要隐藏原始标签，只展示可读的商品推荐卡片、方案评分、亮点和风险提示。",
)
replace_prefix(
    "AI 服务需要根据真实商品数据回答问题",
    "AI 服务需要根据真实商品数据回答问题，不能虚构不存在的品牌、SKU、价格和库存。系统应优先检索 retrieved_catalog 中的商品信息，再结合 FAQ 和知识片段回答。对于涉及最终报价、布线改造、零火线判断、全屋联动和上门勘测的问题，AI 应降低确定性表达，并提供安装风险提示或建议人工审核。",
)
replace_prefix(
    "在意向报价场景中",
    "在意向方案场景中，AI 不仅要生成自然语言回复，还要输出结构化推荐数据。推荐数据以 quote_data 标签附加在 assistant_reply 末尾，其中包含 sku_id、商品名称、价格、数量、图片路径、推荐原因和安装提示。小程序端解析后形成商品卡片，并在卡片上生成 AI 方案体检结果，客户确认后再主动生成真实报价单。",
)


# Architecture section and figure.
replace_prefix(
    "系统总体架构采用分层设计",
    "系统总体架构采用分层设计。最上层是展示层，包括微信小程序、商家 Web 后台、AI 导购交互和报价订单页面。小程序负责客户咨询、方案体检展示和报价查看，商家后台负责商品维护、会话监控、人工接管和报价审核。中间层是 API 接口层与业务服务层，基于 Node.js、Express 和 Sequelize 实现接口、鉴权、数据持久化、缓存和 SSE 事件推送。AI 智能服务层基于 FastAPI、RAG 和大模型接口实现流式回复、quote_data 结构化、方案体检和安装提示生成。",
)
replace_prefix(
    "在数据流向上，客户消息先进入",
    "在数据流向上，客户消息先进入业务后端并写入 MySQL。若会话未被人工接管，后端调用 AI 服务生成流式回复；若会话已经被商家接管，后端跳过 AI 服务，等待商家 staff 消息通过 SSE 推送至小程序。商品、SKU、商品图片、FAQ 和会话历史会被 AI 服务用于检索增强，推荐结果返回后形成图文方案卡，并由小程序端计算方案体检评分、联动亮点和安装风险。客户确认方案后再主动生成报价单，系统不在聊天页强制展示初步报价。",
)
caption_idx, caption = find_para("图 4-1 系统总体架构图")
set_para_text(
    caption,
    "图 4-1 系统总体架构图：采用分层设计，突出无缝接管、AI 方案体检、意向报价卡片与数据流向。",
    size=9,
    align=WD_ALIGN_PARAGRAPH.CENTER,
    first_indent=False,
)

# Replace the old floating architecture figure with a new inline PNG.
pic_para = doc.paragraphs[caption_idx - 2]
old_pic_para = doc.paragraphs[caption_idx - 1]
clear_para(pic_para)
pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic_para.paragraph_format.space_before = Pt(12)
pic_para.paragraph_format.space_after = Pt(6)
pic_para.runs[0].add_picture(str(fig), width=Inches(6.45))
if "<w:pict" in old_pic_para._p.xml or "<w:drawing" in old_pic_para._p.xml:
    old_pic_para._p.getparent().remove(old_pic_para._p)

replace_prefix(
    "系统功能模块可以划分为",
    "系统功能模块可以划分为客户服务模块、商家工作台模块、业务后端模块、AI 服务模块和数据管理模块。客户服务模块负责登录注册、商品浏览、聊天、方案体检和报价查看。商家工作台模块负责商品管理、会话处理、人工接管、工单处理、报价审核和知识库维护。业务后端模块负责接口路由、身份校验、会话服务、消息服务、报价服务、缓存和 SSE 广播。",
)
replace_prefix(
    "AI 服务模块负责检索增强",
    "AI 服务模块负责检索增强、提示词构造、模型调用、结果解析、意向方案数据生成和安装风险提示。数据管理模块负责维护商家、用户、商品、SKU、商品图片、会话、消息、工单、报价、订单等核心数据。各模块之间通过明确接口交互，使系统既能独立开发调试，也能在完整演示时形成连续业务闭环。",
)
replace_prefix(
    "本系统数据库围绕商家经营",
    "本系统数据库围绕商家经营、用户身份、商品目录、商品图片、智能会话、人工接管、报价生成和订单闭环进行设计。会话表 conversations 的 is_human_taken_over 字段默认值为 0，表示 AI 可以继续参与回复；商家接管后更新为 1，后端据此静音 AI。报价相关表通过 quotes 和 quote_items 保存用户主动生成的报价结果，消息表 meta 字段保存推荐商品、图片路径、安装提示和方案体检所需的结构化数据。",
)
replace_prefix(
    "报价单表保存报价主数据",
    "报价单表保存报价主数据，是 AI 意向方案进入交易闭环的关键表。客户在小程序端确认方案卡片后，系统写入 draft 状态报价单，商家审核后再调整为发送、接受或拒绝等状态。",
)


# Key process section.
replace_prefix(
    "关键流程设计是本文系统特色",
    "关键流程设计是本文系统特色的集中体现。系统并不只让 AI 自动回复，也不只把客户转给人工，而是允许商家在 AI 服务过程中主动介入，并让客户侧保持连续体验。意向方案流程把 AI 推荐结果转化为图文卡片和真实报价单，AI 方案体检流程进一步解释方案完整度、联动亮点和安装风险，使模型输出不再停留在文本层面。",
)
replace_prefix(
    "小程序端接收流式 AI 回复时",
    "小程序端接收流式 AI 回复时，会使用正则提取 quote_data 标签并隐藏原始 JSON，只向客户展示可读的意向方案清单。卡片会展示商品图片、价格、小计、推荐原因和安装提示，同时根据设备类型生成 AI 方案体检。客户点击生成报价并查看详情后，小程序调用 POST /mp/conversations/:id/intent-quote 接口，后端根据 sku_id 查询真实 SKU 价格，写入 quotes 和 quote_items 表，生成可由商家审核的 draft 报价单并跳转到报价详情页。",
)
replace_prefix(
    "图 4-6 意向报价卡片关键流程图",
    "图 4-6 意向报价卡片关键流程图：AI 推荐数据被小程序解析为图文方案卡，客户确认后主动生成真实草稿报价单。",
)

body_target_idx, body_target = find_para("4.5 本章小结", 270)
insert_heading_before(body_target, "4.4.3 AI 方案体检与安装风险提示流程", "4.4.2")
insert_body_before(
    body_target,
    "AI 方案体检流程是在意向方案卡片基础上的进一步优化。小程序端解析 quote_data 后，会根据商品名称、推荐原因和设备类型识别方案覆盖范围，例如是否包含网关、控制设备、灯光设备、传感器、安防设备或窗帘电机。系统据此计算方案评分，并生成网关联动、本地控制、灯光场景、自动感应等标签。该评分不是最终施工结论，而是帮助客户快速理解当前方案的完整度和可扩展性。",
)
insert_body_before(
    body_target,
    "安装风险提示由 AI 服务和小程序前端共同完成。AI 服务在推荐数据中补充 install_tip 字段，后端保存到消息元数据，小程序再根据设备类型补充兜底说明。开关类商品提示确认零火线和底盒深度，灯具类商品提示确认尺寸、回路和亮度，传感器提示安装高度与遮挡风险，网关提示协议兼容和网络位置。这样客户看到的不只是商品清单，还能看到为什么这样搭配、落地前需要确认什么，项目特色因此更加接近真实智能家居顾问服务。",
)

replace_prefix(
    "本章完成系统设计说明",
    "本章完成系统设计说明。总体架构图展示了多端、多服务和多数据源之间的协同关系；分组 ER 图说明了会话接管、商品报价和订单闭环的核心实体关系；核心数据表以简化方式列出主要字段；关键流程设计重点突出无缝人工接管、意向方案卡片和 AI 方案体检三个特色功能。",
)


# Implementation and testing sections.
replace_prefix(
    "微信小程序端主要由商品页面",
    "微信小程序端主要由商品页面、聊天页面、报价页面和登录页面组成。聊天页是本次功能优化的重点，chat.js 增加了 quote_data 解析、商品图片展示、意向报价生成、AI 方案体检和会话事件 SSE 监听。页面收到 AI 回复后，会把隐藏 JSON 从文本中剥离出来，并在聊天气泡下方渲染意向方案清单、预估合计、方案评分、联动亮点和安装风险提示。",
)
replace_prefix(
    "聊天页发送消息时优先调用流式接口",
    "聊天页发送消息时优先调用流式接口，页面先追加本地客户消息，再显示 AI 打字机占位。若收到 delta 事件，页面逐步拼接回复；若收到 persisted 事件，页面用数据库中的 AI 消息替换占位内容；若收到 human_takeover 事件，页面移除 AI 占位并等待人工消息。会话事件 SSE 会持续监听 staff_message 和接管状态，使无缝接管在客户侧保持连续体验。AI 方案体检结果由前端根据推荐商品实时计算，不依赖额外页面跳转。",
)
replace_prefix(
    "报价审核模块允许商家查看 AI 生成",
    "报价审核模块允许商家查看客户从 AI 方案卡主动生成的草稿报价，并根据现场安装、预算和库存调整数量与备注。知识库管理模块用于重建 RAG 索引，使商品文档、FAQ 和私有资料能够参与 AI 检索。这样 AI 生成的意向方案不是孤立结果，而是可以进入人工审核和业务确认流程。",
)
replace_prefix(
    "AI 回复要求输出 assistant_reply",
    "AI 回复要求输出 assistant_reply、summary、intent、confidence、should_handoff、recommended_items 和 references。新增逻辑会根据 recommended_items 和检索到的商品目录拼接 quote_data 标签。该标签不会直接展示给客户，而是被小程序解析为方案卡片。后端和 AI 服务还会补充 image_url、line_amount 和 install_tip，使前端能够展示商品图片、小计和安装注意事项。",
)
replace_prefix(
    "本章从小程序、商家后台",
    "本章从小程序、商家后台、业务后端和 AI 服务四个层面说明了系统实现。最新代码已经把无缝人工接管、意向方案卡片和 AI 方案体检做成端到端功能，覆盖数据库字段、接口、SSE 推送、前端按钮、卡片渲染、安装提示和报价落库。",
)
replace_prefix(
    "测试环境包括本地 MySQL",
    "测试环境包括本地 MySQL 数据库、Node.js 后端、FastAPI AI 服务、Vue 商家后台和微信开发者工具。测试方法采用接口测试、页面操作测试和流程联调相结合的方式。重点验证新增字段是否成功写入数据库、接管接口是否生效、SSE 是否能够推送人工消息、quote_data 是否能够被小程序解析、方案体检是否能够展示、用户主动生成报价是否能够落库。",
)
replace_prefix(
    "意向报价测试使用客厅智能灯光",
    "意向方案测试使用客厅智能灯光等需求触发 AI 推荐。AI 回复中包含 quote_data 标签，小程序隐藏标签并展示意向方案清单、商品图片、预估合计、方案体检评分、联动亮点和安装风险提示。点击生成报价并查看详情后，后端根据 sku_id 写入 quotes 和 quote_items 表，并返回 draft 报价单，小程序跳转到报价详情页，商家后台可继续审核该报价。",
)
replace_prefix(
    "AI 结果测试关注回复是否基于真实商品",
    "AI 结果测试关注回复是否基于真实商品、推荐清单是否包含互补设备、方案体检是否能识别网关、开关、灯具和传感器等关键设备，以及复杂问题是否倾向人工审核。由于系统引入 RAG 检索和规则兜底，即使大模型接口临时不可用，系统也能根据商品库生成基础推荐和安装提示，保证演示流程有稳定结果。",
)
replace_prefix(
    "兼容性测试主要关注",
    "兼容性测试主要关注小程序端 SSE 分片接收、商家后台构建和 AI 服务启动。性能方面，商品列表和分类接口通过缓存减少数据库压力，AI 回复通过流式输出改善等待体验，人工接管通过状态字段直接短路 AI 调用，AI 方案体检主要由前端规则和结构化数据完成，不会显著增加后端压力。",
)


# Conclusion.
replace_prefix(
    "系统的主要特色体现在两个方面",
    "系统的主要特色体现在三个方面。第一，无缝劫持式实时人工接管使商家能够主动介入 AI 会话，通过 is_human_taken_over 字段控制 AI 静音，并通过 SSE 把人工回复实时推送给小程序端。第二，基于 RAG 的意向方案卡片使 AI 推荐结果转化为结构化业务数据，客户可以直接在聊天气泡下方查看商品图片、价格、数量和推荐原因，并在确认后主动生成报价单。第三，AI 方案体检功能会对推荐清单进行完整度评分，展示联动标签、方案亮点和安装风险提示，使系统区别于普通问答机器人，更接近智能家居售前顾问。",
)


doc.save(out)
print(out)
