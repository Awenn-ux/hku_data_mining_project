"""
邮件数据模型
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field


class Email(Document):
    """邮件模型"""
    
    user_id: str  # 用户 ID
    message_id: str  # Microsoft Graph 消息 ID
    
    # 邮件基本信息
    subject: str
    sender: str
    sender_email: str
    body_preview: str  # 邮件摘要
    body_content: Optional[str] = None  # 完整内容（脱敏后）
    
    # 分类标签
    categories: List[str] = Field(default_factory=list)
    is_academic: bool = False  # 是否学术相关
    importance: str = "normal"  # normal, high, low
    
    # 时间信息
    received_at: datetime
    
    # 附件信息
    has_attachments: bool = False
    attachment_count: int = 0
    
    # 事件提取
    has_event: bool = False
    event_info: Optional[dict] = None  # 提取的事件信息
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    synced_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "emails"
        indexes = [
            "user_id",
            "message_id",
            "received_at",
            "is_academic",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "message_id": "msg_abc123",
                "subject": "课程注册通知",
                "sender": "教务处",
                "sender_email": "registry@hku.hk",
                "body_preview": "2024年第二学期课程注册将于...",
                "categories": ["academic", "important"],
                "is_academic": True,
                "received_at": "2024-01-01T10:00:00"
            }
        }

