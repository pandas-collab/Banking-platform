from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

class CustomerCreate(BaseModel):
    """Schema for creating a new customer"""
    first_name: str
    last_name: str
    email: str
    phone: str
    date_of_birth: str
    address: str
    city: str
    state: str
    postal_code: str
    country: str = "US"
    
    class Config:
        schema_extra = {
            "example": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+1234567890",
                "date_of_birth": "1990-01-01",
                "address": "123 Main St",
                "city": "Anytown",
                "state": "CA",
                "postal_code": "12345",
                "country": "US"
            }
        }

class AddressBase(BaseModel):
    street: str = Field(..., min_length=1, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    postal_code: str = Field(..., min_length=1, max_length=20)
    country: str = Field(..., min_length=1, max_length=100)

class AddressRequest(AddressBase):
    pass

class AddressResponse(AddressBase):
    pass

class CustomerUpdateRequest(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, min_length=10, max_length=20)
    address: Optional[AddressRequest] = None

class CustomerResponse(BaseModel):
    customer_id: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str]
    address: Optional[AddressResponse]
    kyc_status: str

    class Config:
        from_attributes = True

class KYCDocumentUpload(BaseModel):
    document_type: str = Field(..., regex="^(identity|address|income|employment)$")

class DocumentResponse(BaseModel):
    document_id: str
    document_type: str
    filename: str
    status: str
    uploaded_at: datetime
    verification_notes: Optional[str] = None

    class Config:
        from_attributes = True

class KYCStatusResponse(BaseModel):
    status: str
    documents: List[DocumentResponse]
    verification_date: Optional[datetime] = None
    verification_notes: Optional[str] = None

    class Config:
        from_attributes = True
