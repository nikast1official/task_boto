"""Data models."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class URLMapping:
    """Represents a URL mapping in the database."""
    
    id: Optional[int]
    short_code: str
    original_url: str
    created_at: datetime
    clicks: int = 0
    last_accessed: Optional[datetime] = None
    
    @classmethod
    def from_db_row(cls, row: tuple) -> "URLMapping":
        """Create URLMapping instance from database row."""
        return cls(
            id=row[0],
            short_code=row[1],
            original_url=row[2],
            created_at=datetime.fromisoformat(row[3]),
            clicks=row[4],
            last_accessed=datetime.fromisoformat(row[5]) if row[5] else None,
        )


@dataclass
class URLStats:
    """Statistics for a shortened URL."""
    
    short_code: str
    original_url: str
    clicks: int
    created_at: datetime
    last_accessed: Optional[datetime]
