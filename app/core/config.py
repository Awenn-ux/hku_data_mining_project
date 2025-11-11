"""
应用配置管理模块
"""
import secrets
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用配置类"""
    
    # 基础配置
    APP_NAME: str = "HKU Smart Assistant"
    API_PREFIX: str = "/api"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # MongoDB 配置
    MONGODB_URI: str = "mongodb://root:hwmcd79s@test-db-mongodb.ns-yv64jau0.svc:27017"
    MONGODB_DB: str = "hku_assistant"
    
    # JWT 配置
    JWT_SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24小时
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天
    
    # OpenAI API
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    
    # DeepSeek API (可选)
    DEEPSEEK_API_KEY: Optional[str] = None
    
    # Microsoft Graph API
    GRAPH_CLIENT_ID: Optional[str] = None
    GRAPH_CLIENT_SECRET: Optional[str] = None
    GRAPH_TENANT_ID: Optional[str] = None
    GRAPH_REDIRECT_URI: str = "http://localhost:8000/api/auth/callback"
    GRAPH_SCOPES: list = [
        "User.Read",
        "Mail.Read",
        "Calendars.Read"
    ]
    
    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./storage/chroma"
    CHROMA_COLLECTION_NAME: str = "hku_knowledge_base"
    
    # 文档处理
    UPLOAD_DIR: str = "./storage/uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: list = [".pdf", ".docx", ".txt"]
    
    # RAG 配置
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_DOCUMENTS: int = 5
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()

