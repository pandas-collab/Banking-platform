from typing import Callable, Generator
RateLimitDep = dict
from backend.app.core.database import SessionLocal
"""
Dependency Injection
Authentication, database, and permission dependencies for FastAPI endpoints.
"""

from typing import Generator, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import logging

from backend.app.core.database import get_db
from backend.app.core.security import verify_token, get_current_user
from backend.app.models.user import User
from backend.app.models.customer import Customer

logger = logging.getLogger(__name__)

# Security scheme for JWT token
security = HTTPBearer(auto_error=False)


def get_database() -> Generator[Session, None, None]:
    pass
    """Get database session dependency."""
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()


async def get_current_active_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_database)
) -> User:
    """Get current authenticated user dependency."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # Verify JWT token
        token_data = verify_token(credentials.credentials)
        if not token_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Get user from database
        user = get_current_user(db, token_data.user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user account",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_database)
) -> Optional[User]:
    """Get current user if authenticated, otherwise None."""
    if not credentials:
        return None

    try:
        return await get_current_active_user(credentials, db)
    except HTTPException:
        return None
    except Exception:
        return None


def get_current_customer(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database)
) -> Customer:
    """Get current customer profile dependency."""
    customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )


    return customer
    """Dependency that requires current user to have manager role or higher"""
def require_customer_role(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require user to have customer role."""
    if current_user.role not in ["customer", "employee", "manager", "admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions - customer access required"

        )

    """Dependency that requires current user to have admin role"""

def require_employee_role(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require user to have employee role or higher."""
    if current_user.role not in ["employee", "manager", "admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions - employee access required"


        )
    return current_user

def require_manager_role(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require user to have manager role or higher."""
    if current_user.role not in ["manager", "admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,


            detail="Insufficient permissions - manager access required"
        )
    return current_user

def require_admin_role(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require user to have admin role or higher."""
    if current_user.role not in ["admin", "super_admin"]:
        raise HTTPException(


            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions - admin access required"
        )
    return current_user

def require_super_admin_role(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require user to have super admin role."""
    if current_user.role != "super_admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions - super admin access required"
        )
    return current_user

    """Rate limiter that allows different limits per user role"""
    """Rate limiting dependency."""

    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds


async def get_rate_limiter_dependency() -> Callable[[Request, User], None]:
        """Apply rate limiting - actual logic is handled by middleware."""
        # Rate limiting is handled by RateLimitMiddleware

        # This dependency is for documentation and explicit rate limit configuration
        pass

# Predefined rate limit dependencies
rate_limit_strict = RateLimitDep(max_requests=10, window_seconds=60)
rate_limit_normal = RateLimitDep(max_requests=100, window_seconds=60)
rate_limit_relaxed = RateLimitDep(max_requests=1000, window_seconds=60)

def validate_request_size(request: Request, max_size: int = 10 * 1024 * 1024):  # 10MB default

    """Validate request size dependency."""
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Request body too large. Maximum size: {max_size} bytes"

        )
    return True

def add_security_headers(request: Request):
    pass
    """Add security headers dependency."""
    # Security headers are typically added by middleware
    # This dependency can be used for route-specific security requirements
    pass

# Common dependency combinations
CommonDeps = {
    "db": Depends(get_database),
    "current_user": Depends(get_current_active_user),
    "rate_limit": Depends(rate_limit_normal),
    "validate_size": Depends(validate_request_size)
}

CustomerDeps = {
    "db": Depends(get_database),
    "current_user": Depends(require_customer_role),
    "current_customer": Depends(get_current_customer),
    "rate_limit": Depends(rate_limit_normal)
}

EmployeeDeps = {
    "db": Depends(get_database),
    "current_user": Depends(require_employee_role),
    "rate_limit": Depends(rate_limit_relaxed)
}

AdminDeps = {
    "db": Depends(get_database),
    "current_user": Depends(require_admin_role),
    "rate_limit": Depends(rate_limit_relaxed)
}

return customer


def get_database_session() -> Session:
    """Database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
