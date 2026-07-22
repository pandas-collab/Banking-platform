"""Customer schema definitions."""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class CustomerBase(BaseModel):
    """Base customer schema."""
    full_name: Optional[str] = Field(None, max_length=255)
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=500)


class CustomerCreateRequest(CustomerBase):
    """Customer creation request."""
    full_name: str = Field(..., max_length=255)
    date_of_birth: date = Field(...)
    phone_number: str = Field(..., max_length=20)
    address: str = Field(..., max_length=500)

    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format."""
        if not v.startswith('+'):
            raise ValueError('Phone number must start with country code')
        if len(v) < 10 or len(v) > 15:
            raise ValueError('Phone number must be between 10-15 digits')
        return v


class CustomerUpdateRequest(CustomerBase):
    """Customer update request."""
    pass


class CustomerResponse(CustomerBase):
    """Customer response."""
    id: int
    user_id: int
    kyc_status: str
    kyc_level: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CustomerProfileResponse(CustomerResponse):
    """Customer profile response with additional details."""
    verification_notes: Optional[str] = None


class KYCDocumentBase(BaseModel):
    """Base KYC document schema."""
    document_type: str
    file_name: str
    file_path: str


class KYCDocumentResponse(KYCDocumentBase):
    """KYC document response."""
    id: int
    verification_status: str
    uploaded_at: datetime
    verified_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None

    class Config:
        from_attributes = True


class KYCStatusResponse(BaseModel):
    """KYC status response."""
    customer_id: int
    kyc_status: str
    kyc_level: int
    documents: List[KYCDocumentResponse]
    verification_notes: Optional[str] = None
    last_updated: Optional[datetime] = None

    class Config:
        from_attributes = True

class CustomerOnboarding(BaseModel):
    """Customer onboarding data schema"""
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    occupation: Optional[str] = None
    annual_income: Optional[Decimal] = None
    kyc_documents: Optional[List[str]] = None

    class Config:
        from_attributes = True
