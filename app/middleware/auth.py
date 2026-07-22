if any(path.startswith(excluded_path) for excluded_path in self.excluded_paths):
            response = await call_next(request)
            return response
        
        # Extract token from Authorization header
        authorization: str = request.headers.get("Authorization")
        
        if not authorization:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Authorization header required"}
            )
        
        try:
            # Validate Bearer token format
            if not authorization.startswith("Bearer "):
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid authorization header format"}
                )
            
            token = authorization.split(" ")[1]
            
            # Validate and decode JWT token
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
                        detail="Invalid token payload"
                    )
            except jwt.ExpiredSignatureError:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Token has expired"}
                )
            except jwt.JWTError:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid token"}
                )
            
            # Validate user exists and is active
            db = next(get_db())
            try:
                user = crud_user.get(db, id=int(user_id))
                if not user:
                    return JSONResponse(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        content={"detail": "User not found"}
                    )
                
                if not user.is_active:
                    return JSONResponse(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        content={"detail": "User account is inactive"}
                    )
                
                # Add user to request state for downstream use
                request.state.current_user = user
                request.state.user_id = user.id
                
            except Exception as e:
                logger.error(f"Database error during authentication: {str(e)}")
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={"detail": "Internal server error"}
                )
            finally:
                db.close()
            
            # Continue with the request
            response = await call_next(request)
            return response
            
        except Exception as e:
            logger.error(f"Authentication middleware error: {str(e)}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": "Internal server error"}
            )


class AdminRequiredMiddleware(BaseHTTPMiddleware):
    """
    Middleware to ensure only admin users can access certain routes
    """
    
    def __init__(self, app, admin_paths: Optional[list] = None):
        super().__init__(app)
        self.admin_paths = admin_paths or [
            "/api/v1/admin",
        ]

    async def dispatch(self, request: Request, call_next):
        """
        Check if user has admin privileges for admin routes
        """
        path = request.url.path
        
        # Check if this is an admin route
        if not any(path.startswith(admin_path) for admin_path in self.admin_paths):
            response = await call_next(request)
            return response
        
        # Check if user is authenticated (should be handled by AuthMiddleware first)
        if not hasattr(request.state, "current_user"):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Authentication required"}
            )
        
        user = request.state.current_user
        
        # Check if user has admin privileges
        if not user.is_superuser:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "Admin privileges required"}
            )
        
        response = await call_next(request)
        return response


def get_current_user_from_request(request: Request) -> Optional[User]:
    """
    Helper function to get current user from request state
    """
    return getattr(request.state, "current_user", None)


def get_current_user_id_from_request(request: Request) -> Optional[int]:
    """
    Helper function to get current user ID from request state
    """
    return getattr(request.state, "user_id", None)


def verify_token(token: str) -> Optional[dict]:
    """
    Verify JWT token and return payload
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


def extract_token_from_header(authorization: str) -> str:
    """
    Extract JWT token from Authorization header
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )
    
    return authorization.split(" ")[1]