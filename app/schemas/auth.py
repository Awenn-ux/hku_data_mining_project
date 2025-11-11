"""
认证相关的 Schema
"""
from typing import Optional
from pydantic import BaseModel, EmailStr


class TokenResponse(BaseModel):
    """Token 响应"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """用户响应"""
    id: str
    email: EmailStr
    name: str
    avatar_url: Optional[str] = None
    email_connected: bool = False
    
    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """登录响应"""
    user: UserResponse
    tokens: TokenResponse


class OAuthCallbackRequest(BaseModel):
    """OAuth 回调请求"""
    code: str


class RefreshTokenRequest(BaseModel):
    """刷新 token 请求"""
    refresh_token: str

