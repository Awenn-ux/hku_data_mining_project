"""
系统管理 API 路由
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.email import Email
from app.db.mongodb import db_manager
from app.db.vector_store import vector_store
from app.core.config import settings
from app.schemas.system import (
    HealthResponse,
    SystemStats,
    ConfigUpdate,
    VersionResponse
)
from app.utils.response import APIResponse
from app.core.logging import log


router = APIRouter(prefix="/system", tags=["系统"])


@router.get("/health", response_model=dict)
async def health_check():
    """
    系统健康检查
    
    Returns:
        健康状态
    """
    try:
        # 检查数据库连接
        db = db_manager.get_database()
        await db.command("ping")
        db_status = "healthy"
    except:
        db_status = "unhealthy"
    
    try:
        # 检查向量数据库
        vector_store.get_collection_count()
        vector_status = "healthy"
    except:
        vector_status = "unhealthy"
    
    overall_status = "healthy" if db_status == "healthy" and vector_status == "healthy" else "degraded"
    
    result = HealthResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        database=db_status,
        vector_store=vector_status
    )
    
    return APIResponse.success(data=result.dict())


@router.get("/stats", response_model=dict)
async def get_system_stats(current_user: User = Depends(get_current_user)):
    """
    获取系统统计信息
    
    Args:
        current_user: 当前用户（需要管理员权限，此处简化）
        
    Returns:
        系统统计
    """
    try:
        total_users = await User.count()
        total_conversations = await Conversation.count()
        total_documents = await Document.count()
        total_emails = await Email.count()
        
        try:
            vector_count = vector_store.get_collection_count()
        except:
            vector_count = 0
        
        stats = SystemStats(
            total_users=total_users,
            total_conversations=total_conversations,
            total_documents=total_documents,
            total_emails=total_emails,
            vector_count=vector_count,
            uptime="运行中"  # 可以实现真实的运行时间统计
        )
        
        return APIResponse.success(data=stats.dict())
    
    except Exception as e:
        log.error(f"获取系统统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取系统统计失败"
        )


@router.put("/config")
async def update_config(
    config: ConfigUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    更新系统配置
    
    Args:
        config: 配置更新
        current_user: 当前用户（需要管理员权限）
        
    Returns:
        更新后的配置
    """
    # TODO: 实现配置更新功能
    # 需要添加权限检查
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="配置更新功能待实现"
    )


@router.get("/version", response_model=dict)
async def get_version():
    """
    获取版本信息
    
    Returns:
        版本信息
    """
    result = VersionResponse(
        version=settings.VERSION,
        app_name=settings.APP_NAME
    )
    
    return APIResponse.success(data=result.dict())

