"""Tests for URL shortener service."""

import pytest

from url_shortener.service import URLShortenerService


class TestShortenURL:
    """Tests for shorten_url method."""
    
    def test_shorten_valid_url(self, service):
        """Test shortening a valid URL."""
        url_mapping = service.shorten_url("https://example.com")
        
        assert url_mapping.short_code is not None
        assert len(url_mapping.short_code) == 6
        assert url_mapping.original_url == "https://example.com"
        assert url_mapping.clicks == 0
    
    def test_shorten_invalid_url(self, service):
        """Test shortening an invalid URL raises ValueError."""
        with pytest.raises(ValueError, match="Invalid URL format"):
            service.shorten_url("not a url")
    
    def test_shorten_with_custom_code(self, service):
        """Test shortening with custom code."""
        url_mapping = service.shorten_url(
            "https://example.com",
            custom_code="mycustom"
        )
        
        assert url_mapping.short_code == "mycustom"
    
    def test_shorten_with_invalid_custom_code(self, service):
        """Test shortening with invalid custom code raises ValueError."""
        with pytest.raises(ValueError, match="Invalid custom code format"):
            service.shorten_url("https://example.com", custom_code="ab")
        
        with pytest.raises(ValueError, match="Invalid custom code format"):
            service.shorten_url("https://example.com", custom_code="test code")
    
    def test_shorten_with_taken_custom_code(self, service):
        """Test shortening with already taken custom code raises ValueError."""
        service.shorten_url("https://example.com", custom_code="taken")
        
        with pytest.raises(ValueError, match="Custom code already taken"):
            service.shorten_url("https://another.com", custom_code="taken")
    
    def test_shorten_duplicate_url(self, service):
        """Test shortening duplicate URL returns existing mapping."""
        first = service.shorten_url("https://example.com")
        second = service.shorten_url("https://example.com")
        
        assert first.short_code == second.short_code
        assert first.id == second.id
    
    def test_shorten_duplicate_url_with_allow_duplicates(self, service):
        """Test shortening duplicate URL with allow_duplicates creates new mapping."""
        first = service.shorten_url("https://example.com")
        second = service.shorten_url("https://example.com", allow_duplicates=True)
        
        assert first.short_code != second.short_code
    
    def test_url_normalization(self, service):
        """Test URL normalization on shortening."""
        mapping1 = service.shorten_url("https://example.com/")
        mapping2 = service.shorten_url("https://example.com")
        
        # Should return same mapping due to normalization
        assert mapping1.short_code == mapping2.short_code


class TestGetOriginalURL:
    """Tests for get_original_url method."""
    
    def test_get_existing_url(self, service):
        """Test getting existing URL."""
        url_mapping = service.shorten_url("https://example.com")
        
        original = service.get_original_url(url_mapping.short_code)
        assert original == "https://example.com"
    
    def test_get_nonexistent_url(self, service):
        """Test getting nonexistent URL returns None."""
        original = service.get_original_url("nonexistent")
        assert original is None
    
    def test_get_url_increments_clicks(self, service):
        """Test getting URL increments click counter."""
        url_mapping = service.shorten_url("https://example.com")
        
        # Access multiple times
        for _ in range(3):
            service.get_original_url(url_mapping.short_code)
        
        stats = service.get_url_stats(url_mapping.short_code)
        assert stats.clicks == 3


class TestGetURLStats:
    """Tests for get_url_stats method."""
    
    def test_get_stats_existing_url(self, service):
        """Test getting statistics for existing URL."""
        url_mapping = service.shorten_url("https://example.com")
        
        stats = service.get_url_stats(url_mapping.short_code)
        
        assert stats is not None
        assert stats.short_code == url_mapping.short_code
        assert stats.original_url == "https://example.com"
        assert stats.clicks == 0
        assert stats.last_accessed is None
    
    def test_get_stats_nonexistent_url(self, service):
        """Test getting statistics for nonexistent URL returns None."""
        stats = service.get_url_stats("nonexistent")
        assert stats is None
    
    def test_stats_after_access(self, service):
        """Test statistics update after access."""
        url_mapping = service.shorten_url("https://example.com")
        service.get_original_url(url_mapping.short_code)
        
        stats = service.get_url_stats(url_mapping.short_code)
        assert stats.clicks == 1
        assert stats.last_accessed is not None


class TestUpdateURL:
    """Tests for update_url method."""
    
    def test_update_existing_url(self, service):
        """Test updating existing URL."""
        url_mapping = service.shorten_url("https://example.com")
        
        updated = service.update_url(url_mapping.short_code, "https://new-url.com")
        assert updated is True
        
        original = service.get_original_url(url_mapping.short_code)
        assert original == "https://new-url.com"
    
    def test_update_nonexistent_url(self, service):
        """Test updating nonexistent URL returns False."""
        updated = service.update_url("nonexistent", "https://example.com")
        assert updated is False
    
    def test_update_with_invalid_url(self, service):
        """Test updating with invalid URL raises ValueError."""
        url_mapping = service.shorten_url("https://example.com")
        
        with pytest.raises(ValueError, match="Invalid URL format"):
            service.update_url(url_mapping.short_code, "not a url")


class TestDeleteURL:
    """Tests for delete_url method."""
    
    def test_delete_existing_url(self, service):
        """Test deleting existing URL."""
        url_mapping = service.shorten_url("https://example.com")
        
        deleted = service.delete_url(url_mapping.short_code)
        assert deleted is True
        
        original = service.get_original_url(url_mapping.short_code)
        assert original is None
    
    def test_delete_nonexistent_url(self, service):
        """Test deleting nonexistent URL returns False."""
        deleted = service.delete_url("nonexistent")
        assert deleted is False


class TestListURLs:
    """Tests for list_urls method."""
    
    def test_list_empty(self, service):
        """Test listing URLs when database is empty."""
        urls = service.list_urls()
        assert len(urls) == 0
    
    def test_list_with_urls(self, service):
        """Test listing URLs."""
        # Create multiple URLs
        for i in range(5):
            service.shorten_url(f"https://example{i}.com", custom_code=f"test{i}")
        
        urls = service.list_urls()
        assert len(urls) == 5
    
    def test_list_pagination(self, service):
        """Test listing URLs with pagination."""
        # Create multiple URLs
        for i in range(10):
            service.shorten_url(f"https://example{i}.com", custom_code=f"test{i}")
        
        # Get first page
        page1 = service.list_urls(limit=5, offset=0)
        assert len(page1) == 5
        
        # Get second page
        page2 = service.list_urls(limit=5, offset=5)
        assert len(page2) == 5
        
        # Ensure different results
        page1_codes = {url.short_code for url in page1}
        page2_codes = {url.short_code for url in page2}
        assert page1_codes.isdisjoint(page2_codes)


class TestGetTotalCount:
    """Tests for get_total_count method."""
    
    def test_count_empty(self, service):
        """Test count when database is empty."""
        assert service.get_total_count() == 0
    
    def test_count_with_urls(self, service):
        """Test count with URLs."""
        for i in range(3):
            service.shorten_url(f"https://example{i}.com")
        
        assert service.get_total_count() == 3
