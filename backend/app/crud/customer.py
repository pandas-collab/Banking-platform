from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.customer import Customer, KYCDocument
from app.schemas.customer import CustomerCreate, CustomerUpdate
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    """Get customer by ID"""
    try:
        return db.query(Customer).filter(Customer.id == customer_id).first()
    except Exception as e:
        logger.error(f"Error fetching customer {customer_id}: {str(e)}")
        return None

def get_customer_by_user_id(db: Session, user_id: int) -> Optional[Customer]:
    """Get customer by user ID"""
    try:
        return db.query(Customer).filter(Customer.user_id == user_id).first()
    except Exception as e:
        logger.error(f"Error fetching customer by user_id {user_id}: {str(e)}")
        return None

def create_customer(db: Session, customer: CustomerCreate) -> Customer:
    """Create new customer"""
    try:
        db_customer = Customer(**customer.dict())
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        logger.info(f"Customer created successfully: {db_customer.id}")
        return db_customer
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating customer: {str(e)}")
        raise e

def update_customer_profile(db: Session, customer_id: int, customer_update: CustomerUpdate) -> Optional[Customer]:
    """Update customer profile"""
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None

        update_data = customer_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(customer, field, value)

        db.commit()
        db.refresh(customer)
        logger.info(f"Customer profile updated successfully: {customer.id}")
        return customer
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating customer profile {customer_id}: {str(e)}")
        raise e

def get_customer_kyc_documents(db: Session, customer_id: int) -> List[KYCDocument]:
    """Get all KYC documents for a customer"""
    try:
        return db.query(KYCDocument).filter(
            KYCDocument.customer_id == customer_id
        ).order_by(KYCDocument.uploaded_at.desc()).all()
    except Exception as e:
        logger.error(f"Error fetching KYC documents for customer {customer_id}: {str(e)}")
        return []

def get_kyc_document(db: Session, document_id: int) -> Optional[KYCDocument]:
    """Get KYC document by ID"""
    try:
        return db.query(KYCDocument).filter(KYCDocument.id == document_id).first()
    except Exception as e:
        logger.error(f"Error fetching KYC document {document_id}: {str(e)}")
        return None

def update_customer_kyc_status(db: Session, customer_id: int, status: str) -> Optional[Customer]:
    """Update customer KYC status"""
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None

        customer.kyc_status = status
        db.commit()
        db.refresh(customer)
        logger.info(f"KYC status updated for customer {customer.id}: {status}")
        return customer
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating KYC status for customer {customer_id}: {str(e)}")
        raise e

def get_customers_by_kyc_status(db: Session, kyc_status: str, skip: int = 0, limit: int = 100) -> List[Customer]:
    """Get customers by KYC status"""
    try:
        return db.query(Customer).filter(
            Customer.kyc_status == kyc_status
        ).offset(skip).limit(limit).all()
    except Exception as e:
        logger.error(f"Error fetching customers by KYC status {kyc_status}: {str(e)}")
        return []
