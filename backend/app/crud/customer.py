from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.customer import Customer, KYCDocument
from app.schemas.customer import CustomerUpdateRequest, AddressRequest
import uuid
import logging

logger = logging.getLogger(__name__)

def get_customer_by_id(db: Session, customer_id: str) -> Optional[Customer]:
    """Get customer by ID"""
    try:
        return db.query(Customer).filter(Customer.id == customer_id).first()
    except Exception as e:
        logger.error(f"Error fetching customer {customer_id}: {str(e)}")
        return None

def get_customer_by_user_id(db: Session, user_id: str) -> Optional[Customer]:
    """Get customer by user ID"""
    try:
        return db.query(Customer).filter(Customer.user_id == user_id).first()
    except Exception as e:
        logger.error(f"Error fetching customer by user_id {user_id}: {str(e)}")
        return None

def update_customer_profile(
    db: Session,
    customer: Customer,
    customer_update: CustomerUpdateRequest
) -> Optional[Customer]:
    """Update customer profile information"""
    try:
        update_data = customer_update.dict(exclude_unset=True)

        # Handle address update separately
        address_data = update_data.pop('address', None)

        # Update basic customer fields
        for field, value in update_data.items():
            if hasattr(customer, field):
                setattr(customer, field, value)

        # Update address if provided
        if address_data:
            for field, value in address_data.items():
                setattr(customer, field, value)

        customer.updated_at = db.execute("SELECT NOW()").scalar()
        db.commit()
        db.refresh(customer)

        logger.info(f"Customer profile updated successfully: {customer.id}")
        return customer

    except Exception as e:
        db.rollback()
        logger.error(f"Error updating customer profile {customer.id}: {str(e)}")
        return None

def create_kyc_document(
    db: Session,
    customer_id: str,
    document_type: str,
    filename: str,
    file_path: str,
    file_size: int
) -> Optional[KYCDocument]:
    """Create a new KYC document record"""
    try:
        document = KYCDocument(
            id=str(uuid.uuid4()),
            customer_id=customer_id,
            document_type=document_type,
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            status="PENDING",
            uploaded_at=db.execute("SELECT NOW()").scalar()
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        logger.info(f"KYC document created: {document.id} for customer {customer_id}")
        return document

    except Exception as e:
        db.rollback()
        logger.error(f"Error creating KYC document for customer {customer_id}: {str(e)}")
        return None

def get_kyc_documents(db: Session, customer_id: str) -> List[KYCDocument]:
    """Get all KYC documents for a customer"""
    try:
        return db.query(KYCDocument).filter(
            KYCDocument.customer_id == customer_id
        ).order_by(KYCDocument.uploaded_at.desc()).all()
    except Exception as e:
        logger.error(f"Error fetching KYC documents for customer {customer_id}: {str(e)}")
        return []

def get_kyc_document_by_id(db: Session, document_id: str) -> Optional[KYCDocument]:
    """Get KYC document by ID"""
    try:
        return db.query(KYCDocument).filter(KYCDocument.id == document_id).first()
    except Exception as e:
        logger.error(f"Error fetching KYC document {document_id}: {str(e)}")
        return None

def update_kyc_status(
    db: Session,
    customer: Customer,
    status: str,
    verification_notes: Optional[str] = None
) -> Optional[Customer]:
    """Update customer KYC status"""
    try:
        customer.kyc_status = status
        customer.updated_at = db.execute("SELECT NOW()").scalar()

        if status == "APPROVED":
            customer.kyc_verified_at = db.execute("SELECT NOW()").scalar()

        if verification_notes:
            customer.kyc_notes = verification_notes

        db.commit()
        db.refresh(customer)

        logger.info(f"KYC status updated for customer {customer.id}: {status}")
        return customer

    except Exception as e:
        db.rollback()
        logger.error(f"Error updating KYC status for customer {customer.id}: {str(e)}")
        return None

def update_kyc_document_status(
    db: Session,
    document: KYCDocument,
    status: str,
    verification_notes: Optional[str] = None
) -> Optional[KYCDocument]:
    """Update KYC document status"""
    try:
        document.status = status
        document.verified_at = db.execute("SELECT NOW()").scalar()

        if verification_notes:
            document.verification_notes = verification_notes

        db.commit()
        db.refresh(document)

        logger.info(f"KYC document status updated: {document.id} -> {status}")
        return document

    except Exception as e:
        db.rollback()
        logger.error(f"Error updating KYC document status {document.id}: {str(e)}")
        return None

def get_pending_kyc_customers(db: Session, limit: int = 50) -> List[Customer]:
    """Get customers with pending KYC verification"""
    try:
        return db.query(Customer).filter(
            Customer.kyc_status.in_(["PENDING", "UNDER_REVIEW"])
        ).limit(limit).all()
    except Exception as e:
        logger.error(f"Error fetching pending KYC customers: {str(e)}")
        return []
