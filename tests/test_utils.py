"""Tests for utility functions."""

import pytest

from url_shortener.utils import (
    extract_domain,
    generate_short_code,
    is_valid_short_code,
    is_valid_url,
    normalize_url,
)


class TestGenerateShortCode:
    """Tests for generate_short_code function."""
    
    def test_default_length(self):
        """Test default code length is 6."""
        code = generate_short_code()
        assert len(code) == 6
    
    def test_custom_length(self):
        """Test custom code length."""
        for length in [3, 8, 10]:
            code = generate_short_code(length)
            assert len(code) == length
    
    def test_alphanumeric(self):
        """Test code contains only alphanumeric characters."""
        code = generate_short_code(20)
        assert code.isalnum()
    
    def test_uniqueness(self):
        """Test multiple calls generate different codes."""
        codes = {generate_short_code() for _ in range(100)}
        # Should be mostly unique (allow for small collision chance)
        assert len(codes) > 95


class TestIsValidURL:
    """Tests for is_valid_url function."""
    
    def test_valid_urls(self):
        """Test valid URL formats."""
        valid_urls = [
            "https://www.example.com",
            "http://example.com",
            "https://subdomain.example.com/path",
            "http://example.com:8080/path?query=value",
        ]
        for url in valid_urls:
            assert is_valid_url(url), f"Should be valid: {url}"
    
    def test_invalid_urls(self):
        """Test invalid URL formats."""
        invalid_urls = [
            "not a url",
            "example.com",
            "ftp://example.com",
            "",
            "http://",
            "https://",
        ]
        for url in invalid_urls:
            assert not is_valid_url(url), f"Should be invalid: {url}"


class TestIsValidShortCode:
    """Tests for is_valid_short_code function."""
    
    def test_valid_codes(self):
        """Test valid short code formats."""
        valid_codes = [
            "abc123",
            "ABC_123",
            "test-code",
            "short",
            "a" * 20,  # Maximum length
        ]
        for code in valid_codes:
            assert is_valid_short_code(code), f"Should be valid: {code}"
    
    def test_invalid_codes(self):
        """Test invalid short code formats."""
        invalid_codes = [
            "ab",  # Too short
            "a" * 21,  # Too long
            "hello world",  # Contains space
            "test@code",  # Special character
            "",
            "test.code",
        ]
        for code in invalid_codes:
            assert not is_valid_short_code(code), f"Should be invalid: {code}"


class TestNormalizeURL:
    """Tests for normalize_url function."""
    
    def test_remove_trailing_slash(self):
        """Test trailing slash removal."""
        assert normalize_url("https://example.com/") == "https://example.com"
        assert normalize_url("https://example.com/path/") == "https://example.com/path"
    
    def test_strip_whitespace(self):
        """Test whitespace stripping."""
        assert normalize_url("  https://example.com  ") == "https://example.com"
    
    def test_no_trailing_slash(self):
        """Test URL without trailing slash remains unchanged."""
        url = "https://example.com"
        assert normalize_url(url) == url


class TestExtractDomain:
    """Tests for extract_domain function."""
    
    def test_extract_domain(self):
        """Test domain extraction."""
        assert extract_domain("https://www.example.com/path") == "www.example.com"
        assert extract_domain("http://example.com:8080") == "example.com:8080"
    
    def test_invalid_url(self):
        """Test invalid URL returns None."""
        assert extract_domain("not a url") is None
