# API 示例（含 Python AI 服务联动）

## 1. Web 登录

```bash
curl -X POST http://127.0.0.1:3000/api/auth/web-login \
  -H "Content-Type: application/json" \
  -d '{"user_id":2}'
```

## 2. 小程序登录

```bash
curl -X POST http://127.0.0.1:3000/api/auth/mp-login \
  -H "Content-Type: application/json" \
  -d '{"user_id":3,"wechat_openid":"oWxOpenId_A"}'
```

## 3. 创建会话（会自动触发 AI 回复）

```bash
curl -X POST http://127.0.0.1:3000/api/mp/conversations \
  -H "Authorization: Bearer <mp_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "merchant_id":1,
    "summary":"两房一厅，预算5000左右",
    "first_message":"我家两房一厅，预算5000，想做客厅主灯+走廊人体感应开灯，怎么配？",
    "first_meta":{"lang":"zh","source":"mini_program"}
  }'
```

## 4. 继续发送用户消息（会自动触发 AI 回复）

```bash
curl -X POST http://127.0.0.1:3000/api/mp/conversations/1/messages \
  -H "Authorization: Bearer <mp_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "content":"我不确定有没有零火线，能先给我基础报价吗？",
    "meta":{"lang":"zh","source":"mini_program"}
  }'
```

## 5. 商家端生成 AI 回复建议

```bash
curl -X POST http://127.0.0.1:3000/api/web/conversations/1/ai-reply \
  -H "Authorization: Bearer <web_token>" \
  -H "Content-Type: application/json" \
  -d '{"save_as_message":false}'
```

## 6. 商家端直接写入 AI 消息

```bash
curl -X POST http://127.0.0.1:3000/api/web/conversations/1/ai-reply \
  -H "Authorization: Bearer <web_token>" \
  -H "Content-Type: application/json" \
  -d '{"save_as_message":true}'
```

## 7. 商家端获取 AI 推荐报价项

```bash
curl -X POST http://127.0.0.1:3000/api/web/quotes/ai-suggest \
  -H "Authorization: Bearer <web_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "merchant_id":1,
    "user_id":3,
    "conversation_id":1,
    "ticket_id":1,
    "budget":5000,
    "top_k":6
  }'
```

## 8. 商家端生成正式报价单

```bash
curl -X POST http://127.0.0.1:3000/api/web/quotes/generate \
  -H "Authorization: Bearer <web_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "merchant_id":1,
    "user_id":3,
    "conversation_id":1,
    "ticket_id":1,
    "status":"sent",
    "remark":"先按基础方案估算，实际以现场布线为准",
    "items":[
      {"sku_id":2,"quantity":2},
      {"sku_id":3,"quantity":1},
      {"sku_id":4,"quantity":1}
    ]
  }'
```
