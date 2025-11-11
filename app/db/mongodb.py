"""
MongoDB 数据库连接管理
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from beanie import init_beanie
from app.core.config import settings
from app.core.logging import log


class MongoDBManager:
    """MongoDB 连接管理器"""
    
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None
    
    async def connect_to_database(self):
        """连接到 MongoDB"""
        try:
            log.info("正在连接到 MongoDB...")
            
            self.client = AsyncIOMotorClient(
                settings.MONGODB_URI,
                uuidRepresentation="standard",
                minPoolSize=10,
                maxPoolSize=100,
            )
            
            # 测试连接
            await self.client.admin.command('ping')
            
            self.db = self.client[settings.MONGODB_DB]
            
            # 初始化 Beanie ODM
            from app.models.user import User
            from app.models.conversation import Conversation
            from app.models.document import Document
            from app.models.email import Email
            
            await init_beanie(
                database=self.db,
                document_models=[User, Conversation, Document, Email]
            )
            
            log.info(f"成功连接到 MongoDB: {settings.MONGODB_DB}")
            
        except Exception as e:
            log.error(f"MongoDB 连接失败: {e}")
            raise
    
    async def close_database_connection(self):
        """关闭数据库连接"""
        if self.client:
            log.info("正在关闭 MongoDB 连接...")
            self.client.close()
            log.info("MongoDB 连接已关闭")
    
    def get_database(self) -> AsyncIOMotorDatabase:
        """获取数据库实例"""
        if self.db is None:
            raise RuntimeError("数据库未初始化，请先调用 connect_to_database()")
        return self.db


# 全局数据库管理器实例
db_manager = MongoDBManager()


async def get_database() -> AsyncIOMotorDatabase:
    """依赖注入：获取数据库实例"""
    return db_manager.get_database()

