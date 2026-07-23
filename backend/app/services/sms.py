from typing import Dict, Any, Optional
import aiohttp
import asyncio
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class SMSService:
    def __init__(self):
        self.api_url = getattr(settings, 'SMS_API_URL', 'https://api.sms-provider.com/send')
        self.api_key = getattr(settings, 'SMS_API_KEY', '')
        self.sender_id = getattr(settings, 'SMS_SENDER_ID', 'BANK')

    async def send_sms(
        self,
        phone_number: str,
        message: str,
        template_name: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send SMS message"""
        try:
            if template_name and context:
                message = self.render_template(template_name, context)

            payload = {
                "to": phone_number,
                "message": message,
                "sender_id": self.sender_id,
                "api_key": self.api_key
            }

            timeout = aiohttp.ClientTimeout(total=30)
            headers = {'Content-Type': 'application/json'}

            async with aiohttp.ClientSession(
                timeout=timeout,
                headers=headers
            ) as session:
                async with session.post(self.api_url, json=payload) as response:
                    if response.status == 200:
                        logger.info(f"SMS sent successfully to {phone_number}")
                        return True
                    else:
                        logger.error(f"SMS API error: {response.status}")
                        return False

        except Exception as e:
            logger.error(f"Failed to send SMS to {phone_number}: {e}")
            return False

    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Simple template rendering for SMS"""
        templates = {
            "otp": "Your OTP is: {otp}. Valid for 5 minutes.",
            "transaction_alert": "Transaction: {amount} debited from account {account}. Balance: {balance}",
            "welcome": "Welcome {name}! Your account has been created successfully."
        }

        template = templates.get(template_name, "{message}")
        try:
            return template.format(**context)
        except KeyError as e:
            logger.error(f"Template context missing key: {e}")
            return context.get('message', 'Notification from bank')

sms_service = SMSService()
