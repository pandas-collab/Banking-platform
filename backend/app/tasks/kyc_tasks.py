"""Background tasks for KYC processing."""
import logging
from typing import Dict, Any

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.celery_app import celery_app
from app.crud.customer import customer as customer_crud
from app.services.kyc import kyc_service
from app.services.email import send_email
from app.services.sms import send_sms

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3)
def process_kyc_document(self, document_id: str) -> Dict[str, Any]:

    """Process and verify a KYC document."""
    db: Session = SessionLocal()

    try:
        # Get document
        document = customer_crud.get_kyc_document_by_id(db, document_id)
        if not document:
            logger.error(f"KYC document not found: {document_id}")
            return {"success": False, "error": "Document not found"}

        logger.info(f"Processing KYC document: {document_id}")

        # Simulate document verification logic
        # In a real implementation, this would involve:
        # - OCR processing
        # - Data extraction
        # - Fraud detection
        # - Third-party verification services

        verification_result = simulate_document_verification(document)

        # Update document status
        status = "approved" if verification_result["is_valid"] else "rejected"
        notes = verification_result.get("notes", "")

        updated_document = customer_crud.update_document_status(
            db, document_id, status, notes
        )

        if updated_document:
            # Get customer
            customer_obj = customer_crud.get_customer_by_id(db, document.customer_id)

            if customer_obj:
                # Check if we should update overall KYC status
                all_documents = customer_crud.get_kyc_documents(db, customer_obj.id)
                overall_status = kyc_service.get_kyc_status_summary(all_documents)

                if overall_status != customer_obj.kyc_status:
                    customer_crud.update_kyc_status(db, customer_obj.id, overall_status)

                    # Send notification for status change
                    send_kyc_status_notification.delay(
                        customer_obj.id,
                        overall_status,
                        document.document_type
                    )

        logger.info(f"KYC document processed successfully: {document_id}, status: {status}")

        return {
            "success": True,
            "document_id": document_id,
            "status": status,
            "verification_result": verification_result
        }

    except Exception as e:
        logger.error(f"Error processing KYC document {document_id}: {str(e)}")

        # Retry logic
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying KYC processing for {document_id}, attempt {self.request.retries + 1}")
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        # Mark as failed after max retries
        try:
            customer_crud.update_document_status(
                db, document_id, "failed", "Processing failed after multiple attempts"
            )
        except Exception:
            pass

        return {"success": False, "error": str(e)}

    finally:
        db.close()

@celery_app.task
def verify_customer_identity(customer_id: str) -> Dict[str, Any]:
    """Comprehensive customer identity verification."""
    db: Session = SessionLocal()

    try:
        customer_obj = customer_crud.get_customer_by_id(db, customer_id)
        if not customer_obj:
            return {"success": False, "error": "Customer not found"}

        logger.info(f"Running identity verification for customer: {customer_id}")

        # Get all customer documents
        documents = customer_crud.get_kyc_documents(db, customer_id)

        # Validate completeness
        completeness_check = kyc_service.validate_kyc_completeness(documents)

        if completeness_check["is_complete"]:
            # Run additional verification checks
            verification_result = run_identity_verification_checks(customer_obj, documents)

            if verification_result["passed"]:
                # Update to verified status
                customer_crud.update_kyc_status(db, customer_id, "verified")

                # Send verification success notification
                send_kyc_status_notification.delay(customer_id, "verified", "identity_check")

                logger.info(f"Customer identity verified successfully: {customer_id}")
                return {"success": True, "status": "verified"}
            else:
                # Update to rejected status
                customer_crud.update_kyc_status(db, customer_id, "rejected")

                # Send verification failure notification
                send_kyc_status_notification.delay(customer_id, "rejected", "identity_check")

                logger.warning(f"Customer identity verification failed: {customer_id}")
                return {"success": False, "status": "rejected", "reason": verification_result.get("reason")}
        else:
            logger.info(f"Customer KYC incomplete: {customer_id}, missing: {completeness_check['missing_documents']}")
            return {
                "success": False,
                "status": "incomplete",
                "missing_documents": completeness_check["missing_documents"]
            }

    except Exception as e:
        logger.error(f"Error in identity verification for {customer_id}: {str(e)}")
        return {"success": False, "error": str(e)}

    finally:
        db.close()

@celery_app.task
def send_kyc_notifications(customer_id: str, status: str, document_type: str = None) -> bool:
    """Send KYC status notifications to customer."""
    db: Session = SessionLocal()

    try:
        customer_obj = customer_crud.get_customer_by_id(db, customer_id)
        if not customer_obj:
            logger.error(f"Customer not found for notification: {customer_id}")
            return False

        # Prepare notification content based on status
        notification_content = get_kyc_notification_content(status, document_type)

        # Send email notification
        try:
            send_email(
                to_email=customer_obj.email,
                subject=notification_content["email_subject"],
                body=notification_content["email_body"],
                template="kyc_notification"
            )
            logger.info(f"KYC email notification sent to {customer_obj.email}")
        except Exception as e:
            logger.error(f"Failed to send KYC email notification: {str(e)}")

        # Send SMS notification if phone number exists
        if customer_obj.phone:
            try:
                send_sms(
                    phone_number=customer_obj.phone,
                    message=notification_content["sms_message"]
                )
                logger.info(f"KYC SMS notification sent to {customer_obj.phone}")
            except Exception as e:
                logger.error(f"Failed to send KYC SMS notification: {str(e)}")

        return True

    except Exception as e:
        logger.error(f"Error sending KYC notifications for {customer_id}: {str(e)}")
        return False

    finally:
        db.close()

def simulate_document_verification(document) -> Dict[str, Any]:
    """Simulate document verification process."""
    # In a real implementation, this would involve actual document processing

    # Simulate basic checks
    is_valid = True
    notes = []

    # File existence check
    if not document.file_path or not os.path.exists(document.file_path):
        is_valid = False
        notes.append("File not found or corrupted")

    # Document type specific validation
    if document.document_type in ["passport", "national_id", "driving_license"]:
        # Simulate ID document validation
        confidence_score = 0.85  # Simulate ML confidence
        if confidence_score < 0.7:
            is_valid = False
            notes.append("Low document quality or authenticity score")

    # Simulate processing time
    import time
    time.sleep(2)

    return {
        "is_valid": is_valid,
        "confidence_score": 0.85 if is_valid else 0.45,
        "notes": "; ".join(notes) if notes else "Document verified successfully"
    }

def run_identity_verification_checks(customer, documents) -> Dict[str, Any]:
    """Run comprehensive identity verification checks."""
    # Simulate identity verification logic
    # In real implementation, this would involve:
    # - Cross-referencing with government databases
    # - Biometric verification
    # - Address verification
    # - Credit checks

    checks_passed = 0
    total_checks = 5

    # Document authenticity check
    if any(doc.status == "approved" for doc in documents if doc.document_type in ["passport", "national_id"]):
        checks_passed += 1

    # Address verification check
    if any(doc.status == "approved" for doc in documents if doc.document_type == "address_proof"):
        checks_passed += 1

    # Name consistency check
    checks_passed += 1  # Simulate pass

    # Phone verification check
    if customer.phone:
        checks_passed += 1

    # Email verification check
    if customer.email:
        checks_passed += 1

    passed = checks_passed >= 4  # Require at least 4/5 checks to pass

    return {
        "passed": passed,
        "checks_passed": checks_passed,
        "total_checks": total_checks,
        "reason": "Insufficient verification data" if not passed else "All checks passed"
    }

def get_kyc_notification_content(status: str, document_type: str = None) -> Dict[str, str]:
    """Get notification content based on KYC status."""
    content_map = {
        "pending": {
            "email_subject": "KYC Document Uploaded Successfully",
            "email_body": "Your document has been uploaded and is under review. We'll notify you once verification is complete.",
            "sms_message": "Your KYC document is under review. You'll be notified once verification is complete."
        },
        "approved": {
            "email_subject": "KYC Document Approved",
            "email_body": f"Your {document_type or 'document'} has been approved. Thank you for completing the verification process.",
            "sms_message": f"Your {document_type or 'document'} has been approved."
        },
        "rejected": {
            "email_subject": "KYC Document Rejected",
            "email_body": f"Your {document_type or 'document'} could not be verified. Please upload a clear, valid document.",
            "sms_message": f"Your {document_type or 'document'} was rejected. Please upload a new document."
        },
        "verified": {
            "email_subject": "KYC Verification Complete",
            "email_body": "Congratulations! Your KYC verification is complete. You now have full access to all banking services.",
            "sms_message": "KYC verification complete! Full banking services are now available."
        }
    }

    return content_map.get(status, content_map["pending"])

# Alias for backward compatibility
send_kyc_status_notification = send_kyc_notifications
