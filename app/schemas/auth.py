from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
import re

class RegisterRequest(BaseModel):
    """Registration request schema (SuperAdmin only can register users)"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    role_ids: list[int] = Field(..., min_items=1, description="At least one role required")
    institution_id: Optional[int] = None  # Required for non-SuperAdmin roles

    @validator('password')
    def validate_password(cls, v):
        """Ensure password meets security requirements"""
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        return v

    @validator('phone')
    def validate_phone(cls, v):
        """Basic phone validation"""
        if v and not re.match(r'^\+?[0-9\s\-()]+$', v):
            raise ValueError('Invalid phone number format')
        return v

class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds

class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""
    refresh_token: str

class TokenData(BaseModel):
    """Token payload data"""
    user_id: int
    email: str
    roles: list[str]
    token_type: str  # "access" or "refresh"
