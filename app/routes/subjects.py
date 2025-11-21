from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas.subject import (
    SubjectCreateRequest,
    SubjectUpdateRequest,
    SubjectResponse,
    SubjectListResponse,
    ClassSubjectCreateRequest,
    ClassSubjectResponse,
    ClassSubjectListResponse,
    SubjectTeacherCreateRequest,
    SubjectTeacherUpdateRequest,
    SubjectTeacherResponse,
    SubjectTeacherListResponse
)
from app.services.subject_service import SubjectService, ClassSubjectService, SubjectTeacherService
from app.utils.dependencies import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/subjects", tags=["Subjects"])

# ==================== SUBJECT MASTER ENDPOINTS ====================

@router.post("", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
def create_subject(
    request: SubjectCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new subject (Admin only).

    - **name**: Subject name (e.g., "Mathematics", "English") - must be unique
    - **code**: Optional subject code (e.g., "MATH01") - must be unique if provided
    - **description**: Optional description
    - **is_active**: Active status (default: true)
    """
    return SubjectService.create_subject(db, request)

@router.get("", response_model=SubjectListResponse)
def get_all_subjects(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search by name or code"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all subjects with pagination and filters.
    Accessible by all authenticated users.

    - **skip**: Pagination offset (default: 0)
    - **limit**: Page size (default: 100, max: 1000)
    - **is_active**: Filter by active status (optional)
    - **search**: Search by subject name or code (optional)
    """
    return SubjectService.get_all_subjects(db, skip, limit, is_active, search)

@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get subject details by ID.
    Accessible by all authenticated users.
    """
    return SubjectService.get_subject_by_id(db, subject_id)

@router.put("/{subject_id}", response_model=SubjectResponse)
def update_subject(
    subject_id: int,
    request: SubjectUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update subject details (Admin only).

    Only provided fields will be updated.
    """
    return SubjectService.update_subject(db, subject_id, request)

@router.delete("/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete subject (Admin only).

    This will cascade delete all class-subject mappings and teacher assignments.
    """
    return SubjectService.delete_subject(db, subject_id)

# ==================== CLASS-SUBJECT MAPPING ENDPOINTS ====================

@router.post("/class-subjects", response_model=ClassSubjectResponse, status_code=status.HTTP_201_CREATED, tags=["Class-Subject Mapping"])
def map_subject_to_class(
    request: ClassSubjectCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Map a subject to a class (Admin only).

    - **class_id**: Class ID
    - **subject_id**: Subject ID
    - **is_optional**: Is this an optional/elective subject? (default: false)
    """
    return ClassSubjectService.map_subject_to_class(db, request)

@router.get("/class-subjects", response_model=ClassSubjectListResponse, tags=["Class-Subject Mapping"])
def get_class_subjects(
    class_id: Optional[int] = Query(None, description="Filter by class ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all class-subject mappings.
    Optionally filter by class.
    Accessible by all authenticated users.
    """
    return ClassSubjectService.get_class_subjects(db, class_id)

@router.delete("/class-subjects/{mapping_id}", tags=["Class-Subject Mapping"])
def delete_class_subject(
    mapping_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete class-subject mapping (Admin only).
    """
    return ClassSubjectService.delete_class_subject(db, mapping_id)

# ==================== SUBJECT-TEACHER ASSIGNMENT ENDPOINTS ====================

@router.post("/subject-teachers", response_model=SubjectTeacherResponse, status_code=status.HTTP_201_CREATED, tags=["Subject-Teacher Assignment"])
def assign_teacher_to_subject(
    request: SubjectTeacherCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Assign a teacher to a subject in a class (Admin only).

    - **class_id**: Class ID
    - **subject_id**: Subject ID (must be mapped to the class first)
    - **teacher_id**: Teacher ID (optional, from staff table)
    - **assignment_type**: "primary" or "assistant" (default: "primary")
    """
    return SubjectTeacherService.assign_teacher(db, request)

@router.get("/subject-teachers", response_model=SubjectTeacherListResponse, tags=["Subject-Teacher Assignment"])
def get_subject_teachers(
    class_id: Optional[int] = Query(None, description="Filter by class ID"),
    subject_id: Optional[int] = Query(None, description="Filter by subject ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get subject-teacher assignments.
    Optionally filter by class and/or subject.
    Accessible by all authenticated users.
    """
    return SubjectTeacherService.get_subject_teachers(db, class_id, subject_id)

@router.put("/subject-teachers/{assignment_id}", response_model=SubjectTeacherResponse, tags=["Subject-Teacher Assignment"])
def update_subject_teacher(
    assignment_id: int,
    request: SubjectTeacherUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update subject-teacher assignment (Admin only).

    Only provided fields will be updated.
    """
    return SubjectTeacherService.update_subject_teacher(db, assignment_id, request)

@router.delete("/subject-teachers/{assignment_id}", tags=["Subject-Teacher Assignment"])
def delete_subject_teacher(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete subject-teacher assignment (Admin only).
    """
    return SubjectTeacherService.delete_subject_teacher(db, assignment_id)
