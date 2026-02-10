"""Tests for API endpoints."""

import pytest
from fastapi import status

# Use 422 directly to avoid deprecation warning (HTTP_422_UNPROCESSABLE_ENTITY)
HTTP_422 = getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422)


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root(self, client):
        """Test root endpoint returns API information."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "total_urls" in data


class TestShortenEndpoint:
    """Tests for POST /shorten endpoint."""
    
    def test_shorten_valid_url(self, client):
        """Test shortening a valid URL."""
        response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "short_code" in data
        assert "short_url" in data
        assert data["original_url"] == "https://example.com"
        assert "created_at" in data
    
    def test_shorten_with_custom_code(self, client):
        """Test shortening with custom code."""
        response = client.post(
            "/shorten",
            json={"url": "https://example.com", "custom_code": "mycustom"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["short_code"] == "mycustom"
    
    def test_shorten_invalid_url(self, client):
        """Test shortening invalid URL returns 422 (validation error)."""
        response = client.post(
            "/shorten",
            json={"url": "not a url"}
        )
        
        assert response.status_code == HTTP_422
    
    def test_shorten_missing_url(self, client):
        """Test shortening without URL returns 422."""
        response = client.post("/shorten", json={})
        
        assert response.status_code == HTTP_422
    
    def test_shorten_duplicate_custom_code(self, client):
        """Test shortening with duplicate custom code returns 400."""
        client.post(
            "/shorten",
            json={"url": "https://example.com", "custom_code": "taken"}
        )
        
        response = client.post(
            "/shorten",
            json={"url": "https://another.com", "custom_code": "taken"}
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_shorten_invalid_custom_code(self, client):
        """Test shortening with invalid custom code returns 422."""
        response = client.post(
            "/shorten",
            json={"url": "https://example.com", "custom_code": "ab"}  # Too short
        )
        
        assert response.status_code == HTTP_422
    
    def test_shorten_url_without_scheme(self, client):
        """Test URL without http/https returns 422."""
        response = client.post(
            "/shorten",
            json={"url": "example.com"}
        )
        
        assert response.status_code == HTTP_422


class TestRedirectEndpoint:
    """Tests for GET /{code} endpoint."""
    
    def test_redirect_existing_code(self, client):
        """Test redirecting with existing code."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Test redirect
        response = client.get(f"/{short_code}", follow_redirects=False)
        
        assert response.status_code == status.HTTP_302_FOUND
        assert response.headers["location"] == "https://example.com"
    
    def test_redirect_nonexistent_code(self, client):
        """Test redirecting with nonexistent code returns 404."""
        response = client.get("/nonexistent")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_redirect_increments_clicks(self, client):
        """Test redirect increments click counter."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Access multiple times
        for _ in range(3):
            client.get(f"/{short_code}", follow_redirects=False)
        
        # Check stats
        stats_response = client.get(f"/stats/{short_code}")
        assert stats_response.json()["clicks"] == 3


class TestStatsEndpoint:
    """Tests for GET /stats/{code} endpoint."""
    
    def test_get_stats_existing_url(self, client):
        """Test getting statistics for existing URL."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Get stats
        response = client.get(f"/stats/{short_code}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["short_code"] == short_code
        assert data["original_url"] == "https://example.com"
        assert data["clicks"] == 0
        assert "created_at" in data
    
    def test_get_stats_nonexistent_url(self, client):
        """Test getting statistics for nonexistent URL returns 404."""
        response = client.get("/stats/nonexistent")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_stats_after_access(self, client):
        """Test statistics after URL access."""
        # Create and access URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        client.get(f"/{short_code}", follow_redirects=False)
        
        # Check stats
        response = client.get(f"/stats/{short_code}")
        data = response.json()
        assert data["clicks"] == 1
        assert data["last_accessed"] is not None


class TestUpdateEndpoint:
    """Tests for PUT /{code} endpoint."""
    
    def test_update_existing_url(self, client):
        """Test updating existing URL."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Update URL
        response = client.put(
            f"/{short_code}",
            json={"url": "https://new-url.com"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify update
        redirect_response = client.get(f"/{short_code}", follow_redirects=False)
        assert redirect_response.headers["location"] == "https://new-url.com"
    
    def test_update_nonexistent_url(self, client):
        """Test updating nonexistent URL returns 404."""
        response = client.put(
            "/nonexistent",
            json={"url": "https://example.com"}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_with_invalid_url(self, client):
        """Test updating with invalid URL returns 422."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Try to update with invalid URL
        response = client.put(
            f"/{short_code}",
            json={"url": "not a url"}
        )
        
        assert response.status_code == HTTP_422


class TestDeleteEndpoint:
    """Tests for DELETE /{code} endpoint."""
    
    def test_delete_existing_url(self, client):
        """Test deleting existing URL."""
        # Create a shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Delete URL
        response = client.delete(f"/{short_code}")
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify deletion
        redirect_response = client.get(f"/{short_code}")
        assert redirect_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_nonexistent_url(self, client):
        """Test deleting nonexistent URL returns 404."""
        response = client.delete("/nonexistent")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestListEndpoint:
    """Tests for GET /api/urls endpoint."""
    
    def test_list_empty(self, client):
        """Test listing URLs when database is empty."""
        response = client.get("/api/urls")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["urls"]) == 0
        assert data["total"] == 0
    
    def test_list_with_urls(self, client):
        """Test listing URLs."""
        # Create multiple URLs
        for i in range(3):
            client.post(
                "/shorten",
                json={"url": f"https://example{i}.com", "custom_code": f"test{i}"}
            )
        
        response = client.get("/api/urls")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["urls"]) == 3
        assert data["total"] == 3
    
    def test_list_pagination(self, client):
        """Test listing URLs with pagination."""
        # Create multiple URLs
        for i in range(10):
            client.post(
                "/shorten",
                json={"url": f"https://example{i}.com", "custom_code": f"test{i}"}
            )
        
        # Get first page
        response1 = client.get("/api/urls?limit=5&offset=0")
        data1 = response1.json()
        assert len(data1["urls"]) == 5
        
        # Get second page
        response2 = client.get("/api/urls?limit=5&offset=5")
        data2 = response2.json()
        assert len(data2["urls"]) == 5
        
        # Verify total count
        assert data1["total"] == 10
        assert data2["total"] == 10


class TestIntegration:
    """Integration tests for complete workflows."""
    
    def test_complete_workflow(self, client):
        """Test complete URL shortening workflow."""
        # 1. Create shortened URL
        create_response = client.post(
            "/shorten",
            json={"url": "https://example.com"}
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        short_code = create_response.json()["short_code"]
        
        # 2. Access the URL
        redirect_response = client.get(f"/{short_code}", follow_redirects=False)
        assert redirect_response.status_code == status.HTTP_302_FOUND
        
        # 3. Check statistics
        stats_response = client.get(f"/stats/{short_code}")
        assert stats_response.json()["clicks"] == 1
        
        # 4. Update URL
        update_response = client.put(
            f"/{short_code}",
            json={"url": "https://new-url.com"}
        )
        assert update_response.status_code == status.HTTP_200_OK
        
        # 5. Verify update
        redirect_response2 = client.get(f"/{short_code}", follow_redirects=False)
        assert redirect_response2.headers["location"] == "https://new-url.com"
        
        # 6. Delete URL
        delete_response = client.delete(f"/{short_code}")
        assert delete_response.status_code == status.HTTP_200_OK
        
        # 7. Verify deletion
        redirect_response3 = client.get(f"/{short_code}")
        assert redirect_response3.status_code == status.HTTP_404_NOT_FOUND
    
    def test_multiple_urls_workflow(self, client):
        """Test workflow with multiple URLs."""
        urls = [
            "https://google.com",
            "https://github.com",
            "https://stackoverflow.com"
        ]
        
        # Create multiple URLs
        short_codes = []
        for url in urls:
            response = client.post("/shorten", json={"url": url})
            short_codes.append(response.json()["short_code"])
        
        # Access all URLs
        for code in short_codes:
            client.get(f"/{code}", follow_redirects=False)
        
        # List all URLs
        list_response = client.get("/api/urls")
        assert len(list_response.json()["urls"]) == 3
        
        # Verify all have been accessed
        for url_data in list_response.json()["urls"]:
            assert url_data["clicks"] == 1
