# HKU 智能助手 - API 接口测试用例

## 基础信息

- **根地址**: https://dphmbkrfwkpz.sealoshzh.site
- **API 前缀**: `/api`
- **认证方式**: Bearer Token (JWT)
- **内容类型**: `application/json`

---

## 1. 认证模块测试用例

### 1.1 获取 OAuth 登录 URL

**接口**: `GET /api/auth/login`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/auth/login"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "auth_url": "https://login.microsoftonline.com/..."
  }
}
```

**失败响应** (500):
```json
{
  "code": 500,
  "message": "获取登录 URL 失败",
  "data": null
}
```

---

### 1.2 OAuth 回调处理

**接口**: `POST /api/auth/callback`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/auth/callback" \
  -H "Content-Type: application/json" \
  -d '{"code": "authorization_code_here"}'
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "登录成功",
  "data": {
    "user": {
      "id": "user123",
      "email": "student@connect.hku.hk",
      "name": "张三",
      "avatar_url": null,
      "email_connected": false
    },
    "tokens": {
      "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "token_type": "bearer",
      "expires_in": 86400
    }
  }
}
```

**失败响应** (400):
```json
{
  "code": 400,
  "message": "登录失败: 无效的授权码",
  "data": null
}
```

---

### 1.3 获取当前用户信息

**接口**: `GET /api/auth/me`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "id": "user123",
    "email": "student@connect.hku.hk",
    "name": "张三",
    "avatar_url": null,
    "email_connected": true
  }
}
```

**失败响应** (401):
```json
{
  "code": 401,
  "message": "无效的认证凭证",
  "data": null
}
```

---

### 1.4 刷新访问令牌

**接口**: `POST /api/auth/refresh`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/auth/refresh" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "YOUR_REFRESH_TOKEN"}'
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "Token 刷新成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 86400
  }
}
```

**失败响应** (401):
```json
{
  "code": 401,
  "message": "刷新令牌无效或已过期",
  "data": null
}
```

---

### 1.5 用户登出

**接口**: `POST /api/auth/logout`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/auth/logout" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "登出成功",
  "data": null
}
```

---

## 2. 聊天问答模块测试用例

### 2.1 发送问题并获取回答

**接口**: `POST /api/chat/query`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/chat/query" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "如何注册下学期的课程？",
    "conversation_id": null
  }'
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "查询成功",
  "data": {
    "answer": "您可以通过学校的选课系统注册课程。登录 Portal 后，进入 Course Registration 页面...",
    "sources": [
      {
        "type": "knowledge_base",
        "title": "课程注册指南.pdf",
        "content": "课程注册流程：1. 登录系统...",
        "relevance_score": 0.92,
        "metadata": {
          "document_id": "doc123",
          "page": 5
        }
      },
      {
        "type": "email",
        "title": "2024年春季课程注册通知",
        "content": "亲爱的同学，春季学期课程注册将于...",
        "relevance_score": 0.85,
        "metadata": {
          "sender": "registry@hku.hk",
          "received_at": "2024-01-15T10:00:00Z"
        }
      }
    ],
    "conversation_id": "conv_abc123"
  }
}
```

**失败响应** (422):
```json
{
  "code": 422,
  "message": "请求参数验证失败",
  "data": {
    "errors": [
      {
        "loc": ["body", "question"],
        "msg": "field required",
        "type": "value_error.missing"
      }
    ]
  }
}
```

**失败响应** (500):
```json
{
  "code": 500,
  "message": "查询失败: OpenAI API Key 未配置",
  "data": null
}
```

---

### 2.2 获取对话历史列表

**接口**: `GET /api/chat/conversations`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/chat/conversations" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "id": "conv_abc123",
      "title": "如何注册下学期的课程？",
      "message_count": 4,
      "created_at": "2024-01-10T10:00:00Z",
      "updated_at": "2024-01-10T10:15:00Z"
    },
    {
      "id": "conv_xyz789",
      "title": "图书馆开放时间",
      "message_count": 2,
      "created_at": "2024-01-09T14:30:00Z",
      "updated_at": "2024-01-09T14:32:00Z"
    }
  ]
}
```

**失败响应** (401):
```json
{
  "code": 401,
  "message": "无效的认证凭证",
  "data": null
}
```

---

### 2.3 获取对话详情

**接口**: `GET /api/chat/conversations/{id}`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/chat/conversations/conv_abc123" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "id": "conv_abc123",
    "title": "如何注册下学期的课程？",
    "messages": [
      {
        "role": "user",
        "content": "如何注册下学期的课程？",
        "timestamp": "2024-01-10T10:00:00Z",
        "sources": null
      },
      {
        "role": "assistant",
        "content": "您可以通过学校的选课系统注册课程...",
        "timestamp": "2024-01-10T10:00:05Z",
        "sources": [
          {
            "type": "knowledge_base",
            "title": "课程注册指南.pdf",
            "content": "课程注册流程...",
            "relevance_score": 0.92
          }
        ]
      }
    ],
    "created_at": "2024-01-10T10:00:00Z",
    "updated_at": "2024-01-10T10:15:00Z"
  }
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "对话不存在",
  "data": null
}
```

**失败响应** (403):
```json
{
  "code": 403,
  "message": "无权访问此对话",
  "data": null
}
```

---

### 2.4 删除对话

**接口**: `DELETE /api/chat/conversations/{id}`

**请求示例**:
```bash
curl -X DELETE "https://dphmbkrfwkpz.sealoshzh.site/api/chat/conversations/conv_abc123" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "对话删除成功",
  "data": null
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "对话不存在",
  "data": null
}
```

---

## 3. 知识库管理模块测试用例

### 3.1 上传文档

**接口**: `POST /api/knowledge/upload`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/upload" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/document.pdf"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "文档上传成功",
  "data": {
    "document_id": "doc_abc123",
    "filename": "课程手册.pdf",
    "status": "processing",
    "message": "文档上传成功，正在处理中"
  }
}
```

**失败响应** (400):
```json
{
  "code": 400,
  "message": "不支持的文件类型: .exe",
  "data": null
}
```

**失败响应** (400):
```json
{
  "code": 400,
  "message": "文件大小超过限制: 15728640 bytes",
  "data": null
}
```

---

### 3.2 获取文档列表

**接口**: `GET /api/knowledge/documents`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/documents" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "id": "doc_abc123",
      "filename": "课程手册.pdf",
      "file_type": "pdf",
      "file_size": 1024000,
      "title": "2024年课程手册",
      "category": "academic",
      "status": "completed",
      "chunk_count": 50,
      "created_at": "2024-01-10T10:00:00Z"
    },
    {
      "id": "doc_xyz789",
      "filename": "学生守则.docx",
      "file_type": "docx",
      "file_size": 512000,
      "title": null,
      "category": null,
      "status": "processing",
      "chunk_count": 0,
      "created_at": "2024-01-09T14:30:00Z"
    }
  ]
}
```

---

### 3.3 获取文档详情

**接口**: `GET /api/knowledge/documents/{id}`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/documents/doc_abc123" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "id": "doc_abc123",
    "filename": "课程手册.pdf",
    "file_type": "pdf",
    "file_size": 1024000,
    "title": "2024年课程手册",
    "description": "包含所有课程的详细信息",
    "category": "academic",
    "status": "completed",
    "chunk_count": 50,
    "error_message": null,
    "created_at": "2024-01-10T10:00:00Z",
    "updated_at": "2024-01-10T10:05:00Z",
    "processed_at": "2024-01-10T10:05:00Z"
  }
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "文档不存在",
  "data": null
}
```

---

### 3.4 删除文档

**接口**: `DELETE /api/knowledge/documents/{id}`

**请求示例**:
```bash
curl -X DELETE "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/documents/doc_abc123" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "文档删除成功",
  "data": null
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "文档不存在",
  "data": null
}
```

---

### 3.5 重新处理文档

**接口**: `POST /api/knowledge/documents/{id}/process`

**请求示例**:
```bash
curl -X POST "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/documents/doc_abc123/process" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "文档正在重新处理",
  "data": {
    "status": "processing"
  }
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "文档不存在",
  "data": null
}
```

---

### 3.6 语义搜索文档

**接口**: `GET /api/knowledge/search`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/knowledge/search?query=课程注册&top_k=5" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "content": "课程注册流程：1. 登录系统 2. 选择课程 3. 确认注册...",
      "metadata": {
        "document_id": "doc_abc123",
        "filename": "课程手册.pdf",
        "chunk_index": 10,
        "total_chunks": 50
      },
      "relevance_score": 0.92
    },
    {
      "content": "注册截止日期：每学期第二周的周五...",
      "metadata": {
        "document_id": "doc_abc123",
        "filename": "课程手册.pdf",
        "chunk_index": 11,
        "total_chunks": 50
      },
      "relevance_score": 0.88
    }
  ]
}
```

**失败响应** (422):
```json
{
  "code": 422,
  "message": "请求参数验证失败",
  "data": {
    "errors": [
      {
        "loc": ["query", "query"],
        "msg": "field required",
        "type": "value_error.missing"
      }
    ]
  }
}
```

---

## 4. 邮箱集成模块测试用例

### 4.1 连接邮箱账户

**接口**: `GET /api/email/connect`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/email/connect" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "邮箱连接成功",
  "data": {
    "status": "connected"
  }
}
```

**失败响应** (400):
```json
{
  "code": 400,
  "message": "请先完成 OAuth 登录",
  "data": null
}
```

**失败响应** (500):
```json
{
  "code": 500,
  "message": "邮箱连接失败: 无法访问 Microsoft Graph API",
  "data": null
}
```

---

### 4.2 获取邮件列表

**接口**: `GET /api/email/messages`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/email/messages?limit=20&category=academic" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "id": "email_abc123",
      "message_id": "msg_xyz789",
      "subject": "2024年春季课程注册通知",
      "sender": "教务处",
      "sender_email": "registry@hku.hk",
      "body_preview": "亲爱的同学，春季学期课程注册将于下周一开始...",
      "categories": ["academic", "important"],
      "is_academic": true,
      "importance": "high",
      "received_at": "2024-01-15T10:00:00Z",
      "has_attachments": true
    }
  ]
}
```

**失败响应** (401):
```json
{
  "code": 401,
  "message": "无效的认证凭证",
  "data": null
}
```

---

### 4.3 获取邮件详情

**接口**: `GET /api/email/messages/{id}`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/email/messages/msg_xyz789" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "id": "email_abc123",
    "message_id": "msg_xyz789",
    "subject": "2024年春季课程注册通知",
    "sender": "教务处",
    "sender_email": "registry@hku.hk",
    "body_preview": "亲爱的同学，春季学期课程注册将于下周一开始...",
    "body_content": "亲爱的同学，\n\n春季学期课程注册将于下周一（1月22日）上午9:00开始...",
    "categories": ["academic", "important"],
    "is_academic": true,
    "importance": "high",
    "received_at": "2024-01-15T10:00:00Z",
    "has_attachments": true,
    "attachment_count": 2,
    "has_event": true,
    "event_info": {
      "title": "课程注册开始",
      "start_time": "2024-01-22T09:00:00Z",
      "end_time": "2024-01-22T17:00:00Z"
    }
  }
}
```

**失败响应** (404):
```json
{
  "code": 404,
  "message": "邮件不存在",
  "data": null
}
```

---

### 4.4 提取日历事件

**接口**: `GET /api/email/events`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/email/events" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "title": "数据结构课程",
      "start_time": "2024-01-20T14:00:00Z",
      "end_time": "2024-01-20T16:00:00Z",
      "location": "Room 305, Main Building",
      "description": "第一节课：数组和链表",
      "source": "calendar"
    },
    {
      "title": "课程注册截止",
      "start_time": "2024-01-26T23:59:00Z",
      "end_time": "2024-01-26T23:59:00Z",
      "location": null,
      "description": null,
      "source": "email"
    }
  ]
}
```

**失败响应** (400):
```json
{
  "code": 400,
  "message": "用户未授权日历访问",
  "data": null
}
```

---

### 4.5 搜索邮件内容

**接口**: `GET /api/email/search`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/email/search?query=课程注册" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "id": "email_abc123",
      "message_id": "msg_xyz789",
      "subject": "2024年春季课程注册通知",
      "sender": "教务处",
      "sender_email": "registry@hku.hk",
      "body_preview": "亲爱的同学，春季学期课程注册将于下周一开始...",
      "categories": ["academic", "important"],
      "is_academic": true,
      "importance": "high",
      "received_at": "2024-01-15T10:00:00Z",
      "has_attachments": true
    }
  ]
}
```

**失败响应** (422):
```json
{
  "code": 422,
  "message": "请求参数验证失败",
  "data": {
    "errors": [
      {
        "loc": ["query", "query"],
        "msg": "ensure this value has at least 1 characters",
        "type": "value_error.any_str.min_length"
      }
    ]
  }
}
```

---

## 5. 系统管理模块测试用例

### 5.1 系统健康检查

**接口**: `GET /api/system/health`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/system/health"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "status": "healthy",
    "timestamp": "2024-01-15T10:00:00Z",
    "database": "healthy",
    "vector_store": "healthy"
  }
}
```

**降级响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "status": "degraded",
    "timestamp": "2024-01-15T10:00:00Z",
    "database": "healthy",
    "vector_store": "unhealthy"
  }
}
```

---

### 5.2 系统统计信息

**接口**: `GET /api/system/stats`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/system/stats" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "total_users": 1250,
    "total_conversations": 5680,
    "total_documents": 342,
    "total_emails": 12500,
    "vector_count": 17100,
    "uptime": "运行中"
  }
}
```

**失败响应** (401):
```json
{
  "code": 401,
  "message": "无效的认证凭证",
  "data": null
}
```

---

### 5.3 获取版本信息

**接口**: `GET /api/system/version`

**请求示例**:
```bash
curl -X GET "https://dphmbkrfwkpz.sealoshzh.site/api/system/version"
```

**成功响应** (200):
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "version": "1.0.0",
    "app_name": "HKU Smart Assistant"
  }
}
```

---

## 通用错误响应

### 400 Bad Request
```json
{
  "code": 400,
  "message": "请求参数错误",
  "data": null
}
```

### 401 Unauthorized
```json
{
  "code": 401,
  "message": "无效的认证凭证",
  "data": null
}
```

### 403 Forbidden
```json
{
  "code": 403,
  "message": "无权访问此资源",
  "data": null
}
```

### 404 Not Found
```json
{
  "code": 404,
  "message": "资源不存在",
  "data": null
}
```

### 422 Unprocessable Entity
```json
{
  "code": 422,
  "message": "请求参数验证失败",
  "data": {
    "errors": [
      {
        "loc": ["body", "field_name"],
        "msg": "field required",
        "type": "value_error.missing"
      }
    ]
  }
}
```

### 500 Internal Server Error
```json
{
  "code": 500,
  "message": "内部服务器错误",
  "data": null,
  "trace_id": "req_abc123"
}
```

---

## 测试建议

### 1. 认证流程测试
1. 先测试 `/api/auth/login` 获取登录 URL
2. 完成 OAuth 后测试 `/api/auth/callback`
3. 使用返回的 token 测试其他需要认证的接口
4. 测试 token 过期后的刷新流程

### 2. 功能模块测试
1. **知识库**: 上传 → 查看列表 → 搜索 → 删除
2. **聊天**: 发送问题 → 查看历史 → 查看详情 → 删除
3. **邮箱**: 连接 → 查看邮件 → 搜索 → 提取事件

### 3. 边界条件测试
- 空参数
- 无效的 ID
- 超大文件上传
- 过长的查询文本
- 过期的 token

### 4. 性能测试
- 并发请求
- 大量数据查询
- 文件上传速度

---

## Postman Collection

您可以将以上测试用例导入 Postman 进行批量测试。建议创建环境变量：

```json
{
  "base_url": "https://dphmbkrfwkpz.sealoshzh.site",
  "access_token": "YOUR_ACCESS_TOKEN",
  "refresh_token": "YOUR_REFRESH_TOKEN"
}
```

---

**文档版本**: 1.0.0  
**最后更新**: 2024-01-15  
**根地址**: https://dphmbkrfwkpz.sealoshzh.site

