"""
RAG (检索增强生成) 服务
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import openai
from app.core.config import settings
from app.core.logging import log
from app.db.vector_store import vector_store
from app.models.user import User
from app.models.conversation import Conversation
from app.models.email import Email
from app.schemas.chat import SourceInfo, ChatQueryResponse


class RAGService:
    """RAG 问答服务"""
    
    def __init__(self):
        """初始化 OpenAI 客户端"""
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
        else:
            log.warning("OpenAI API Key 未配置")
    
    async def answer_question(
        self,
        user: User,
        question: str,
        conversation_id: Optional[str] = None
    ) -> ChatQueryResponse:
        """
        回答问题
        
        Args:
            user: 用户对象
            question: 问题
            conversation_id: 对话 ID
            
        Returns:
            回答响应
        """
        try:
            # 1. 查询理解
            query_info = await self._understand_query(question)
            
            # 2. 并行检索
            kb_results = await self._search_knowledge_base(question)
            email_results = await self._search_user_emails(user, question)
            
            # 3. 上下文融合
            context = self._aggregate_context(kb_results, email_results)
            
            # 4. 获取对话历史
            conversation_context = []
            if conversation_id:
                conversation = await Conversation.get(conversation_id)
                if conversation:
                    conversation_context = conversation.messages[-5:]  # 最近 5 条消息
            
            # 5. 答案生成
            answer = await self._generate_answer(question, context, conversation_context)
            
            # 6. 提取来源信息
            sources = self._extract_sources(kb_results, email_results)
            
            # 7. 保存对话
            conversation_id = await self._save_conversation(
                user, question, answer, sources, conversation_id
            )
            
            return ChatQueryResponse(
                answer=answer,
                sources=sources,
                conversation_id=conversation_id
            )
        
        except Exception as e:
            log.error(f"问答处理失败: {e}")
            raise
    
    async def _understand_query(self, question: str) -> Dict[str, Any]:
        """
        查询理解
        
        Args:
            question: 问题
            
        Returns:
            查询信息
        """
        # 简化版本：直接返回问题
        # 生产环境可以添加意图分类、实体提取等
        return {
            "original": question,
            "intent": "general",  # 可以是 academic, administrative, personal
            "language": "zh" if any('\u4e00' <= char <= '\u9fff' for char in question) else "en"
        }
    
    async def _search_knowledge_base(self, query: str) -> List[Dict[str, Any]]:
        """
        搜索知识库
        
        Args:
            query: 查询文本
            
        Returns:
            搜索结果
        """
        try:
            results = await vector_store.search(
                query=query,
                top_k=settings.TOP_K_DOCUMENTS
            )
            
            formatted_results = []
            for i, doc in enumerate(results["documents"]):
                formatted_results.append({
                    "content": doc,
                    "metadata": results["metadatas"][i] if i < len(results["metadatas"]) else {},
                    "score": 1 - results["distances"][i] if i < len(results["distances"]) else 0,
                    "source_type": "knowledge_base"
                })
            
            return formatted_results
        
        except Exception as e:
            log.error(f"知识库搜索失败: {e}")
            return []
    
    async def _search_user_emails(self, user: User, query: str) -> List[Dict[str, Any]]:
        """
        搜索用户邮件
        
        Args:
            user: 用户对象
            query: 查询文本
            
        Returns:
            搜索结果
        """
        try:
            # 简单的关键词匹配（生产环境应使用更复杂的搜索）
            emails = await Email.find(
                Email.user_id == str(user.id),
                Email.is_academic == True
            ).limit(5).to_list()
            
            results = []
            for email in emails:
                # 简单的相关性计算
                relevance = 0
                query_lower = query.lower()
                if query_lower in email.subject.lower():
                    relevance += 0.5
                if query_lower in email.body_preview.lower():
                    relevance += 0.3
                
                if relevance > 0:
                    results.append({
                        "content": f"主题: {email.subject}\n内容: {email.body_preview}",
                        "metadata": {
                            "subject": email.subject,
                            "sender": email.sender,
                            "received_at": email.received_at.isoformat()
                        },
                        "score": relevance,
                        "source_type": "email"
                    })
            
            # 按相关性排序
            results.sort(key=lambda x: x["score"], reverse=True)
            
            return results[:3]  # 最多返回 3 封相关邮件
        
        except Exception as e:
            log.error(f"邮件搜索失败: {e}")
            return []
    
    def _aggregate_context(
        self,
        kb_results: List[Dict[str, Any]],
        email_results: List[Dict[str, Any]]
    ) -> str:
        """
        聚合上下文
        
        Args:
            kb_results: 知识库结果
            email_results: 邮件结果
            
        Returns:
            聚合后的上下文
        """
        context_parts = []
        
        if kb_results:
            context_parts.append("## 知识库相关信息：\n")
            for i, result in enumerate(kb_results[:3], 1):
                context_parts.append(f"{i}. {result['content'][:500]}...\n")
        
        if email_results:
            context_parts.append("\n## 个人邮件相关信息：\n")
            for i, result in enumerate(email_results, 1):
                context_parts.append(f"{i}. {result['content'][:300]}...\n")
        
        return "\n".join(context_parts)
    
    async def _generate_answer(
        self,
        question: str,
        context: str,
        conversation_history: List[Dict[str, Any]]
    ) -> str:
        """
        生成答案
        
        Args:
            question: 问题
            context: 上下文
            conversation_history: 对话历史
            
        Returns:
            答案
        """
        try:
            # 构建提示
            messages = [
                {
                    "role": "system",
                    "content": (
                        "你是 HKU (香港大学) 的智能助手。请根据提供的知识库信息和用户的个人邮件信息，"
                        "为学生提供准确、有用的回答。如果信息不足，请诚实地说明。"
                        "回答应该友好、专业，支持中英文混合。"
                    )
                }
            ]
            
            # 添加对话历史
            for msg in conversation_history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # 添加当前问题和上下文
            user_message = f"参考信息：\n{context}\n\n问题：{question}"
            messages.append({"role": "user", "content": user_message})
            
            # 调用 OpenAI API
            if not settings.OPENAI_API_KEY:
                return "OpenAI API 未配置，无法生成回答。这是一个模拟回答。"
            
            response = openai.ChatCompletion.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            
            answer = response.choices[0].message.content.strip()
            
            return answer
        
        except Exception as e:
            log.error(f"答案生成失败: {e}")
            return "抱歉，生成回答时出现错误。请稍后再试。"
    
    def _extract_sources(
        self,
        kb_results: List[Dict[str, Any]],
        email_results: List[Dict[str, Any]]
    ) -> List[SourceInfo]:
        """提取来源信息"""
        sources = []
        
        for result in kb_results[:3]:
            sources.append(SourceInfo(
                type="knowledge_base",
                title=result["metadata"].get("title", "知识库文档"),
                content=result["content"][:200],
                relevance_score=result["score"],
                metadata=result["metadata"]
            ))
        
        for result in email_results:
            sources.append(SourceInfo(
                type="email",
                title=result["metadata"].get("subject", "邮件"),
                content=result["content"][:200],
                relevance_score=result["score"],
                metadata=result["metadata"]
            ))
        
        return sources
    
    async def _save_conversation(
        self,
        user: User,
        question: str,
        answer: str,
        sources: List[SourceInfo],
        conversation_id: Optional[str] = None
    ) -> str:
        """保存对话"""
        try:
            if conversation_id:
                conversation = await Conversation.get(conversation_id)
            else:
                conversation = None
            
            if not conversation:
                # 创建新对话
                conversation = Conversation(
                    user_id=str(user.id),
                    title=question[:50],  # 使用问题前 50 字作为标题
                    messages=[]
                )
            
            # 添加消息
            conversation.messages.append({
                "role": "user",
                "content": question,
                "timestamp": datetime.utcnow()
            })
            
            conversation.messages.append({
                "role": "assistant",
                "content": answer,
                "timestamp": datetime.utcnow(),
                "sources": [source.dict() for source in sources]
            })
            
            conversation.message_count = len(conversation.messages)
            conversation.updated_at = datetime.utcnow()
            
            await conversation.save()
            
            return str(conversation.id)
        
        except Exception as e:
            log.error(f"保存对话失败: {e}")
            return ""


# 全局 RAG 服务实例
rag_service = RAGService()

