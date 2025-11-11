"""
认证 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_current_user
from app.models.user import User
from app.services.auth_service import auth_service
from app.schemas.auth import (
    LoginResponse,
    OAuthCallbackRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserResponse
)
from app.utils.response import APIResponse
from app.core.logging import log


router = APIRouter(prefix="/auth", tags=["认证"])


@router.get("/login")
async def login():
    """
    获取 OAuth 登录 URL
    
    Returns:
        包含授权 URL 的响应
    """
    try:
        auth_url = auth_service.get_authorization_url()
        return APIResponse.success(
            data={"auth_url": auth_url},
            message="请访问此 URL 完成登录"
        )
    except Exception as e:
        log.error(f"获取登录 URL 失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取登录 URL 失败"
        )


@router.post("/callback", response_model=dict)
async def oauth_callback(request: OAuthCallbackRequest):
    """
    处理 OAuth 回调
    
    Args:
        request: 包含授权码的请求
        
    Returns:
        用户信息和 token
    """
    try:
        result = await auth_service.handle_oauth_callback(request.code)
        return APIResponse.success(
            data={
                "user": result.user.dict(),
                "tokens": result.tokens.dict()
            },
            message="登录成功"
        )
    except Exception as e:
        log.error(f"OAuth 回调处理失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"登录失败: {str(e)}"
        )


@router.get("/me", response_model=dict)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息
    
    Args:
        current_user: 当前登录用户
        
    Returns:
        用户信息
    """
    return APIResponse.success(
        data=UserResponse(
            id=str(current_user.id),
            email=current_user.email,
            name=current_user.name,
            avatar_url=current_user.avatar_url,
            email_connected=current_user.email_connected
        ).dict()
    )


@router.post("/refresh", response_model=dict)
async def refresh_token(request: RefreshTokenRequest):
    """
    刷新访问令牌
    
    Args:
        request: 刷新令牌请求
        
    Returns:
        新的 token
    """
    try:
        tokens = await auth_service.refresh_access_token(request.refresh_token)
        return APIResponse.success(
            data=tokens.dict(),
            message="Token 刷新成功"
        )
    except Exception as e:
        log.error(f"Token 刷新失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="刷新令牌无效或已过期"
        )


@router.post("/dev-login", response_model=dict)
async def dev_login():
    """
    开发者登录（跳过 OAuth，用于开发测试）
    
    Returns:
        用户信息和 token
    """
    try:
        result = await auth_service.dev_login()
        return APIResponse.success(
            data={
                "user": result.user.dict(),
                "tokens": result.tokens.dict()
            },
            message="开发者登录成功"
        )
    except Exception as e:
        log.error(f"开发者登录失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"开发者登录失败: {str(e)}"
        )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    用户登出
    
    Args:
        current_user: 当前登录用户
        
    Returns:
        登出成功消息
    """
    # 可以在这里添加 token 黑名单逻辑
    log.info(f"用户登出: {current_user.email}")
    
    return APIResponse.success(
        message="登出成功"
    )

