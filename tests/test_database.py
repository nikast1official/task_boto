"""Tests for database operations."""

import pytest
from datetime import datetime

from url_shortener.models import URLMapping


class TestDatabase:
    """Tests for Database class."""
    
    def test_create_url(self, temp_db):
        """Test creating a URL mapping."""
        url_mapping = temp_db.create_url("test123", "https://example.com")
        
        assert url_mapping.id is not None
        assert url_mapping.short_code == "test123"
        assert url_mapping.original_url == "https://example.com"
        assert url_mapping.clicks == 0
        assert isinstance(url_mapping.created_at, datetime)
    
    def test_create_duplicate_code_raises_error(self, temp_db):
        """Test creating duplicate short code raises error."""
        temp_db.create_url("test123", "https://example.com")
        
        with pytest.raises(Exception):  # SQLite IntegrityError
            temp_db.create_url("test123", "https://another.com")
    
    def test_get_url_by_code(self, temp_db):
        """Test retrieving URL by short code."""
        temp_db.create_url("test123", "https://example.com")
        
        url_mapping = temp_db.get_url_by_code("test123")
        
        assert url_mapping is not None
        assert url_mapping.short_code == "test123"
        assert url_mapping.original_url == "https://example.com"
    
    def test_get_nonexistent_code(self, temp_db):
        """Test retrieving nonexistent code returns None."""
        url_mapping = temp_db.get_url_by_code("nonexistent")
        assert url_mapping is None
    
    def test_get_url_by_original(self, temp_db):
        """Test retrieving URL by original URL."""
        temp_db.create_url("test123", "https://example.com")
        
        url_mapping = temp_db.get_url_by_original("https://example.com")
        
        assert url_mapping is not None
        assert url_mapping.short_code == "test123"
    
    def test_increment_clicks(self, temp_db):
        """Test incrementing click counter."""
        temp_db.create_url("test123", "https://example.com")
        
        # Increment multiple times
        for i in range(3):
            assert temp_db.increment_clicks("test123")
        
        url_mapping = temp_db.get_url_by_code("test123")
        assert url_mapping.clicks == 3
        assert url_mapping.last_accessed is not None
    
    def test_increment_nonexistent_code(self, temp_db):
        """Test incrementing nonexistent code returns False."""
        result = temp_db.increment_clicks("nonexistent")
        assert result is False
    
    def test_update_url(self, temp_db):
        """Test updating URL mapping."""
        temp_db.create_url("test123", "https://example.com")
        
        updated = temp_db.update_url("test123", "https://new-url.com")
        assert updated is True
        
        url_mapping = temp_db.get_url_by_code("test123")
        assert url_mapping.original_url == "https://new-url.com"
    
    def test_update_nonexistent_code(self, temp_db):
        """Test updating nonexistent code returns False."""
        updated = temp_db.update_url("nonexistent", "https://example.com")
        assert updated is False
    
    def test_delete_url(self, temp_db):
        """Test deleting URL mapping."""
        temp_db.create_url("test123", "https://example.com")
        
        deleted = temp_db.delete_url("test123")
        assert deleted is True
        
        url_mapping = temp_db.get_url_by_code("test123")
        assert url_mapping is None
    
    def test_delete_nonexistent_code(self, temp_db):
        """Test deleting nonexistent code returns False."""
        deleted = temp_db.delete_url("nonexistent")
        assert deleted is False
    
    def test_short_code_exists(self, temp_db):
        """Test checking if short code exists."""
        temp_db.create_url("test123", "https://example.com")
        
        assert temp_db.short_code_exists("test123") is True
        assert temp_db.short_code_exists("nonexistent") is False
    
    def test_get_all_urls(self, temp_db):
        """Test getting all URLs with pagination."""
        # Create multiple URLs
        for i in range(5):
            temp_db.create_url(f"test{i}", f"https://example{i}.com")
        
        # Get all URLs
        urls = temp_db.get_all_urls(limit=10, offset=0)
        assert len(urls) == 5
        
        # Test pagination
        urls_page1 = temp_db.get_all_urls(limit=2, offset=0)
        assert len(urls_page1) == 2
        
        urls_page2 = temp_db.get_all_urls(limit=2, offset=2)
        assert len(urls_page2) == 2
    
    def test_get_total_count(self, temp_db):
        """Test getting total count of URLs."""
        assert temp_db.get_total_count() == 0
        
        # Create URLs
        for i in range(3):
            temp_db.create_url(f"test{i}", f"https://example{i}.com")
        
        assert temp_db.get_total_count() == 3


class TestURLMapping:
    """Tests for URLMapping model."""
    
    def test_from_db_row(self):
        """Test creating URLMapping from database row."""
        row = (
            1,
            "test123",
            "https://example.com",
            "2024-01-01T12:00:00",
            5,
            "2024-01-02T12:00:00"
        )
        
        mapping = URLMapping.from_db_row(row)
        
        assert mapping.id == 1
        assert mapping.short_code == "test123"
        assert mapping.original_url == "https://example.com"
        assert mapping.clicks == 5
        assert isinstance(mapping.created_at, datetime)
        assert isinstance(mapping.last_accessed, datetime)
    
    def test_from_db_row_no_last_accessed(self):
        """Test creating URLMapping with null last_accessed."""
        row = (
            1,
            "test123",
            "https://example.com",
            "2024-01-01T12:00:00",
            0,
            None
        )
        
        mapping = URLMapping.from_db_row(row)
        assert mapping.last_accessed is None
