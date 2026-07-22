from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from app.api.v1 import auth, customers, accounts, transactions, transfers, loans, cards, beneficiaries, notifications, admin
from app.core.config import settings
from app.core.redis import redis_client
from app.middleware.rate_limiter import RateLimitingMiddleware
from app.middleware.audit_logger import AuditLoggingMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Banking API starting up...")
    yield
    # Shutdown
    logger.info("Banking API shutting down...")

app = FastAPI(
    title="Banking API",
    description="Comprehensive banking system API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(AuditLoggingMiddleware)
app.add_middleware(RateLimitingMiddleware, redis_client=redis_client)

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(customers.router, prefix="/api/v1/customers", tags=["customers"])
app.include_router(accounts.router, prefix="/api/v1/accounts", tags=["accounts"])
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["transactions"])
app.include_router(transfers.router, prefix="/api/v1/transfers", tags=["transfers"])
app.include_router(loans.router, prefix="/api/v1/loans", tags=["loans"])
app.include_router(cards.router, prefix="/api/v1/cards", tags=["cards"])
app.include_router(beneficiaries.router, prefix="/api/v1/beneficiaries", tags=["beneficiaries"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])

@app.get("/")
async def root():
    return {"message": "Banking API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
