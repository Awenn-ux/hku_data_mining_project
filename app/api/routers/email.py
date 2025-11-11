"""
邮件集成 API 路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.deps import get_current_user
from app.models.user import User
from app.models.email import Email
from app.services.email_service import email_service
from app.schemas.email import (
    EmailMessageResponse,
    EmailDetailResponse,
    EmailAnalysisRequest,
    EmailAnalysisResponse,
    CalendarEvent
)
from app.utils.response import APIResponse
from app.core.logging import log


router = APIRouter(prefix="/email", tags=["邮件"])


@router.get("/connect")
async def connect_email(current_user: User = Depends(get_current_user)):
    """
    连接邮箱账户
    
    Args:
        current_user: 当前用户
        
    Returns:
        连接状态
    """
    if not current_user.access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先完成 OAuth 登录"
        )
    
    try:
        # 同步邮件
        await email_service.sync_user_emails(current_user, limit=20)
        
        # 更新连接状态
        current_user.email_connected = True
        await current_user.save()
        
        return APIResponse.success(
            data={"status": "connected"},
            message="邮箱连接成功"
        )
    
    except Exception as e:
        log.error(f"邮箱连接失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"邮箱连接失败: {str(e)}"
        )


@router.get("/messages", response_model=dict)
async def get_messages(
    limit: int = Query(default=50, ge=1, le=100),
    category: str = None,
    current_user: User = Depends(get_current_user)
):
    """
    获取邮件列表
    
    Args:
        limit: 返回数量
        category: 分类过滤
        current_user: 当前用户
        
    Returns:
        邮件列表
    """
    try:
        query = Email.find(Email.user_id == str(current_user.id))
        
        if category:
            query = query.find(Email.categories == category)
        
        emails = await query.sort("-received_at").limit(limit).to_list()
        
        result = [
            EmailMessageResponse(
                id=str(email.id),
                message_id=email.message_id,
                subject=email.subject,
                sender=email.sender,
                sender_email=email.sender_email,
                body_preview=email.body_preview,
                categories=email.categories,
                is_academic=email.is_academic,
                importance=email.importance,
                received_at=email.received_at,
                has_attachments=email.has_attachments
            ).dict()
            for email in emails
        ]
        
        return APIResponse.success(data=result)
    
    except Exception as e:
        log.error(f"获取邮件列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取邮件列表失败"
        )


@router.get("/messages/{message_id}", response_model=dict)
async def get_message_detail(
    message_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    获取邮件详情
    
    Args:
        message_id: 邮件 ID
        current_user: 当前用户
        
    Returns:
        邮件详情
    """
    try:
        email = await email_service.get_email_detail(current_user, message_id)
        
        result = EmailDetailResponse(
            id=str(email.id),
            message_id=email.message_id,
            subject=email.subject,
            sender=email.sender,
            sender_email=email.sender_email,
            body_preview=email.body_preview,
            body_content=email.body_content,
            categories=email.categories,
            is_academic=email.is_academic,
            importance=email.importance,
            received_at=email.received_at,
            has_attachments=email.has_attachments,
            attachment_count=email.attachment_count,
            has_event=email.has_event,
            event_info=email.event_info
        )
        
        return APIResponse.success(data=result.dict())
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"获取邮件详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取邮件详情失败"
        )


@router.post("/analyze", response_model=dict)
async def analyze_emails(
    request: EmailAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """
    分析邮件内容
    
    Args:
        request: 分析请求
        current_user: 当前用户
        
    Returns:
        分析结果
    """
    # TODO: 实现邮件分析功能
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="邮件分析功能待实现"
    )


@router.get("/events", response_model=dict)
async def get_calendar_events(current_user: User = Depends(get_current_user)):
    """
    提取日程事件
    
    Args:
        current_user: 当前用户
        
    Returns:
        日历事件列表
    """
    try:
        events = await email_service.extract_calendar_events(current_user)
        
        result = [event.dict() for event in events]
        
        return APIResponse.success(data=result)
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        log.error(f"提取日历事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="提取日历事件失败"
        )


@router.get("/search", response_model=dict)
async def search_emails(
    query: str = Query(..., min_length=1),
    current_user: User = Depends(get_current_user)
):
    """
    搜索邮件内容
    
    Args:
        query: 搜索查询
        current_user: 当前用户
        
    Returns:
        搜索结果
    """
    try:
        # 简单的关键词搜索
        emails = await Email.find(
            Email.user_id == str(current_user.id)
        ).to_list()
        
        # 过滤匹配的邮件
        query_lower = query.lower()
        matched_emails = [
            email for email in emails
            if query_lower in email.subject.lower() or query_lower in email.body_preview.lower()
        ]
        
        result = [
            EmailMessageResponse(
                id=str(email.id),
                message_id=email.message_id,
                subject=email.subject,
                sender=email.sender,
                sender_email=email.sender_email,
                body_preview=email.body_preview,
                categories=email.categories,
                is_academic=email.is_academic,
                importance=email.importance,
                received_at=email.received_at,
                has_attachments=email.has_attachments
            ).dict()
            for email in matched_emails[:20]  # 限制返回 20 条
        ]
        
        return APIResponse.success(data=result)
    
    except Exception as e:
        log.error(f"搜索邮件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索邮件失败"
        )

