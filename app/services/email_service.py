"""
邮件集成服务
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
from app.core.logging import log
from app.models.user import User
from app.models.email import Email
from app.schemas.email import EmailMessageResponse, CalendarEvent


class EmailService:
    """邮件服务"""
    
    GRAPH_API_BASE = "https://graph.microsoft.com/v1.0"
    
    async def sync_user_emails(self, user: User, limit: int = 50) -> List[Email]:
        """
        同步用户邮件
        
        Args:
            user: 用户对象
            limit: 同步数量限制
            
        Returns:
            邮件列表
        """
        if not user.access_token:
            raise ValueError("用户未授权邮箱访问")
        
        try:
            # 调用 Microsoft Graph API
            headers = {
                "Authorization": f"Bearer {user.access_token}",
                "Content-Type": "application/json"
            }
            
            url = f"{self.GRAPH_API_BASE}/me/messages"
            params = {
                "$top": limit,
                "$orderby": "receivedDateTime desc",
                "$select": "id,subject,from,bodyPreview,receivedDateTime,hasAttachments,importance"
            }
            
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            messages = response.json().get("value", [])
            
            # 保存到数据库
            synced_emails = []
            for msg in messages:
                # 检查是否已存在
                existing = await Email.find_one(
                    Email.user_id == str(user.id),
                    Email.message_id == msg["id"]
                )
                
                if existing:
                    continue
                
                sender_info = msg.get("from", {}).get("emailAddress", {})
                
                email = Email(
                    user_id=str(user.id),
                    message_id=msg["id"],
                    subject=msg.get("subject", ""),
                    sender=sender_info.get("name", ""),
                    sender_email=sender_info.get("address", ""),
                    body_preview=msg.get("bodyPreview", ""),
                    importance=msg.get("importance", "normal"),
                    received_at=datetime.fromisoformat(msg["receivedDateTime"].replace("Z", "+00:00")),
                    has_attachments=msg.get("hasAttachments", False),
                    is_academic=self._is_academic_email(msg)
                )
                
                await email.insert()
                synced_emails.append(email)
            
            # 更新用户同步时间
            user.email_last_sync = datetime.utcnow()
            await user.save()
            
            log.info(f"同步邮件完成: {len(synced_emails)} 封新邮件")
            
            return synced_emails
        
        except Exception as e:
            log.error(f"邮件同步失败: {e}")
            raise
    
    async def get_email_detail(self, user: User, message_id: str) -> Email:
        """
        获取邮件详情
        
        Args:
            user: 用户对象
            message_id: 消息 ID
            
        Returns:
            邮件对象
        """
        email = await Email.find_one(
            Email.user_id == str(user.id),
            Email.message_id == message_id
        )
        
        if not email:
            raise ValueError("邮件不存在")
        
        # 如果没有完整内容，从 Graph API 获取
        if not email.body_content and user.access_token:
            try:
                headers = {"Authorization": f"Bearer {user.access_token}"}
                url = f"{self.GRAPH_API_BASE}/me/messages/{message_id}"
                
                response = requests.get(url, headers=headers)
                response.raise_for_status()
                
                data = response.json()
                body = data.get("body", {})
                
                # 提取并清洗邮件正文
                body_content = body.get("content", "")
                if body.get("contentType") == "html":
                    body_content = self._clean_html(body_content)
                
                email.body_content = body_content
                await email.save()
            
            except Exception as e:
                log.error(f"获取邮件详情失败: {e}")
        
        return email
    
    async def extract_calendar_events(self, user: User) -> List[CalendarEvent]:
        """
        提取日历事件
        
        Args:
            user: 用户对象
            
        Returns:
            日历事件列表
        """
        if not user.access_token:
            raise ValueError("用户未授权日历访问")
        
        try:
            headers = {"Authorization": f"Bearer {user.access_token}"}
            url = f"{self.GRAPH_API_BASE}/me/calendar/events"
            params = {
                "$top": 50,
                "$orderby": "start/dateTime",
                "$select": "subject,start,end,location,bodyPreview"
            }
            
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            events_data = response.json().get("value", [])
            
            events = []
            for event in events_data:
                events.append(CalendarEvent(
                    title=event.get("subject", ""),
                    start_time=datetime.fromisoformat(event["start"]["dateTime"]),
                    end_time=datetime.fromisoformat(event["end"]["dateTime"]),
                    location=event.get("location", {}).get("displayName"),
                    description=event.get("bodyPreview"),
                    source="calendar"
                ))
            
            return events
        
        except Exception as e:
            log.error(f"日历事件提取失败: {e}")
            raise
    
    def _is_academic_email(self, message: Dict[str, Any]) -> bool:
        """
        判断是否为学术相关邮件
        
        Args:
            message: 邮件数据
            
        Returns:
            是否学术相关
        """
        academic_keywords = [
            "课程", "course", "exam", "考试", "作业", "assignment",
            "lecture", "讲座", "研讨会", "seminar", "论文", "paper",
            "注册", "registration", "成绩", "grade"
        ]
        
        subject = message.get("subject", "").lower()
        body = message.get("bodyPreview", "").lower()
        
        return any(keyword in subject or keyword in body for keyword in academic_keywords)
    
    @staticmethod
    def _clean_html(html_content: str) -> str:
        """清洗 HTML 内容"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            return soup.get_text(separator='\n', strip=True)
        except:
            return html_content


# 全局邮件服务实例
email_service = EmailService()

