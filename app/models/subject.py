from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, UniqueConstraint, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum

class AssignmentType(str, enum.Enum):
    """Enum for teacher assignment types"""
    PRIMARY = "primary"
    ASSISTANT = "assistant"

class Subject(Base):
    """
    Subject master table.
    Contains all subjects (Math, Science, English, etc.) that can be taught.
    """
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)  # e.g., "Mathematics", "English"
    code = Column(String(20), unique=True, nullable=True, index=True)  # e.g., "MATH01", "ENG01"
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    class_subjects = relationship("ClassSubject", back_populates="subject", cascade="all, delete-orphan")
    subject_teachers = relationship("SubjectTeacher", back_populates="subject", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Subject {self.name}>"


class ClassSubject(Base):
    """
    Class-Subject mapping table.
    Maps which subjects are taught in which classes.
    Example: Grade 5 has Math, Science, English, Social Studies.
    """
    __tablename__ = "class_subjects"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    is_optional = Column(Boolean, default=False, nullable=False)  # For optional/elective subjects

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    class_obj = relationship("Class", backref="class_subjects")
    subject = relationship("Subject", back_populates="class_subjects")

    # Unique constraint: same subject cannot be added twice to the same class
    __table_args__ = (
        UniqueConstraint('class_id', 'subject_id', name='uq_class_subject'),
    )

    def __repr__(self):
        return f"<ClassSubject Class:{self.class_id} Subject:{self.subject_id}>"


class SubjectTeacher(Base):
    """
    Subject-Teacher assignment table.
    Maps which teacher teaches which subject in which class.
    Example: Mr. Smith teaches Math in Grade 5, Mrs. Johnson teaches English in Grade 5.
    """
    __tablename__ = "subject_teachers"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    teacher_id = Column(Integer, nullable=True)  # FK to staff table (will be added when Staff module is built)
    assignment_type = Column(String(20), nullable=True, default="primary")  # primary or assistant

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    class_obj = relationship("Class", backref="subject_teachers")
    subject = relationship("Subject", back_populates="subject_teachers")
    # teacher = relationship("Staff", backref="subject_assignments")  # Will be uncommented when Staff module exists

    def __repr__(self):
        return f"<SubjectTeacher Class:{self.class_id} Subject:{self.subject_id} Teacher:{self.teacher_id}>"
