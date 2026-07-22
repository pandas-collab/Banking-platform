from celery import current_app
from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.services.kyc import KYCService
from app.services.email import send_email
from app.services.sms import send_sms
from app.crud import customer as crud_customer
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3)
def process_kyc_document(self, document_id: str):
    """Background task to process KYC document"""
    try:
        db = SessionLocal()
        kyc_service = KYCService()

        logger.info(f"Starting KYC document processing: {document_id}")

        # Process the document
        success = kyc_service.process_document(db, document_id)

        if success:
            logger.info(f"KYC document processed successfully: {document_id}")

            # Get document to check final status
            document = crud_customer.get_kyc_document_by_id(db, document_id)
            if document:
                # Send notification about status update
                send_kyc_status_notification.delay(
                    document.customer_id,
                    document.status,
                    f"Your {document.document_type} document has been {document.status.lower()}"
                )
        else:
            logger.error(f"KYC document processing failed: {document_id}")
            raise Exception("Document processing failed")

        db.close()

    except Exception as e:
        logger.error(f"Error in process_kyc_document task: {str(e)}")

        # Retry with exponential backoff
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        # Final failure - send notification
        try:
            db = SessionLocal()
            document = crud_customer.get_kyc_document_by_id(db, document_id)
            if document:
                send_kyc_status_notification.delay(
                    document.customer_id,
                    "FAILED",
                    "Document processing failed. Please try uploading again."
                )
            db.close()
        except Exception as notification_error:
            logger.error(f"Failed to send failure notification: {str(notification_error)}")

@celery_app.task(bind=True, max_retries=3)
def send_kyc_status_notification(self, customer_id: str, status: str, message: str):
    """Send KYC status notification to customer"""
    try:
        db = SessionLocal()

        # Get customer information
        customer = crud_customer.get_customer_by_id(db, customer_id)
        if not customer:
            logger.error(f"Customer not found for notification: {customer_id}")
            return

        # Prepare notification content
        subject = f"KYC Document Status Update - {status.title()}"

        email_body = f"""
        Dear {customer.first_name} {customer.last_name},

        Your KYC document status has been updated:

        Status: {status}
        Message: {message}

        {self._get_status_message(status)}

        If you have any questions, please contact our support team.

        Best regards,
        Banking Team
        """

        # Send email notification
        if customer.email:
            send_email.delay(
                to_email=customer.email,
                subject=subject,
                body=email_body
            )

        # Send SMS notification if phone available
        if customer.phone:
            sms_message = f"KYC Update: Your document is now {status}. {message}"
            send_sms.delay(
                phone_number=customer.phone,
                message=sms_message
            )

        logger.info(f"KYC status notification sent to customer {customer_id}: {status}")
        db.close()

    except Exception as e:
        logger.error(f"Error sending KYC notification: {str(e)}")

        # Retry with exponential backoff
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=30 * (2 ** self.request.retries))

@celery_app.task
def cleanup_expired_documents():
    """Periodic task to cleanup expired KYC documents"""
    try:
        db = SessionLocal()
        kyc_service = KYCService()

        logger.info("Starting cleanup of expired KYC documents")

        # Clean up documents older than 30 days
        cleaned_count = kyc_service.cleanup_expired_documents(db, days=30)

        logger.info(f"Cleanup completed: {cleaned_count} documents removed")
        db.close()

        return {"cleaned_count": cleaned_count}

    except Exception as e:
        logger.error(f"Error in cleanup_expired_documents task: {str(e)}")
        raise

@celery_app.task
def generate_kyc_report():
    """Generate daily KYC processing report"""
    try:
        from datetime import datetime, timedelta

        db = SessionLocal()

        logger.info("Generating KYC processing report")

        # Get yesterday's stats
        yesterday = datetime.utcnow() - timedelta(days=1)

        # Query statistics (this would need proper date filtering in models)
        pending_customers = crud_customer.get_pending_kyc_customers(db, limit=1000)

        stats = {
            "date": yesterday.strftime("%Y-%m-%d"),
            "total_pending": len([c for c in pending_customers if c.kyc_status == "PENDING"]),
            "under_review": len([c for c in pending_customers if c.kyc_status == "UNDER_REVIEW"]),
            "total_processed": len(pending_customers)
        }

        logger.info(f"KYC Report generated: {stats}")

        # Send report to admin (could be extended)
        # send_email.delay(
        #     to_email="admin@bank.com",
        #     subject="Daily KYC Processing Report",
        #     body=f"KYC Processing Stats: {stats}"
        # )

        db.close()
        return stats

    except Exception as e:
        logger.error(f"Error generating KYC report: {str(e)}")
        raise

def _get_status_message(status: str) -> str:
    """Get user-friendly status message"""
    messages = {
        "PENDING": "Your document is in queue for verification. We'll notify you once it's reviewed.",
        "UNDER_REVIEW": "Our team is currently reviewing your document. This usually takes 1-2 business days.",
        "APPROVED": "Congratulations! Your document has been approved. Your account access may be enhanced.",
        "REJECTED": "Unfortunately, your document could not be verified. Please upload a clearer document.",
        "FAILED": "There was a technical issue processing your document. Please try uploading again."
    }
    return messages.get(status, "Status updated.")

# Periodic task configuration
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """Setup periodic tasks for KYC processing"""

    # Cleanup expired documents daily at 2 AM
    sender.add_periodic_task(
        crontab(hour=2, minute=0),
        cleanup_expired_documents.s(),
        name='cleanup expired KYC documents'
    )

    # Generate daily report at 6 AM
    sender.add_periodic_task(
        crontab(hour=6, minute=0),
        generate_kyc_report.s(),
        name='generate daily KYC report'
    )
