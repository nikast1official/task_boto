"""Convenient script to run the application."""

import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from url_shortener.main import main

if __name__ == "__main__":
    main()
