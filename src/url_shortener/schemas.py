"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ShortenURLRequest(BaseModel):
    """Request schema for URL shortening."""
    
    url: str = Field(..., description="The URL to shorten", min_length=1)
    custom_code: Optional[str] = Field(
        None, 
        description="Custom short code (optional)",
        min_length=3,
        max_length=20,
        pattern=r'^[a-zA-Z0-9_-]+$'
    )
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate URL format."""
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class ShortenURLResponse(BaseModel):
    """Response schema for URL shortening."""

    short_code: str = Field(..., description="Generated short code")
    short_url: str = Field(..., description="Complete short URL")
    original_url: str = Field(..., description="Original URL")
    created_at: datetime = Field(..., description="Creation timestamp")


class UpdateURLRequest(BaseModel):
    """Request schema for updating URL."""
    
    url: str = Field(..., description="The new URL", min_length=1)
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate URL format."""
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class URLStatsResponse(BaseModel):
    """Response schema for URL statistics."""

    short_code: str
    original_url: str
    clicks: int
    created_at: datetime
    last_accessed: Optional[datetime]


class URLListResponse(BaseModel):
    """Response schema for URL list."""
    
    urls: list[URLStatsResponse]
    total: int
    limit: int
    offset: int


class ErrorResponse(BaseModel):
    """Error response schema."""
    
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str
    total_urls: int
