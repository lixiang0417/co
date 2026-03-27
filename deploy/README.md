# 部署说明（参考）

> 满足任务书中“腾讯云CVM + Nginx反向代理 + PM2管理Node进程”的要求。

## 1. 目录结构

- backend：Node.js 业务服务（3000）
- ai-service：Python AI 服务（8001）
- web-merchant：Vite 打包后的静态文件（dist）

## 2. PM2 启动 Node

在服务器上：

```bash
cd backend
npm ci --omit=dev
pm2 start src/server.js --name smart-home-ai-backend
pm2 save
```

## 3. Python AI 服务

建议用 systemd 或 supervisor 管理。

示例（systemd）：

- `/etc/systemd/system/smart-home-ai.service`

```ini
[Unit]
Description=Smart Home AI Service
After=network.target

[Service]
WorkingDirectory=/opt/smart-home-ai/ai-service
Environment="APP_ENV=production"
ExecStart=/opt/smart-home-ai/ai-service/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8001
Restart=always

[Install]
WantedBy=multi-user.target
```

## 4. Nginx 反向代理

参考 `nginx.conf`：

- `/api/` 转发 Node (3000)
- `/ai/` 转发 Python (8001)
- `/` 静态资源（web-merchant/dist）

