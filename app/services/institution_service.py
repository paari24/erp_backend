from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.institution import Institution
from app.schemas.institution import InstitutionCreateRequest, InstitutionUpdateRequest, InstitutionListResponse, InstitutionResponse

class InstitutionService:
    """Business logic for institution operations"""

    @staticmethod
    def create_institution(db: Session, request: InstitutionCreateRequest) -> Institution:
        """
        Create a new institution (SuperAdmin only).
        Validates uniqueness of code.
        """
        # Check if code already exists
        existing = db.query(Institution).filter(Institution.code == request.code.upper()).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Institution with code '{request.code.upper()}' already exists"
            )

        # Create new institution
        new_institution = Institution(
            name=request.name,
            type=request.type.value,
            code=request.code.upper(),
            email=request.email,
            phone=request.phone,
            website=request.website,
            address_line1=request.address_line1,
            address_line2=request.address_line2,
            city=request.city,
            state=request.state,
            country=request.country,
            postal_code=request.postal_code,
            logo_url=request.logo_url,
            description=request.description,
            is_active=1 if request.is_active else 0
        )

        db.add(new_institution)
        db.commit()
        db.refresh(new_institution)

        return new_institution

    @staticmethod
    def get_institution_by_id(db: Session, institution_id: int) -> Institution:
        """Get institution by ID"""
        institution = db.query(Institution).filter(Institution.id == institution_id).first()

        if not institution:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Institution with ID {institution_id} not found"
            )

        return institution

    @staticmethod
    def get_all_institutions(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> InstitutionListResponse:
        """
        Get all institutions with pagination and filters.
        """
        query = db.query(Institution)

        # Filter by active status
        if is_active is not None:
            query = query.filter(Institution.is_active == (1 if is_active else 0))

        # Search by name or code
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (Institution.name.ilike(search_pattern)) |
                (Institution.code.ilike(search_pattern))
            )

        # Get total count
        total = query.count()

        # Apply pagination
        institutions = query.order_by(Institution.created_at.desc()).offset(skip).limit(limit).all()

        return InstitutionListResponse(
            total=total,
            page=(skip // limit) + 1 if limit > 0 else 1,
            page_size=limit,
            institutions=[InstitutionResponse.model_validate(inst) for inst in institutions]
        )

    @staticmethod
    def update_institution(
        db: Session,
        institution_id: int,
        request: InstitutionUpdateRequest
    ) -> Institution:
        """Update institution details"""
        institution = InstitutionService.get_institution_by_id(db, institution_id)

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if field == "type" and value:
                setattr(institution, field, value.value)
            elif field == "is_active" and value is not None:
                setattr(institution, field, 1 if value else 0)
            else:
                setattr(institution, field, value)

        db.commit()
        db.refresh(institution)

        return institution

    @staticmethod
    def delete_institution(db: Session, institution_id: int) -> dict:
        """
        Soft delete institution (set is_active to 0).
        SuperAdmin only.
        """
        institution = InstitutionService.get_institution_by_id(db, institution_id)

        # Check if institution has associated users/students (future)
        # For now, just soft delete
        institution.is_active = 0
        db.commit()

        return {
            "message": f"Institution '{institution.name}' has been deactivated",
            "institution_id": institution_id
        }

    @staticmethod
    def activate_institution(db: Session, institution_id: int) -> Institution:
        """Reactivate a deactivated institution"""
        institution = InstitutionService.get_institution_by_id(db, institution_id)

        institution.is_active = 1
        db.commit()
        db.refresh(institution)

        return institution
