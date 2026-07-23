from celery import Celery
from sqlalchemy.orm import Session
from backend.app.core.database import SessionLocal
from backend.app.core.celery_app import celery_app
from backend.app.services.email import EmailService
from backend.app.models.notification import Notification


@celery_app.task(bind=True, name="send_email_task")
def send_email_task(self, to_email: str, subject: str, body: str, template_name: str = None, context: dict = None, notification_id: int = None):
    """
    Background task to send email notifications
    """
    db = SessionLocal()
    try:
        email_service = EmailService()

        if template_name and context:
            result = email_service.send_templated_email(
                to_email=to_email,
                template_name=template_name,
                context=context,
                subject=subject
            )
        else:
            result = email_service.send_email(
                to_email=to_email,
                subject=subject,
                body=body
            )

        # Update notification status on success
        if notification_id and result.get("success"):
            notification = db.query(Notification).filter(
                Notification.id == notification_id
            ).first()
            if notification:
                notification.status = "sent"
                notification.sent_at = result.get("sent_at")
                db.commit()

        return result

    except Exception as exc:
        # Update notification status on failure
        if notification_id:
            try:
                notification = db.query(Notification).filter(
                    Notification.id == notification_id
                ).first()
                if notification:
                    notification.status = "failed"
                    notification.error_message = str(exc)
                    db.commit()
            except Exception:
                pass  # Don't let notification update failures break the task

        # Re-raise the exception for Celery to handle
        raise self.retry(exc=exc, countdown=60, max_retries=3)

    finally:
        db.close()


@celery_app.task(name="send_bulk_email_task")
def send_bulk_email_task(recipients: list, subject: str, template_name: str, context: dict):
    """
    Background task to send bulk email notifications
    """
    email_service = EmailService()
    results = []

    for recipient in recipients:
        try:
            result = email_service.send_templated_email(
                to_email=recipient,
                template_name=template_name,
                context=context,
                subject=subject
            )
            results.append({"recipient": recipient, "status": "sent", "result": result})
        except Exception as e:
            results.append({"recipient": recipient, "status": "failed", "error": str(e)})

    return results
