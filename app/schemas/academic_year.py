from pydantic import BaseModel, Field, validator
from datetime import date, datetime
from typing import Optional

# ==================== TERM SCHEMAS ====================

class TermCreateRequest(BaseModel):
    """Schema for creating a new term"""
    name: str = Field(..., min_length=1, max_length=100, description="Term name (e.g., 'Term 1', 'Semester 1')")
    start_date: date = Field(..., description="Term start date")
    end_date: date = Field(..., description="Term end date")

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        """Ensure end_date is after start_date"""
        if 'start_date' in values and end_date <= values['start_date']:
            raise ValueError('end_date must be after start_date')
        return end_date

class TermUpdateRequest(BaseModel):
    """Schema for updating a term"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        """Ensure end_date is after start_date if both provided"""
        if end_date and 'start_date' in values and values['start_date']:
            if end_date <= values['start_date']:
                raise ValueError('end_date must be after start_date')
        return end_date

class TermResponse(BaseModel):
    """Schema for term response"""
    id: int
    academic_year_id: int
    name: str
    start_date: date
    end_date: date
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==================== ACADEMIC YEAR SCHEMAS ====================

class AcademicYearCreateRequest(BaseModel):
    """Schema for creating a new academic year"""
    institution_id: int = Field(..., gt=0, description="Institution ID")
    name: str = Field(..., min_length=1, max_length=100, description="Academic year name (e.g., '2024-2025')")
    start_date: date = Field(..., description="Academic year start date")
    end_date: date = Field(..., description="Academic year end date")
    is_active: bool = Field(default=False, description="Set as active academic year")
    terms: Optional[list[TermCreateRequest]] = Field(default=[], description="Optional list of terms")

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        """Ensure end_date is after start_date"""
        if 'start_date' in values and end_date <= values['start_date']:
            raise ValueError('end_date must be after start_date')
        return end_date

    @validator('name')
    def validate_name_format(cls, v):
        """Validate academic year name format (e.g., 2024-2025)"""
        # Allow formats like "2024-2025" or "2024" or "AY 2024-25"
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()

class AcademicYearUpdateRequest(BaseModel):
    """Schema for updating an academic year"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        """Ensure end_date is after start_date if both provided"""
        if end_date and 'start_date' in values and values['start_date']:
            if end_date <= values['start_date']:
                raise ValueError('end_date must be after start_date')
        return end_date

class AcademicYearResponse(BaseModel):
    """Schema for academic year response"""
    id: int
    institution_id: int
    name: str
    start_date: date
    end_date: date
    is_active: bool
    created_at: datetime
    updated_at: datetime
    terms: list[TermResponse] = []

    class Config:
        from_attributes = True

class AcademicYearListResponse(BaseModel):
    """Schema for paginated academic year list"""
    total: int
    page: int
    page_size: int
    academic_years: list[AcademicYearResponse]
