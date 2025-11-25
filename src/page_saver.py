"""Page saving functionality for multiple output formats."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import base64
import hashlib
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from docx import Document
from docx.shared import Pt, Inches
from weasyprint import HTML
import io

from src.filename_sanitizer import FilenameSanitizer


class PageSaveError(Exception):
    """Raised when page saving fails."""
    pass


class PageSaver(ABC):
    """Abstract base class for different page save formats."""
    
    def __init__(self, output_dir: Path):
        """
        Initialize saver with output directory.
        
        Args:
            output_dir: Directory where files will be saved
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    @abstractmethod
    def save(self, html_content: str, title: str, url: str) -> Path:
        """
        Save page content in specific format.
        
        Args:
            html_content: The HTML content to save
            title: Page title (used for filename)
            url: Original URL (for reference)
            
        Returns:
            Path to the saved file
            
        Raises:
            PageSaveError: If saving fails
        """
        pass
    
    def _get_safe_filename(self, title: str, extension: str) -> Path:
        """
        Generate safe filename from title.
        
        Args:
            title: Page title
            extension: File extension (including dot, e.g., '.html')
            
        Returns:
            Full path to file with safe filename
        """
        safe_name = FilenameSanitizer.sanitize(title)
        filepath = self.output_dir / f"{safe_name}{extension}"
        return FilenameSanitizer.ensure_unique(filepath)

    def _clean_soup(self, soup: BeautifulSoup):
        """
        Clean the HTML soup by removing unwanted elements.
        
        Args:
            soup: BeautifulSoup object to clean
        """
        # Remove all script tags to prevent redirects
        for script in soup.find_all('script'):
            script.decompose()
        
        # Remove noscript tags (often contain "JavaScript disabled" warnings)
        for noscript in soup.find_all('noscript'):
            noscript.decompose()
        
        # Remove elements containing specific JS warning text
        for element in soup.find_all(string=lambda text: text and "without JavaScript enabled" in text):
            parent = element.parent
            if parent:
                parent.decompose()
        
        # Remove external stylesheets and replace with inline note
        for link in soup.find_all('link', rel='stylesheet'):
            link.decompose()
        
        # Remove other potentially problematic elements
        for tag in soup.find_all(['iframe', 'object', 'embed']):
            tag.decompose()


class HTMLSaver(PageSaver):
    """Saves pages as static HTML files."""
    
    def __init__(self, output_dir: Path, download_images: bool = True):
        """
        Initialize HTML saver.
        
        Args:
            output_dir: Directory where files will be saved
            download_images: Whether to download and embed images (default True)
        """
        super().__init__(output_dir)
        self.download_images = download_images
        self.images_dir = self.output_dir / 'images'
        if self.download_images:
            self.images_dir.mkdir(parents=True, exist_ok=True)
    
    def _download_image(self, image_url: str, base_url: str) -> Optional[str]:
        """
        Download image and return base64 encoded data or local path.
        
        Args:
            image_url: URL of the image
            base_url: Base URL for resolving relative URLs
            
        Returns:
            Base64 data URI or None if download fails
        """
        try:
            # Resolve relative URLs
            full_url = urljoin(base_url, image_url)
            
            # Skip data URIs
            if full_url.startswith('data:'):
                return full_url
            
            # Download image with timeout
            response = requests.get(full_url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            # Get content type
            content_type = response.headers.get('content-type', 'image/jpeg')
            
            # Convert to base64 data URI
            image_data = base64.b64encode(response.content).decode('utf-8')
            return f"data:{content_type};base64,{image_data}"
            
        except Exception as e:
            print(f"  ⚠ Failed to download image {image_url}: {str(e)}")
            return None
    
    def _process_images(self, soup: BeautifulSoup, base_url: str):
        """
        Download and embed all images in the HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative URLs
        """
        if not self.download_images:
            return
        
        # Process all img tags
        for img in soup.find_all('img'):
            src = img.get('src')
            if not src:
                continue
            
            # Download and convert to data URI
            data_uri = self._download_image(src, base_url)
            if data_uri:
                img['src'] = data_uri
    
    def save(self, html_content: str, title: str, url: str) -> Path:
        """
        Save rendered HTML content as static file.
        
        This method removes JavaScript and creates a static snapshot
        of the rendered page to prevent redirects when opening locally.
        
        Args:
            html_content: The HTML content to save
            title: Page title (used for filename)
            url: Original URL (for reference)
            
        Returns:
            Path to the saved HTML file
            
        Raises:
            PageSaveError: If saving fails
        """
        try:
            filepath = self._get_safe_filename(title, '.html')
            
            # Parse HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Download and embed images
            self._process_images(soup, url)
            
            # Download and embed images
            self._process_images(soup, url)
            
            # Clean HTML
            self._clean_soup(soup)
            
            # Create a clean HTML structure
            static_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f6f4;
            color: #333;
        }}
        .metadata {{
            background-color: #fff;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            border-left: 4px solid #4a90e2;
        }}
        .content {{
            background-color: #fff;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 2px solid #4a90e2;
            padding-bottom: 10px;
        }}
        img {{
            max-width: 100%;
            height: auto;
            display: block;
            margin: 20px 0;
        }}
        a {{
            color: #4a90e2;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        pre {{
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 4px;
            overflow-x: auto;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
        }}
    </style>
</head>
<body>
    <div class="metadata">
        <strong>原始URL:</strong> <a href="{url}" target="_blank">{url}</a><br>
        <strong>标题:</strong> {title}<br>
        <strong>保存时间:</strong> {self._get_current_time()}<br>
        <strong>离线模式:</strong> 图片已嵌入，可离线查看
    </div>
    <div class="content">
        {soup.body.decode_contents() if soup.body else str(soup)}
    </div>
</body>
</html>"""
            
            filepath.write_text(static_html, encoding='utf-8')
            return filepath
            
        except Exception as e:
            raise PageSaveError(f"Failed to save HTML: {str(e)}")
    
    def _get_current_time(self) -> str:
        """Get current time as formatted string."""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class PDFSaver(PageSaver):
    """Saves pages as PDF files using weasyprint."""
    
    def save(self, html_content: str, title: str, url: str) -> Path:
        """
        Convert HTML to PDF and save.
        
        Args:
            html_content: The HTML content to convert
            title: Page title (used for filename)
            url: Original URL (for reference)
            
        Returns:
            Path to the saved PDF file
            
        Raises:
            PageSaveError: If conversion or saving fails
        """
        try:
            filepath = self._get_safe_filename(title, '.pdf')
            
            # Parse and clean HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            self._clean_soup(soup)
            cleaned_html_content = soup.body.decode_contents() if soup.body else str(soup)
            
            # Add basic CSS for better PDF rendering
            styled_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{title}</title>
                <style>
                    body {{
                        font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "WenQuanYi Micro Hei", Arial, sans-serif;
                        line-height: 1.6;
                        margin: 2cm;
                    }}
                    img {{
                        max-width: 100%;
                        height: auto;
                        page-break-inside: avoid;
                    }}
                    h1, h2, h3, h4, h5, h6 {{
                        page-break-after: avoid;
                        page-break-inside: avoid;
                    }}
                    p, pre, blockquote {{
                        page-break-inside: avoid;
                    }}
                    pre {{
                        background-color: #f4f4f4;
                        padding: 10px;
                        overflow-x: auto;
                    }}
                </style>
            </head>
            <body>
                <h1>{title}</h1>
                <p><small>Source: {url}</small></p>
                <hr>
                {cleaned_html_content}
            </body>
            </html>
            """
            
            # Convert HTML to PDF
            HTML(string=styled_html).write_pdf(filepath)
            return filepath
            
        except Exception as e:
            raise PageSaveError(f"Failed to save PDF: {str(e)}")


class WordSaver(PageSaver):
    """Saves pages as Word documents using python-docx."""
    
    def save(self, html_content: str, title: str, url: str) -> Path:
        """
        Convert HTML to Word document and save.
        
        Args:
            html_content: The HTML content to convert
            title: Page title (used for filename)
            url: Original URL (for reference)
            
        Returns:
            Path to the saved Word file
            
        Raises:
            PageSaveError: If conversion or saving fails
        """
        try:
            filepath = self._get_safe_filename(title, '.docx')
            
            # Create document
            doc = Document()
            
            # Add title
            title_para = doc.add_heading(title, level=1)
            
            # Add URL reference
            url_para = doc.add_paragraph()
            url_para.add_run(f"Source: {url}").italic = True
            
            # Parse HTML and extract text content
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Process HTML elements
            self._process_html_elements(doc, soup)
            
            # Save document
            doc.save(filepath)
            return filepath
            
        except Exception as e:
            raise PageSaveError(f"Failed to save Word document: {str(e)}")
    
    def _process_html_elements(self, doc: Document, soup: BeautifulSoup):
        """
        Process HTML elements and add to Word document.
        
        Args:
            doc: The Word document
            soup: BeautifulSoup parsed HTML
        """
        # Find main content (try common content containers)
        main_content = (
            soup.find('main') or 
            soup.find('article') or 
            soup.find('div', class_=lambda x: x and 'content' in x.lower()) or
            soup.find('body') or
            soup
        )
        
        # Track processed text to avoid duplicates
        processed_texts = set()
        
        # Process all relevant elements in order
        for element in main_content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'pre', 'blockquote']):
            self._add_element_to_doc(doc, element, processed_texts)
    
    def _add_element_to_doc(self, doc: Document, element, processed_texts):
        """
        Add an HTML element to Word document, avoiding duplicates.
        
        Args:
            doc: The Word document
            element: BeautifulSoup element to add
            processed_texts: Set of already processed text content
        """
        if not element or not hasattr(element, 'name'):
            return
        
        # Get text content
        text = element.get_text(strip=True)
        
        # Skip if empty or already processed
        if not text or text in processed_texts:
            return
        
        # Mark as processed
        processed_texts.add(text)
        
        # Process based on element type
        if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            level = int(element.name[1])
            doc.add_heading(text, level=level)
        
        elif element.name == 'p':
            doc.add_paragraph(text)
        
        elif element.name in ['ul', 'ol']:
            # Process list items
            for li in element.find_all('li', recursive=False):
                li_text = li.get_text(strip=True)
                if li_text and li_text not in processed_texts:
                    doc.add_paragraph(li_text, style='List Bullet')
                    processed_texts.add(li_text)
        
        elif element.name == 'pre':
            para = doc.add_paragraph(text)
            para.style = 'No Spacing'
            for run in para.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(9)
        
        elif element.name == 'blockquote':
            para = doc.add_paragraph(text)
            para.style = 'Quote'
