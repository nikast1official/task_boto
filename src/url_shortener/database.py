"""Database operations using SQLite."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Generator, Optional

from .config import settings
from .logger import logger
from .models import URLMapping


class Database:
    """Database manager for URL shortener."""
    
    def __init__(self, db_path: str = None):
        """Initialize database connection."""
        self.db_path = db_path or settings.database_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self) -> None:
        """Create database directory if it doesn't exist."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
    
    @contextmanager
    def _get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Get database connection context manager."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def _init_database(self) -> None:
        """Initialize database schema."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Create urls table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    short_code TEXT UNIQUE NOT NULL,
                    original_url TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    clicks INTEGER DEFAULT 0,
                    last_accessed TEXT
                )
            """)
            
            # Create indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_short_code 
                ON urls(short_code)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at 
                ON urls(created_at DESC)
            """)
            
            logger.info("Database initialized successfully")
    
    def create_url(self, short_code: str, original_url: str) -> URLMapping:
        """Create a new URL mapping."""
        created_at = datetime.now(timezone.utc)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO urls (short_code, original_url, created_at, clicks)
                VALUES (?, ?, ?, 0)
                """,
                (short_code, original_url, created_at.isoformat())
            )
            url_id = cursor.lastrowid
        
        logger.info(f"Created URL mapping: {short_code} -> {original_url}")
        
        return URLMapping(
            id=url_id,
            short_code=short_code,
            original_url=original_url,
            created_at=created_at,
            clicks=0,
        )
    
    def get_url_by_code(self, short_code: str) -> Optional[URLMapping]:
        """Get URL mapping by short code."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM urls WHERE short_code = ?",
                (short_code,)
            )
            row = cursor.fetchone()
        
        if row:
            return URLMapping.from_db_row(tuple(row))
        return None
    
    def get_url_by_original(self, original_url: str) -> Optional[URLMapping]:
        """Get URL mapping by original URL."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM urls WHERE original_url = ? LIMIT 1",
                (original_url,)
            )
            row = cursor.fetchone()
        
        if row:
            return URLMapping.from_db_row(tuple(row))
        return None
    
    def increment_clicks(self, short_code: str) -> bool:
        """Increment click counter for a URL."""
        last_accessed = datetime.now(timezone.utc)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE urls 
                SET clicks = clicks + 1, last_accessed = ?
                WHERE short_code = ?
                """,
                (last_accessed.isoformat(), short_code)
            )
            updated = cursor.rowcount > 0
        
        if updated:
            logger.info(f"Incremented clicks for {short_code}")
        
        return updated
    
    def update_url(self, short_code: str, new_url: str) -> bool:
        """Update the original URL for a short code."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE urls SET original_url = ? WHERE short_code = ?",
                (new_url, short_code)
            )
            updated = cursor.rowcount > 0
        
        if updated:
            logger.info(f"Updated URL for {short_code} to {new_url}")
        
        return updated
    
    def delete_url(self, short_code: str) -> bool:
        """Delete a URL mapping."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM urls WHERE short_code = ?",
                (short_code,)
            )
            deleted = cursor.rowcount > 0
        
        if deleted:
            logger.info(f"Deleted URL mapping for {short_code}")
        
        return deleted
    
    def short_code_exists(self, short_code: str) -> bool:
        """Check if short code already exists."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM urls WHERE short_code = ? LIMIT 1",
                (short_code,)
            )
            return cursor.fetchone() is not None
    
    def get_all_urls(self, limit: int = 100, offset: int = 0) -> list[URLMapping]:
        """Get all URL mappings with pagination."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM urls ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, offset)
            )
            rows = cursor.fetchall()
        
        return [URLMapping.from_db_row(tuple(row)) for row in rows]
    
    def get_total_count(self) -> int:
        """Get total count of URL mappings."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM urls")
            return cursor.fetchone()[0]
