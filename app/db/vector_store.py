"""
向量数据库管理 (ChromaDB)
"""
from typing import List, Dict, Any, Optional
import chromadb
from app.core.config import settings
from app.core.logging import log


class VectorStoreManager:
    """向量数据库管理器"""
    
    def __init__(self):
        self.client: Optional[chromadb.Client] = None
        self.collection = None
    
    def initialize(self):
        """初始化 ChromaDB"""
        try:
            log.info("正在初始化 ChromaDB...")
            
            # 使用新的 PersistentClient API
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR
            )
            
            # 获取或创建集合
            self.collection = self.client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                metadata={"description": "HKU 知识库向量存储"}
            )
            
            log.info(f"ChromaDB 初始化成功，集合: {settings.CHROMA_COLLECTION_NAME}")
            
        except Exception as e:
            log.error(f"ChromaDB 初始化失败: {e}")
            raise
    
    async def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> None:
        """
        添加文档到向量数据库
        
        Args:
            documents: 文档文本列表
            metadatas: 文档元数据列表
            ids: 文档 ID 列表
        """
        try:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            log.info(f"成功添加 {len(documents)} 个文档到向量数据库")
        except Exception as e:
            log.error(f"添加文档失败: {e}")
            raise
    
    async def search(
        self,
        query: str,
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        语义搜索
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            filter_dict: 过滤条件
            
        Returns:
            搜索结果
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=filter_dict
            )
            
            return {
                "documents": results["documents"][0] if results["documents"] else [],
                "metadatas": results["metadatas"][0] if results["metadatas"] else [],
                "distances": results["distances"][0] if results["distances"] else [],
                "ids": results["ids"][0] if results["ids"] else []
            }
        except Exception as e:
            log.error(f"向量搜索失败: {e}")
            raise
    
    async def delete_documents(self, ids: List[str]) -> None:
        """删除文档"""
        try:
            self.collection.delete(ids=ids)
            log.info(f"成功删除 {len(ids)} 个文档")
        except Exception as e:
            log.error(f"删除文档失败: {e}")
            raise
    
    def get_collection_count(self) -> int:
        """获取集合中的文档数量"""
        return self.collection.count()


# 全局向量存储管理器实例
vector_store = VectorStoreManager()

