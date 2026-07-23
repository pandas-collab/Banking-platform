if origin:
            logger.debug(f"CORS request from origin: {origin}")
        
        # Handle preflight requests
        if request.method == "OPTIONS":
            response = await self._handle_preflight(request)
            return response
        
        # Process actual request
        response = await call_next(request)
        
        # Add CORS headers to response
        self._add_cors_headers(response, origin)
        
        return response

    async def _handle_preflight(self, request: Request):
        """
        Handle CORS preflight OPTIONS requests.
        """
        from fastapi.responses import Response
        
        origin = request.headers.get("origin")
        requested_method = request.headers.get("access-control-request-method")
        requested_headers = request.headers.get("access-control-request-headers")
        
        # Check if origin is allowed
        if not self._is_origin_allowed(origin):
            logger.warning(f"CORS preflight rejected for origin: {origin}")
            return Response(status_code=403)
        
        # Check if method is allowed
        if requested_method and requested_method not in self.allow_methods:
            logger.warning(f"CORS method not allowed: {requested_method}")
            return Response(status_code=403)
        
        response = Response(status_code=200)
        self._add_cors_headers(response, origin, is_preflight=True)
        
        # Add preflight-specific headers
        if requested_method:
            response.headers["access-control-allow-methods"] = ", ".join(self.allow_methods)
        
        if requested_headers:
            response.headers["access-control-allow-headers"] = requested_headers
        else:
            response.headers["access-control-allow-headers"] = ", ".join(self.allow_headers)
        
        response.headers["access-control-max-age"] = str(self.max_age)
        
        logger.debug(f"CORS preflight approved for origin: {origin}")
        return response

    def _add_cors_headers(self, response, origin: Optional[str], is_preflight: bool = False):
        """
        Add CORS headers to response.
        """
        if self._is_origin_allowed(origin):
            if "*" in self.allow_origins and not self.allow_credentials:
                response.headers["access-control-allow-origin"] = "*"
            elif origin:
                response.headers["access-control-allow-origin"] = origin
        
        if self.allow_credentials:
            response.headers["access-control-allow-credentials"] = "true"
        
        if self.expose_headers and not is_preflight:
            response.headers["access-control-expose-headers"] = ", ".join(self.expose_headers)
        
        # Add security headers
        response.headers["vary"] = "Origin"

    def _is_origin_allowed(self, origin: Optional[str]) -> bool:
        """
        Check if the origin is allowed based on configuration.
        """
        if not origin:
            return True
        
        if "*" in self.allow_origins:
            return True
        
        if origin in self.allow_origins:
            return True
        
        # Check for wildcard patterns
        for allowed_origin in self.allow_origins:
            if allowed_origin.startswith("*."):
                domain = allowed_origin[2:]
                if origin.endswith(f".{domain}") or origin == domain:
                    return True
        
        return False


def setup_cors(app: FastAPI) -> None:
    """
    Configure CORS middleware for the FastAPI application.
    """
    try:
        # Get CORS configuration from settings
        cors_origins = []
        
        if hasattr(settings, 'BACKEND_CORS_ORIGINS') and settings.BACKEND_CORS_ORIGINS:
            if isinstance(settings.BACKEND_CORS_ORIGINS, str):
                cors_origins = [
                    origin.strip() 
                    for origin in settings.BACKEND_CORS_ORIGINS.split(",")
                    if origin.strip()
                ]
            elif isinstance(settings.BACKEND_CORS_ORIGINS, list):
                cors_origins = settings.BACKEND_CORS_ORIGINS
        
        # Default origins for development
        if not cors_origins:
            cors_origins = [
                "http://localhost:3000",  # React development server
                "http://localhost:5173",  # Vite development server
                "http://127.0.0.1:3000",
                "http://127.0.0.1:5173",
            ]
        
        # Add production origins if configured
        if hasattr(settings, 'FRONTEND_URL') and settings.FRONTEND_URL:
            cors_origins.append(settings.FRONTEND_URL)
        
        # Configure CORS middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cors_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "PATCH"],
            allow_headers=[
                "Accept",
                "Accept-Language",
                "Content-Language", 
                "Content-Type",
                "Authorization",
                "X-Requested-With",
                "X-CSRF-Token",
                "X-API-Key",
                "Cache-Control"
            ],
            expose_headers=[
                "X-Total-Count",
                "X-Page-Count", 
                "X-Request-ID",
                "Content-Disposition"
            ]
        )
        
        logger.info(f"CORS middleware configured with origins: {cors_origins}")
        
    except Exception as e:
        logger.error(f"Failed to configure CORS middleware: {str(e)}")
        # Fallback to permissive CORS for development
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=False,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        logger.warning("Using fallback permissive CORS configuration")


def get_cors_config():
    """
    Get current CORS configuration for debugging purposes.
    """
    try:
        config = {
            "origins": getattr(settings, 'BACKEND_CORS_ORIGINS', []),
            "frontend_url": getattr(settings, 'FRONTEND_URL', None),
            "environment": getattr(settings, 'ENVIRONMENT', 'development')
        }
        return config
    except Exception as e:
        logger.error(f"Failed to get CORS configuration: {str(e)}")
        return {"error": str(e)}