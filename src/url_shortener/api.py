"""FastAPI application and endpoints."""

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Path, Query, status
from fastapi.responses import RedirectResponse, JSONResponse

from . import __version__
from .config import settings
from .database import Database
from .logger import logger
from .schemas import (
    ErrorResponse,
    HealthResponse,
    ShortenURLRequest,
    ShortenURLResponse,
    UpdateURLRequest,
    URLListResponse,
    URLStatsResponse,
)
from .service import URLShortenerService


# Global instances
db: Optional[Database] = None
service: Optional[URLShortenerService] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    global db, service
    
    # Startup
    logger.info("Starting URL Shortener application")
    db = Database()
    service = URLShortenerService(db)
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="A simple and efficient URL shortening service",
    lifespan=lifespan,
)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": __version__,
        "docs": "/docs",
        "endpoints": {
            "shorten": "POST /shorten",
            "redirect": "GET /{code}",
            "stats": "GET /stats/{code}",
            "health": "GET /health",
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    total_urls = service.get_total_count()
    
    return HealthResponse(
        status="healthy",
        version=__version__,
        total_urls=total_urls,
    )


@app.post(
    "/shorten",
    response_model=ShortenURLResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["URL Shortening"],
    responses={
        400: {"model": ErrorResponse, "description": "Invalid URL or custom code"},
        409: {"model": ErrorResponse, "description": "Custom code already exists"},
    }
)
async def shorten_url(request: ShortenURLRequest):
    """
    Shorten a URL.
    
    - **url**: The URL to shorten (required)
    - **custom_code**: Optional custom short code (3-20 alphanumeric characters)
    
    Returns the shortened URL with its metadata.
    """
    try:
        url_mapping = service.shorten_url(
            original_url=request.url,
            custom_code=request.custom_code,
            allow_duplicates=False,
        )
        
        short_url = f"{settings.base_url}/{url_mapping.short_code}"
        
        return ShortenURLResponse(
            short_code=url_mapping.short_code,
            short_url=short_url,
            original_url=url_mapping.original_url,
            created_at=url_mapping.created_at,
        )
    
    except ValueError as e:
        logger.warning(f"Bad request: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except RuntimeError as e:
        logger.error(f"Internal error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get(
    "/{code}",
    tags=["URL Shortening"],
    responses={
        302: {"description": "Redirect to original URL"},
        404: {"model": ErrorResponse, "description": "Short code not found"},
    }
)
async def redirect_to_url(
    code: str = Path(..., description="Short code", min_length=3, max_length=20)
):
    """
    Redirect to the original URL using short code.
    
    This endpoint increments the click counter for analytics.
    """
    original_url = service.get_original_url(code)
    
    if not original_url:
        logger.warning(f"Short code not found: {code}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short code '{code}' not found"
        )
    
    return RedirectResponse(
        url=original_url,
        status_code=status.HTTP_302_FOUND
    )


@app.get(
    "/stats/{code}",
    response_model=URLStatsResponse,
    tags=["Analytics"],
    responses={
        404: {"model": ErrorResponse, "description": "Short code not found"},
    }
)
async def get_url_stats(
    code: str = Path(..., description="Short code", min_length=3, max_length=20)
):
    """
    Get statistics for a shortened URL.
    
    Returns click count, creation date, and last access time.
    """
    stats = service.get_url_stats(code)
    
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short code '{code}' not found"
        )
    
    return URLStatsResponse(
        short_code=stats.short_code,
        original_url=stats.original_url,
        clicks=stats.clicks,
        created_at=stats.created_at,
        last_accessed=stats.last_accessed,
    )


@app.put(
    "/{code}",
    tags=["URL Management"],
    responses={
        200: {"description": "URL updated successfully"},
        400: {"model": ErrorResponse, "description": "Invalid URL format"},
        404: {"model": ErrorResponse, "description": "Short code not found"},
    }
)
async def update_url(
    request: UpdateURLRequest,
    code: str = Path(..., description="Short code", min_length=3, max_length=20)
):
    """
    Update the original URL for a short code.
    
    This allows changing the destination without changing the short code.
    """
    try:
        updated = service.update_url(code, request.url)
        
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Short code '{code}' not found"
            )
        
        return {"message": "URL updated successfully", "short_code": code}
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.delete(
    "/{code}",
    tags=["URL Management"],
    responses={
        200: {"description": "URL deleted successfully"},
        404: {"model": ErrorResponse, "description": "Short code not found"},
    }
)
async def delete_url(
    code: str = Path(..., description="Short code", min_length=3, max_length=20)
):
    """
    Delete a shortened URL.
    
    This permanently removes the URL mapping from the database.
    """
    deleted = service.delete_url(code)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Short code '{code}' not found"
        )
    
    return {"message": "URL deleted successfully", "short_code": code}


@app.get(
    "/api/urls",
    response_model=URLListResponse,
    tags=["URL Management"],
)
async def list_urls(
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip")
):
    """
    List all shortened URLs with pagination.
    
    Returns paginated list of all URL mappings with their statistics.
    """
    urls = service.list_urls(limit=limit, offset=offset)
    total = service.get_total_count()
    
    url_stats = [
        URLStatsResponse(
            short_code=url.short_code,
            original_url=url.original_url,
            clicks=url.clicks,
            created_at=url.created_at,
            last_accessed=url.last_accessed,
        )
        for url in urls
    ]
    
    return URLListResponse(
        urls=url_stats,
        total=total,
        limit=limit,
        offset=offset,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error"},
    )
