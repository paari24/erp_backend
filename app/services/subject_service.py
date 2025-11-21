from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.subject import Subject, ClassSubject, SubjectTeacher
from app.models.class_section import Class
from app.schemas.subject import (
    SubjectCreateRequest,
    SubjectUpdateRequest,
    SubjectListResponse,
    SubjectResponse,
    ClassSubjectCreateRequest,
    ClassSubjectListResponse,
    ClassSubjectResponse,
    SubjectTeacherCreateRequest,
    SubjectTeacherUpdateRequest,
    SubjectTeacherListResponse
)

class SubjectService:
    """Business logic for subject operations"""

    @staticmethod
    def create_subject(db: Session, request: SubjectCreateRequest) -> Subject:
        """
        Create a new subject.
        Validates uniqueness of name and code.
        """
        # Check if subject name already exists
        existing_name = db.query(Subject).filter(Subject.name == request.name).first()
        if existing_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Subject with name '{request.name}' already exists"
            )

        # Check if code already exists (if provided)
        if request.code:
            existing_code = db.query(Subject).filter(Subject.code == request.code).first()
            if existing_code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Subject with code '{request.code}' already exists"
                )

        new_subject = Subject(
            name=request.name,
            code=request.code,
            description=request.description,
            is_active=request.is_active
        )

        db.add(new_subject)
        db.commit()
        db.refresh(new_subject)

        return new_subject

    @staticmethod
    def get_subject_by_id(db: Session, subject_id: int) -> Subject:
        """Get subject by ID"""
        subject = db.query(Subject).filter(Subject.id == subject_id).first()

        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject with ID {subject_id} not found"
            )

        return subject

    @staticmethod
    def get_all_subjects(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> SubjectListResponse:
        """Get all subjects with pagination and filters"""
        query = db.query(Subject)

        # Filter by active status
        if is_active is not None:
            query = query.filter(Subject.is_active == is_active)

        # Search by name or code
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (Subject.name.ilike(search_pattern)) |
                (Subject.code.ilike(search_pattern))
            )

        # Get total count
        total = query.count()

        # Apply pagination
        subjects = query.order_by(Subject.name).offset(skip).limit(limit).all()

        return SubjectListResponse(
            total=total,
            page=(skip // limit) + 1 if limit > 0 else 1,
            page_size=limit,
            subjects=[SubjectResponse.model_validate(s) for s in subjects]
        )

    @staticmethod
    def update_subject(
        db: Session,
        subject_id: int,
        request: SubjectUpdateRequest
    ) -> Subject:
        """Update subject details"""
        subject = SubjectService.get_subject_by_id(db, subject_id)

        # If updating name, check uniqueness
        if request.name and request.name != subject.name:
            existing = db.query(Subject).filter(
                Subject.name == request.name,
                Subject.id != subject_id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Subject with name '{request.name}' already exists"
                )

        # If updating code, check uniqueness
        if request.code and request.code != subject.code:
            existing = db.query(Subject).filter(
                Subject.code == request.code,
                Subject.id != subject_id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Subject with code '{request.code}' already exists"
                )

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(subject, field, value)

        db.commit()
        db.refresh(subject)

        return subject

    @staticmethod
    def delete_subject(db: Session, subject_id: int) -> dict:
        """Delete subject (cascades to class_subjects and subject_teachers)"""
        subject = SubjectService.get_subject_by_id(db, subject_id)

        db.delete(subject)
        db.commit()

        return {
            "message": f"Subject '{subject.name}' has been deleted",
            "subject_id": subject_id
        }


class ClassSubjectService:
    """Business logic for class-subject mapping operations"""

    @staticmethod
    def map_subject_to_class(db: Session, request: ClassSubjectCreateRequest) -> ClassSubject:
        """
        Map a subject to a class.
        Validates that both class and subject exist.
        Enforces uniqueness (same subject cannot be added twice to same class).
        """
        # Verify class exists
        class_obj = db.query(Class).filter(Class.id == request.class_id).first()
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class with ID {request.class_id} not found"
            )

        # Verify subject exists
        subject = db.query(Subject).filter(Subject.id == request.subject_id).first()
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject with ID {request.subject_id} not found"
            )

        # Check if mapping already exists
        existing = db.query(ClassSubject).filter(
            ClassSubject.class_id == request.class_id,
            ClassSubject.subject_id == request.subject_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Subject '{subject.name}' is already mapped to this class"
            )

        new_mapping = ClassSubject(
            class_id=request.class_id,
            subject_id=request.subject_id,
            is_optional=request.is_optional
        )

        db.add(new_mapping)
        db.commit()
        db.refresh(new_mapping)

        return new_mapping

    @staticmethod
    def get_class_subjects(db: Session, class_id: Optional[int] = None) -> ClassSubjectListResponse:
        """Get all class-subject mappings, optionally filtered by class"""
        query = db.query(ClassSubject)

        if class_id:
            query = query.filter(ClassSubject.class_id == class_id)

        mappings = query.all()

        return ClassSubjectListResponse(
            total=len(mappings),
            class_subjects=[ClassSubjectResponse.model_validate(m) for m in mappings]
        )

    @staticmethod
    def delete_class_subject(db: Session, mapping_id: int) -> dict:
        """Delete class-subject mapping"""
        mapping = db.query(ClassSubject).filter(ClassSubject.id == mapping_id).first()
        if not mapping:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class-subject mapping with ID {mapping_id} not found"
            )

        db.delete(mapping)
        db.commit()

        return {
            "message": "Class-subject mapping has been deleted",
            "mapping_id": mapping_id
        }


class SubjectTeacherService:
    """Business logic for subject-teacher assignment operations"""

    @staticmethod
    def assign_teacher(db: Session, request: SubjectTeacherCreateRequest) -> SubjectTeacher:
        """
        Assign a teacher to a subject in a class.
        Validates that class and subject exist.
        Teacher validation will be added when Staff module exists.
        """
        # Verify class exists
        class_obj = db.query(Class).filter(Class.id == request.class_id).first()
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class with ID {request.class_id} not found"
            )

        # Verify subject exists
        subject = db.query(Subject).filter(Subject.id == request.subject_id).first()
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject with ID {request.subject_id} not found"
            )

        # Verify subject is mapped to the class
        class_subject = db.query(ClassSubject).filter(
            ClassSubject.class_id == request.class_id,
            ClassSubject.subject_id == request.subject_id
        ).first()
        if not class_subject:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Subject '{subject.name}' is not mapped to this class. Please map it first."
            )

        new_assignment = SubjectTeacher(
            class_id=request.class_id,
            subject_id=request.subject_id,
            teacher_id=request.teacher_id,
            assignment_type=request.assignment_type.value
        )

        db.add(new_assignment)
        db.commit()
        db.refresh(new_assignment)

        return new_assignment

    @staticmethod
    def get_subject_teachers(
        db: Session,
        class_id: Optional[int] = None,
        subject_id: Optional[int] = None
    ) -> SubjectTeacherListResponse:
        """Get subject-teacher assignments with optional filters"""
        query = db.query(SubjectTeacher)

        if class_id:
            query = query.filter(SubjectTeacher.class_id == class_id)

        if subject_id:
            query = query.filter(SubjectTeacher.subject_id == subject_id)

        assignments = query.all()

        return SubjectTeacherListResponse(
            total=len(assignments),
            subject_teachers=[SubjectTeacherResponse.model_validate(a) for a in assignments]
        )

    @staticmethod
    def update_subject_teacher(
        db: Session,
        assignment_id: int,
        request: SubjectTeacherUpdateRequest
    ) -> SubjectTeacher:
        """Update subject-teacher assignment"""
        assignment = db.query(SubjectTeacher).filter(SubjectTeacher.id == assignment_id).first()
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject-teacher assignment with ID {assignment_id} not found"
            )

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "assignment_type" and value:
                setattr(assignment, field, value.value)
            else:
                setattr(assignment, field, value)

        db.commit()
        db.refresh(assignment)

        return assignment

    @staticmethod
    def delete_subject_teacher(db: Session, assignment_id: int) -> dict:
        """Delete subject-teacher assignment"""
        assignment = db.query(SubjectTeacher).filter(SubjectTeacher.id == assignment_id).first()
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject-teacher assignment with ID {assignment_id} not found"
            )

        db.delete(assignment)
        db.commit()

        return {
            "message": "Subject-teacher assignment has been deleted",
            "assignment_id": assignment_id
        }
