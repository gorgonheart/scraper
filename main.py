"""Main entry point for the xiaobot web scraper CLI."""

import os
import sys
import platform

# Set library path for WeasyPrint on macOS
if platform.system() == 'Darwin':  # macOS
    homebrew_lib = '/opt/homebrew/lib'
    if os.path.exists(homebrew_lib):
        dyld_path = os.environ.get('DYLD_LIBRARY_PATH', '')
        if homebrew_lib not in dyld_path:
            os.environ['DYLD_LIBRARY_PATH'] = f"{homebrew_lib}:{dyld_path}" if dyld_path else homebrew_lib

from src.cli import main

if __name__ == "__main__":
    main()
