"""Customer management and KYC API endpoints."""
import logging
from typing import Any, List, Optional, Dict

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from fastapi import (

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    APIRouter, Depends, HTTPException, File, UploadFile, Form, status
)
from fastapi.responses import JSONResponse

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from sqlalchemy.orm import Session

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

from app.api import deps

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from app.crud.customer import customer as customer_crud

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from app.schemas.customer import (

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    CustomerResponse,
    CustomerUpdateRequest,
    CustomerProfileResponse,
    KYCStatusResponse,
    KYCDocumentResponse
)
from app.services.kyc import KYCService

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from app.tasks.kyc_tasks import process_kyc_document

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer_data: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Create new customer profile"""
    try:
        customer = crud.customer.create(db=db, obj_in=customer_data, user_id=current_user.id)
        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/profile", response_model=CustomerProfileResponse)
async def get_customer_profile(
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
) -> Any:
    """Get customer profile information."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return CustomerProfileResponse(
        id=customer.id,
        user_id=customer.user_id,
        full_name=customer.full_name,
        date_of_birth=customer.date_of_birth,
        phone_number=customer.phone_number,
        address=customer.address,
        kyc_status=customer.kyc_status,
        kyc_level=customer.kyc_level,
        created_at=customer.created_at,
        updated_at=customer.updated_at
    )


@router.put("/profile", response_model=CustomerResponse)
async def update_customer_profile(
    customer_update: CustomerUpdateRequest,
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
) -> Any:
    """Update customer profile information."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    # Update customer
    updated_customer = customer_crud.update(
        db=db,
        db_obj=customer,
        obj_in=customer_update
    )

    logger.info(f"Customer profile updated: {updated_customer.id}")

    return CustomerResponse(
        id=updated_customer.id,
        user_id=updated_customer.user_id,
        full_name=updated_customer.full_name,
        date_of_birth=updated_customer.date_of_birth,
        phone_number=updated_customer.phone_number,
        address=updated_customer.address,
        kyc_status=updated_customer.kyc_status,
        kyc_level=updated_customer.kyc_level,
        created_at=updated_customer.created_at,
        updated_at=updated_customer.updated_at
    )


@router.get("/kyc/status", response_model=KYCStatusResponse)
async def get_kyc_status(
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
) -> Any:
    """Get KYC verification status."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Get KYC documents
    documents = customer_crud.get_kyc_documents(
        db=db, customer_id=customer.id
    )

    return KYCStatusResponse(
        customer_id=customer.id,
        kyc_status=customer.kyc_status,
        kyc_level=customer.kyc_level,
        documents=[
            KYCDocumentResponse(
                id=doc.id,
                document_type=doc.document_type,
                file_name=doc.file_name,
                file_path=doc.file_path,
                verification_status=doc.verification_status,
                uploaded_at=doc.uploaded_at,
                verified_at=doc.verified_at,
                rejection_reason=doc.rejection_reason
            )
            for doc in documents
        ],
        verification_notes=customer.verification_notes,
        last_updated=customer.updated_at
    )


@router.post("/kyc/upload")
async def upload_kyc_document(
    document_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
):
    """Upload KYC document for verification."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Validate file type and size
    kyc_service = KYCService()
    if not kyc_service.validate_document_file(file):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type or size"
        )

    try:
        # Save file and create document record
        file_path = await kyc_service.save_document_file(
            file, customer.id, document_type
        )

        document = customer_crud.create_kyc_document(
            db=db,
            customer_id=customer.id,
            document_type=document_type,
            file_name=file.filename,
            file_path=file_path
        )

        # Start background processing
        process_kyc_document.delay(document.id)

        logger.info(
            f"KYC document uploaded: {document.id} for customer "
            f"{customer.id}"
        )

        return JSONResponse(
            status_code=200,
            content={
                "message": "Document uploaded successfully",
                "document_id": document.id
            }
        )

    except Exception as e:
        logger.error(f"Failed to upload KYC document: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to upload document"
        )


@router.get("/kyc/documents", response_model=List[KYCDocumentResponse])
async def get_kyc_documents(
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
) -> Any:
    """Get all KYC documents for customer."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    documents = customer_crud.get_kyc_documents(
        db=db, customer_id=customer.id
    )

    return [
        KYCDocumentResponse(
            id=doc.id,
            document_type=doc.document_type,
            file_name=doc.file_name,
            file_path=doc.file_path,
            verification_status=doc.verification_status,
            uploaded_at=doc.uploaded_at,
            verified_at=doc.verified_at,
            rejection_reason=doc.rejection_reason
        )
        for doc in documents
    ]


@router.delete("/kyc/documents/{document_id}")
async def delete_kyc_document(
    document_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Any = Depends(deps.get_current_user)
):
    """Delete a KYC document."""
    customer = customer_crud.get_by_user_id(
        db=db, user_id=current_user.id
    )
    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Verify document belongs to customer
    document = customer_crud.get_kyc_document(
        db=db, document_id=document_id
    )
    if not document or document.customer_id != customer.id:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Delete document
    customer_crud.delete_kyc_document(db=db, document_id=document_id)

    logger.info(f"KYC document deleted: {document_id}")

    return JSONResponse(
        status_code=200,
        content={"message": "Document deleted successfully"}
    )

@router.post("/{customer_id}/onboard", response_model=schemas.CustomerResponse)
def onboard_customer(
    customer_id: int,
    onboarding_data: schemas.CustomerOnboarding,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Complete customer onboarding process"""
    try:
        customer = crud.customer.get(db=db, id=customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        # Update customer with onboarding data
        customer = crud.customer.update(db=db, db_obj=customer, obj_in=onboarding_data)

        # Trigger KYC verification
        from app.tasks.kyc_tasks import process_kyc_verification
        process_kyc_verification.delay(customer_id)

        return customer
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
