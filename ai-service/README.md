# Python AI Service（FastAPI + 火山引擎 Ark + Seedream）

## 这次修复了什么

你之前的 401 主要是因为聊天接口打到了错误的地址：

- 错误链路：`https://operator.las.cn-beijing.volces.com/api/v1/chat/completions`
- 正确链路：`https://ark.cn-beijing.volces.com/api/v3/chat/completions`

当前版本已经拆成两套地址：

- `ARK_CHAT_BASE_URL`：聊天 / 报价
- `ARK_IMAGE_BASE_URL`：Seedream 图片生成

## 1. 准备环境

```bash
cd ai-service
python -m venv .venv
```

### Windows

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

## 2. 配置 `.env`

把 `ARK_API_KEY` 填成你自己的火山引擎 API Key：

```env
ARK_API_KEY=你的火山引擎API Key
ARK_CHAT_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
ARK_IMAGE_BASE_URL=https://operator.las.cn-beijing.volces.com/api/v1
ARK_CHAT_MODEL=doubao-seed-2-0-lite-260215
ARK_IMAGE_MODEL=doubao-seedream-5-0-lite-260128
```

## 3. 启动

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## 4. 健康检查

```bash
curl http://127.0.0.1:8001/health
```

你要重点看：

- `chat_base_url`
- `chat_endpoint`

应当分别是：

- `https://ark.cn-beijing.volces.com/api/v3`
- `https://ark.cn-beijing.volces.com/api/v3/chat/completions`

## 5. 验证聊天模型

```bash
curl http://127.0.0.1:8001/api/ai/provider-check
```

成功时看：

- `ok = true`
- `provider = "ark"`
- `llm_attempted = true`
- `llm_request_id` 非空
- `debug.endpoint = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"`

## 6. 验证 Seedream 图片模型

```bash
curl http://127.0.0.1:8001/api/ai/provider-check-image
```

## 7. 会话 AI 回复

```bash
curl -X POST http://127.0.0.1:8001/api/ai/reply -H "Content-Type: application/json" -d '{"conversation_id":1}'
```

## 8. AI 报价建议

```bash
curl -X POST http://127.0.0.1:8001/api/ai/quote-suggestion -H "Content-Type: application/json" -d '{"merchant_id":1,"conversation_id":1,"user_id":3,"budget":5000}'
```


## 超时与稳定性建议

建议在 `.env` 中设置：

```env
LLM_JSON_MODE=false
ARK_REPLY_MAX_TOKENS=384
ARK_QUOTE_MAX_TOKENS=512
HTTP_TIMEOUT=45
```

这样可以避免 `response_format=json_object` 先触发 400，再重试一次的额外等待。

## 9. 构建 RAG 向量索引（推荐）

任务书要求使用 RAG + 向量库保证“回答基于商家私有资料”。本工程集成了 ChromaDB（本地持久化）。

首次启动后请执行（以商家1为例）：

```bash
curl -X POST http://127.0.0.1:8001/api/kb/reindex \
  -H "Content-Type: application/json" \
  -d '{"merchant_id":1,"reset":true}'
```

检索验证：

```bash
curl "http://127.0.0.1:8001/api/kb/query?merchant_id=1&q=零火线%20Aqara%20H1&top_k=6"
```

> 说明：向量嵌入采用离线可用的 HashingEmbeddingFunction，不依赖模型下载，适合毕业设计演示。
