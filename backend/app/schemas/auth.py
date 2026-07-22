"""
Authentication request/response schemas using Pydantic
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator
import re

"""Login request schema"""
email: EmailStr = Field(..., description="User email address")
password: str = Field(..., min_length=1, description="User password")

remember_me: Optional[bool] = Field(False, description="Remember me option")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }
    )


class RegisterRequest(BaseModel):
    """Registration request schema"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")
    username: str
    password: str
    phone: str = Field(..., description="Phone number")

    @validator('password')
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')

        if not re.search(r'[A-Z]', v):
        email: str

        if not re.search(r'[a-z]', v):
    password: str

        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')

        return v

    @validator('phone')
    def validate_phone(cls, v):
        """Validate phone number format"""
        # Remove spaces, dashes, parentheses
        phone_clean = re.sub(r'[\s\-\(\)]', '', v)

        # Check if it matches common phone patterns
        if not re.match(r'^\+?[\d]{10,15}$', phone_clean):
            raise ValueError('Invalid phone number format')

        return phone_clean

    @validator('first_name', 'last_name')
    def validate_name(cls, v):
        """Validate name contains only letters and spaces"""
        if not re.match(r'^[a-zA-Z\s]+$', v.strip()):

            raise ValueError('Name must contain only letters and spaces')

        return v.strip().title()



class ForgotPasswordRequest(BaseModel):
    """Forgot password request schema"""
    email: EmailStr = Field(..., description="User email address")


class ResetPasswordRequest(BaseModel):
    """Reset password request schema"""
    token: str = Field(..., description="Password reset token")
    new_password: str = Field(..., min_length=8, description="New password")

    @validator('new_password')
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')

        if not re.search(r'[A-Z]', v):

    user_id: int

        if not re.search(r'[a-z]', v):
    token_type: str

        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')

        return v


class UserResponse(BaseModel):
    """User response schema"""

    user_id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    phone: str = Field(..., description="Phone number")
    is_active: bool = Field(..., description="User active status")

    role: str = Field(..., description="User role")
    created_at: str = Field(..., description="Creation timestamp")

    class Config:

        from_attributes = True


class LoginResponse(BaseModel):
    """Login response schema"""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    user: UserResponse = Field(..., description="User information")

    token_type: str = Field(default="bearer", description="Token type")



class RegisterResponse(BaseModel):

class RefreshTokenResponse(BaseModel):
    """Refresh token response schema"""
    access_token: str = Field(..., description="New JWT access token")
    refresh_token: str = Field(..., description="New JWT refresh token")


class LogoutResponse(MessageResponse):
    """Logout response schema"""

    pass


class ForgotPasswordResponse(MessageResponse):
    """Forgot password response schema"""
    pass


class ResetPasswordResponse(MessageResponse):
    """Reset password response schema"""
    pass


class TokenPayload(BaseModel):
    """Token payload schema"""
    sub: str = Field(..., description="Subject (user ID)")
    exp: int = Field(..., description="Expiration timestamp")
    iat: int = Field(..., description="Issued at timestamp")
    type: str = Field(..., description="Token type")
    email: Optional[str] = Field(None, description="User email")
    role: Optional[str] = Field(None, description="User role")
