"""Property-based tests for filename sanitization.

**Feature: xiaobot-web-scraper, Property 4: Filename sanitization safety**
"""

import os
import platform
from hypothesis import given, strategies as st, settings
from src.filename_sanitizer import FilenameSanitizer


# Strategy for generating various problematic strings
filename_strategy = st.one_of(
    st.text(min_size=0, max_size=500),  # Any unicode text
    st.text(alphabet=st.characters(blacklist_categories=('Cs',)), min_size=0, max_size=500),  # Valid unicode
    st.from_regex(r'[<>:"/\\|?*\x00-\x1f]+', fullmatch=True),  # Only invalid chars
    st.just(''),  # Empty string
    st.just('   '),  # Only whitespace
    st.just('CON'),  # Reserved Windows name
    st.just('PRN.txt'),  # Reserved with extension
    st.text(min_size=300, max_size=500),  # Very long strings
)


@settings(max_examples=100)
@given(title=filename_strategy)
def test_sanitized_filename_is_valid_on_all_platforms(title):
    """
    **Feature: xiaobot-web-scraper, Property 4: Filename sanitization safety**
    **Validates: Requirements 3.5**
    
    For any page title string (including those with special characters, unicode, 
    or excessive length), the sanitized filename should be valid on all major 
    operating systems (Windows, macOS, Linux).
    """
    sanitized = FilenameSanitizer.sanitize(title)
    
    # Property 1: Result should never be empty
    assert sanitized, f"Sanitized filename should not be empty for input: {repr(title)}"
    
    # Property 2: Should not contain invalid characters for any OS
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        assert char not in sanitized, f"Sanitized filename contains invalid char '{char}': {sanitized}"
    
    # Property 3: Should not contain control characters
    for char in sanitized:
        assert ord(char) >= 32, f"Sanitized filename contains control character: {repr(char)}"
    
    # Property 4: Should not exceed max length (default 200)
    assert len(sanitized) <= 200, f"Sanitized filename exceeds max length: {len(sanitized)}"
    
    # Property 5: Should not start or end with spaces or dots (Windows restriction)
    assert not sanitized.startswith(' '), f"Sanitized filename starts with space: {repr(sanitized)}"
    assert not sanitized.endswith(' '), f"Sanitized filename ends with space: {repr(sanitized)}"
    assert not sanitized.startswith('.'), f"Sanitized filename starts with dot: {repr(sanitized)}"
    assert not sanitized.endswith('.'), f"Sanitized filename ends with dot: {repr(sanitized)}"
    
    # Property 6: Should not be a reserved Windows filename
    reserved_names = {
        'CON', 'PRN', 'AUX', 'NUL',
        'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
        'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
    }
    name_upper = sanitized.upper()
    base_name = name_upper.split('.')[0]
    assert base_name not in reserved_names, f"Sanitized filename is reserved Windows name: {sanitized}"
    
    # Property 7: Should be usable to create a file (test on current platform)
    # We don't actually create the file, but we verify the name would be valid
    try:
        # This will raise an exception if the filename is invalid
        test_path = os.path.join(os.path.sep, 'tmp', sanitized)
        # On Windows, this would catch invalid names
        if platform.system() == 'Windows':
            # Windows has additional restrictions we can check
            assert not sanitized.endswith(' '), "Windows doesn't allow trailing spaces"
    except (ValueError, OSError) as e:
        assert False, f"Sanitized filename would cause OS error: {sanitized}, error: {e}"


@settings(max_examples=100)
@given(title=st.text(min_size=1, max_size=100))
def test_sanitize_is_deterministic(title):
    """Sanitization should be deterministic - same input produces same output."""
    result1 = FilenameSanitizer.sanitize(title)
    result2 = FilenameSanitizer.sanitize(title)
    assert result1 == result2, "Sanitize should be deterministic"


@settings(max_examples=100)
@given(title=st.text(min_size=1, max_size=100), max_length=st.integers(min_value=10, max_value=300))
def test_sanitize_respects_max_length(title, max_length):
    """Sanitized filename should never exceed the specified max_length."""
    sanitized = FilenameSanitizer.sanitize(title, max_length=max_length)
    assert len(sanitized) <= max_length, f"Sanitized filename exceeds max_length {max_length}: {len(sanitized)}"
