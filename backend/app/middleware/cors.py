"""CORS middleware configuration."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings


def add_cors_middleware(app: FastAPI) -> None:
    """Add CORS middleware to FastAPI app."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=[
            "Accept",
            "Accept-Language",
            "Content-Language",
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "X-CSRF-Token",
        ],
        expose_headers=[
            "X-Total-Count",
            "X-Page-Count",
            "Content-Range",
        ]
    )


class CORSConfig:
    """CORS configuration class."""

    def __init__(self):
        self.allowed_origins = settings.cors_origins
        self.allow_credentials = True
        self.allowed_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
        self.allowed_headers = [
            "Accept",
            "Accept-Language",
            "Content-Language",
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "X-CSRF-Token",
        ]

    def is_allowed_origin(self, origin: str) -> bool:
        """Check if origin is allowed."""
        return origin in self.allowed_origins or "*" in self.allowed_origins

    def get_middleware_kwargs(self) -> dict:
        """Get CORS middleware configuration."""
        return {
            "allow_origins": self.allowed_origins,
            "allow_credentials": self.allow_credentials,
            "allow_methods": self.allowed_methods,
            "allow_headers": self.allowed_headers,
        }


# Global CORS config instance
cors_config = CORSConfig()
