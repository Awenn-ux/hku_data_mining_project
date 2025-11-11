"""
聊天相关的 Schema
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class ChatQueryRequest(BaseModel):
    """聊天查询请求"""
    question: str = Field(..., min_length=1, max_length=1000)
    conversation_id: Optional[str] = None


class SourceInfo(BaseModel):
    """来源信息"""
    type: str  # "knowledge_base" 或 "email"
    title: str
    content: str
    relevance_score: float
    metadata: Optional[Dict[str, Any]] = None


class ChatQueryResponse(BaseModel):
    """聊天查询响应"""
    answer: str
    sources: List[SourceInfo]
    conversation_id: str


class MessageResponse(BaseModel):
    """消息响应"""
    role: str
    content: str
    timestamp: datetime
    sources: Optional[List[SourceInfo]] = None


class ConversationListResponse(BaseModel):
    """对话列表响应"""
    id: str
    title: str
    message_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ConversationDetailResponse(BaseModel):
    """对话详情响应"""
    id: str
    title: str
    messages: List[MessageResponse]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

