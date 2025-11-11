"""
知识库管理 API 路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from app.api.deps import get_current_user
from app.models.user import User
from app.services.knowledge_service import knowledge_service
from app.schemas.knowledge import (
    DocumentUploadResponse,
    DocumentListResponse,
    DocumentDetailResponse,
    SearchRequest,
    SearchResult
)
from app.utils.response import APIResponse
from app.core.logging import log


router = APIRouter(prefix="/knowledge", tags=["知识库"])


@router.post("/upload", response_model=dict)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    上传文档
    
    Args:
        file: 上传的文件
        current_user: 当前用户
        
    Returns:
        上传结果
    """
    try:
        result = await knowledge_service.upload_document(current_user, file)
        return APIResponse.success(
            data=result.dict(),
            message="文档上传成功"
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"文档上传失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="文档上传失败"
        )


@router.get("/documents", response_model=dict)
async def get_documents(current_user: User = Depends(get_current_user)):
    """
    获取文档列表
    
    Args:
        current_user: 当前用户
        
    Returns:
        文档列表
    """
    try:
        documents = await knowledge_service.get_documents(current_user)
        
        result = [
            DocumentListResponse(
                id=str(doc.id),
                filename=doc.filename,
                file_type=doc.file_type,
                file_size=doc.file_size,
                title=doc.title,
                category=doc.category,
                status=doc.status,
                chunk_count=doc.chunk_count,
                created_at=doc.created_at
            ).dict()
            for doc in documents
        ]
        
        return APIResponse.success(data=result)
    
    except Exception as e:
        log.error(f"获取文档列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取文档列表失败"
        )


@router.get("/documents/{document_id}", response_model=dict)
async def get_document_detail(
    document_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    获取文档详情
    
    Args:
        document_id: 文档 ID
        current_user: 当前用户
        
    Returns:
        文档详情
    """
    try:
        document = await knowledge_service.get_document_detail(document_id)
        
        result = DocumentDetailResponse(
            id=str(document.id),
            filename=document.filename,
            file_type=document.file_type,
            file_size=document.file_size,
            title=document.title,
            description=document.description,
            category=document.category,
            status=document.status,
            chunk_count=document.chunk_count,
            error_message=document.error_message,
            created_at=document.created_at,
            updated_at=document.updated_at,
            processed_at=document.processed_at
        )
        
        return APIResponse.success(data=result.dict())
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"获取文档详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取文档详情失败"
        )


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    删除文档
    
    Args:
        document_id: 文档 ID
        current_user: 当前用户
        
    Returns:
        删除成功消息
    """
    try:
        await knowledge_service.delete_document(document_id)
        return APIResponse.success(message="文档删除成功")
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"删除文档失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除文档失败"
        )


@router.post("/documents/{document_id}/process")
async def reprocess_document(
    document_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    重新处理文档
    
    Args:
        document_id: 文档 ID
        current_user: 当前用户
        
    Returns:
        处理状态
    """
    try:
        await knowledge_service.reprocess_document(document_id)
        return APIResponse.success(
            data={"status": "processing"},
            message="文档正在重新处理"
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"重新处理文档失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="重新处理文档失败"
        )


@router.get("/search", response_model=dict)
async def search_documents(
    query: str,
    top_k: int = 5,
    category: str = None,
    current_user: User = Depends(get_current_user)
):
    """
    语义搜索文档
    
    Args:
        query: 搜索查询
        top_k: 返回结果数量
        category: 分类过滤
        current_user: 当前用户
        
    Returns:
        搜索结果
    """
    try:
        results = await knowledge_service.search_documents(
            query=query,
            top_k=top_k,
            category=category
        )
        
        result_data = [r.dict() for r in results]
        
        return APIResponse.success(data=result_data)
    
    except Exception as e:
        log.error(f"搜索文档失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索文档失败"
        )

