from sqlalchemy import Column, Integer, String, Date, Boolean, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class AcademicYear(Base):
    """
    Academic Year model.
    Represents a school/college year (e.g., 2024-2025).
    Linked to an institution. Only one academic year can be active per institution.
    """
    __tablename__ = "academic_years"

    id = Column(Integer, primary_key=True, index=True)
    institution_id = Column(Integer, ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "2024-2025"
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)  # Only one active per institution

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    institution = relationship("Institution", backref="academic_years")
    terms = relationship("Term", back_populates="academic_year", cascade="all, delete-orphan")

    # Constraints
    __table_args__ = (
        CheckConstraint('end_date > start_date', name='check_year_dates'),
    )

    def __repr__(self):
        return f"<AcademicYear {self.name} ({self.institution_id})>"


class Term(Base):
    """
    Term/Semester model.
    Represents a term or semester within an academic year.
    Examples: Term 1, Term 2, Semester 1, Quarter 1, etc.
    """
    __tablename__ = "terms"

    id = Column(Integer, primary_key=True, index=True)
    academic_year_id = Column(Integer, ForeignKey("academic_years.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "Term 1", "Semester 1"
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    academic_year = relationship("AcademicYear", back_populates="terms")

    # Constraints
    __table_args__ = (
        CheckConstraint('end_date > start_date', name='check_term_dates'),
    )

    def __repr__(self):
        return f"<Term {self.name} (Year: {self.academic_year_id})>"
