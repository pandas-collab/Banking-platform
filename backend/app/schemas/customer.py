"""
Customer Pydantic schemas
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, validator


class CustomerBase(BaseModel):
    """Base customer schema"""
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    date_of_birth: Optional[datetime] = None


class CustomerCreate(CustomerBase):
    """Customer creation schema"""
    pass


class CustomerUpdate(BaseModel):
    """Customer update schema"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None


class CustomerResponse(CustomerBase):
    """Customer response schema"""
    id: int
    user_id: int
    kyc_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class KYCDocumentBase(BaseModel):
    """Base KYC document schema"""
    document_type: str
    status: str


class KYCDocumentResponse(KYCDocumentBase):
    """KYC document response schema"""
    document_id: str
    customer_id: int
    file_path: str
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    extracted_data: Optional[Dict[str, Any]] = None


class KYCStatusResponse(BaseModel):
    """KYC status response schema"""
    customer_id: int
    status: str
    documents: List[KYCDocumentResponse]
    verification_date: Optional[datetime] = None
    remarks: Optional[str] = None
