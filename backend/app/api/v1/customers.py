"""
Customer Profile and KYC Management API Endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.crud import customer as customer_crud
from app.services import kyc
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
    KYCDocumentResponse,
    KYCStatusResponse
)
from app.models.user import User
from app.tasks.kyc_tasks import process_kyc_document_task


router = APIRouter()


@router.post("/", response_model=CustomerResponse, status_code=201)
async def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new customer profile"""
    return customer_crud.create(db=db, obj_in=customer)


@router.get("/profile", response_model=CustomerResponse)
def get_customer_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get customer profile"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")
    return customer


@router.put("/profile", response_model=CustomerResponse)
def update_customer_profile(
    profile_update: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update customer profile"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")
    return customer_crud.update_customer_profile(
        db=db, customer_id=customer.id, profile_update=profile_update
    )


@router.post("/kyc/documents", response_model=KYCDocumentResponse, status_code=201)
async def upload_kyc_document(
    file: UploadFile = File(...),
    document_type: str = "identity",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload KYC document"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    # Process document upload
    document_result = await kyc.upload_document(
        customer_id=customer.id,
        file=file,
        document_type=document_type
    )

    # Trigger background processing
    process_kyc_document_task.delay(customer.id, document_result["document_id"])

    return document_result


@router.get("/kyc/documents/{document_id}", response_model=KYCDocumentResponse)
async def get_kyc_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get KYC document details"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    document = await kyc.get_document(customer.id, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.get("/kyc/status", response_model=KYCStatusResponse)
def get_kyc_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get KYC verification status"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return kyc.get_kyc_status(customer.id)


@router.post("/kyc/verify", response_model=KYCStatusResponse)
async def initiate_kyc_verification(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Initiate KYC verification process"""
    customer = customer_crud.get_customer_by_user_id(db=db, user_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    return await kyc.initiate_verification(customer.id)
