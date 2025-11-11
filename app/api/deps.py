"""
API 依赖注入
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.logging import log
from app.models.user import User
from app.services.auth_service import auth_service


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """
    获取当前登录用户
    
    Args:
        credentials: HTTP 认证凭证
        
    Returns:
        用户对象
        
    Raises:
        HTTPException: 认证失败
    """
    token = credentials.credentials
    
    user = await auth_service.get_current_user(token)
    
    if not user:
        log.warning("认证失败: 无效的 token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[User]:
    """
    获取当前用户（可选）
    
    Args:
        credentials: HTTP 认证凭证
        
    Returns:
        用户对象或 None
    """
    if not credentials:
        return None
    
    token = credentials.credentials
    user = await auth_service.get_current_user(token)
    
    return user

