from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshTokenRequest
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.utils.dependencies import get_current_user, require_super_admin
from app.utils.security import verify_token
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Register a new user (SuperAdmin only).

    - **email**: Valid email address (must be unique)
    - **password**: Minimum 8 characters, must contain uppercase, lowercase, and digit
    - **full_name**: User's full name
    - **phone**: Optional phone number
    - **role_ids**: List of role IDs to assign
    - **institution_id**: Required for non-SuperAdmin users
    """
    user = AuthService.register_user(db, request, current_user.id)
    return user

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login with email and password.
    Returns access token (30 min) and refresh token (7 days).

    - **email**: User's email
    - **password**: User's password
    """
    return AuthService.login(db, request)

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    Refresh access token using refresh token.
    Returns new access and refresh tokens.

    - **refresh_token**: Valid refresh token from login
    """
    # Verify refresh token
    token_data = verify_token(request.refresh_token, expected_type="refresh")

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    return AuthService.refresh_access_token(db, token_data.user_id)

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user's profile.
    Requires valid access token in Authorization header.
    """
    return current_user

@router.get("/protected-example")
def protected_route(current_user: User = Depends(get_current_user)):
    """
    Example protected route that requires authentication.
    Use this pattern for all protected endpoints.
    """
    return {
        "message": "This is a protected route",
        "user_email": current_user.email,
        "roles": current_user.get_role_names()
    }
