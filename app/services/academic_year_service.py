from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.academic_year import AcademicYear, Term
from app.models.institution import Institution
from app.schemas.academic_year import (
    AcademicYearCreateRequest,
    AcademicYearUpdateRequest,
    AcademicYearListResponse,
    AcademicYearResponse,
    TermCreateRequest,
    TermUpdateRequest
)

class AcademicYearService:
    """Business logic for academic year operations"""

    @staticmethod
    def create_academic_year(db: Session, request: AcademicYearCreateRequest) -> AcademicYear:
        """
        Create a new academic year with optional terms.
        Enforces: Only one active academic year per institution.
        """
        # Verify institution exists
        institution = db.query(Institution).filter(Institution.id == request.institution_id).first()
        if not institution:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Institution with ID {request.institution_id} not found"
            )

        # If setting as active, deactivate other active years for this institution
        if request.is_active:
            db.query(AcademicYear).filter(
                AcademicYear.institution_id == request.institution_id,
                AcademicYear.is_active == True
            ).update({"is_active": False})

        # Create academic year
        new_year = AcademicYear(
            institution_id=request.institution_id,
            name=request.name,
            start_date=request.start_date,
            end_date=request.end_date,
            is_active=request.is_active
        )

        db.add(new_year)
        db.flush()  # Get the ID without committing

        # Create terms if provided
        if request.terms:
            for term_data in request.terms:
                # Validate term dates are within academic year
                if term_data.start_date < request.start_date or term_data.end_date > request.end_date:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Term '{term_data.name}' dates must be within academic year dates"
                    )

                term = Term(
                    academic_year_id=new_year.id,
                    name=term_data.name,
                    start_date=term_data.start_date,
                    end_date=term_data.end_date
                )
                db.add(term)

        db.commit()
        db.refresh(new_year)

        return new_year

    @staticmethod
    def get_academic_year_by_id(db: Session, year_id: int) -> AcademicYear:
        """Get academic year by ID with terms"""
        year = db.query(AcademicYear).filter(AcademicYear.id == year_id).first()

        if not year:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Academic year with ID {year_id} not found"
            )

        return year

    @staticmethod
    def get_all_academic_years(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        institution_id: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> AcademicYearListResponse:
        """Get all academic years with pagination and filters"""
        query = db.query(AcademicYear)

        # Filter by institution
        if institution_id:
            query = query.filter(AcademicYear.institution_id == institution_id)

        # Filter by active status
        if is_active is not None:
            query = query.filter(AcademicYear.is_active == is_active)

        # Get total count
        total = query.count()

        # Apply pagination
        years = query.order_by(AcademicYear.start_date.desc()).offset(skip).limit(limit).all()

        return AcademicYearListResponse(
            total=total,
            page=(skip // limit) + 1 if limit > 0 else 1,
            page_size=limit,
            academic_years=[AcademicYearResponse.model_validate(year) for year in years]
        )

    @staticmethod
    def update_academic_year(
        db: Session,
        year_id: int,
        request: AcademicYearUpdateRequest
    ) -> AcademicYear:
        """Update academic year details"""
        year = AcademicYearService.get_academic_year_by_id(db, year_id)

        # If setting as active, deactivate other active years for this institution
        if request.is_active and not year.is_active:
            db.query(AcademicYear).filter(
                AcademicYear.institution_id == year.institution_id,
                AcademicYear.is_active == True,
                AcademicYear.id != year_id
            ).update({"is_active": False})

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(year, field, value)

        db.commit()
        db.refresh(year)

        return year

    @staticmethod
    def delete_academic_year(db: Session, year_id: int) -> dict:
        """Delete academic year (cascades to terms)"""
        year = AcademicYearService.get_academic_year_by_id(db, year_id)

        db.delete(year)
        db.commit()

        return {
            "message": f"Academic year '{year.name}' has been deleted",
            "year_id": year_id
        }

    @staticmethod
    def get_active_year_for_institution(db: Session, institution_id: int) -> Optional[AcademicYear]:
        """Get the currently active academic year for an institution"""
        return db.query(AcademicYear).filter(
            AcademicYear.institution_id == institution_id,
            AcademicYear.is_active == True
        ).first()


class TermService:
    """Business logic for term operations"""

    @staticmethod
    def create_term(db: Session, year_id: int, request: TermCreateRequest) -> Term:
        """Create a new term for an academic year"""
        # Verify academic year exists
        year = db.query(AcademicYear).filter(AcademicYear.id == year_id).first()
        if not year:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Academic year with ID {year_id} not found"
            )

        # Validate term dates are within academic year
        if request.start_date < year.start_date or request.end_date > year.end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Term dates must be within academic year dates ({year.start_date} to {year.end_date})"
            )

        new_term = Term(
            academic_year_id=year_id,
            name=request.name,
            start_date=request.start_date,
            end_date=request.end_date
        )

        db.add(new_term)
        db.commit()
        db.refresh(new_term)

        return new_term

    @staticmethod
    def get_terms_by_year(db: Session, year_id: int) -> list[Term]:
        """Get all terms for an academic year"""
        year = db.query(AcademicYear).filter(AcademicYear.id == year_id).first()
        if not year:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Academic year with ID {year_id} not found"
            )

        return db.query(Term).filter(Term.academic_year_id == year_id).order_by(Term.start_date).all()

    @staticmethod
    def update_term(db: Session, term_id: int, request: TermUpdateRequest) -> Term:
        """Update term details"""
        term = db.query(Term).filter(Term.id == term_id).first()
        if not term:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Term with ID {term_id} not found"
            )

        # Get academic year for validation
        year = db.query(AcademicYear).filter(AcademicYear.id == term.academic_year_id).first()

        # Update fields if provided
        update_data = request.model_dump(exclude_unset=True)

        # Validate dates if being updated
        start_date = update_data.get('start_date', term.start_date)
        end_date = update_data.get('end_date', term.end_date)

        if start_date < year.start_date or end_date > year.end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Term dates must be within academic year dates ({year.start_date} to {year.end_date})"
            )

        for field, value in update_data.items():
            setattr(term, field, value)

        db.commit()
        db.refresh(term)

        return term

    @staticmethod
    def delete_term(db: Session, term_id: int) -> dict:
        """Delete a term"""
        term = db.query(Term).filter(Term.id == term_id).first()
        if not term:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Term with ID {term_id} not found"
            )

        db.delete(term)
        db.commit()

        return {
            "message": f"Term '{term.name}' has been deleted",
            "term_id": term_id
        }
