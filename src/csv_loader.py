"""CSV URL loader for reading and validating URLs from CSV files."""

import re
from pathlib import Path
from typing import List, Tuple
import pandas as pd


class CSVParseError(Exception):
    """Raised when CSV parsing fails."""
    pass


class CSVLoader:
    """Handles loading and validating URLs from CSV files."""
    
    # Simple URL validation regex
    URL_PATTERN = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    
    @staticmethod
    def load_urls_from_csv(csv_path: Path, url_column: str = 'url') -> List[str]:
        """
        Read and parse URLs from CSV file.
        
        Args:
            csv_path: Path to the CSV file
            url_column: Name of the column containing URLs (default 'url')
            
        Returns:
            List of valid URLs
            
        Raises:
            CSVParseError: If CSV is malformed, empty, or contains invalid URLs
        """
        if not csv_path.exists():
            raise CSVParseError(f"CSV file not found: {csv_path}")
        
        try:
            # Read CSV file
            df = pd.read_csv(csv_path)
        except pd.errors.EmptyDataError:
            raise CSVParseError(f"CSV file is empty: {csv_path}")
        except pd.errors.ParserError as e:
            raise CSVParseError(f"Malformed CSV file: {csv_path}\nError: {str(e)}")
        except Exception as e:
            raise CSVParseError(f"Failed to read CSV file: {csv_path}\nError: {str(e)}")
        
        # Check if CSV is empty
        if df.empty:
            raise CSVParseError(f"CSV file contains no data: {csv_path}")
        
        # Check if URL column exists
        if url_column not in df.columns:
            # Try to find a column that might contain URLs
            possible_columns = [col for col in df.columns if 'url' in col.lower()]
            if possible_columns:
                url_column = possible_columns[0]
            else:
                raise CSVParseError(
                    f"URL column '{url_column}' not found in CSV. "
                    f"Available columns: {', '.join(df.columns)}"
                )
        
        # Extract URLs and validate
        urls = []
        invalid_entries = []
        
        for idx, row in df.iterrows():
            url = row[url_column]
            
            # Skip empty/null values
            if pd.isna(url) or not str(url).strip():
                invalid_entries.append((idx + 2, "Empty or null URL"))  # +2 for header and 0-indexing
                continue
            
            url_str = str(url).strip()
            
            # Validate URL format
            if not CSVLoader.is_valid_url(url_str):
                invalid_entries.append((idx + 2, f"Invalid URL format: {url_str}"))
                continue
            
            urls.append(url_str)
        
        # Report invalid entries if any
        if invalid_entries:
            error_lines = "\n".join([f"  Line {line}: {error}" for line, error in invalid_entries])
            raise CSVParseError(
                f"CSV contains invalid entries:\n{error_lines}\n"
                f"Valid URLs found: {len(urls)}, Invalid entries: {len(invalid_entries)}"
            )
        
        if not urls:
            raise CSVParseError(f"No valid URLs found in CSV file: {csv_path}")
        
        return urls
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Validate URL format.
        
        Args:
            url: URL string to validate
            
        Returns:
            True if URL is valid, False otherwise
        """
        if not url or not isinstance(url, str):
            return False
        
        return bool(CSVLoader.URL_PATTERN.match(url.strip()))
