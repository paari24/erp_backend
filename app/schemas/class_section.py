from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

# ==================== SECTION SCHEMAS ====================

class SectionCreateRequest(BaseModel):
    """Schema for creating a new section"""
    name: str = Field(..., min_length=1, max_length=50, description="Section name (e.g., 'A', 'B', 'C')")
    capacity: Optional[int] = Field(None, gt=0, le=200, description="Maximum student capacity")
    class_teacher_id: Optional[int] = Field(None, description="Class teacher ID (from staff table)")

    @validator('name')
    def validate_name(cls, v):
        """Trim and validate section name"""
        return v.strip().upper()  # Store section names in uppercase (A, B, C)

class SectionUpdateRequest(BaseModel):
    """Schema for updating a section"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    capacity: Optional[int] = Field(None, gt=0, le=200)
    class_teacher_id: Optional[int] = None

    @validator('name')
    def validate_name(cls, v):
        """Trim and validate section name"""
        if v:
            return v.strip().upper()
        return v

class SectionResponse(BaseModel):
    """Schema for section response"""
    id: int
    class_id: int
    name: str
    capacity: Optional[int] = None
    class_teacher_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==================== CLASS SCHEMAS ====================

class ClassCreateRequest(BaseModel):
    """Schema for creating a new class"""
    institution_id: int = Field(..., gt=0, description="Institution ID")
    academic_year_id: int = Field(..., gt=0, description="Academic year ID")
    name: str = Field(..., min_length=1, max_length=100, description="Class name (e.g., 'LKG', 'Grade 1', 'Class 10')")
    order_no: int = Field(default=0, ge=0, description="Display order (for sorting)")
    is_active: bool = Field(default=True, description="Active status")
    sections: Optional[list[SectionCreateRequest]] = Field(default=[], description="Optional list of sections")

    @validator('name')
    def validate_name(cls, v):
        """Trim class name"""
        return v.strip()

class ClassUpdateRequest(BaseModel):
    """Schema for updating a class"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    order_no: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None

    @validator('name')
    def validate_name(cls, v):
        """Trim class name"""
        if v:
            return v.strip()
        return v

class ClassResponse(BaseModel):
    """Schema for class response"""
    id: int
    institution_id: int
    academic_year_id: int
    name: str
    order_no: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    sections: list[SectionResponse] = []

    class Config:
        from_attributes = True

class ClassListResponse(BaseModel):
    """Schema for paginated class list"""
    total: int
    page: int
    page_size: int
    classes: list[ClassResponse]
