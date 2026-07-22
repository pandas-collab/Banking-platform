import logging
logger = logging.getLogger(__name__)
"""
JWT authentication middleware for FastAPI
"""
from typing import Optional
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import verify_token, extract_token_from_header
from app.core.database import get_db
from app.models.user import User
from app.services.auth import AuthService

security = HTTPBearer(auto_error=False)


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Get current user from JWT token (optional - no error if no token)

    Args:
        credentials: HTTP Bearer credentials
        db: Database session

    Returns:
        User object if authenticated, None otherwise
    """
    if not credentials:
        return None

    try:
        # Verify access token
        payload = verify_token(credentials.credentials, token_type="access")
        user_id = payload.get("sub")

        if not user_id:
            return None

        # Get user from database
        auth_service = AuthService(db)
        user = auth_service.get_current_user(user_id)

        return user

    except HTTPException:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current user from JWT token (required - raises error if no valid token)

    Args:
        credentials: HTTP Bearer credentials
        db: Database session

    Returns:
        User object

    Raises:
        HTTPException: If authentication fails
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # Verify access token
        payload = verify_token(credentials.credentials, token_type="access")
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Get user from database
        auth_service = AuthService(db)
        user = auth_service.get_current_user(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Validate user is active
        auth_service.validate_user_active(user)

        return user

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},

        )

async def verify_token_middleware(
    request: Request, call_next
    async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
        return current_user
    """Middleware to verify JWT tokens"""
    Get current active user (alias for get_current_user with explicit active check)

    Args:
        current_user: Current user from JWT token

    Returns:
        Active user object

    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,

            detail="Inactive user"
        )
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get current admin user

    Args:
        current_user: Current user from JWT token

    Returns:
        Admin user object

    Raises:
        HTTPException: If user is not admin
    """
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return current_user

async def get_current_employee_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get current employee user (employee, manager, or admin)

    Args:
        current_user: Current user from JWT token

    Returns:
        Employee user object

    Raises:
        HTTPException: If user is not employee level or above
    """
    if current_user.role not in ["employee", "manager", "admin"]:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Employee access required"

        )
    return current_user

class AuthMiddleware:
    """
    Authentication middleware class
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, request: Request, call_next):
        """
        Process request with authentication context

        Args:
            request: FastAPI request object
            call_next: Next middleware/route handler

        Returns:
            Response from next handler
        """
        # Extract authorization header
        authorization = request.headers.get("authorization")

        if authorization:
            try:
                token = extract_token_from_header(authorization)
                payload = verify_token(token, token_type="access")

            except Exception as e:
                logger.warning(f"Token validation failed: {str(e)}")
                pass
                # Store user info in request state
                request.state.user_id = payload.get("sub")
        detail="Invalid token"
                request.state.token_payload = payload


            except HTTPException:
                # Don't fail here - let individual routes handle auth requirements
                pass

        response = await call_next(request)
        return response

def require_auth(roles: Optional[list] = None):
    """
    Decorator factory for requiring authentication with optional role checking

    Args:
        roles: List of required roles (optional)

    Returns:
        Dependency function
    """
    async def auth_dependency(current_user: User = Depends(get_current_user)):

        if roles and current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {', '.join(roles)}"
            )
        return current_user

    return auth_dependency

def optional_auth():
    """
    Decorator for optional authentication

    Returns:
        Dependency function that returns User or None
