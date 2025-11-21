from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum

class AssignmentTypeEnum(str, Enum):
    """Assignment type enum for validation"""
    PRIMARY = "primary"
    ASSISTANT = "assistant"

# ==================== SUBJECT SCHEMAS ====================

class SubjectCreateRequest(BaseModel):
    """Schema for creating a new subject"""
    name: str = Field(..., min_length=1, max_length=100, description="Subject name (e.g., 'Mathematics')")
    code: Optional[str] = Field(None, min_length=1, max_length=20, description="Subject code (e.g., 'MATH01')")
    description: Optional[str] = None
    is_active: bool = Field(default=True, description="Active status")

    @validator('name')
    def validate_name(cls, v):
        """Trim subject name"""
        return v.strip()

    @validator('code')
    def validate_code(cls, v):
        """Trim and uppercase subject code"""
        if v:
            return v.strip().upper()
        return v

class SubjectUpdateRequest(BaseModel):
    """Schema for updating a subject"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    code: Optional[str] = Field(None, min_length=1, max_length=20)
    description: Optional[str] = None
    is_active: Optional[bool] = None

    @validator('name')
    def validate_name(cls, v):
        """Trim subject name"""
        if v:
            return v.strip()
        return v

    @validator('code')
    def validate_code(cls, v):
        """Trim and uppercase subject code"""
        if v:
            return v.strip().upper()
        return v

class SubjectResponse(BaseModel):
    """Schema for subject response"""
    id: int
    name: str
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SubjectListResponse(BaseModel):
    """Schema for paginated subject list"""
    total: int
    page: int
    page_size: int
    subjects: list[SubjectResponse]

# ==================== CLASS SUBJECT MAPPING SCHEMAS ====================

class ClassSubjectCreateRequest(BaseModel):
    """Schema for mapping subject to class"""
    class_id: int = Field(..., gt=0, description="Class ID")
    subject_id: int = Field(..., gt=0, description="Subject ID")
    is_optional: bool = Field(default=False, description="Is this an optional/elective subject?")

class ClassSubjectResponse(BaseModel):
    """Schema for class-subject mapping response"""
    id: int
    class_id: int
    subject_id: int
    is_optional: bool
    created_at: datetime
    updated_at: datetime
    subject: SubjectResponse

    class Config:
        from_attributes = True

class ClassSubjectListResponse(BaseModel):
    """Schema for list of class-subject mappings"""
    total: int
    class_subjects: list[ClassSubjectResponse]

# ==================== SUBJECT TEACHER ASSIGNMENT SCHEMAS ====================

class SubjectTeacherCreateRequest(BaseModel):
    """Schema for assigning teacher to subject"""
    class_id: int = Field(..., gt=0, description="Class ID")
    subject_id: int = Field(..., gt=0, description="Subject ID")
    teacher_id: Optional[int] = Field(None, gt=0, description="Teacher ID (from staff table)")
    assignment_type: AssignmentTypeEnum = Field(default=AssignmentTypeEnum.PRIMARY, description="Primary or Assistant")

class SubjectTeacherUpdateRequest(BaseModel):
    """Schema for updating subject-teacher assignment"""
    teacher_id: Optional[int] = Field(None, gt=0)
    assignment_type: Optional[AssignmentTypeEnum] = None

class SubjectTeacherResponse(BaseModel):
    """Schema for subject-teacher assignment response"""
    id: int
    class_id: int
    subject_id: int
    teacher_id: Optional[int] = None
    assignment_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    subject: SubjectResponse

    class Config:
        from_attributes = True

class SubjectTeacherListResponse(BaseModel):
    """Schema for list of subject-teacher assignments"""
    total: int
    subject_teachers: list[SubjectTeacherResponse]
