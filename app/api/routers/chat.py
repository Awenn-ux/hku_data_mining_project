"""
聊天问答 API 路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation
from app.services.rag_service import rag_service
from app.schemas.chat import (
    ChatQueryRequest,
    ChatQueryResponse,
    ConversationListResponse,
    ConversationDetailResponse,
    MessageResponse
)
from app.utils.response import APIResponse
from app.core.logging import log


router = APIRouter(prefix="/chat", tags=["聊天"])


@router.post("/query", response_model=dict)
async def chat_query(
    request: ChatQueryRequest,
    current_user: User = Depends(get_current_user)
):
    """
    发送问题并获取回答
    
    Args:
        request: 聊天查询请求
        current_user: 当前用户
        
    Returns:
        回答和来源信息
    """
    try:
        response = await rag_service.answer_question(
            user=current_user,
            question=request.question,
            conversation_id=request.conversation_id
        )
        
        return APIResponse.success(
            data=response.dict(),
            message="查询成功"
        )
    
    except Exception as e:
        log.error(f"聊天查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.get("/conversations", response_model=dict)
async def get_conversations(current_user: User = Depends(get_current_user)):
    """
    获取对话历史列表
    
    Args:
        current_user: 当前用户
        
    Returns:
        对话列表
    """
    try:
        conversations = await Conversation.find(
            Conversation.user_id == str(current_user.id)
        ).sort("-updated_at").to_list()
        
        result = [
            ConversationListResponse(
                id=str(conv.id),
                title=conv.title,
                message_count=conv.message_count,
                created_at=conv.created_at,
                updated_at=conv.updated_at
            ).dict()
            for conv in conversations
        ]
        
        return APIResponse.success(data=result)
    
    except Exception as e:
        log.error(f"获取对话列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取对话列表失败"
        )


@router.get("/conversations/{conversation_id}", response_model=dict)
async def get_conversation_detail(
    conversation_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    获取特定对话详情
    
    Args:
        conversation_id: 对话 ID
        current_user: 当前用户
        
    Returns:
        对话详情
    """
    try:
        conversation = await Conversation.get(conversation_id)
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="对话不存在"
            )
        
        if conversation.user_id != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此对话"
            )
        
        messages = [
            MessageResponse(
                role=msg["role"],
                content=msg["content"],
                timestamp=msg["timestamp"],
                sources=msg.get("sources")
            ).dict()
            for msg in conversation.messages
        ]
        
        result = ConversationDetailResponse(
            id=str(conversation.id),
            title=conversation.title,
            messages=messages,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at
        )
        
        return APIResponse.success(data=result.dict())
    
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"获取对话详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取对话详情失败"
        )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    删除对话
    
    Args:
        conversation_id: 对话 ID
        current_user: 当前用户
        
    Returns:
        删除成功消息
    """
    try:
        conversation = await Conversation.get(conversation_id)
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="对话不存在"
            )
        
        if conversation.user_id != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此对话"
            )
        
        await conversation.delete()
        
        return APIResponse.success(message="对话删除成功")
    
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"删除对话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除对话失败"
        )


@router.post("/stream")
async def chat_stream(
    request: ChatQueryRequest,
    current_user: User = Depends(get_current_user)
):
    """
    流式问答（SSE）
    
    注意：这是一个简化的实现示例
    生产环境需要实现真正的流式响应
    """
    # TODO: 实现真正的流式响应
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="流式响应功能待实现"
    )

