from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings
from app.schemas.auth import TokenData

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash a plain text password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(user_id: int, email: str, roles: list[str]) -> str:
    """
    Create JWT access token with user claims.
    Expires in ACCESS_TOKEN_EXPIRE_MINUTES.
    """
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": str(user_id),
        "email": email,
        "roles": roles,
        "token_type": "access",
        "exp": expire,
        "iat": datetime.utcnow()
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(user_id: int, email: str, roles: list[str]) -> str:
    """
    Create JWT refresh token.
    Expires in REFRESH_TOKEN_EXPIRE_DAYS.
    """
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    payload = {
        "sub": str(user_id),
        "email": email,
        "roles": roles,
        "token_type": "refresh",
        "exp": expire,
        "iat": datetime.utcnow()
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def verify_token(token: str, expected_type: str = "access") -> Optional[TokenData]:
    """
    Verify and decode JWT token.
    Returns TokenData if valid, None otherwise.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

        user_id: int = int(payload.get("sub"))
        email: str = payload.get("email")
        roles: list[str] = payload.get("roles", [])
        token_type: str = payload.get("token_type")

        # Verify token type matches expected type
        if token_type != expected_type:
            return None

        if user_id is None or email is None:
            return None

        return TokenData(
            user_id=user_id,
            email=email,
            roles=roles,
            token_type=token_type
        )
    except JWTError:
        return None
