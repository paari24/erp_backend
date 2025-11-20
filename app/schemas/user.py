from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

class RoleResponse(BaseModel):
    """Role response schema"""
    id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    """User response schema (excludes password)"""
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    is_active: bool
    is_verified: bool
    institution_id: Optional[int] = None
    roles: list[RoleResponse] = []
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True
