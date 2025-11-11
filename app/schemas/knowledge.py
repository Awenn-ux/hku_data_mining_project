"""
知识库相关的 Schema
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    document_id: str
    filename: str
    status: str
    message: str


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    id: str
    filename: str
    file_type: str
    file_size: int
    title: Optional[str]
    category: Optional[str]
    status: str
    chunk_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class DocumentDetailResponse(BaseModel):
    """文档详情响应"""
    id: str
    filename: str
    file_type: str
    file_size: int
    title: Optional[str]
    description: Optional[str]
    category: Optional[str]
    status: str
    chunk_count: int
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    """搜索请求"""
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)
    category: Optional[str] = None


class SearchResult(BaseModel):
    """搜索结果"""
    content: str
    metadata: dict
    relevance_score: float

