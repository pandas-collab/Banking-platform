"""KYC verification service."""
import os
import uuid
import logging
from datetime import datetime
from pathlib import Path

from app.core.config import settings
from app.tasks.kyc_tasks import process_kyc_document

logger = logging.getLogger(__name__)

class KYCService:

    """Service for handling KYC operations."""

    # Allowed document types
    ALLOWED_DOCUMENT_TYPES = [
        "passport",
        "driving_license",
        "national_id",
        "utility_bill",
        "bank_statement",
        "address_proof"
    ]

    # Allowed file extensions
    ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"}

    # Max file size (5MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024

    def __init__(self):
        """Initialize KYC service."""
        self.upload_dir = Path(settings.UPLOAD_DIR) / "kyc_documents"
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def validate_document_type(self, document_type: str) -> bool:
        """Validate document type."""
        return document_type.lower() in self.ALLOWED_DOCUMENT_TYPES

    def validate_file_extension(self, filename: str) -> bool:
        """Validate file extension."""
        ext = Path(filename).suffix.lower()
        return ext in self.ALLOWED_EXTENSIONS

    def validate_file_size(self, file_size: int) -> bool:
        """Validate file size."""
        return file_size <= self.MAX_FILE_SIZE

    def generate_secure_filename(self, customer_id: str, original_filename: str) -> str:
        """Generate a secure filename for uploaded document."""
        ext = Path(original_filename).suffix.lower()
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{customer_id}_{timestamp}_{unique_id}{ext}"

    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file to disk."""
        file_path = self.upload_dir / filename

        try:
            with open(file_path, "wb") as f:
                f.write(file_content)

            logger.info(f"File saved successfully: {file_path}")
            return str(file_path)

        except Exception as e:
            logger.error(f"Error saving file {filename}: {str(e)}")
            raise

    def delete_file(self, file_path: str) -> bool:
        """Delete a file from disk."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {str(e)}")
            return False

    def process_document_upload(
        self,
        customer_id: str,
        document_type: str,
        file_content: bytes,
        original_filename: str,
        file_size: int
    ) -> Dict[str, Any]:
        """Process document upload with validation."""

        # Validate document type
        if not self.validate_document_type(document_type):
            return {
                "success": False,
                "error": f"Invalid document type. Allowed types: {', '.join(self.ALLOWED_DOCUMENT_TYPES)}"
            }

        # Validate file extension
        if not self.validate_file_extension(original_filename):
            return {
                "success": False,
                "error": f"Invalid file type. Allowed extensions: {', '.join(self.ALLOWED_EXTENSIONS)}"
            }

        # Validate file size
        if not self.validate_file_size(file_size):
            return {
                "success": False,
                "error": f"File too large. Maximum size: {self.MAX_FILE_SIZE / (1024*1024):.1f}MB"
            }

        try:
            # Generate secure filename
            secure_filename = self.generate_secure_filename(customer_id, original_filename)

            # Save file
            file_path = self.save_uploaded_file(file_content, secure_filename)

            return {
                "success": True,
                "file_path": file_path,
                "file_name": secure_filename,
                "original_filename": original_filename
            }

        except Exception as e:
            logger.error(f"Error processing document upload: {str(e)}")
            return {
                "success": False,
                "error": "Failed to save document. Please try again."
            }

    def trigger_document_verification(self, document_id: str) -> bool:
        """Trigger background verification for uploaded document."""
        try:
            # Queue background task for document processing
            process_kyc_document.delay(document_id)
            logger.info(f"Queued KYC document for processing: {document_id}")
            return True

        except Exception as e:
            logger.error(f"Error queuing document verification: {str(e)}")
            return False

    def get_kyc_status_summary(self, documents: List[Any]) -> str:
        """Calculate overall KYC status based on documents."""
        if not documents:
            return "pending"

        # Count documents by status
        status_counts = {}
        for doc in documents:
            status = doc.status
            status_counts[status] = status_counts.get(status, 0) + 1

        # Business logic for overall status
        _ = len(documents)
        approved_docs = status_counts.get("approved", 0)
        rejected_docs = status_counts.get("rejected", 0)

        if rejected_docs > 0:
            return "rejected"
        elif approved_docs >= 2:  # Require at least 2 approved documents
            return "verified"
        elif approved_docs > 0:
            return "partial"
        else:
            return "pending"

    def validate_kyc_completeness(self, documents: List[Any]) -> Dict[str, Any]:
        """Validate if KYC is complete based on required documents."""
        required_types = ["national_id", "address_proof"]

        approved_types = set()
        for doc in documents:
            if doc.status == "approved":
                approved_types.add(doc.document_type)

        missing_types = set(required_types) - approved_types
        is_complete = len(missing_types) == 0

        return {
            "is_complete": is_complete,
            "missing_documents": list(missing_types),
            "approved_documents": list(approved_types)
        }

# Create service instance

kyc_service = KYCService()
