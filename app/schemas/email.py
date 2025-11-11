"""
邮件相关的 Schema
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class EmailMessageResponse(BaseModel):
    """邮件消息响应"""
    id: str
    message_id: str
    subject: str
    sender: str
    sender_email: str
    body_preview: str
    categories: List[str]
    is_academic: bool
    importance: str
    received_at: datetime
    has_attachments: bool
    
    class Config:
        from_attributes = True


class EmailDetailResponse(BaseModel):
    """邮件详情响应"""
    id: str
    message_id: str
    subject: str
    sender: str
    sender_email: str
    body_preview: str
    body_content: Optional[str]
    categories: List[str]
    is_academic: bool
    importance: str
    received_at: datetime
    has_attachments: bool
    attachment_count: int
    has_event: bool
    event_info: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


class EmailAnalysisRequest(BaseModel):
    """邮件分析请求"""
    email_ids: List[str] = Field(..., min_items=1)


class EmailAnalysisResponse(BaseModel):
    """邮件分析响应"""
    summary: str
    key_points: List[str]
    action_items: List[str]
    categories: List[str]


class CalendarEvent(BaseModel):
    """日历事件"""
    title: str
    start_time: datetime
    end_time: datetime
    location: Optional[str]
    description: Optional[str]
    source: str  # "email" 或 "calendar"

