from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum
import re

class InstitutionTypeEnum(str, Enum):
    """Institution type enum for validation"""
    SCHOOL = "school"
    COLLEGE = "college"
    UNIVERSITY = "university"
    TRAINING_CENTER = "training_center"
    OTHER = "other"

class InstitutionCreateRequest(BaseModel):
    """Schema for creating a new institution"""
    name: str = Field(..., min_length=3, max_length=255, description="Institution name")
    type: InstitutionTypeEnum = Field(default=InstitutionTypeEnum.SCHOOL)
    code: str = Field(..., min_length=2, max_length=50, description="Unique institution code")

    # Contact
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=255)

    # Address
    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)

    # Additional
    logo_url: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    is_active: bool = True

    @validator('code')
    def validate_code(cls, v):
        """Validate institution code - alphanumeric and underscores only"""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Code must contain only letters, numbers, and underscores')
        return v.upper()  # Always store codes in uppercase

    @validator('phone')
    def validate_phone(cls, v):
        """Basic phone validation"""
        if v and not re.match(r'^\+?[0-9\s\-()]+$', v):
            raise ValueError('Invalid phone number format')
        return v

    @validator('website')
    def validate_website(cls, v):
        """Basic URL validation"""
        if v and not re.match(r'^https?://', v):
            raise ValueError('Website must start with http:// or https://')
        return v

class InstitutionUpdateRequest(BaseModel):
    """Schema for updating an existing institution"""
    name: Optional[str] = Field(None, min_length=3, max_length=255)
    type: Optional[InstitutionTypeEnum] = None

    # Contact
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=255)

    # Address
    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)

    # Additional
    logo_url: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    is_active: Optional[bool] = None

    @validator('phone')
    def validate_phone(cls, v):
        """Basic phone validation"""
        if v and not re.match(r'^\+?[0-9\s\-()]+$', v):
            raise ValueError('Invalid phone number format')
        return v

    @validator('website')
    def validate_website(cls, v):
        """Basic URL validation"""
        if v and not re.match(r'^https?://', v):
            raise ValueError('Website must start with http:// or https://')
        return v

class InstitutionResponse(BaseModel):
    """Schema for institution response"""
    id: int
    name: str
    type: str
    code: str

    # Contact
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None

    # Address
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None

    # Additional
    logo_url: Optional[str] = None
    description: Optional[str] = None
    is_active: bool

    # Timestamps
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class InstitutionListResponse(BaseModel):
    """Schema for paginated institution list"""
    total: int
    page: int
    page_size: int
    institutions: list[InstitutionResponse]
