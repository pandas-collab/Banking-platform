from typing import List
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.customer import Customer
from app.crud import customer as crud_customer
from app.schemas.customer import (
    CustomerResponse,
    CustomerUpdateRequest,
    KYCDocumentUpload,
    KYCStatusResponse,
    DocumentResponse,
    AddressResponse
)
from app.services.kyc import KYCService
from app.tasks.kyc_tasks import process_kyc_document
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_current_customer(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Customer:
    """Get current customer from authenticated user"""
    customer = crud_customer.get_customer_by_user_id(db, current_user.id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )
    return customer

@router.get("/profile", response_model=CustomerResponse)
async def get_customer_profile(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get customer profile information"""
    try:
        # Build address response
        address = None
        if customer.street:
            address = AddressResponse(
                street=customer.street or "",
                city=customer.city or "",
                state=customer.state or "",
                postal_code=customer.postal_code or "",
                country=customer.country or ""
            )

        return CustomerResponse(
            customer_id=customer.id,
            first_name=customer.first_name,
            last_name=customer.last_name,
            email=customer.email,
            phone=customer.phone,
            address=address,
            kyc_status=customer.kyc_status
        )

    except Exception as e:
        logger.error(f"Error fetching customer profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch customer profile"
        )

@router.put("/profile", response_model=dict)
async def update_customer_profile(
    customer_update: CustomerUpdateRequest,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Update customer profile information"""
    try:
        updated_customer = crud_customer.update_customer_profile(
            db, customer, customer_update
        )

        if not updated_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update customer profile"
            )

        # Build address response
        address = None
        if updated_customer.street:
            address = AddressResponse(
                street=updated_customer.street or "",
                city=updated_customer.city or "",
                state=updated_customer.state or "",
                postal_code=updated_customer.postal_code or "",
                country=updated_customer.country or ""
            )

        customer_response = CustomerResponse(
            customer_id=updated_customer.id,
            first_name=updated_customer.first_name,
            last_name=updated_customer.last_name,
            email=updated_customer.email,
            phone=updated_customer.phone,
            address=address,
            kyc_status=updated_customer.kyc_status
        )

        return {
            "message": "Customer profile updated successfully",
            "customer": customer_response
        }

    except Exception as e:
        logger.error(f"Error updating customer profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update customer profile"
        )

@router.post("/kyc/upload", response_model=dict)
async def upload_kyc_document(
    document_type: str,
    file: UploadFile = File(...),
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Upload KYC document for verification"""
    try:
        # Validate document type
        valid_types = ["identity", "address", "income", "employment"]
        if document_type not in valid_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid document type. Must be one of: {', '.join(valid_types)}"
            )

        # Initialize KYC service
        kyc_service = KYCService()

        # Validate and process document upload
        document = await kyc_service.upload_document(
            db, customer.id, document_type, file
        )

        if not document:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to upload document"
            )

        # Trigger background processing
        process_kyc_document.delay(document.id)

        return {
            "document_id": document.id,
            "status": document.status,
            "message": "Document uploaded successfully and queued for verification"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading KYC document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload KYC document"
        )

@router.get("/kyc/status", response_model=KYCStatusResponse)
async def get_kyc_status(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get KYC verification status and documents"""
    try:
        # Fetch KYC documents
        documents = crud_customer.get_kyc_documents(db, customer.id)

        # Build document responses
        document_responses = []
        for doc in documents:
            document_responses.append(DocumentResponse(
                document_id=doc.id,
                document_type=doc.document_type,
                filename=doc.filename,
                status=doc.status,
                uploaded_at=doc.uploaded_at,
                verification_notes=doc.verification_notes
            ))

        return KYCStatusResponse(
            status=customer.kyc_status,
            documents=document_responses,
            verification_date=customer.kyc_verified_at,
            verification_notes=customer.kyc_notes
        )

    except Exception as e:
        logger.error(f"Error fetching KYC status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch KYC status"
        )

@router.get("/kyc/documents", response_model=List[DocumentResponse])
async def get_kyc_documents(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Get all KYC documents for the customer"""
    try:
        documents = crud_customer.get_kyc_documents(db, customer.id)

        return [
            DocumentResponse(
                document_id=doc.id,
                document_type=doc.document_type,
                filename=doc.filename,
                status=doc.status,
                uploaded_at=doc.uploaded_at,
                verification_notes=doc.verification_notes
            )
            for doc in documents
        ]

    except Exception as e:
        logger.error(f"Error fetching KYC documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch KYC documents"
        )

@router.delete("/kyc/documents/{document_id}", response_model=dict)
async def delete_kyc_document(
    document_id: str,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    """Delete a KYC document (only if pending)"""
    try:
        # Get document and verify ownership
        document = crud_customer.get_kyc_document_by_id(db, document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        if document.customer_id != customer.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this document"
            )

        if document.status != "PENDING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only delete pending documents"
            )

        # Initialize KYC service to handle file deletion
        kyc_service = KYCService()
        success = await kyc_service.delete_document(db, document)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete document"
            )

        return {"message": "Document deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting KYC document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document"
        )


@router.put("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update customer profile by ID (admin/manager only)"""
    # Check if current user has permission to update other customers
    if current_user.role not in ['admin', 'manager']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update customer profiles"
        )

    # Get the customer to update
    customer = crud_customer.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    # Update the customer
    updated_customer = crud_customer.update_customer(db, customer_id, customer_update)

    # Prepare address response
    address = AddressResponse(
        street=updated_customer.street or "",
        city=updated_customer.city or "",
        state=updated_customer.state or "",
        postal_code=updated_customer.postal_code or "",
        country=updated_customer.country or ""
    )

    return CustomerResponse(
        customer_id=updated_customer.id,
        first_name=updated_customer.first_name,
        last_name=updated_customer.last_name,
        email=updated_customer.email,
        phone=updated_customer.phone,
        address=address,
        kyc_status=updated_customer.kyc_status,
        created_at=updated_customer.created_at,
        updated_at=updated_customer.updated_at
    )

@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer_profile(
    customer_id: int,
    customer_data: CustomerUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update customer profile by ID (admin/employee only)"""
    if current_user.role not in ["admin", "employee"]:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to update customer profiles"
        )

    # Get existing customer
    customer = crud_customer.get_customer_by_id(db, customer_id=customer_id)
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Update customer
    updated_customer = crud_customer.update_customer(
        db,
        customer_id=customer_id,
        customer_update=customer_data
    )

    return CustomerResponse(
        id=updated_customer.id,
        user_id=updated_customer.user_id,
        first_name=updated_customer.first_name,
        last_name=updated_customer.last_name,
        date_of_birth=updated_customer.date_of_birth,
        phone_number=updated_customer.phone_number,
        address=updated_customer.address,
        kyc_status=updated_customer.kyc_status,
        created_at=updated_customer.created_at,
        updated_at=updated_customer.updated_at
    )
