"""
Wookie Books - Main application entry point.
This file initializes the FastAPI application and includes all the routers.
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, Response, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.auth import router as auth_router
from app.api.v1.books import router as books_router
from app.api.v1.users import router as users_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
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
app.include_router(auth_router, prefix="/api/v1", tags=["auth"])
app.include_router(books_router, prefix="/api/v1", tags=["books"])
app.include_router(users_router, prefix="/api/v1", tags=["users"])


@app.get("/", tags=["root"])
async def root():
    """Root endpoint to check if the API is running."""
    return {"message": "Welcome to Wookie Books API"}


# Custom middleware for content negotiation
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from fastapi import Depends

@app.middleware("http")
async def content_negotiation_middleware(request: Request, call_next):
    """
    Middleware to handle content negotiation based on Accept header.
    Supports JSON and XML responses (note: XML support is a placeholder in this version).
    
    Excludes documentation routes and non-API routes from content negotiation.
    """
    # Skip content negotiation for documentation routes and non-API routes
    path = request.url.path
    if (path.startswith("/docs") or 
        path.startswith("/redoc") or 
        path.endswith("/openapi.json") or 
        not path.startswith("/api/")):
        return await call_next(request)
    
    # Process the request
    response = await call_next(request)
    
    return response