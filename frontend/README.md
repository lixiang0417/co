# 智能家居 AI 导购前端工程

这个目录包含两套前端代码：

- `web-merchant/`：商家 Web 后台（Vue 3 + Vite）
- `wechat-miniprogram/`：微信小程序端（原生小程序）

## 1. 商家 Web 后台

### 功能
- JWT 登录：`POST /api/auth/web-login`
- 产品查询：`GET /api/web/products`
- 会话查看 / 回复：`GET /api/web/conversations/:id`、`POST /api/web/conversations/:id/messages`
- **AI 生成回复建议**：`POST /api/web/conversations/:id/ai-reply`
- 工单创建 / 查询：`POST /api/web/tickets`、`GET /api/web/tickets/:id`
- **AI 推荐报价方案**：`POST /api/web/quotes/ai-suggest`
- 报价单生成 / 查询：`POST /api/web/quotes/generate`、`GET /api/web/quotes/:id`

### 启动
```bash
cd web-merchant
cp .env.example .env
npm install
npm run dev
```

默认接口地址：
```env
VITE_API_BASE_URL=http://localhost:3000/api
```

---

## 2. 微信小程序端

### 功能
- JWT 登录
- 产品查询
- 创建咨询会话
- 发送消息
- **自动显示 AI 回复**
- **AI 判断转人工后自动提示**
- 查看报价单列表 / 详情

### 打开方式
1. 用微信开发者工具打开 `wechat-miniprogram/`
2. 检查 `utils/config.js` 中的接口地址
3. 编译运行

### 接口地址配置
小程序默认写的是：

```js
const baseUrl = 'http://127.0.0.1:3000/api';
```

如果你用微信开发者工具模拟器，通常本机接口可直接调试。  
如果你用真机调试，请改成你电脑的局域网 IP，例如：

```js
const baseUrl = 'http://192.168.1.20:3000/api';
```

---

## 3. 演示数据建议

### 商家后台
- Web 登录：`user_id=1`（销售-小张）或 `user_id=2`（设计-小李）

### 小程序用户
- `user_id=3`（客户-阿明）
- `user_id=4`（客户-小芳）

### 典型流程
1. 小程序端登录并进入产品列表，点击“咨询这个产品”
2. 在聊天页创建会话并发送首条消息
3. 系统自动调用 Python AI 服务写入 AI 回复
4. 如果 AI 判断需要人工，会自动把会话置为 `handoff`，并可自动建工单
5. 商家 Web 端输入 `conversation_id` 查看消息与 AI 建议
6. 商家 Web 端使用 AI 推荐报价项生成正式报价单
7. 小程序端进入“我的报价”查看方案明细

---

## 4. 当前未覆盖的扩展能力

### 后端依赖但未前端化的能力
- 订单管理页面
- 工单列表页 / 报价列表页
- 商家知识库管理
- 会话质量监控看板

### 毕业设计可继续补充
- WebSocket 实时消息推送
- 微信 `wx.login + code2Session`
- 商家员工密码登录
- Element Plus 组件化后台界面
- Taro 版本小程序迁移
