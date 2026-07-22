"""
API Router Configuration
Centralizes all API route registrations for the banking application.
"""

from fastapi import APIRouter
from backend.app.api.v1 import (
    auth,
    customers,
    accounts,
    transactions,
    transfers,
    loans,
    cards,
    beneficiaries,
    notifications,
    admin
)

# Create main API router
api_router = APIRouter()

# Include v1 API routes with proper prefixes and tags
api_router.include_router(
    auth.router,
    prefix="/v1/auth",
    tags=["Authentication"]
)

api_router.include_router(
    customers.router,
    prefix="/v1/customers",
    tags=["Customer Management"]
)

api_router.include_router(
    accounts.router,
    prefix="/v1/accounts",
    tags=["Account Management"]
)

api_router.include_router(
    transactions.router,
    prefix="/v1/transactions",
    tags=["Transactions"]
)

api_router.include_router(
    transfers.router,
    prefix="/v1/transfers",
    tags=["Transfers"]
)

api_router.include_router(
    loans.router,
    prefix="/v1/loans",
    tags=["Loans"]
)

api_router.include_router(
    cards.router,
    prefix="/v1/cards",
    tags=["Cards"]
)

api_router.include_router(
    beneficiaries.router,
    prefix="/v1/beneficiaries",
    tags=["Beneficiaries"]
)

api_router.include_router(
    notifications.router,
    prefix="/v1/notifications",
    tags=["Notifications"]
)

api_router.include_router(
    admin.router,
    prefix="/v1/admin",
    tags=["Administration"]
)

# API Information endpoint


@api_router.get("/info", tags=["API Info"])
async def api_info():
    """Get API information and available endpoints."""
    return {
        "api_version": "v1",
        "endpoints": {
            "authentication": "/api/v1/auth/*",
            "customers": "/api/v1/customers/*",
            "accounts": "/api/v1/accounts/*",
            "transactions": "/api/v1/transactions/*",
            "transfers": "/api/v1/transfers/*",
            "loans": "/api/v1/loans/*",
            "cards": "/api/v1/cards/*",
            "beneficiaries": "/api/v1/beneficiaries/*",
            "notifications": "/api/v1/notifications/*",
            "admin": "/api/v1/admin/*"
        },
        "documentation": "/docs"
    }
