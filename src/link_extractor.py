"""Link extraction and CSV export functionality."""

from pathlib import Path
from typing import List, Dict
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import pandas as pd

from src.filename_sanitizer import FilenameSanitizer


class LinkExtractor:
    """Extracts and processes links from page content."""
    
    def __init__(self, output_dir: Path):
        """
        Initialize extractor with output directory.
        
        Args:
            output_dir: Directory where CSV files will be saved
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def extract_links(self, html_content: str, base_url: str) -> List[Dict[str, str]]:
        """
        Extract all links from main content area.
        
        Args:
            html_content: The HTML content to parse
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries with 'text' and 'url' keys
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Try to find main content area (common patterns)
        main_content = (
            soup.find('main') or
            soup.find('article') or
            soup.find('div', class_=lambda x: x and any(
                keyword in x.lower() for keyword in ['content', 'article', 'post', 'main']
            )) or
            soup.find('body') or
            soup
        )
        
        links = []
        
        # Extract all anchor tags
        for anchor in main_content.find_all('a', href=True):
            href = anchor.get('href', '').strip()
            
            # Skip empty hrefs, anchors, and javascript links
            if not href or href.startswith('#') or href.startswith('javascript:'):
                continue
            
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            
            # Get link text (or use URL if no text)
            link_text = anchor.get_text(strip=True) or absolute_url
            
            links.append({
                'text': link_text,
                'url': absolute_url
            })
        
        return links
    
    def save_to_csv(self, links: List[Dict[str, str]], filename: str) -> Path:
        """
        Save extracted links to CSV file.
        
        Args:
            links: List of link dictionaries with 'text' and 'url' keys
            filename: Base filename (will be sanitized)
            
        Returns:
            Path to the saved CSV file
        """
        # Generate safe filename
        safe_name = FilenameSanitizer.sanitize(filename)
        filepath = self.output_dir / f"{safe_name}.csv"
        filepath = FilenameSanitizer.ensure_unique(filepath)
        
        # Create DataFrame
        if links:
            df = pd.DataFrame(links)
        else:
            # Create empty DataFrame with headers
            df = pd.DataFrame(columns=['text', 'url'])
        
        # Save to CSV
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        return filepath
