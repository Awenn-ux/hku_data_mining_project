# HKU 智能助手 - 部署指南

## 📋 部署前准备

### 1. 环境要求

- Python 3.9+
- MongoDB 数据库
- 足够的存储空间（用于文档上传和向量数据库）

### 2. 必需的外部服务

#### OpenAI API
1. 访问 https://platform.openai.com/
2. 创建 API Key
3. 记录 API Key 用于配置

#### Microsoft Graph API
1. 访问 Azure Portal (https://portal.azure.com/)
2. 注册新的应用程序
3. 配置以下权限：
   - `User.Read`
   - `Mail.Read`
   - `Calendars.Read`
4. 记录以下信息：
   - Client ID
   - Client Secret
   - Tenant ID

## 🚀 部署步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd hku-assistant
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

创建 `.env` 文件：

```env
# 应用配置
APP_NAME=HKU Smart Assistant
API_PREFIX=/api
DEBUG=False

# MongoDB 配置
MONGODB_URI=mongodb://root:hwmcd79s@test-db-mongodb.ns-yv64jau0.svc:27017
MONGODB_DB=hku_assistant

# JWT 配置（生产环境请更换为随机生成的密钥）
JWT_SECRET_KEY=your-very-secure-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_MINUTES=10080

# OpenAI API
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4

# Microsoft Graph API
GRAPH_CLIENT_ID=your-azure-app-client-id
GRAPH_CLIENT_SECRET=your-azure-app-client-secret
GRAPH_TENANT_ID=your-azure-tenant-id
GRAPH_REDIRECT_URI=https://your-domain.com/api/auth/callback

# ChromaDB
CHROMA_PERSIST_DIR=./storage/chroma

# 日志
LOG_LEVEL=INFO
```

### 5. 创建必要的目录

```bash
mkdir -p logs storage/chroma storage/uploads
```

### 6. 启动应用

#### 开发环境

```bash
./run.sh
# 或
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 生产环境

使用 Gunicorn + Uvicorn workers:

```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

## 🐳 Docker 部署

### 创建 Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p logs storage/chroma storage/uploads

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 构建和运行

```bash
# 构建镜像
docker build -t hku-assistant .

# 运行容器
docker run -d \
  --name hku-assistant \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  hku-assistant
```

## 🔧 生产环境优化

### 1. Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 2. HTTPS 配置

使用 Let's Encrypt:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. Systemd 服务

创建 `/etc/systemd/system/hku-assistant.service`:

```ini
[Unit]
Description=HKU Smart Assistant
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/hku-assistant
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

启动服务:

```bash
sudo systemctl daemon-reload
sudo systemctl enable hku-assistant
sudo systemctl start hku-assistant
```

## 📊 监控和日志

### 查看日志

```bash
# 应用日志
tail -f logs/app.log

# 访问日志
tail -f logs/access.log

# 错误日志
tail -f logs/error.log
```

### 健康检查

```bash
curl http://localhost:8000/api/system/health
```

## 🔒 安全建议

1. **更换密钥**: 生产环境务必更换 `JWT_SECRET_KEY`
2. **限制 CORS**: 在 `app/main.py` 中配置具体的允许域名
3. **数据库安全**: 使用强密码，限制数据库访问
4. **HTTPS**: 生产环境必须使用 HTTPS
5. **防火墙**: 配置防火墙规则，只开放必要端口
6. **定期备份**: 定期备份数据库和上传的文件

## 🐛 故障排查

### 数据库连接失败

```bash
# 检查 MongoDB 连接
mongosh "mongodb://root:password@host:27017"
```

### 向量数据库错误

```bash
# 清除 ChromaDB 数据
rm -rf storage/chroma/*
```

### 依赖问题

```bash
# 重新安装依赖
pip install --force-reinstall -r requirements.txt
```

## 📞 支持

如遇到部署问题，请查看日志文件或联系开发团队。

