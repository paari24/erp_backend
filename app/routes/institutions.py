from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.institution import (
    InstitutionCreateRequest,
    InstitutionUpdateRequest,
    InstitutionResponse,
    InstitutionListResponse
)
from app.services.institution_service import InstitutionService
from app.utils.dependencies import get_current_user, require_super_admin, require_admin, require_staff
from app.models.user import User

router = APIRouter(prefix="/institutions", tags=["Institutions"])

@router.post("", response_model=InstitutionResponse, status_code=status.HTTP_201_CREATED)
def create_institution(
    request: InstitutionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Create a new institution (SuperAdmin only).

    - **name**: Institution name (3-255 characters)
    - **type**: school, college, university, training_center, or other
    - **code**: Unique institution code (alphanumeric + underscores)
    - **email**: Contact email (optional)
    - **phone**: Contact phone (optional)
    - **address fields**: Full address (optional)
    - **logo_url**: URL to institution logo (optional)
    - **description**: Additional details (optional)
    - **is_active**: Active status (default: true)
    """
    return InstitutionService.create_institution(db, request)

@router.get("", response_model=InstitutionListResponse)
def get_all_institutions(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search by name or code"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_staff)
):
    """
    Get all institutions with pagination and filters.
    Accessible by SuperAdmin, Admin, and Staff.

    - **skip**: Pagination offset (default: 0)
    - **limit**: Page size (default: 100, max: 1000)
    - **is_active**: Filter by active status (optional)
    - **search**: Search by institution name or code (optional)
    """
    return InstitutionService.get_all_institutions(db, skip, limit, is_active, search)

@router.get("/{institution_id}", response_model=InstitutionResponse)
def get_institution(
    institution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_staff)
):
    """
    Get institution details by ID.
    Accessible by SuperAdmin, Admin, and Staff.
    """
    return InstitutionService.get_institution_by_id(db, institution_id)

@router.put("/{institution_id}", response_model=InstitutionResponse)
def update_institution(
    institution_id: int,
    request: InstitutionUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update institution details.
    Accessible by SuperAdmin and Admin.

    Only provided fields will be updated.
    """
    return InstitutionService.update_institution(db, institution_id, request)

@router.delete("/{institution_id}")
def delete_institution(
    institution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Soft delete (deactivate) an institution.
    SuperAdmin only.

    This sets is_active to false instead of deleting the record.
    """
    return InstitutionService.delete_institution(db, institution_id)

@router.post("/{institution_id}/activate", response_model=InstitutionResponse)
def activate_institution(
    institution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Reactivate a deactivated institution.
    SuperAdmin only.
    """
    return InstitutionService.activate_institution(db, institution_id)
