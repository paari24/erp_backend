from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.class_section import Class, Section
from app.models.institution import Institution
from app.models.academic_year import AcademicYear
from app.schemas.class_section import (
    ClassCreateRequest,
    ClassUpdateRequest,
    ClassListResponse,
    ClassResponse,
    SectionCreateRequest,
    SectionUpdateRequest
)

class ClassService:
    """Business logic for class operations"""

    @staticmethod
    def create_class(db: Session, request: ClassCreateRequest) -> Class:
        """
        Create a new class with optional sections.
        Validates institution and academic year exist.
        Enforces unique class name per institution per academic year.
        """
        # Verify institution exists
        institution = db.query(Institution).filter(Institution.id == request.institution_id).first()
        if not institution:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Institution with ID {request.institution_id} not found"
            )

        # Verify academic year exists and belongs to institution
        academic_year = db.query(AcademicYear).filter(
            AcademicYear.id == request.academic_year_id,
            AcademicYear.institution_id == request.institution_id
        ).first()
        if not academic_year:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Academic year with ID {request.academic_year_id} not found for this institution"
            )

        # Check if class name already exists for this institution and academic year
        existing_class = db.query(Class).filter(
            Class.institution_id == request.institution_id,
            Class.academic_year_id == request.academic_year_id,
            Class.name == request.name
        ).first()
        if existing_class:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Class '{request.name}' already exists for this institution and academic year"
            )

        # Create class
        new_class = Class(
            institution_id=request.institution_id,
            academic_year_id=request.academic_year_id,
            name=request.name,
            order_no=request.order_no,
            is_active=request.is_active
        )

        db.add(new_class)
        db.flush()  # Get the ID without committing

        # Create sections if provided
        if request.sections:
            section_names = set()
            for section_data in request.sections:
                # Check for duplicate section names within the request
                if section_data.name in section_names:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Duplicate section name '{section_data.name}' in request"
                    )
                section_names.add(section_data.name)

                section = Section(
                    class_id=new_class.id,
                    name=section_data.name,
                    capacity=section_data.capacity,
                    class_teacher_id=section_data.class_teacher_id
                )
                db.add(section)

        db.commit()
        db.refresh(new_class)

        return new_class

    @staticmethod
    def get_class_by_id(db: Session, class_id: int) -> Class:
        """Get class by ID with sections"""
        class_obj = db.query(Class).filter(Class.id == class_id).first()

        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class with ID {class_id} not found"
            )

        return class_obj

    @staticmethod
    def get_all_classes(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        institution_id: Optional[int] = None,
        academic_year_id: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> ClassListResponse:
        """Get all classes with pagination and filters"""
        query = db.query(Class)

        # Filter by institution
        if institution_id:
            query = query.filter(Class.institution_id == institution_id)

        # Filter by academic year
        if academic_year_id:
            query = query.filter(Class.academic_year_id == academic_year_id)

        # Filter by active status
        if is_active is not None:
            query = query.filter(Class.is_active == is_active)

        # Get total count
        total = query.count()

        # Apply pagination and ordering
        classes = query.order_by(Class.order_no, Class.name).offset(skip).limit(limit).all()

        return ClassListResponse(
            total=total,
            page=(skip // limit) + 1 if limit > 0 else 1,
            page_size=limit,
            classes=[ClassResponse.model_validate(c) for c in classes]
        )

    @staticmethod
    def update_class(
        db: Session,
        class_id: int,
        request: ClassUpdateRequest
    ) -> Class:
        """Update class details"""
        class_obj = ClassService.get_class_by_id(db, class_id)

        # If updating name, check uniqueness
        if request.name and request.name != class_obj.name:
            existing = db.query(Class).filter(
                Class.institution_id == class_obj.institution_id,
                Class.academic_year_id == class_obj.academic_year_id,
                Class.name == request.name,
                Class.id != class_id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Class '{request.name}' already exists for this institution and academic year"
                )

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(class_obj, field, value)

        db.commit()
        db.refresh(class_obj)

        return class_obj

    @staticmethod
    def delete_class(db: Session, class_id: int) -> dict:
        """Delete class (cascades to sections)"""
        class_obj = ClassService.get_class_by_id(db, class_id)

        db.delete(class_obj)
        db.commit()

        return {
            "message": f"Class '{class_obj.name}' has been deleted",
            "class_id": class_id
        }


class SectionService:
    """Business logic for section operations"""

    @staticmethod
    def create_section(db: Session, class_id: int, request: SectionCreateRequest) -> Section:
        """Create a new section for a class"""
        # Verify class exists
        class_obj = db.query(Class).filter(Class.id == class_id).first()
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class with ID {class_id} not found"
            )

        # Check if section name already exists for this class
        existing_section = db.query(Section).filter(
            Section.class_id == class_id,
            Section.name == request.name
        ).first()
        if existing_section:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Section '{request.name}' already exists for this class"
            )

        new_section = Section(
            class_id=class_id,
            name=request.name,
            capacity=request.capacity,
            class_teacher_id=request.class_teacher_id
        )

        db.add(new_section)
        db.commit()
        db.refresh(new_section)

        return new_section

    @staticmethod
    def get_sections_by_class(db: Session, class_id: int) -> list[Section]:
        """Get all sections for a class"""
        class_obj = db.query(Class).filter(Class.id == class_id).first()
        if not class_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Class with ID {class_id} not found"
            )

        return db.query(Section).filter(Section.class_id == class_id).order_by(Section.name).all()

    @staticmethod
    def update_section(db: Session, section_id: int, request: SectionUpdateRequest) -> Section:
        """Update section details"""
        section = db.query(Section).filter(Section.id == section_id).first()
        if not section:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Section with ID {section_id} not found"
            )

        # If updating name, check uniqueness within the class
        if request.name and request.name != section.name:
            existing = db.query(Section).filter(
                Section.class_id == section.class_id,
                Section.name == request.name,
                Section.id != section_id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Section '{request.name}' already exists for this class"
                )

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(section, field, value)

        db.commit()
        db.refresh(section)

        return section

    @staticmethod
    def delete_section(db: Session, section_id: int) -> dict:
        """Delete a section"""
        section = db.query(Section).filter(Section.id == section_id).first()
        if not section:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Section with ID {section_id} not found"
            )

        db.delete(section)
        db.commit()

        return {
            "message": f"Section '{section.name}' has been deleted",
            "section_id": section_id
        }
