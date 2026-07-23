from typing import Dict, Any, Optional, List, Union
from enum import Enum
import asyncio
from app.services.email import EmailService
from app.services.sms import SMSService
import logging

logger = logging.getLogger(__name__)

class NotificationType(Enum):
    EMAIL = "email"
    SMS = "sms"
    IN_APP = "in_app"
    PUSH = "push"

class NotificationPriority(Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class NotificationService:
    def __init__(self):
        self.email_service = EmailService()
        self.sms_service = SMSService()
        self._templates = {}

    async def send_notification(
        self,
        notification_type: NotificationType,
        recipient: str,
        subject: str = None,
        message: str = None,
        template_name: str = None,
        template_data: Dict[str, Any] = None,
        priority: NotificationPriority = NotificationPriority.NORMAL,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        try:
            if notification_type == NotificationType.EMAIL:
                if not subject:
                    raise ValueError("Subject is required for email notifications")
                return await self.email_service.send_email(
                    to_email=recipient,
                    subject=subject,
                    body=message,
                    template_name=template_name,
                    template_data=template_data
                )
            elif notification_type == NotificationType.SMS:
                return await self.sms_service.send_sms(
                    phone_number=recipient,
                    message=message,
                    template_name=template_name,
                    context=template_data
                )
            elif notification_type == NotificationType.IN_APP:
                return await self._send_in_app_notification(
                    user_id=recipient,
                    message=message,
                    metadata=metadata
                )
            else:
                raise ValueError(f"Unsupported notification type: {notification_type}")
        except Exception as e:
            logger.error(f"Failed to send {notification_type.value} notification: {str(e)}")
            return {"success": False, "error": str(e)}

    async def _send_in_app_notification(
        self,
        user_id: str,
        message: str,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        # Placeholder for in-app notification logic
        logger.info(f"In-app notification sent to user {user_id}: {message}")
        return {"success": True, "notification_id": f"in_app_{user_id}"}

    async def send_bulk_notifications(
        self,
        notifications: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        results = []
        for notification in notifications:
            result = await self.send_notification(**notification)
            results.append(result)
        return results

    def register_template(self, name: str, template_data: Dict[str, Any]):
        self._templates[name] = template_data

    def get_template(self, name: str) -> Optional[Dict[str, Any]]:
        return self._templates.get(name)
