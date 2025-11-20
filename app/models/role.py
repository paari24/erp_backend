from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Role(Base):
    """
    Role model for RBAC (Role-Based Access Control).
    Predefined roles: SuperAdmin, Admin, Staff, Student, Parent
    """
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)  # e.g., "SuperAdmin"
    description = Column(Text, nullable=True)

    # Relationships
    users = relationship("User", secondary="user_roles", back_populates="roles")

    def __repr__(self):
        return f"<Role {self.name}>"
