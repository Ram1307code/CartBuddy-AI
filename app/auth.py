from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from starlette.requests import Request
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)

from .database import SessionLocal
from . import models

# Security configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Use argon2 instead of bcrypt to avoid version conflicts
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_token_from_request(request: Request) -> str:
    """Extract token from Authorization header."""
    auth_header = request.headers.get("Authorization", "")
    logger.info(f"[TOKEN] Authorization header present: {len(auth_header) > 0}")
    logger.info(f"[TOKEN] Header value starts with: {auth_header[:20] if auth_header else 'EMPTY'}")
    if not auth_header.startswith("Bearer "):
        logger.error(f"[TOKEN] Invalid header format")
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = auth_header.split(" ")[1]
    logger.info(f"[TOKEN] Token extracted successfully, length: {len(token)}")
    return token


def verify_token(token: str) -> dict:
    """Verify JWT token and return payload."""
    try:
        logger.info(f"[TOKEN] Attempting to verify token of length {len(token)}")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        logger.info(f"[TOKEN] Token verified successfully. Payload: {payload}")
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            logger.error("[TOKEN] Missing 'sub' in payload")
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError as e:
        logger.error(f"[TOKEN] JWT Decode Error: {type(e).__name__}: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[TOKEN] Unexpected error in verify_token: {type(e).__name__}: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> models.User:
    """Get current authenticated user."""
    try:
        logger.info("[AUTH] get_current_user called")
        token = get_token_from_request(request)
        logger.info("[AUTH] Token extracted")
        payload = verify_token(token)
        logger.info("[AUTH] Token verified")
        user_id_str = payload.get("sub")
        user_id = int(user_id_str)
        logger.info(f"[AUTH] Looking up user {user_id}")
        
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if user is None:
            logger.error(f"[AUTH] User {user_id} not found")
            raise HTTPException(status_code=401, detail="User not found")
        logger.info(f"[AUTH] User found: {user.email}")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[AUTH] Error in get_current_user: {type(e).__name__}: {e}")
        raise HTTPException(status_code=401, detail="Could not validate credentials")


async def get_current_admin(current_user: models.User = Depends(get_current_user)) -> models.User:
    """Get current user and verify they're admin."""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user
