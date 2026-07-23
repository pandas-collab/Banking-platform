from typing import Dict, Any, Optional, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class EmailTemplateRenderer:
    def __init__(self, template_dir: str = "templates/email"):
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )

    def render_template(self, template_name: str, context: Dict[str, Any]) -> Dict[str, str]:
        """Render email template with context"""
        try:
            html_template = self.env.get_template(f"{template_name}.html")
            text_template = self.env.get_template(f"{template_name}.txt")

            return {
                "html": html_template.render(**context),
                "text": text_template.render(**context)
            }
        except Exception as e:
            logger.error(f"Template rendering error: {e}")
            return {"html": "", "text": ""}

class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.template_renderer = EmailTemplateRenderer()

    async def send_email(
        self,
        to_email: str,
        subject: str,
        template_name: str,
        context: Dict[str, Any],
        attachments: Optional[List[str]] = None
    ) -> bool:
        """Send email using template"""
        try:
            rendered = self.template_renderer.render_template(template_name, context)

            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.smtp_user
            msg['To'] = to_email

            # Add text and HTML parts
            text_part = MIMEText(rendered["text"], 'plain')
            html_part = MIMEText(rendered["html"], 'html')

            msg.attach(text_part)
            msg.attach(html_part)

            # Add attachments if provided
            if attachments:
                for file_path in attachments:
                    if os.path.isfile(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                            encoders.encode_base64(part)
                            part.add_header(
                                'Content-Disposition',
                                f'attachment; filename= {os.path.basename(file_path)}'
                            )
                            msg.attach(part)

            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False

email_service = EmailService()
