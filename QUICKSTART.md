# HKU 智能助手 - 快速启动指南

## 🚀 5 分钟快速启动

### 第 1 步：安装 Python 依赖

```bash
pip install -r requirements.txt
```



创建 `.env` 文件：

```bash
# 复制示例配置
cat > .env << 'EOF'
# 应用配置
APP_NAME=HKU Smart Assistant
DEBUG=True

# MongoDB（使用提供的连接）
MONGODB_URI=mongodb://root:hwmcd79s@test-db-mongodb.ns-yv64jau0.svc:27017
MONGODB_DB=hku_assistant

# JWT（临时密钥，生产环境请更换）
JWT_SECRET_KEY=dev-secret-key-change-in-production
JWT_ALGORITHM=HS256

# OpenAI（可选，用于 AI 问答）
DEEPSEEK_API_KEY=sk-aba1e87216b741bc8ef20e7f53a30853

# Microsoft Graph（可选，用于邮箱集成）
GRAPH_CLIENT_ID=your-client-id
GRAPH_CLIENT_SECRET=your-client-secret
GRAPH_TENANT_ID=your-tenant-id

# 日志
LOG_LEVEL=INFO
EOF
```

### 第 2 步：启动应用

```bash
# 方式 1: 使用启动脚本
./run.sh

# 方式 2: 直接使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 第 4 步：验证启动

打开浏览器访问：

- **API 文档**: http://localhost:8000/api/docs
- **健康检查**: http://localhost:8000/api/system/health
- **主页**: http://localhost:8000/

## 📋 功能模块说明

### 1. 认证模块 (`/api/auth`)

**无需外部配置即可使用的功能**:
- JWT token 生成和验证
- 用户会话管理

**需要配置 Microsoft Graph API**:
- OAuth 登录
- Microsoft 账号集成

### 2. 知识库模块 (`/api/knowledge`)

**完全可用**:
- 文档上传（PDF、DOCX、TXT）
- 文档管理
- 语义搜索

**依赖**: ChromaDB（自动初始化）

### 3. 聊天模块 (`/api/chat`)

**基础功能可用**:
- 对话管理
- 消息存储

**需要 OpenAI API**:
- AI 智能问答
- RAG 检索增强生成

### 4. 邮件模块 (`/api/email`)

**需要 Microsoft Graph API**:
- 邮箱同步
- 邮件搜索
- 日历事件提取

### 5. 系统模块 (`/api/system`)

**完全可用**:
- 健康检查
- 系统统计
- 版本信息

## 🧪 快速测试

### 测试 1: 健康检查

```bash
curl http://localhost:8000/api/system/health
```

预期响应：
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "status": "healthy",
    "timestamp": "2024-01-01T10:00:00",
    "database": "healthy",
    "vector_store": "healthy"
  }
}
```

### 测试 2: 上传文档

```bash
curl -X POST "http://localhost:8000/api/knowledge/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@your-document.pdf"
```

### 测试 3: 智能问答（需要 OpenAI API）

```bash
curl -X POST "http://localhost:8000/api/chat/query" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "如何注册课程？"
  }'
```

## 🔑 获取 Token（开发环境）

在没有配置 OAuth 的情况下，可以手动创建 JWT token 用于测试：

```python
from app.core.security import create_access_token

# 创建测试 token
token = create_access_token({"sub": "test_user", "email": "test@hku.hk"})
print(token)
```

## 📚 API 文档

FastAPI 自动生成交互式 API 文档：

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

在 Swagger UI 中可以：
- 查看所有 API 端点
- 测试 API 调用
- 查看请求/响应模型

## 🐛 常见问题

### 问题 1: MongoDB 连接失败

**解决方案**:
```bash
# 检查 MongoDB 是否可访问
ping test-db-mongodb.ns-yv64jau0.svc

# 或使用本地 MongoDB
MONGODB_URI=mongodb://localhost:27017
```

### 问题 2: 依赖安装失败

**解决方案**:
```bash
# 更新 pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题 3: ChromaDB 初始化失败

**解决方案**:
```bash
# 创建存储目录
mkdir -p storage/chroma

# 清除旧数据
rm -rf storage/chroma/*
```

### 问题 4: 端口被占用

**解决方案**:
```bash
# 更换端口
uvicorn app.main:app --port 8001

# 或找到占用进程
lsof -i :8000
kill -9 <PID>
```

## 🎯 下一步

### 基础使用（无需外部服务）

1. ✅ 上传知识库文档
2. ✅ 管理文档
3. ✅ 查看系统统计

### 完整功能（需要配置）

1. **配置 OpenAI API**
   - 获取 API Key: https://platform.openai.com/
   - 设置 `OPENAI_API_KEY` 环境变量
   - 使用 AI 问答功能

2. **配置 Microsoft Graph API**
   - 注册 Azure 应用: https://portal.azure.com/
   - 配置 OAuth 回调 URL
   - 设置相关环境变量
   - 使用邮箱集成功能

## 📖 更多文档

- **完整文档**: `README.md`
- **部署指南**: `DEPLOYMENT.md`
- **项目总结**: `PROJECT_SUMMARY.md`

## 💡 提示

- 开发环境建议设置 `DEBUG=True` 查看详细日志
- 查看日志文件: `tail -f logs/app.log`
- 使用 API 文档测试功能: http://localhost:8000/api/docs

-

