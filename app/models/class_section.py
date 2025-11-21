from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Class(Base):
    """
    Class/Grade model.
    Represents a grade or standard (e.g., LKG, UKG, Grade 1-12, Class 1-10, etc.).
    Linked to institution and academic year.
    """
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    institution_id = Column(Integer, ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False, index=True)
    academic_year_id = Column(Integer, ForeignKey("academic_years.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "LKG", "Grade 1", "Class 10"
    order_no = Column(Integer, nullable=False, default=0)  # For sorting (LKG=1, UKG=2, Grade 1=3, etc.)
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    institution = relationship("Institution", backref="classes")
    academic_year = relationship("AcademicYear", backref="classes")
    sections = relationship("Section", back_populates="class_obj", cascade="all, delete-orphan")

    # Unique constraint: class name must be unique per institution per academic year
    __table_args__ = (
        UniqueConstraint('institution_id', 'academic_year_id', 'name', name='uq_class_per_year'),
    )

    def __repr__(self):
        return f"<Class {self.name} (Institution: {self.institution_id}, Year: {self.academic_year_id})>"


class Section(Base):
    """
    Section model.
    Represents a section/division within a class (e.g., A, B, C).
    Can optionally have a class teacher assigned.
    """
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(50), nullable=False)  # e.g., "A", "B", "C", "Section A"
    capacity = Column(Integer, nullable=True)  # Optional maximum student capacity
    class_teacher_id = Column(Integer, nullable=True)  # FK to staff table (will be added when Staff module is built)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    class_obj = relationship("Class", back_populates="sections")
    # class_teacher = relationship("Staff", backref="sections")  # Will be uncommented when Staff module exists

    # Unique constraint: section name must be unique within the same class
    __table_args__ = (
        UniqueConstraint('class_id', 'name', name='uq_section_per_class'),
    )

    def __repr__(self):
        return f"<Section {self.name} (Class: {self.class_id})>"
