
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings, logger

# ==========================================
# ROUTES
# ==========================================

from app.routes import (
    resume,
    interview,
    liveavatar,
    career_tools,
)

from app.auth import router as auth_router
from app.features import router as features_router

# ==========================================
# DATABASE
# ==========================================

from app.models import User, CareerApplication
from app.database import Base, engine


# ==========================================
# CORS ORIGINS
# ==========================================

LOCAL_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

PRODUCTION_FRONTEND_URL = (
    "https://hire-ready-ai-enterprise-ai-ecosyst.vercel.app"
)

cors_origins = [
    *LOCAL_ORIGINS,
    *settings.CORS_ORIGINS,
    PRODUCTION_FRONTEND_URL,
]

# Include optional frontend URL from Render environment
if settings.FRONTEND_URL:
    cors_origins.append(settings.FRONTEND_URL)

# Normalize and remove duplicates
cors_origins = list(
    dict.fromkeys(
        origin.strip().rstrip("/")
        for origin in cors_origins
        if origin and origin.strip()
    )
)

logger.info(
    "Configured CORS origins: %s",
    cors_origins,
)


# ==========================================
# APPLICATION LIFESPAN
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info(
        "Starting %s...",
        settings.APP_NAME,
    )

    try:
        Base.metadata.create_all(bind=engine)

        logger.info(
            "Database tables initialized successfully."
        )

    except Exception:
        logger.exception(
            "Database initialization failed."
        )
        raise

    logger.info(
        "%s started successfully.",
        settings.APP_NAME,
    )

    yield

    logger.info(
        "%s shutting down...",
        settings.APP_NAME,
    )


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    # HireReady AI

    AI-powered career development and interview preparation platform.

    ## Features

    - Resume Analyzer
    - ATS Score Analysis
    - Job Description Matching
    - AI Mock Interview
    - AI Interview Questions
    - Interview Scorecard
    - Live AI Interviewer
    - AI Resume Builder
    - AI Cover Letter Generator
    - LinkedIn Profile Optimization
    - Career Roadmap
    - Job Search
    - User Authentication
    - Career Application Tracking
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ==========================================
# CORS MIDDLEWARE
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=600,
)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(auth_router)

app.include_router(resume.router)

app.include_router(interview.router)

app.include_router(liveavatar.router)

app.include_router(career_tools.router)

app.include_router(features_router)


# ==========================================
# GLOBAL EXCEPTION HANDLER
# ==========================================

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):

    logger.exception(
        "Unhandled exception | Method: %s | Path: %s",
        request.method,
        request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "An internal server error occurred.",
            "path": request.url.path,
        },
    )


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get(
    "/",
    tags=["System"],
    summary="API welcome endpoint",
)
async def root():

    return {
        "success": True,
        "message": f"Welcome to {settings.APP_NAME} API",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/health",
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get(
    "/api/health",
    tags=["System"],
    summary="API health check",
)
async def health_check():

    return {
        "success": True,
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# ==========================================
# APPLICATION INFORMATION
# ==========================================

@app.get(
    "/api/info",
    tags=["System"],
    summary="Application information",
)
async def application_info():

    return {
        "success": True,
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "features": [
            "Resume Analyzer",
            "ATS Analysis",
            "Job Description Matching",
            "AI Mock Interview",
            "AI Interview Questions",
            "Interview Scorecard",
            "Live AI Interviewer",
            "AI Resume Builder",
            "Cover Letter Generator",
            "LinkedIn Optimization",
            "Career Roadmap",
            "Job Search",
            "User Authentication",
            "Career Application Tracking",
        ],
    }


# ==========================================
# APPLICATION STATUS
# ==========================================

@app.get(
    "/api/status",
    tags=["System"],
    summary="Application status",
)
async def application_status():

    return {
        "success": True,
        "application": settings.APP_NAME,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
    }


# ==========================================
# LOG REGISTERED ROUTES
# ==========================================

for route in app.routes:

    if hasattr(route, "methods"):

        logger.info(
            "Registered route: %s %s",
            ",".join(sorted(route.methods)),
            route.path,
        )
