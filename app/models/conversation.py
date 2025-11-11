"""
对话数据模型
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from beanie import Document
from pydantic import Field


class Message(Dict[str, Any]):
    """消息模型"""
    role: str  # "user" 或 "assistant"
    content: str
    timestamp: datetime
    sources: Optional[List[Dict[str, Any]]] = None


class Conversation(Document):
    """对话模型"""
    
    user_id: str  # 用户 ID
    title: str = "新对话"  # 对话标题
    
    # 消息历史
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    
    # 统计信息
    message_count: int = 0
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "conversations"
        indexes = [
            "user_id",
            "created_at",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "title": "关于课程注册的问题",
                "messages": [
                    {
                        "role": "user",
                        "content": "如何注册下学期的课程？",
                        "timestamp": "2024-01-01T10:00:00"
                    },
                    {
                        "role": "assistant",
                        "content": "您可以通过学校的选课系统注册课程...",
                        "timestamp": "2024-01-01T10:00:05",
                        "sources": []
                    }
                ]
            }
        }

