"""
知识库管理服务
"""
import os
import uuid
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from fastapi import UploadFile
from app.core.config import settings
from app.core.logging import log
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.db.vector_store import vector_store
from app.utils.document_processor import DocumentProcessor
from app.schemas.knowledge import DocumentUploadResponse, SearchResult


class KnowledgeService:
    """知识库服务"""
    
    def __init__(self):
        """初始化上传目录"""
        Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    
    async def upload_document(
        self,
        user: User,
        file: UploadFile
    ) -> DocumentUploadResponse:
        """
        上传文档
        
        Args:
            user: 用户对象
            file: 上传文件
            
        Returns:
            上传响应
        """
        try:
            # 验证文件
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in settings.ALLOWED_EXTENSIONS:
                raise ValueError(f"不支持的文件类型: {file_ext}")
            
            # 读取文件大小
            content = await file.read()
            file_size = len(content)
            
            if file_size > settings.MAX_UPLOAD_SIZE:
                raise ValueError(f"文件大小超过限制: {file_size} bytes")
            
            # 生成唯一文件名
            file_id = str(uuid.uuid4())
            file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{file_ext}")
            
            # 保存文件
            with open(file_path, "wb") as f:
                f.write(content)
            
            # 创建文档记录
            document = Document(
                filename=file.filename,
                file_path=file_path,
                file_size=file_size,
                file_type=file_ext[1:],  # 移除点号
                uploaded_by=str(user.id),
                status=DocumentStatus.PENDING
            )
            await document.insert()
            
            log.info(f"文档上传成功: {file.filename} (ID: {document.id})")
            
            # 异步处理文档（这里同步调用，生产环境应使用任务队列）
            await self._process_document(document)
            
            return DocumentUploadResponse(
                document_id=str(document.id),
                filename=file.filename,
                status=document.status,
                message="文档上传成功，正在处理中"
            )
        
        except Exception as e:
            log.error(f"文档上传失败: {e}")
            raise
    
    async def _process_document(self, document: Document):
        """
        处理文档：提取文本、分块、向量化
        
        Args:
            document: 文档对象
        """
        try:
            # 更新状态
            document.status = DocumentStatus.PROCESSING
            await document.save()
            
            # 提取文本并分块
            processor = DocumentProcessor()
            full_text, chunks = processor.process_document(
                document.file_path,
                document.file_type
            )
            
            # 生成向量 ID
            vector_ids = [f"{document.id}_{i}" for i in range(len(chunks))]
            
            # 准备元数据
            metadatas = [
                {
                    "document_id": str(document.id),
                    "filename": document.filename,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "file_type": document.file_type
                }
                for i in range(len(chunks))
            ]
            
            # 添加到向量数据库
            await vector_store.add_documents(
                documents=chunks,
                metadatas=metadatas,
                ids=vector_ids
            )
            
            # 更新文档状态
            document.status = DocumentStatus.COMPLETED
            document.chunk_count = len(chunks)
            document.vector_ids = vector_ids
            document.processed_at = datetime.utcnow()
            await document.save()
            
            log.info(f"文档处理完成: {document.filename} ({len(chunks)} chunks)")
        
        except Exception as e:
            log.error(f"文档处理失败: {e}")
            document.status = DocumentStatus.FAILED
            document.error_message = str(e)
            await document.save()
    
    async def get_documents(self, user: User) -> List[Document]:
        """
        获取文档列表
        
        Args:
            user: 用户对象
            
        Returns:
            文档列表
        """
        documents = await Document.find().sort("-created_at").to_list()
        return documents
    
    async def get_document_detail(self, document_id: str) -> Document:
        """
        获取文档详情
        
        Args:
            document_id: 文档 ID
            
        Returns:
            文档对象
        """
        document = await Document.get(document_id)
        if not document:
            raise ValueError("文档不存在")
        return document
    
    async def delete_document(self, document_id: str):
        """
        删除文档
        
        Args:
            document_id: 文档 ID
        """
        document = await Document.get(document_id)
        if not document:
            raise ValueError("文档不存在")
        
        try:
            # 从向量数据库删除
            if document.vector_ids:
                await vector_store.delete_documents(document.vector_ids)
            
            # 删除文件
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
            
            # 删除数据库记录
            await document.delete()
            
            log.info(f"文档删除成功: {document.filename}")
        
        except Exception as e:
            log.error(f"文档删除失败: {e}")
            raise
    
    async def reprocess_document(self, document_id: str):
        """
        重新处理文档
        
        Args:
            document_id: 文档 ID
        """
        document = await Document.get(document_id)
        if not document:
            raise ValueError("文档不存在")
        
        # 删除旧的向量
        if document.vector_ids:
            await vector_store.delete_documents(document.vector_ids)
        
        # 重新处理
        await self._process_document(document)
    
    async def search_documents(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None
    ) -> List[SearchResult]:
        """
        语义搜索文档
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            category: 文档分类过滤
            
        Returns:
            搜索结果
        """
        filter_dict = {"category": category} if category else None
        
        results = await vector_store.search(
            query=query,
            top_k=top_k,
            filter_dict=filter_dict
        )
        
        search_results = []
        for i, doc in enumerate(results["documents"]):
            search_results.append(SearchResult(
                content=doc,
                metadata=results["metadatas"][i] if i < len(results["metadatas"]) else {},
                relevance_score=1 - results["distances"][i] if i < len(results["distances"]) else 0
            ))
        
        return search_results


# 全局知识库服务实例
knowledge_service = KnowledgeService()

