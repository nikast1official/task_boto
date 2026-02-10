"""Script to check if the project is set up correctly."""

import sys
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 12):
        print("❌ Python 3.12+ required!")
        return False
    
    print("✓ Python version OK")
    return True


def check_dependencies():
    """Check if required dependencies are installed."""
    required = ["fastapi", "uvicorn", "pydantic", "pytest"]
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies installed")
    return True


def check_project_structure():
    """Check if project structure is correct."""
    required_files = [
        "pyproject.toml",
        "requirements.txt",
        "README.md",
        "run.py",
        "src/url_shortener/__init__.py",
        "src/url_shortener/api.py",
        "src/url_shortener/database.py",
        "src/url_shortener/service.py",
        "tests/conftest.py",
        "tests/test_api.py",
    ]
    
    missing = []
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"❌ {file_path} not found")
            missing.append(file_path)
    
    if missing:
        print(f"\n❌ Missing files: {', '.join(missing)}")
        return False
    
    print("✓ Project structure OK")
    return True


def main():
    """Run all checks."""
    print("=" * 60)
    print("URL Shortener - Setup Check")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{'='*60}")
        print(f"Checking {name}...")
        print("-" * 60)
        result = check_func()
        results.append(result)
    
    print(f"\n{'='*60}")
    if all(results):
        print("✓✓✓ All checks passed! ✓✓✓")
        print("=" * 60)
        print("\nYou can now run the application:")
        print("  python run.py")
        print("\nOr run the tests:")
        print("  pytest")
        print("\nFor more information, see README.md")
        return 0
    else:
        print("❌❌❌ Some checks failed! ❌❌❌")
        print("=" * 60)
        print("\nPlease fix the issues above before running the application.")
        print("See README.md for full installation and troubleshooting.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
