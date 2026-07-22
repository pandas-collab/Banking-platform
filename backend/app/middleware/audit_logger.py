"""
Audit Logging Middleware
Comprehensive request/response audit logging with sensitive data masking
"""

import json
import logging
import time
from datetime import datetime
from typing import Callable, Dict, Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class AuditLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all API requests and responses for audit purposes
    """

    def __init__(self, app, log_requests: bool = True, log_responses: bool = True):
        super().__init__(app)
        self.log_requests = log_requests
        self.log_responses = log_responses
        self.sensitive_fields = {
            'password', 'token', 'access_token', 'refresh_token',
            'secret', 'key', 'pin', 'otp', 'ssn', 'account_number'
        }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        try:
            # Capture request data
            request_body = None
            if request.method in ["POST", "PUT", "PATCH"]:
                body = await request.body()
                if body:
                    try:
                        request_body = json.loads(body.decode('utf-8'))
                        # Sanitize sensitive data
                        request_body = self._sanitize_data(request_body)
                    except json.JSONDecodeError:
                        request_body = {"_raw": body.decode('utf-8', errors='ignore')[:1000]}
                    except Exception:
                        request_body = {"_error": "Failed to capture request body"}

            # Capture query parameters
            query_params = dict(request.query_params) if request.query_params else None

            audit_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "method": request.method,
                "url": str(request.url),
                "client_ip": self._get_client_ip(request),
                "user_agent": request.headers.get("user-agent"),
                "request_body": request_body,
                "query_params": query_params
            }

            # Process request
            response = await call_next(request)

            # Calculate processing time
            process_time = time.time() - start_time
            audit_data["process_time"] = process_time
            audit_data["status_code"] = response.status_code

            # Log the audit data
            if self.log_requests:
                logger.info(f"AUDIT: {json.dumps(audit_data)}")

            return response

        except Exception as e:
            logger.error(f"Audit logging error: {e}")
            # Still process the request even if audit logging fails
            response = await call_next(request)
            return response

    def _sanitize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove or mask sensitive data from logs"""
        if not isinstance(data, dict):
            return data

        sanitized = {}
        for key, value in data.items():
            if key.lower() in self.sensitive_fields:
                sanitized[key] = "***MASKED***"
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_data(value)
            else:
                sanitized[key] = value
        return sanitized

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP considering proxy headers"""
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip

        return request.client.host if request.client else "unknown"
