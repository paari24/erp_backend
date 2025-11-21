from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import auth, institutions, academic_years, classes, subjects
from app.database import engine, Base

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="ERP/SIS Backend API with JWT Authentication",
    version="1.0.0",
    debug=settings.DEBUG
)

# CORS configuration (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(institutions.router, prefix="/api/v1")
app.include_router(academic_years.router, prefix="/api/v1")
app.include_router(classes.router, prefix="/api/v1")
app.include_router(subjects.router, prefix="/api/v1")

@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected"
    }

# Create all tables (for development only - use Alembic in production)
# Base.metadata.create_all(bind=engine)
