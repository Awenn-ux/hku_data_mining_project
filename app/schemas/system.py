"""
系统相关的 Schema
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    timestamp: datetime
    database: str
    vector_store: str


class SystemStats(BaseModel):
    """系统统计信息"""
    total_users: int
    total_conversations: int
    total_documents: int
    total_emails: int
    vector_count: int
    uptime: str


class ConfigUpdate(BaseModel):
    """配置更新"""
    key: str
    value: Any


class VersionResponse(BaseModel):
    """版本信息响应"""
    version: str
    app_name: str

