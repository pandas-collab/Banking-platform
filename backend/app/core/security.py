from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db

# Simple token storage (in production, use Redis or database)
active_tokens: Dict[str, Dict[str, Any]] = {}

security = HTTPBearer()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create simple access token (mock implementation)
    """
    import uuid
    token = str(uuid.uuid4())
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))

    active_tokens[token] = {
        "data": data,
        "expires": expire
    }
    return token


def verify_token(token: str):
    """
    Verify simple token
    """
    if token not in active_tokens:
        return None

    token_data = active_tokens[token]
    if datetime.utcnow() > token_data["expires"]:
        del active_tokens[token]
        return None

    return token_data["data"]


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get current authenticated user from token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = verify_token(credentials.credentials)
        if payload is None:
            raise credentials_exception

        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        return {"id": user_id, "email": payload.get("email")}
    except Exception:
        raise credentials_exception


def get_password_hash(password: str) -> str:
    """
    Hash password (mock implementation)
    """
    return f"hashed_{password}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password (mock implementation)
    """
    return hashed_password == f"hashed_{plain_password}"
