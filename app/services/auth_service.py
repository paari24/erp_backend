from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
from app.models.user import User
from app.models.role import Role
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.utils.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.config import settings

class AuthService:
    """Business logic for authentication operations"""

    @staticmethod
    def register_user(db: Session, request: RegisterRequest, created_by_user_id: int) -> User:
        """
        Register a new user (SuperAdmin only).
        Validates roles, hashes password, creates user record.
        """
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == request.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Validate roles exist
        roles = db.query(Role).filter(Role.id.in_(request.role_ids)).all()
        if len(roles) != len(request.role_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more invalid role IDs"
            )

        # Check if SuperAdmin role is being assigned (only allow if institution_id is None)
        role_names = [role.name for role in roles]
        if "SuperAdmin" in role_names and request.institution_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="SuperAdmin cannot be assigned to an institution"
            )

        # Require institution_id for non-SuperAdmin roles
        if "SuperAdmin" not in role_names and request.institution_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Institution ID required for non-SuperAdmin users"
            )

        # Create new user
        new_user = User(
            email=request.email,
            password_hash=hash_password(request.password),
            full_name=request.full_name,
            phone=request.phone,
            institution_id=request.institution_id,
            is_active=True,
            is_verified=False
        )

        # Assign roles
        new_user.roles = roles

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    @staticmethod
    def login(db: Session, request: LoginRequest) -> TokenResponse:
        """
        Authenticate user and return JWT tokens.
        Updates last_login timestamp.
        """
        # Find user by email
        user = db.query(User).filter(User.email == request.email).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated. Contact administrator."
            )

        # Get user roles
        role_names = user.get_role_names()

        # Generate tokens
        access_token = create_access_token(user.id, user.email, role_names)
        refresh_token = create_refresh_token(user.id, user.email, role_names)

        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    @staticmethod
    def refresh_access_token(db: Session, user_id: int) -> TokenResponse:
        """
        Generate new access token using refresh token.
        """
        user = db.query(User).filter(User.id == user_id).first()

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        role_names = user.get_role_names()

        access_token = create_access_token(user.id, user.email, role_names)
        refresh_token = create_refresh_token(user.id, user.email, role_names)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
