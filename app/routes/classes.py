from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.class_section import (
    ClassCreateRequest,
    ClassUpdateRequest,
    ClassResponse,
    ClassListResponse,
    SectionCreateRequest,
    SectionUpdateRequest,
    SectionResponse
)
from app.services.class_section_service import ClassService, SectionService
from app.utils.dependencies import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/classes", tags=["Classes & Sections"])

# ==================== CLASS ENDPOINTS ====================

@router.post("", response_model=ClassResponse, status_code=status.HTTP_201_CREATED)
def create_class(
    request: ClassCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new class (Admin only).

    - **institution_id**: Institution ID
    - **academic_year_id**: Academic year ID (must belong to the institution)
    - **name**: Class name (e.g., "LKG", "Grade 1", "Class 10")
    - **order_no**: Display order for sorting (default: 0)
    - **is_active**: Active status (default: true)
    - **sections**: Optional list of sections to create
    """
    return ClassService.create_class(db, request)

@router.get("", response_model=ClassListResponse)
def get_all_classes(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    institution_id: Optional[int] = Query(None, description="Filter by institution ID"),
    academic_year_id: Optional[int] = Query(None, description="Filter by academic year ID"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all classes with pagination and filters.
    Accessible by all authenticated users.

    - **skip**: Pagination offset (default: 0)
    - **limit**: Page size (default: 100, max: 1000)
    - **institution_id**: Filter by institution (optional)
    - **academic_year_id**: Filter by academic year (optional)
    - **is_active**: Filter by active status (optional)
    """
    return ClassService.get_all_classes(db, skip, limit, institution_id, academic_year_id, is_active)

@router.get("/{class_id}", response_model=ClassResponse)
def get_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get class details by ID (includes sections).
    Accessible by all authenticated users.
    """
    return ClassService.get_class_by_id(db, class_id)

@router.put("/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: int,
    request: ClassUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update class details (Admin only).

    Only provided fields will be updated.
    """
    return ClassService.update_class(db, class_id, request)

@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete class (Admin only).

    This will cascade delete all associated sections.
    """
    return ClassService.delete_class(db, class_id)

# ==================== SECTION ENDPOINTS ====================

@router.post("/{class_id}/sections", response_model=SectionResponse, status_code=status.HTTP_201_CREATED)
def create_section(
    class_id: int,
    request: SectionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new section for a class (Admin only).

    - **name**: Section name (e.g., "A", "B", "C") - will be uppercased
    - **capacity**: Optional maximum student capacity
    - **class_teacher_id**: Optional class teacher ID
    """
    return SectionService.create_section(db, class_id, request)

@router.get("/{class_id}/sections", response_model=list[SectionResponse])
def get_sections(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all sections for a class.
    Accessible by all authenticated users.
    """
    return SectionService.get_sections_by_class(db, class_id)

@router.put("/sections/{section_id}", response_model=SectionResponse)
def update_section(
    section_id: int,
    request: SectionUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update section details (Admin only).

    Only provided fields will be updated.
    """
    return SectionService.update_section(db, section_id, request)

@router.delete("/sections/{section_id}")
def delete_section(
    section_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete a section (Admin only).
    """
    return SectionService.delete_section(db, section_id)
