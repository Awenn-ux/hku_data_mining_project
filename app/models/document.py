"""
文档数据模型
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from beanie import Document
from pydantic import Field


class DocumentStatus(str, Enum):
    """文档处理状态"""
    PENDING = "pending"  # 等待处理
    PROCESSING = "processing"  # 处理中
    COMPLETED = "completed"  # 处理完成
    FAILED = "failed"  # 处理失败


class Document(Document):
    """文档模型"""
    
    filename: str  # 原始文件名
    file_path: str  # 文件存储路径
    file_size: int  # 文件大小（字节）
    file_type: str  # 文件类型 (pdf, docx, txt)
    
    # 文档信息
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None  # 文档分类
    
    # 处理状态
    status: DocumentStatus = DocumentStatus.PENDING
    error_message: Optional[str] = None
    
    # 向量化信息
    chunk_count: int = 0  # 分块数量
    vector_ids: List[str] = Field(default_factory=list)  # 向量数据库中的 ID 列表
    
    # 上传者信息
    uploaded_by: str  # 用户 ID
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    
    class Settings:
        name = "documents"
        indexes = [
            "uploaded_by",
            "status",
            "category",
            "created_at",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "filename": "课程手册.pdf",
                "file_path": "/uploads/abc123.pdf",
                "file_size": 1024000,
                "file_type": "pdf",
                "title": "2024年课程手册",
                "category": "academic",
                "status": "completed",
                "chunk_count": 50,
                "uploaded_by": "user123"
            }
        }

