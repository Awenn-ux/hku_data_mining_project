"""
认证服务
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import msal
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.core.logging import log
from app.models.user import User
from app.schemas.auth import TokenResponse, UserResponse, LoginResponse


class AuthService:
    """认证服务"""
    
    def __init__(self):
        """初始化 MSAL 应用"""
        self.msal_app = None
        # 延迟初始化，只在有有效配置时才创建
        if (settings.GRAPH_CLIENT_ID and 
            settings.GRAPH_CLIENT_SECRET and 
            settings.GRAPH_TENANT_ID and 
            settings.GRAPH_TENANT_ID != "your-tenant-id"):
            try:
                self.msal_app = msal.ConfidentialClientApplication(
                    settings.GRAPH_CLIENT_ID,
                    authority=f"https://login.microsoftonline.com/{settings.GRAPH_TENANT_ID}",
                    client_credential=settings.GRAPH_CLIENT_SECRET,
                )
            except Exception as e:
                log.warning(f"MSAL 初始化失败: {e}")
                self.msal_app = None
        else:
            log.warning("Microsoft Graph API 未配置或配置无效")
    
    def get_authorization_url(self) -> str:
        """
        获取 OAuth 授权 URL
        
        Returns:
            授权 URL
        """
        if not self.msal_app:
            raise ValueError("Microsoft Graph API 未配置")
        
        auth_url = self.msal_app.get_authorization_request_url(
            scopes=settings.GRAPH_SCOPES,
            redirect_uri=settings.GRAPH_REDIRECT_URI
        )
        
        return auth_url
    
    async def handle_oauth_callback(self, code: str) -> LoginResponse:
        """
        处理 OAuth 回调
        
        Args:
            code: 授权码
            
        Returns:
            登录响应
        """
        if not self.msal_app:
            raise ValueError("Microsoft Graph API 未配置")
        
        try:
            # 交换 token
            result = self.msal_app.acquire_token_by_authorization_code(
                code,
                scopes=settings.GRAPH_SCOPES,
                redirect_uri=settings.GRAPH_REDIRECT_URI
            )
            
            if "error" in result:
                raise ValueError(f"Token 获取失败: {result.get('error_description')}")
            
            # 获取用户信息
            access_token = result.get("access_token")
            id_token_claims = result.get("id_token_claims", {})
            
            email = id_token_claims.get("preferred_username") or id_token_claims.get("email")
            name = id_token_claims.get("name", "")
            microsoft_id = id_token_claims.get("oid")
            
            # 查找或创建用户
            user = await User.find_one(User.email == email)
            
            if not user:
                user = User(
                    email=email,
                    name=name,
                    microsoft_id=microsoft_id,
                    access_token=access_token,
                    refresh_token=result.get("refresh_token"),
                    token_expires_at=datetime.utcnow() + timedelta(seconds=result.get("expires_in", 3600))
                )
                await user.insert()
                log.info(f"新用户注册: {email}")
            else:
                # 更新用户 token
                user.access_token = access_token
                user.refresh_token = result.get("refresh_token")
                user.token_expires_at = datetime.utcnow() + timedelta(seconds=result.get("expires_in", 3600))
                user.last_login = datetime.utcnow()
                await user.save()
                log.info(f"用户登录: {email}")
            
            # 生成 JWT tokens
            token_data = {"sub": str(user.id), "email": user.email}
            jwt_access_token = create_access_token(token_data)
            jwt_refresh_token = create_refresh_token(token_data)
            
            return LoginResponse(
                user=UserResponse(
                    id=str(user.id),
                    email=user.email,
                    name=user.name,
                    avatar_url=user.avatar_url,
                    email_connected=user.email_connected
                ),
                tokens=TokenResponse(
                    access_token=jwt_access_token,
                    refresh_token=jwt_refresh_token,
                    expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
                )
            )
        
        except Exception as e:
            log.error(f"OAuth 回调处理失败: {e}")
            raise
    
    async def get_current_user(self, token: str) -> Optional[User]:
        """
        根据 JWT token 获取当前用户
        
        Args:
            token: JWT token
            
        Returns:
            用户对象
        """
        payload = verify_token(token, "access")
        if not payload:
            return None
        
        user_id = payload.get("sub")
        user = await User.get(user_id)
        
        return user
    
    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """
        刷新访问令牌
        
        Args:
            refresh_token: 刷新令牌
            
        Returns:
            新的 token
        """
        payload = verify_token(refresh_token, "refresh")
        if not payload:
            raise ValueError("无效的刷新令牌")
        
        user_id = payload.get("sub")
        user = await User.get(user_id)
        
        if not user:
            raise ValueError("用户不存在")
        
        # 生成新的 access token
        token_data = {"sub": str(user.id), "email": user.email}
        new_access_token = create_access_token(token_data)
        
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=refresh_token,  # 保持原刷新令牌
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
    
    async def dev_login(self) -> LoginResponse:
        """
        开发者登录（跳过 OAuth，用于开发测试）
        
        Returns:
            登录响应
        """
        # 使用固定的开发用户邮箱
        dev_email = "dev@hku.hk"
        dev_name = "开发测试用户"
        
        # 查找或创建开发用户
        user = await User.find_one(User.email == dev_email)
        
        if not user:
            user = User(
                email=dev_email,
                name=dev_name,
                email_connected=False,
            )
            await user.insert()
            log.info(f"创建开发用户: {dev_email}")
        else:
            user.last_login = datetime.utcnow()
            await user.save()
            log.info(f"开发用户登录: {dev_email}")
        
        # 生成 JWT tokens
        token_data = {"sub": str(user.id), "email": user.email}
        jwt_access_token = create_access_token(token_data)
        jwt_refresh_token = create_refresh_token(token_data)
        
        return LoginResponse(
            user=UserResponse(
                id=str(user.id),
                email=user.email,
                name=user.name,
                avatar_url=user.avatar_url,
                email_connected=user.email_connected
            ),
            tokens=TokenResponse(
                access_token=jwt_access_token,
                refresh_token=jwt_refresh_token,
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        )


# 全局认证服务实例
auth_service = AuthService()

