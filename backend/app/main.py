from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import customers

app = FastAPI(
    title="Banking API",
    description="Digital Banking Platform API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(customers.router, prefix="/api/v1/customers", tags=["customers"])


@app.get("/")
async def root():
    return {"message": "Banking API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
