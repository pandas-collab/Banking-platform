if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        
        return v

    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        """Validate password confirmation matches password"""
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v

    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        phone_pattern = r'^\+?1?-?\(?[0-9]{3}\)?-?[0-9]{3}-?[0-9]{4}$'
        if not re.match(phone_pattern, v.replace(' ', '')):
            raise ValueError('Invalid phone number format')
        return v

    @validator('date_of_birth')
    def validate_date_of_birth(cls, v):
        """Validate date of birth format and minimum age"""
        from datetime import datetime
        try:
            birth_date = datetime.strptime(v, '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            if age < 18:
                raise ValueError('Must be at least 18 years old')
        except ValueError as e:
            if 'time data' in str(e):
                raise ValueError('Invalid date format. Use YYYY-MM-DD')
            raise e
        return v

    @validator('terms_accepted')
    def validate_terms_acceptance(cls, v):
        """Validate terms and conditions are accepted"""
        if not v:
            raise ValueError('Terms and conditions must be accepted')
        return v

    @validator('first_name', 'last_name')
    def validate_names(cls, v):
        """Validate name contains only letters and spaces"""
        if not re.match(r'^[a-zA-Z\s]+$', v):
            raise ValueError('Name must contain only letters and spaces')
        return v.strip()

    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePassword123!",
                "confirm_password": "SecurePassword123!",
                "first_name": "John",
                "last_name": "Doe",
                "phone_number": "+1-555-123-4567",
                "date_of_birth": "1990-01-15",
                "terms_accepted": True
            }
        }


class PasswordResetRequest(BaseModel):
    """Schema for password reset request"""
    email: EmailStr = Field(..., description="Email address for password reset")

    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com"
            }
        }


class PasswordReset(BaseModel):
    """Schema for password reset confirmation"""
    token: str = Field(..., description="Password reset token")
    new_password: str = Field(..., min_length=8, description="New password")
    confirm_password: str = Field(..., description="Password confirmation")

    @validator('new_password')
    def validate_password_strength(cls, v):
        """Validate password meets security requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        
        return v

    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        """Validate password confirmation matches password"""
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('Passwords do not match')
        return v

    class Config:
        schema_extra = {
            "example": {
                "token": "abc123def456",
                "new_password": "NewSecurePassword123!",
                "confirm_password": "NewSecurePassword123!"
            }
        }


class PasswordChange(BaseModel):
    """Schema for password change request"""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")
    confirm_password: str = Field(..., description="Password confirmation")

    @validator('new_password')
    def validate_password_strength(cls, v):
        """Validate password meets security requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        
        return v

    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        """Validate password confirmation matches password"""
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('Passwords do not match')
        return v

    @validator('new_password')
    def validate_different_password(cls, v, values, **kwargs):
        """Validate new password is different from current"""
        if 'current_password' in values and v == values['current_password']:
            raise ValueError('New password must be different from current password')
        return v

    class Config:
        schema_extra = {
            "example": {
                "current_password": "OldPassword123!",
                "new_password": "NewSecurePassword123!",
                "confirm_password": "NewSecurePassword123!"
            }
        }


class EmailVerification(BaseModel):
    """Schema for email verification"""
    token: str = Field(..., description="Email verification token")

    class Config:
        schema_extra = {
            "example": {
                "token": "abc123def456ghi789"
            }
        }


class ResendVerification(BaseModel):
    """Schema for resending email verification"""
    email: EmailStr = Field(..., description="Email address to resend verification")

    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com"
            }
        }


class TokenResponse(BaseModel):
    """Schema for token response"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")

    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "token_type": "bearer",
                "expires_in": 3600
            }
        }


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request"""
    refresh_token: str = Field(..., description="Refresh token")

    class Config:
        schema_extra = {
            "example": {
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
            }
        }


class TwoFactorSetup(BaseModel):
    """Schema for two-factor authentication setup"""
    password: str = Field(..., description="Current password for verification")
    totp_code: Optional[str] = Field(None, description="TOTP code for verification")

    class Config:
        schema_extra = {
            "example": {
                "password": "CurrentPassword123!",
                "totp_code": "123456"
            }
        }


class TwoFactorVerification(BaseModel):
    """Schema for two-factor authentication verification"""
    totp_code: str = Field(..., min_length=6, max_length=6, description="TOTP code")

    @validator('totp_code')
    def validate_totp_code(cls, v):
        """Validate TOTP code is numeric and 6 digits"""
        if not v.isdigit():
            raise ValueError('TOTP code must be numeric')
        if len(v) != 6:
            raise ValueError('TOTP code must be 6 digits')
        return v

    class Config:
        schema_extra = {
            "example": {
                "totp_code": "123456"
            }
        }


class TwoFactorDisable(BaseModel):
    """Schema for disabling two-factor authentication"""
    password: str = Field(..., description="Current password for verification")
    totp_code: str = Field(..., min_length=6, max_length=6, description="TOTP code")

    @validator('totp_code')
    def validate_totp_code(cls, v):
        """Validate TOTP code is numeric and 6 digits"""
        if not v.isdigit():
            raise ValueError('TOTP code must be numeric')
        if len(v) != 6:
            raise ValueError('TOTP code must be 6 digits')
        return v

    class Config:
        schema_extra = {
            "example": {
                "password": "CurrentPassword123!",
                "totp_code": "123456"
            }
        }


class LoginResponse(BaseModel):
    """Schema for login response"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user_id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    is_verified: bool = Field(..., description="Email verification status")
    requires_2fa: Optional[bool] = Field(None, description="Two-factor authentication requirement")

    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "token_type": "bearer",
                "expires_in": 3600,
                "user_id": 1,
                "email": "user@example.com",
                "is_verified": True,
                "requires_2fa": False
            }
        }