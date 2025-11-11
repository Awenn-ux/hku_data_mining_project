"""
用户数据模型
"""
from datetime import datetime
from typing import Optional
from beanie import Document
from pydantic import Field, EmailStr


class User(Document):
    """用户模型"""
    
    email: EmailStr
    name: str
    microsoft_id: Optional[str] = None  # Microsoft 账号 ID
    avatar_url: Optional[str] = None
    
    # Token 信息
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_expires_at: Optional[datetime] = None
    
    # 邮箱集成状态
    email_connected: bool = False
    email_last_sync: Optional[datetime] = None
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
    class Settings:
        name = "users"
        indexes = [
            "email",
            "microsoft_id",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "student@connect.hku.hk",
                "name": "张三",
                "microsoft_id": "abc123",
            }
        }

