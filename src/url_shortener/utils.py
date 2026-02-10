"""Utility functions."""

import random
import re
import string
from typing import Optional
from urllib.parse import urlparse


def generate_short_code(length: int = 6) -> str:
    """Generate a random short code."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))


def is_valid_url(url: str) -> bool:
    """Validate if string is a valid http(s) URL."""
    try:
        result = urlparse(url)
        if not result.scheme or not result.netloc:
            return False
        return result.scheme in ("http", "https")
    except Exception:
        return False


def is_valid_short_code(code: str) -> bool:
    """Validate if string is a valid short code format."""
    # Allow alphanumeric characters, hyphens, and underscores
    # Length between 3 and 20 characters
    pattern = r'^[a-zA-Z0-9_-]{3,20}$'
    return bool(re.match(pattern, code))


def normalize_url(url: str) -> str:
    """Normalize URL by removing trailing slashes and fragments."""
    url = url.strip()
    
    # Remove trailing slash
    if url.endswith('/'):
        url = url[:-1]
    
    return url


def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL."""
    try:
        parsed = urlparse(url)
        return parsed.netloc or None
    except Exception:
        return None
