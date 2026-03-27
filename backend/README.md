# smart-home-ai-backend

基于你现有 MySQL 表结构的主业务后端工程：

- ORM：Sequelize
- 后端框架：Node.js + Express
- 数据库：MySQL 8
- 鉴权：JWT
- AI 集成：Python FastAPI 微服务（GLM-5）
- 终端拆分：
  - 商家端：Web 管理后台（`/api/web/*`）
  - 用户端：微信小程序（`/api/mp/*`）

> 这套代码直接映射你已经建好的表，不会自动 `sync` 建表，默认按照你现有数据库 `smart_home_ai` 运行。

---

## 1. 已实现功能

### 商家 Web 端
- 员工/管理员 JWT 登录
- 商家产品查询
- 查看客户会话详情
- 人工 / AI / 系统消息入库
- **AI 生成会话回复建议**
- 工单创建
- 工单详情查询
- **AI 推荐报价 SKU 组合**
- 报价单生成
- 报价单详情查询

### 微信小程序端
- 客户 JWT 登录
- 产品查询
- 创建会话
- 查看会话详情
- 用户消息入库
- **自动触发 Python AI 回复**
- **AI 判断是否转人工并自动建工单（可配置）**
- 查看报价单列表
- 查看报价单详情

---

## 2. 目录结构

```bash
smart-home-ai-backend
├── .env.example
├── package.json
├── README.md
├── docs
│   └── api-examples.md
├── scripts
│   └── check-syntax.js
└── src
    ├── app.js
    ├── server.js
    ├── config
    ├── controllers
    ├── middlewares
    ├── models
    ├── routes
    ├── services
    └── utils
```

---

## 3. 启动步骤

### 3.1 安装依赖

```bash
npm install
```

### 3.2 配置环境变量

```bash
cp .env.example .env
```

默认示例：

```env
PORT=3000
NODE_ENV=development
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=smart_home_ai
DB_USER=root
DB_PASSWORD=MySQL@123456
DB_LOGGING=false
JWT_SECRET=smart-home-ai-demo-secret-change-me
AI_ENABLED=true
AI_AUTO_REPLY=true
AI_AUTO_CREATE_TICKET=true
AI_SERVICE_BASE_URL=http://127.0.0.1:8001
AI_SERVICE_TIMEOUT=45000
```

### 3.3 启动项目

开发模式：

```bash
npm run dev
```

生产模式：

```bash
npm start
```

### 3.4 语法检查

```bash
npm run check
```

---

## 4. 演示账号（基于你给的模拟数据）

### Web 商家员工登录
- 销售-小张：`user_id=1`，`phone=18011112222`
- 设计-小李：`user_id=2`，`phone=18033334444`

### 微信小程序客户登录
- 客户-阿明：`user_id=3`，`wechat_openid=oWxOpenId_A`
- 客户-小芳：`user_id=4`，`wechat_openid=oWxOpenId_B`

---

## 5. 接口概览

### 认证接口
- `POST /api/auth/web-login`
- `POST /api/auth/mp-login`
- `GET /api/auth/me`

### 小程序接口
- `GET /api/mp/products`
- `POST /api/mp/conversations`
- `GET /api/mp/conversations/:id`
- `POST /api/mp/conversations/:id/messages`
- `GET /api/mp/quotes`
- `GET /api/mp/quotes/:id`

### 商家 Web 接口
- `GET /api/web/products`
- `GET /api/web/conversations/:id`
- `POST /api/web/conversations/:id/messages`
- `POST /api/web/conversations/:id/ai-reply`
- `POST /api/web/tickets`
- `GET /api/web/tickets/:id`
- `POST /api/web/quotes/ai-suggest`
- `POST /api/web/quotes/generate`
- `GET /api/web/quotes/:id`

---

## 6. AI 工作流说明

### 6.1 小程序用户发消息后
Node 后端会：

1. 把用户消息写入 `messages`
2. 调用 Python AI 服务 `/api/ai/reply`
3. 把 AI 回复写入 `messages`（`sender='ai'`）
4. 如果 AI 判断需要人工，则自动把 `conversations.status` 改成 `handoff`
5. 如果开启 `AI_AUTO_CREATE_TICKET=true`，则自动创建/复用工单

### 6.2 商家 Web 查看会话时
商家可以点击：

- **AI 生成建议回复**：只返回建议，不写库
- **直接写入 AI 消息**：把 AI 回复直接写入会话消息流

### 6.3 AI 推荐报价项
商家在报价页可以输入：

- `conversation_id`
- `ticket_id`
- `user_id`
- `budget`

系统会调用 Python AI 服务 `/api/ai/quote-suggestion` 返回推荐 SKU 列表，再由商家确认后生成正式报价单。

---

## 7. 当前 AI 实现边界

这一版是 **能跑通毕业设计演示流程** 的轻量版 AI 服务：

- 检索来源：MySQL 产品库 + 本地 FAQ JSON 文件
- 模式：轻量 RAG + LLM JSON 结构化输出
- 未接入：向量数据库、知识库管理后台、模型流式输出到前端、消息推送

如果你后续继续扩展，可以再加：

- 向量库（Milvus / Chroma）
- 商家知识库上传与管理
- WebSocket 实时推送 AI 回复
- 会话质量分析与统计看板
