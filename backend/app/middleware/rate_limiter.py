"""
Rate Limiting Middleware
Redis-based rate limiting with different limits per endpoint type.
"""

import time
from typing import Optional, Dict, Any
from fastapi import HTTPException, Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as redis
import logging

from backend.app.core.redis import get_redis_client

logger = logging.getLogger(__name__)

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using sliding window algorithm with Redis."""

    def __init__(self, app):
        super().__init__(app)
        self.redis_client: Optional[redis.Redis] = None

        # Rate limit configurations (requests per minute)
        self.rate_limits = {
            # Authentication endpoints - more restrictive
            "/api/v1/auth/login": 10,
            "/api/v1/auth/register": 5,
            "/api/v1/auth/forgot-password": 3,
            "/api/v1/auth/reset-password": 5,

            # General API endpoints
            "default": 100,

            # Admin endpoints - higher limits
            "/api/v1/admin": 1000,
        }

        # VIP user exemptions
        self.vip_users = set()
        self.vip_ips = {"127.0.0.1", "::1"}  # Localhost exemptions

    async def dispatch(self, request: Request, call_next):
        """Process request through rate limiting logic."""
        try:
            # Skip rate limiting for health checks and static files
            if self._should_skip_rate_limiting(request.url.path):
                return await call_next(request)

            # Get Redis client
            if not self.redis_client:
                try:
                    self.redis_client = get_redis_client()
                except Exception as e:
                    logger.warning(f"Redis connection failed, skipping rate limiting: {e}")
                    return await call_next(request)

            # Check rate limit
            client_id = self._get_client_identifier(request)
            endpoint = request.url.path

            # Check if user is exempted
            if self._is_exempted_user(request, client_id):
                response = await call_next(request)
                response.headers["X-RateLimit-Exempted"] = "true"
                return response

            # Apply rate limiting
            is_allowed, rate_info = await self._check_rate_limit(client_id, endpoint)

            if not is_allowed:
                # Rate limit exceeded
                logger.warning(f"Rate limit exceeded for {client_id} on {endpoint}")
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "Rate limit exceeded",
                        "message": f"Too many requests. Limit: {rate_info['limit']} requests per minute",
                        "retry_after": rate_info.get("retry_after", 60),
                        "current_usage": rate_info.get("current", 0)
                    }
                )

            # Process request
            response = await call_next(request)

            # Add rate limit headers to response
            self._add_rate_limit_headers(response, rate_info)

            return response

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Rate limiting middleware error: {e}", exc_info=True)
            # Fail open - allow request if rate limiting fails
            return await call_next(request)

    def _should_skip_rate_limiting(self, path: str) -> bool:
        """Check if path should skip rate limiting."""
        skip_paths = {
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/api/v1/openapi.json",
            "/favicon.ico"
        }
        return path in skip_paths or path.startswith("/static/")

    def _get_client_identifier(self, request: Request) -> str:
        """Get unique identifier for client (IP + user if authenticated)."""
        client_ip = request.client.host

        # Try to get user ID from request if authenticated
        user_id = None
        try:
            # Check for user in request state (set by auth middleware)
            if hasattr(request.state, "current_user") and request.state.current_user:
                user_id = getattr(request.state.current_user, "id", None)
        except Exception:
            pass

        # Use user ID if available, otherwise use IP
        if user_id:
            return f"user:{user_id}"
        else:
            return f"ip:{client_ip}"

    def _is_exempted_user(self, request: Request, client_id: str) -> bool:
        """Check if user/IP is exempted from rate limiting."""
        # Check VIP IPs
        client_ip = request.client.host
        if client_ip in self.vip_ips:
            return True

        # Check VIP users
        if client_id.startswith("user:"):
            user_id = client_id.split(":", 1)[1]
            if user_id in self.vip_users:
                return True

        # Check for admin role
        try:
            if hasattr(request.state, "current_user") and request.state.current_user:
                user_role = getattr(request.state.current_user, "role", None)
                if user_role in ["admin", "super_admin"]:
                    return True
        except Exception:
            pass

        return False

    def _get_rate_limit_for_endpoint(self, endpoint: str) -> int:
        """Get rate limit for specific endpoint."""
        # Check for exact match first
        if endpoint in self.rate_limits:
            return self.rate_limits[endpoint]

        # Check for prefix matches
        for path_prefix, limit in self.rate_limits.items():
            if endpoint.startswith(path_prefix):
                return limit

        # Return default rate limit
        return self.rate_limits["default"]

    async def _check_rate_limit(self, client_id: str, endpoint: str) -> tuple[bool, Dict[str, Any]]:
        """Check rate limit using sliding window algorithm."""
        try:
            current_time = int(time.time())
            window_start = current_time - 60  # 1-minute sliding window
            rate_limit = self._get_rate_limit_for_endpoint(endpoint)

            # Redis key for this client and endpoint
            redis_key = f"rate_limit:{client_id}:{endpoint}"

            # Use Redis pipeline for atomic operations
            pipe = self.redis_client.pipeline()

            # Remove expired entries (older than 1 minute)
            pipe.zremrangebyscore(redis_key, 0, window_start)

            # Count current requests in the window
            pipe.zcard(redis_key)

            # Add current request timestamp
            pipe.zadd(redis_key, {str(current_time): current_time})

            # Set expiration for the key
            pipe.expire(redis_key, 120)  # 2 minutes to be safe

            results = await pipe.execute()
            current_count = results[1]  # Count after removing expired entries

            rate_info = {
                "limit": rate_limit,
                "current": current_count,
                "remaining": max(0, rate_limit - current_count),
                "reset_time": current_time + 60,
                "retry_after": 60 if current_count >= rate_limit else 0
            }

            # Check if limit is exceeded
            is_allowed = current_count < rate_limit

            return is_allowed, rate_info

        except Exception as e:
            logger.error(f"Rate limit check failed: {e}", exc_info=True)
            # Fail open - allow request if Redis operations fail
            return True, {"limit": 0, "current": 0, "remaining": 0, "reset_time": 0}

    def _add_rate_limit_headers(self, response: Response, rate_info: Dict[str, Any]):
        """Add rate limiting headers to response."""
        response.headers["X-RateLimit-Limit"] = str(rate_info.get("limit", 0))
        response.headers["X-RateLimit-Remaining"] = str(rate_info.get("remaining", 0))
        response.headers["X-RateLimit-Reset"] = str(rate_info.get("reset_time", 0))

        if rate_info.get("retry_after", 0) > 0:
            response.headers["Retry-After"] = str(rate_info["retry_after"])
