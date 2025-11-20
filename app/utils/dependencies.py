from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.utils.security import verify_token
from typing import List

# HTTP Bearer token scheme
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user from JWT token.
    Use this in protected routes.
    """
    token = credentials.credentials

    # Verify token
    token_data = verify_token(token, expected_type="access")

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user = db.query(User).filter(User.id == token_data.user_id).first()

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

def require_roles(required_roles: List[str]):
    """
    Dependency factory to check if user has required role(s).

    Usage:
        @router.get("/admin-only", dependencies=[Depends(require_roles(["SuperAdmin", "Admin"]))])
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_roles = current_user.get_role_names()

        # Check if user has at least one of the required roles
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {', '.join(required_roles)}"
            )

        return current_user

    return role_checker

# Specific role dependencies (shortcuts)
require_super_admin = require_roles(["SuperAdmin"])
require_admin = require_roles(["SuperAdmin", "Admin"])
require_staff = require_roles(["SuperAdmin", "Admin", "Staff"])
