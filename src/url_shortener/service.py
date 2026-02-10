"""Business logic for URL shortening."""

from typing import Optional

from .config import settings
from .database import Database
from .logger import logger
from .models import URLMapping, URLStats
from .utils import generate_short_code, is_valid_short_code, is_valid_url, normalize_url


class URLShortenerService:
    """Service for URL shortening operations."""
    
    def __init__(self, db: Database):
        """Initialize service with database."""
        self.db = db
    
    def shorten_url(
        self, 
        original_url: str, 
        custom_code: Optional[str] = None,
        allow_duplicates: bool = False
    ) -> URLMapping:
        """
        Shorten a URL.
        
        Args:
            original_url: The original URL to shorten
            custom_code: Optional custom short code
            allow_duplicates: If False, return existing mapping for duplicate URLs
            
        Returns:
            URLMapping object
            
        Raises:
            ValueError: If URL is invalid or custom code is taken
        """
        # Validate URL
        if not is_valid_url(original_url):
            logger.warning(f"Invalid URL provided: {original_url}")
            raise ValueError("Invalid URL format")
        
        # Normalize URL
        original_url = normalize_url(original_url)
        
        # Check for existing mapping if duplicates not allowed
        if not allow_duplicates:
            existing = self.db.get_url_by_original(original_url)
            if existing:
                logger.info(f"Returning existing mapping for {original_url}")
                return existing
        
        # Generate or validate short code
        if custom_code:
            if not is_valid_short_code(custom_code):
                logger.warning(f"Invalid custom code format: {custom_code}")
                raise ValueError("Invalid custom code format")
            
            if self.db.short_code_exists(custom_code):
                logger.warning(f"Custom code already exists: {custom_code}")
                raise ValueError("Custom code already taken")
            
            short_code = custom_code
        else:
            # Generate unique short code
            max_attempts = 10
            for attempt in range(max_attempts):
                short_code = generate_short_code(settings.short_code_length)
                if not self.db.short_code_exists(short_code):
                    break
            else:
                logger.error("Failed to generate unique short code")
                raise RuntimeError("Failed to generate unique short code")
        
        # Create mapping
        url_mapping = self.db.create_url(short_code, original_url)
        logger.info(f"Created short URL: {short_code} for {original_url}")
        
        return url_mapping
    
    def get_original_url(self, short_code: str) -> Optional[str]:
        """
        Get original URL by short code and increment click counter.
        
        Args:
            short_code: The short code to lookup
            
        Returns:
            Original URL or None if not found
        """
        url_mapping = self.db.get_url_by_code(short_code)
        
        if url_mapping:
            # Increment click counter
            self.db.increment_clicks(short_code)
            logger.info(f"Redirecting {short_code} to {url_mapping.original_url}")
            return url_mapping.original_url
        
        logger.warning(f"Short code not found: {short_code}")
        return None
    
    def get_url_stats(self, short_code: str) -> Optional[URLStats]:
        """Get statistics for a shortened URL."""
        url_mapping = self.db.get_url_by_code(short_code)
        
        if url_mapping:
            return URLStats(
                short_code=url_mapping.short_code,
                original_url=url_mapping.original_url,
                clicks=url_mapping.clicks,
                created_at=url_mapping.created_at,
                last_accessed=url_mapping.last_accessed,
            )
        
        return None
    
    def update_url(self, short_code: str, new_url: str) -> bool:
        """
        Update the original URL for a short code.
        
        Args:
            short_code: The short code to update
            new_url: The new original URL
            
        Returns:
            True if updated, False if not found
            
        Raises:
            ValueError: If new URL is invalid
        """
        if not is_valid_url(new_url):
            logger.warning(f"Invalid URL provided for update: {new_url}")
            raise ValueError("Invalid URL format")
        
        new_url = normalize_url(new_url)
        updated = self.db.update_url(short_code, new_url)
        
        if updated:
            logger.info(f"Updated {short_code} to {new_url}")
        else:
            logger.warning(f"Short code not found for update: {short_code}")
        
        return updated
    
    def delete_url(self, short_code: str) -> bool:
        """
        Delete a URL mapping.
        
        Args:
            short_code: The short code to delete
            
        Returns:
            True if deleted, False if not found
        """
        deleted = self.db.delete_url(short_code)
        
        if deleted:
            logger.info(f"Deleted short URL: {short_code}")
        else:
            logger.warning(f"Short code not found for deletion: {short_code}")
        
        return deleted
    
    def list_urls(self, limit: int = 100, offset: int = 0) -> list[URLMapping]:
        """List all URL mappings with pagination."""
        return self.db.get_all_urls(limit, offset)
    
    def get_total_count(self) -> int:
        """Get total count of URL mappings."""
        return self.db.get_total_count()
