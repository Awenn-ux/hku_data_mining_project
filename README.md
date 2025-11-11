# HKU 智能助手 - 后端系统

## 📋 项目简介

HKU 智能助手是一个为香港大学学生服务的智能问答系统，集成学校知识库和个人邮箱信息，提供个性化的 AI 助手服务。

## 核心功能

- **智能问答**: 基于 RAG (检索增强生成) 的问答系统
- **知识库管理**: 支持 PDF、DOCX、TXT 文档上传和语义搜索
- **邮箱集成**: 安全访问 Outlook 邮箱，提取个性化信息
- **用户认证**: Microsoft OAuth 2.0 身份验证
- **多语言支持**: 中英文混合问答

## 技术栈

- **后端框架**: FastAPI (Python 3.9+)
- **数据库**: MongoDB (业务数据) + ChromaDB (向量存储)
- **AI 服务**: OpenAI GPT-4 API
- **邮件集成**: Microsoft Graph API
- **认证**: OAuth 2.0 + JWT

## 项目结构

```
app/
├── api/                    # API 路由
│   ├── routers/           # 各模块路由
│   └── deps.py            # 依赖注入
├── core/                   # 核心配置
│   ├── config.py          # 应用配置
│   ├── logging.py         # 日志配置
│   └── security.py        # 安全相关
├── db/                     # 数据库
│   ├── mongodb.py         # MongoDB 连接
│   └── vector_store.py    # ChromaDB 管理
├── models/                 # 数据模型
│   ├── user.py
│   ├── conversation.py
│   ├── document.py
│   └── email.py
├── schemas/                # Pydantic schemas
├── services/               # 业务逻辑
│   ├── auth_service.py
│   ├── rag_service.py
│   ├── email_service.py
│   └── knowledge_service.py
├── utils/                  # 工具函数
└── main.py                 # 主应用
```



### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
# MongoDB 配置
MONGODB_URI=mongodb://root:hwmcd79s@test-db-mongodb.ns-yv64jau0.svc:27017
MONGODB_DB=hku_assistant

# OpenAI API
OPENAI_API_KEY=your-openai-api-key

# Microsoft Graph API
GRAPH_CLIENT_ID=your-client-id
GRAPH_CLIENT_SECRET=your-client-secret
GRAPH_TENANT_ID=your-tenant-id

# JWT 配置
JWT_SECRET_KEY=your-secret-key-here
```

### 3. 启动应用

```bash
# 开发模式
uvicorn app.main:app --reload

# 或者直接运行
python -m app.main
```

访问 API 文档：http://localhost:8000/api/docs

## 📚 API 文档

### 认证模块 (`/api/auth`)

- `GET /login` - 获取 OAuth 登录 URL
- `POST /callback` - 处理 OAuth 回调
- `GET /me` - 获取当前用户信息
- `POST /refresh` - 刷新访问令牌
- `POST /logout` - 用户登出

### 聊天模块 (`/api/chat`)

- `POST /query` - 发送问题并获取回答
- `GET /conversations` - 获取对话历史列表
- `GET /conversations/{id}` - 获取对话详情
- `DELETE /conversations/{id}` - 删除对话

### 知识库模块 (`/api/knowledge`)

- `POST /upload` - 上传文档
- `GET /documents` - 获取文档列表
- `GET /documents/{id}` - 获取文档详情
- `DELETE /documents/{id}` - 删除文档
- `POST /documents/{id}/process` - 重新处理文档
- `GET /search` - 语义搜索文档

### 邮件模块 (`/api/email`)

- `GET /connect` - 连接邮箱账户
- `GET /messages` - 获取邮件列表
- `GET /messages/{id}` - 获取邮件详情
- `GET /events` - 提取日程事件
- `GET /search` - 搜索邮件内容

### 系统模块 (`/api/system`)

- `GET /health` - 系统健康检查
- `GET /stats` - 系统统计信息
- `GET /version` - 获取版本信息

## 🔒 安全说明

- 所有 API（除了认证端点）都需要 JWT token
- 使用 Bearer token 格式：`Authorization: Bearer <token>`
- 敏感数据已脱敏处理
- 支持 HTTPS 部署

## 📝 开发说明

### 添加新的 API 端点

1. 在 `app/api/routers/` 创建或修改路由文件
2. 在 `app/services/` 实现业务逻辑
3. 在 `app/schemas/` 定义请求/响应模型
4. 在 `app/main.py` 注册路由

### 日志记录

日志文件位置：`logs/app.log`

使用 loguru 进行日志记录：

```python
from app.core.logging import log

log.info("信息日志")
log.error("错误日志")
log.warning("警告日志")
```



```bash
# 运行测试（待实现）
pytest tests/
```

