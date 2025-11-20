from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum

class InstitutionType(str, enum.Enum):
    """Enum for different types of educational institutions"""
    SCHOOL = "school"
    COLLEGE = "college"
    UNIVERSITY = "university"
    TRAINING_CENTER = "training_center"
    OTHER = "other"

class Institution(Base):
    """
    Institution/Organization model.
    Represents a school, college, or any educational institution.
    This is the root entity for multi-tenant architecture.
    """
    __tablename__ = "institutions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    type = Column(String(50), nullable=False, default="school")  # Store as string, validated by Pydantic
    code = Column(String(50), unique=True, nullable=False, index=True)  # Unique institution code

    # Contact Information
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    website = Column(String(255), nullable=True)

    # Address
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)

    # Additional Info
    logo_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)

    # Status
    is_active = Column(Integer, nullable=False, default=1)  # 1=active, 0=inactive

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships (will be added when other modules are built)
    # users = relationship("User", back_populates="institution")
    # academic_years = relationship("AcademicYear", back_populates="institution")
    # students = relationship("Student", back_populates="institution")

    def __repr__(self):
        return f"<Institution {self.name} ({self.code})>"
