from app.tasks.kyc_tasks import process_kyc_documents, verify_customer_identity
import os
import uuid
import aiofiles
from typing import Optional, List
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.crud import customer as crud_customer
from app.models.customer import KYCDocument, Customer
import logging
import magic
from pathlib import Path

logger = logging.getLogger(__name__)

class KYCService:
    """Service for KYC document management and verification"""

    # Allowed file types and sizes
    ALLOWED_TYPES = {
        'application/pdf': '.pdf',
        'image/jpeg': '.jpg',
        'image/jpg': '.jpg',
        'image/png': '.png'
    }
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR = "uploads/kyc"

    def __init__(self):
        # Ensure upload directory exists
        Path(self.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

    async def upload_document(
        self,
        db: Session,
        customer_id: str,
        document_type: str,
        file: UploadFile
    ) -> Optional[KYCDocument]:
        """Upload and validate KYC document"""
        try:
            # Validate file
            await self._validate_file(file)

            # Generate unique filename
            file_extension = self._get_file_extension(file.content_type)
            filename = f"{customer_id}_{document_type}_{uuid.uuid4().hex}{file_extension}"
            file_path = os.path.join(self.UPLOAD_DIR, filename)

            # Save file to disk
            await self._save_file(file, file_path)

            # Create database record
            document = crud_customer.create_kyc_document(
                db=db,
                customer_id=customer_id,
                document_type=document_type,
                filename=file.filename or filename,
                file_path=file_path,
                file_size=file.size or 0
            )

            if document:
                logger.info(f"KYC document uploaded successfully: {document.id}")

            return document

        except Exception as e:
            logger.error(f"Error uploading KYC document: {str(e)}")
            # Clean up file if database operation failed
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            return None

    async def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""
        # Check file size
        if hasattr(file, 'size') and file.size and file.size > self.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum allowed size of {self.MAX_FILE_SIZE // (1024*1024)}MB"
            )

        # Check content type
        if file.content_type not in self.ALLOWED_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed types: {', '.join(self.ALLOWED_TYPES.values())}"
            )

        # Read a small chunk to verify content
        content = await file.read(1024)
        await file.seek(0)  # Reset file pointer

        # Additional validation can be added here
        if len(content) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File appears to be empty"
            )

    def _get_file_extension(self, content_type: str) -> str:
        """Get file extension from content type"""
        return self.ALLOWED_TYPES.get(content_type, '.bin')

    async def _save_file(self, file: UploadFile, file_path: str) -> None:
        """Save uploaded file to disk"""
        try:
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
        except Exception as e:
            logger.error(f"Error saving file {file_path}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save uploaded file"
            )

    def process_document(self, db: Session, document_id: str) -> bool:
        """Process KYC document for verification"""
        try:
            document = crud_customer.get_kyc_document_by_id(db, document_id)
            if not document:
                logger.error(f"Document not found for processing: {document_id}")
                return False

            # Update status to under review
            crud_customer.update_kyc_document_status(
                db, document, "UNDER_REVIEW"
            )

            # Simulate document processing
            # In a real implementation, this would involve:
            # - OCR text extraction
            # - Document authenticity checks
            # - Data validation against customer profile
            # - Third-party verification services

            processing_result = self._simulate_processing(document)

            # Update document status based on processing result
            new_status = "APPROVED" if processing_result else "REJECTED"
            verification_notes = "Automated verification completed" if processing_result else "Document verification failed"

            crud_customer.update_kyc_document_status(
                db, document, new_status, verification_notes
            )

            # Update overall customer KYC status if needed
            self._update_customer_kyc_status(db, document.customer_id)

            logger.info(f"Document processing completed: {document_id} -> {new_status}")
            return True

        except Exception as e:
            logger.error(f"Error processing KYC document {document_id}: {str(e)}")
            return False

    def _simulate_processing(self, document: KYCDocument) -> bool:
        """Simulate document processing logic"""
        # Simple simulation - in reality this would be much more complex
        # For demo purposes, approve most documents

        # Check if file exists
        if not os.path.exists(document.file_path):
            return False

        # Check file size is reasonable
        if document.file_size < 1000:  # Less than 1KB likely invalid
            return False

        # Simulate 90% approval rate for demo
        import random
        return random.random() < 0.9

    def _update_customer_kyc_status(self, db: Session, customer_id: str) -> None:
        """Update overall customer KYC status based on document statuses"""
        try:
            customer = crud_customer.get_customer_by_id(db, customer_id)
            if not customer:
                return

            documents = crud_customer.get_kyc_documents(db, customer_id)

            # Check document statuses
            approved_docs = [d for d in documents if d.status == "APPROVED"]
            rejected_docs = [d for d in documents if d.status == "REJECTED"]
            pending_docs = [d for d in documents if d.status in ["PENDING", "UNDER_REVIEW"]]

            # Determine overall status
            new_status = customer.kyc_status  # Keep current status by default

            if len(rejected_docs) > 0:
                new_status = "REJECTED"
            elif len(pending_docs) > 0:
                new_status = "UNDER_REVIEW"
            elif len(approved_docs) >= 2:  # Require at least 2 approved documents
                new_status = "APPROVED"

            # Update customer status if changed
            if new_status != customer.kyc_status:
                crud_customer.update_kyc_status(
                    db, customer, new_status, f"Updated based on document verification results"
                )

        except Exception as e:
            logger.error(f"Error updating customer KYC status for {customer_id}: {str(e)}")

    async def delete_document(self, db: Session, document: KYCDocument) -> bool:
        """Delete KYC document and associated file"""
        try:
            # Remove file from disk
            if os.path.exists(document.file_path):
                os.remove(document.file_path)

            # Remove database record
            db.delete(document)
            db.commit()

            logger.info(f"KYC document deleted successfully: {document.id}")
            return True

        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting KYC document {document.id}: {str(e)}")
            return False

    def get_document_file_path(self, document: KYCDocument) -> str:
        """Get full file path for document"""
        return document.file_path

    async def cleanup_expired_documents(self, db: Session, days: int = 30) -> int:
        """Clean up expired rejected documents"""
        try:
            from datetime import datetime, timedelta
            from sqlalchemy import and_

            cutoff_date = datetime.utcnow() - timedelta(days=days)

            expired_docs = db.query(KYCDocument).filter(
                and_(
                    KYCDocument.status == "REJECTED",
                    KYCDocument.uploaded_at < cutoff_date
                )
            ).all()

            cleaned_count = 0
            for doc in expired_docs:
                if await self.delete_document(db, doc):
                    cleaned_count += 1

            logger.info(f"Cleaned up {cleaned_count} expired KYC documents")
            return cleaned_count

        except Exception as e:
            logger.error(f"Error cleaning up expired documents: {str(e)}")
            return 0

    def trigger_background_verification(self, customer_id: int, document_ids: List[int]) -> str:
        """Trigger background KYC verification process"""
        try:
            # Queue document processing task
            process_task = process_kyc_documents.delay(document_ids)

            # Queue identity verification task
            identity_task = verify_customer_identity.delay(customer_id)

            # Update customer status to indicate processing has started
            self.update_kyc_status(customer_id, "processing")

            return f"Background verification initiated: {process_task.id}, {identity_task.id}"
        except Exception as e:
            logger.error(f"Failed to trigger background verification: {str(e)}")
            raise

    def schedule_periodic_review(self, customer_id: int, review_date: datetime) -> bool:
        """Schedule periodic KYC review"""
        try:
            # This would integrate with Celery beat for scheduled tasks
            # For now, we'll just log the scheduling
            logger.info(f"Scheduled KYC review for customer {customer_id} on {review_date}")
            return True
        except Exception as e:
            logger.error(f"Failed to schedule periodic review: {str(e)}")
            return False
