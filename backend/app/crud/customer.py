"""Customer CRUD operations."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.crud.base import CRUDBase
from app.models.customer import Customer, KYCDocument
from app.schemas.customer import (
    CustomerCreateRequest, CustomerUpdateRequest
)


class CRUDCustomer(CRUDBase[Customer, CustomerCreateRequest,
                             CustomerUpdateRequest]):
    """Customer CRUD operations."""

    def get_by_user_id(self, db: Session,
                       user_id: int) -> Optional[Customer]:
        """Get customer by user ID."""
        return db.query(self.model).filter(
            self.model.user_id == user_id
        ).first()

    def get_by_phone_number(self, db: Session,
                            phone_number: str) -> Optional[Customer]:
        """Get customer by phone number."""
        return db.query(self.model).filter(
            self.model.phone_number == phone_number
        ).first()

    def update_kyc_status(self, db: Session, customer_id: int,
                          kyc_status: str, kyc_level: int = None,
                          verification_notes: str = None) -> Customer:
        """Update customer KYC status."""
        customer = self.get(db=db, id=customer_id)
        if customer:
            customer.kyc_status = kyc_status
            if kyc_level is not None:
                customer.kyc_level = kyc_level
            if verification_notes is not None:
                customer.verification_notes = verification_notes

            db.commit()
            db.refresh(customer)

        return customer

    def create_kyc_document(self, db: Session, customer_id: int,
                            document_type: str, file_name: str,
                            file_path: str) -> KYCDocument:
        """Create KYC document record."""
        document = KYCDocument(
            customer_id=customer_id,
            document_type=document_type,
            file_name=file_name,
            file_path=file_path,
            verification_status="pending"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    def get_kyc_documents(self, db: Session,
                          customer_id: int) -> List[KYCDocument]:
        """Get all KYC documents for customer."""
        return db.query(KYCDocument).filter(
            KYCDocument.customer_id == customer_id
        ).order_by(KYCDocument.uploaded_at.desc()).all()

    def get_kyc_document(self, db: Session,
                         document_id: int) -> Optional[KYCDocument]:
        """Get KYC document by ID."""
        return db.query(KYCDocument).filter(
            KYCDocument.id == document_id
        ).first()

    def update_kyc_document(self, db: Session, document_id: int,
                            verification_status: str,
                            rejection_reason: str = None) -> KYCDocument:
        """Update KYC document verification status."""
        document = self.get_kyc_document(db=db, document_id=document_id)
        if document:
            document.verification_status = verification_status
            if rejection_reason:
                document.rejection_reason = rejection_reason

            db.commit()
            db.refresh(document)

        return document

    def delete_kyc_document(self, db: Session, document_id: int) -> bool:
        """Delete KYC document."""
        document = self.get_kyc_document(db=db, document_id=document_id)
        if document:
            db.delete(document)
            db.commit()
            return True
        return False

    def get_customers_by_kyc_status(self, db: Session,
                                    kyc_status: str) -> List[Customer]:
        """Get customers by KYC status."""
        return db.query(self.model).filter(
            self.model.kyc_status == kyc_status
        ).all()

    def search_customers(self, db: Session, search_term: str,
                         limit: int = 50) -> List[Customer]:
        """Search customers by name or phone number."""
        return db.query(self.model).filter(
            self.model.full_name.ilike(f"%{search_term}%") |
            self.model.phone_number.ilike(f"%{search_term}%")
        ).limit(limit).all()


customer = CRUDCustomer(Customer)
