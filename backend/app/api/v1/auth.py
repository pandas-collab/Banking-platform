"""
Authentication API endpoints for login, register, refresh, and logout.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.auth import UserLogin, UserRegister, TokenResponse, UserResponse
from app.services.auth import get_auth_service
from app.middleware.auth import get_current_user, verify_refresh_token
from app.models.user import User

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """Login endpoint - authenticate user and return JWT tokens."""
    auth_service = get_auth_service(db)
    return auth_service.login_user(login_data)


@router.post("/register", response_model=UserResponse)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """Register endpoint - create new user account."""
    auth_service = get_auth_service(db)
    user = auth_service.register_user(user_data)
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(

    payload: dict = Depends(verify_refresh_token),
    db: Session = Depends(get_db)
):
    """Refresh endpoint - generate new access and refresh tokens."""
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    auth_service = get_auth_service(db)
    return auth_service.refresh_tokens(int(user_id))


@router.post("/logout")
def logout(

    current_user: User = Depends(get_current_user)
):
    """Logout endpoint - invalidate user session."""
    # In a production system, you might want to blacklist the token
    # For now, we just return a success message

    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(

    current_user: User = Depends(get_current_user)
):
    """Get current user information."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active
    )
