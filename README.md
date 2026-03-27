# 智能家居 AI 导购系统（Ark + Seedream 版）

## 先说最重要的一点

你指定的 **Doubao-Seedream-5.0-lite** 按火山引擎当前文档属于 **图片生成模型**，走的是
`POST /api/v1/online/images/generations`，而不是当前这套“AI 对话生成报价”使用的
`POST /api/v1/chat/completions`。所以这次代码已经改成：

- **聊天 / 报价流**：使用 `ARK_CHAT_MODEL`
- **图片能力 / Seedream 验证**：使用 `ARK_IMAGE_MODEL`

这样整套系统才能正常运行。

## 目录结构

- `database/`：数据库初始化 SQL
- `backend/`：Node.js + Express + Sequelize 主业务后端
- `ai-service/`：Python FastAPI AI 服务（火山引擎 Ark）
- `frontend/web-merchant/`：商家 Web 后台（Vue 3 + Element Plus + Vite）
- `frontend/wechat-miniprogram/`：微信小程序前端

## 一、数据库初始化

```bash
mysql -u root -p < database/init.sql
```

默认示例密码：

```bash
MySQL@123456
```

## 二、启动 Python AI 服务

```bash
cd ai-service
python -m venv .venv
```

### Windows CMD

```bash
.venv\Scripts\activate
```

### macOS / Linux

```bash
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

> 安全起见，代码包不会内置你的 API Key。请在 `ai-service/.env` 中填写 `ARK_API_KEY`。

启动：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### 验证聊天模型

```bash
http://127.0.0.1:8001/api/ai/provider-check
```

### 验证 Seedream 图片模型

```bash
http://127.0.0.1:8001/api/ai/provider-check-image
```

## 三、启动 Node 后端

```bash
cd backend
copy .env.example .env
npm install
npm run dev
```

确认 `backend/.env` 至少包含：

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=smart_home_ai
DB_USER=root
DB_PASSWORD=MySQL@123456
AI_ENABLED=true
AI_AUTO_REPLY=true
AI_AUTO_CREATE_TICKET=true
AI_SERVICE_BASE_URL=http://127.0.0.1:8001
```

## 四、启动商家 Web

```bash
cd frontend/web-merchant
copy .env.example .env
npm install
npm run dev
```

浏览器打开终端输出地址，一般是：

```bash
http://localhost:5173

登录后默认进入 **工作台**（卡片式入口）：

- 工作台：查看待处理数量，点击卡片进入列表
- 会话列表：卡片展示会话摘要/最后消息，点击进入会话详情处理
- 工单列表：卡片展示工单状态与分配情况，点击进入详情
- 报价列表：卡片展示报价金额与状态，点击进入报价编辑器
```

## 五、启动微信小程序

用微信开发者工具打开：

```bash
frontend/wechat-miniprogram
```

检查 `utils/config.js`：

```js
const baseUrl = 'http://127.0.0.1:3000/api';
```

真机调试改成你电脑局域网 IP。

## 六、演示顺序

1. 启动 MySQL
2. 启动 `ai-service`
3. 访问 `/api/ai/provider-check` 确认聊天模型可用
4. 访问 `/api/ai/provider-check-image` 确认 Seedream 可用
5. （推荐）Web 端进入“知识库 / 向量索引”，点击“重建索引”，让 AI 更严格地基于商品库回答
6. 启动 `backend`
7. 启动 `web-merchant`
8. 打开微信小程序，发起 AI 咨询并生成初步报价草稿
9. Web 端审核并修改报价
