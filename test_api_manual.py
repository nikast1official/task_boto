"""
Скрипт для ручного тестирования API.
Запустите этот скрипт после запуска приложения для быстрой проверки всех endpoints.
"""

import requests
import sys
import time
from typing import Optional

BASE_URL = "http://localhost:8000"


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    """Print formatted header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")


def print_success(text: str):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")


def print_error(text: str):
    """Print error message."""
    print(f"{Colors.RED}✗ {text}{Colors.END}")


def print_info(text: str):
    """Print info message."""
    print(f"{Colors.YELLOW}ℹ {text}{Colors.END}")


def check_api_running() -> bool:
    """Check if API is running."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def test_health_check():
    """Test health check endpoint."""
    print_header("Test 1: Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print_success(f"Health check passed")
            print_info(f"Status: {data['status']}")
            print_info(f"Version: {data['version']}")
            print_info(f"Total URLs: {data['total_urls']}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Health check error: {e}")
        return False


def test_shorten_url():
    """Test URL shortening."""
    print_header("Test 2: Shorten URL")
    
    try:
        test_url = "https://github.com/python/cpython"
        response = requests.post(
            f"{BASE_URL}/shorten",
            json={"url": test_url}
        )
        
        if response.status_code == 201:
            data = response.json()
            print_success("URL shortened successfully")
            print_info(f"Original: {data['original_url']}")
            print_info(f"Short code: {data['short_code']}")
            print_info(f"Short URL: {data['short_url']}")
            return data['short_code']
        else:
            print_error(f"Failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except Exception as e:
        print_error(f"Error: {e}")
        return None


def test_custom_code():
    """Test custom short code."""
    print_header("Test 3: Custom Short Code")
    
    try:
        custom_code = f"test{int(time.time())}"  # Unique code
        test_url = "https://fastapi.tiangolo.com"
        
        response = requests.post(
            f"{BASE_URL}/shorten",
            json={"url": test_url, "custom_code": custom_code}
        )
        
        if response.status_code == 201:
            data = response.json()
            if data['short_code'] == custom_code:
                print_success(f"Custom code '{custom_code}' created successfully")
                return custom_code
            else:
                print_error("Custom code doesn't match")
                return None
        else:
            print_error(f"Failed with status {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Error: {e}")
        return None


def test_redirect(short_code: str):
    """Test redirect."""
    print_header("Test 4: Redirect")
    
    try:
        response = requests.get(
            f"{BASE_URL}/{short_code}",
            allow_redirects=False
        )
        
        if response.status_code == 302:
            location = response.headers.get('location')
            print_success("Redirect successful")
            print_info(f"Status: 302 Found")
            print_info(f"Location: {location}")
            return True
        else:
            print_error(f"Expected 302, got {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def test_stats(short_code: str):
    """Test statistics."""
    print_header("Test 5: Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/stats/{short_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_success("Statistics retrieved")
            print_info(f"Short code: {data['short_code']}")
            print_info(f"Original URL: {data['original_url']}")
            print_info(f"Clicks: {data['clicks']}")
            print_info(f"Created: {data['created_at']}")
            print_info(f"Last accessed: {data.get('last_accessed', 'Never')}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def test_update(short_code: str):
    """Test URL update."""
    print_header("Test 6: Update URL")
    
    try:
        new_url = "https://docs.python.org"
        response = requests.put(
            f"{BASE_URL}/{short_code}",
            json={"url": new_url}
        )
        
        if response.status_code == 200:
            print_success("URL updated successfully")
            
            # Verify update
            stats_response = requests.get(f"{BASE_URL}/stats/{short_code}")
            if stats_response.status_code == 200:
                data = stats_response.json()
                if data['original_url'] == new_url:
                    print_success(f"Verified: URL changed to {new_url}")
                    return True
                else:
                    print_error("Update verification failed")
                    return False
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def test_list_urls():
    """Test listing URLs."""
    print_header("Test 7: List URLs")
    
    try:
        response = requests.get(f"{BASE_URL}/api/urls?limit=5")
        
        if response.status_code == 200:
            data = response.json()
            print_success("URLs listed successfully")
            print_info(f"Total URLs: {data['total']}")
            print_info(f"Showing: {len(data['urls'])} URLs")
            
            for url in data['urls'][:3]:  # Show first 3
                print_info(f"  • {url['short_code']} → {url['original_url'][:50]}...")
            
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def test_delete(short_code: str):
    """Test URL deletion."""
    print_header("Test 8: Delete URL")
    
    try:
        response = requests.delete(f"{BASE_URL}/{short_code}")
        
        if response.status_code == 200:
            print_success("URL deleted successfully")
            
            # Verify deletion
            verify_response = requests.get(f"{BASE_URL}/{short_code}")
            if verify_response.status_code == 404:
                print_success("Verified: URL no longer exists")
                return True
            else:
                print_error("Deletion verification failed")
                return False
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def test_error_cases():
    """Test error handling."""
    print_header("Test 9: Error Handling")
    
    all_passed = True
    
    # Test invalid URL
    try:
        response = requests.post(
            f"{BASE_URL}/shorten",
            json={"url": "not-a-url"}
        )
        if response.status_code == 400:
            print_success("Invalid URL rejected correctly (400)")
        else:
            print_error(f"Invalid URL: expected 400, got {response.status_code}")
            all_passed = False
    except Exception as e:
        print_error(f"Error: {e}")
        all_passed = False
    
    # Test nonexistent code
    try:
        response = requests.get(f"{BASE_URL}/nonexistent123456")
        if response.status_code == 404:
            print_success("Nonexistent code returns 404 correctly")
        else:
            print_error(f"Nonexistent code: expected 404, got {response.status_code}")
            all_passed = False
    except Exception as e:
        print_error(f"Error: {e}")
        all_passed = False
    
    # Test invalid custom code
    try:
        response = requests.post(
            f"{BASE_URL}/shorten",
            json={"url": "https://example.com", "custom_code": "ab"}  # Too short
        )
        if response.status_code == 422:
            print_success("Invalid custom code rejected correctly (422)")
        else:
            print_error(f"Invalid custom code: expected 422, got {response.status_code}")
            all_passed = False
    except Exception as e:
        print_error(f"Error: {e}")
        all_passed = False
    
    return all_passed


def main():
    """Run all tests."""
    print(f"\n{Colors.BOLD}URL Shortener - API Manual Test{Colors.END}")
    print(f"{Colors.BOLD}Testing API at: {BASE_URL}{Colors.END}")
    
    # Check if API is running
    print_info("Checking if API is running...")
    if not check_api_running():
        print_error("API is not running!")
        print_info("Please start the API first: python run.py")
        sys.exit(1)
    
    print_success("API is running")
    
    # Run tests
    results = []
    
    # Test 1: Health check
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Shorten URL
    short_code = test_shorten_url()
    results.append(("Shorten URL", short_code is not None))
    
    if not short_code:
        print_error("Cannot continue tests without a short code")
        return
    
    # Test 3: Custom code
    custom_code = test_custom_code()
    results.append(("Custom Code", custom_code is not None))
    
    # Test 4: Redirect
    results.append(("Redirect", test_redirect(short_code)))
    
    # Test 5: Statistics
    results.append(("Statistics", test_stats(short_code)))
    
    # Test 6: Update
    results.append(("Update URL", test_update(short_code)))
    
    # Test 7: List URLs
    results.append(("List URLs", test_list_urls()))
    
    # Test 8: Delete
    if custom_code:
        results.append(("Delete URL", test_delete(custom_code)))
    
    # Test 9: Error handling
    results.append(("Error Handling", test_error_cases()))
    
    # Summary
    print_header("Test Summary")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = f"{Colors.GREEN}✓ PASSED{Colors.END}" if result else f"{Colors.RED}✗ FAILED{Colors.END}"
        print(f"{name:.<50} {status}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 All tests passed! API is working correctly.{Colors.END}")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ Some tests failed. Please check the errors above.{Colors.END}")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Tests interrupted by user{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}Unexpected error: {e}{Colors.END}")
        sys.exit(1)
