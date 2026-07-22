if credentials:
            if not credentials.scheme == "Bearer":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid authentication scheme."
                )
            
            token = credentials.credentials
            if not self.verify_jwt(token):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid token or expired token."
                )
            
            return token
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid authorization code."
            )

    def verify_jwt(self, token: str) -> bool:
        """
        Verify JWT token validity
        """
        try:
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=[settings.ALGORITHM]
            )
            return payload is not None
        except JWTError:
            return False

    def decode_jwt(self, token: str) -> Optional[dict]:
        """
        Decode JWT token and return payload
        """
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            return payload
        except JWTError:
            return None


def get_current_user(
    token: str = None,
    db: Session = None
) -> User:
    """
    Get current authenticated user from token
    """
    if not token or not db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = crud_user.get(db, id=user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user


def get_current_active_user(current_user: User) -> User:
    """
    Get current active user
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Inactive user"
        )
    return current_user


def get_current_verified_user(current_user: User) -> User:
    """
    Get current verified user (email verified)
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User email not verified"
        )
    
    return current_user


def get_current_superuser(current_user: User) -> User:
    """
    Get current superuser
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The user doesn't have enough privileges"
        )
    return current_user


def verify_token_permissions(token: str, required_permissions: list) -> bool:
    """
    Verify if token has required permissions
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        token_permissions = payload.get("permissions", [])
        
        # Check if all required permissions are present
        for permission in required_permissions:
            if permission not in token_permissions:
                return False
        
        return True
        
    except JWTError:
        return False


def check_user_permissions(user: User, required_permissions: list) -> bool:
    """
    Check if user has required permissions
    """
    if user.is_superuser:
        return True
    
    user_permissions = []
    
    # Add role-based permissions
    if hasattr(user, 'role') and user.role:
        if user.role == "admin":
            user_permissions.extend([
                "read:users", "write:users", "read:accounts", 
                "write:accounts", "read:transactions", "write:transactions"
            ])
        elif user.role == "customer":
            user_permissions.extend([
                "read:own_account", "write:own_account", 
                "read:own_transactions", "write:own_transactions"
            ])
        elif user.role == "staff":
            user_permissions.extend([
                "read:accounts", "read:transactions", "read:users"
            ])
    
    # Check if all required permissions are present
    for permission in required_permissions:
        if permission not in user_permissions:
            return False
    
    return True


async def authenticate_request(request: Request) -> Optional[User]:
    """
    Authenticate request and return user if valid
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    
    try:
        scheme, token = auth_header.split()
        if scheme.lower() != "bearer":
            return None
        
        jwt_bearer = JWTBearer()
        if not jwt_bearer.verify_jwt(token):
            return None
        
        payload = jwt_bearer.decode_jwt(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        # Get database session
        db_gen = get_db()
        db = next(db_gen)
        
        try:
            user = crud_user.get(db, id=user_id)
            if user and user.is_active:
                return user
        finally:
            db.close()
    
    except (ValueError, AttributeError, JWTError):
        pass
    
    return None


def require_permissions(required_permissions: list):
    """
    Decorator to require specific permissions for route access
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Extract request from args/kwargs
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Request object not found"
                )
            
            user = await authenticate_request(request)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            if not check_user_permissions(user, required_permissions):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions"
                )
            
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator