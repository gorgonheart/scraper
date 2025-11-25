"""Filename sanitization utilities for cross-platform compatibility."""

import re
import unicodedata
from pathlib import Path


class FilenameSanitizer:
    """Handles filename sanitization for cross-platform compatibility."""
    
    # Characters that are invalid in filenames on Windows, macOS, or Linux
    INVALID_CHARS = r'[<>:"/\\|?*\x00-\x1f]'
    
    @staticmethod
    def sanitize(title: str, max_length: int = 200) -> str:
        """
        Convert page title to valid filename.
        
        Args:
            title: The page title to sanitize
            max_length: Maximum length for the filename (default 200)
            
        Returns:
            A sanitized filename safe for all major operating systems
        """
        if not title or not title.strip():
            # Handle empty or whitespace-only titles
            return "untitled"
        
        # Normalize unicode characters (e.g., convert accented chars to ASCII equivalents where possible)
        # Use NFKD normalization to decompose characters
        normalized = unicodedata.normalize('NFKD', title)
        
        # Remove invalid characters
        sanitized = re.sub(FilenameSanitizer.INVALID_CHARS, '_', normalized)
        
        # Replace multiple spaces or underscores with single underscore
        sanitized = re.sub(r'[\s_]+', '_', sanitized)
        
        # Remove leading/trailing underscores, dots, and spaces
        sanitized = sanitized.strip('_. ')
        
        # Handle reserved Windows filenames (CON, PRN, AUX, NUL, COM1-9, LPT1-9)
        reserved_names = {
            'CON', 'PRN', 'AUX', 'NUL',
            'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
            'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
        }
        name_upper = sanitized.upper()
        if name_upper in reserved_names or name_upper.split('.')[0] in reserved_names:
            sanitized = f"_{sanitized}"
        
        # Limit length
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length].rstrip('_. ')
        
        # Final check - if somehow we ended up with empty string, use fallback
        if not sanitized:
            return "untitled"
        
        return sanitized
    
    @staticmethod
    def ensure_unique(filepath: Path) -> Path:
        """
        Ensure filename is unique by adding counter if needed.
        
        Args:
            filepath: The desired file path
            
        Returns:
            A unique file path (may have counter appended)
        """
        if not filepath.exists():
            return filepath
        
        # Split into stem and suffix
        stem = filepath.stem
        suffix = filepath.suffix
        parent = filepath.parent
        
        # Try adding counter until we find a unique name
        counter = 1
        while True:
            new_path = parent / f"{stem}_{counter}{suffix}"
            if not new_path.exists():
                return new_path
            counter += 1
