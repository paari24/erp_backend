from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.academic_year import (
    AcademicYearCreateRequest,
    AcademicYearUpdateRequest,
    AcademicYearResponse,
    AcademicYearListResponse,
    TermCreateRequest,
    TermUpdateRequest,
    TermResponse
)
from app.services.academic_year_service import AcademicYearService, TermService
from app.utils.dependencies import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/academic-years", tags=["Academic Years"])

# ==================== ACADEMIC YEAR ENDPOINTS ====================

@router.post("", response_model=AcademicYearResponse, status_code=status.HTTP_201_CREATED)
def create_academic_year(
    request: AcademicYearCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new academic year (Admin only).

    - **institution_id**: Institution ID
    - **name**: Academic year name (e.g., "2024-2025")
    - **start_date**: Academic year start date
    - **end_date**: Academic year end date (must be after start_date)
    - **is_active**: Set as active academic year (only one active per institution)
    - **terms**: Optional list of terms/semesters
    """
    return AcademicYearService.create_academic_year(db, request)

@router.get("", response_model=AcademicYearListResponse)
def get_all_academic_years(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    institution_id: Optional[int] = Query(None, description="Filter by institution ID"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all academic years with pagination and filters.
    Accessible by all authenticated users.

    - **skip**: Pagination offset (default: 0)
    - **limit**: Page size (default: 100, max: 1000)
    - **institution_id**: Filter by institution (optional)
    - **is_active**: Filter by active status (optional)
    """
    return AcademicYearService.get_all_academic_years(db, skip, limit, institution_id, is_active)

@router.get("/active/{institution_id}", response_model=AcademicYearResponse)
def get_active_academic_year(
    institution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get the currently active academic year for an institution.
    Returns 404 if no active year found.
    """
    year = AcademicYearService.get_active_year_for_institution(db, institution_id)
    if not year:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active academic year found for institution {institution_id}"
        )
    return year

@router.get("/{year_id}", response_model=AcademicYearResponse)
def get_academic_year(
    year_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get academic year details by ID (includes terms).
    Accessible by all authenticated users.
    """
    return AcademicYearService.get_academic_year_by_id(db, year_id)

@router.put("/{year_id}", response_model=AcademicYearResponse)
def update_academic_year(
    year_id: int,
    request: AcademicYearUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update academic year details (Admin only).

    Only provided fields will be updated.
    Setting is_active=true will deactivate other years for the same institution.
    """
    return AcademicYearService.update_academic_year(db, year_id, request)

@router.delete("/{year_id}")
def delete_academic_year(
    year_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete academic year (Admin only).

    This will cascade delete all associated terms.
    """
    return AcademicYearService.delete_academic_year(db, year_id)

# ==================== TERM ENDPOINTS ====================

@router.post("/{year_id}/terms", response_model=TermResponse, status_code=status.HTTP_201_CREATED)
def create_term(
    year_id: int,
    request: TermCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new term for an academic year (Admin only).

    - **name**: Term name (e.g., "Term 1", "Semester 1")
    - **start_date**: Term start date (must be within academic year)
    - **end_date**: Term end date (must be within academic year and after start_date)
    """
    return TermService.create_term(db, year_id, request)

@router.get("/{year_id}/terms", response_model=list[TermResponse])
def get_terms(
    year_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all terms for an academic year.
    Accessible by all authenticated users.
    """
    return TermService.get_terms_by_year(db, year_id)

@router.put("/terms/{term_id}", response_model=TermResponse)
def update_term(
    term_id: int,
    request: TermUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update term details (Admin only).

    Only provided fields will be updated.
    Term dates must remain within academic year dates.
    """
    return TermService.update_term(db, term_id, request)

@router.delete("/terms/{term_id}")
def delete_term(
    term_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete a term (Admin only).
    """
    return TermService.delete_term(db, term_id)
