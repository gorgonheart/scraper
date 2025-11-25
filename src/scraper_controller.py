"""Main scraper controller that orchestrates all components."""

import time
from pathlib import Path
from typing import List, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from src.config import ScraperConfig, ProcessResult, ScraperReport
from src.browser_manager import BrowserManager, BrowserConnectionError
from src.csv_loader import CSVLoader, CSVParseError
from src.page_saver import HTMLSaver, PDFSaver, WordSaver, PageSaveError
from src.link_extractor import LinkExtractor


class ScraperController:
    """Main orchestrator that coordinates all scraping components."""
    
    def __init__(self, config: ScraperConfig):
        """
        Initialize controller with configuration.
        
        Args:
            config: Scraper configuration
        """
        self.config = config
        self.console = Console()
        
        # Initialize components
        self.browser_manager: Optional[BrowserManager] = None
        self.html_saver: Optional[HTMLSaver] = None
        self.pdf_saver: Optional[PDFSaver] = None
        self.word_saver: Optional[WordSaver] = None
        self.link_extractor: Optional[LinkExtractor] = None
        
        # Setup output directories
        self._setup_output_directories()
    
    def _setup_output_directories(self):
        """Create output directory structure."""
        base_dir = self.config.output_base_dir
        
        # Create subdirectories for each format
        html_dir = base_dir / 'html'
        pdf_dir = base_dir / 'pdf'
        word_dir = base_dir / 'word'
        links_dir = base_dir / 'links'
        
        # Initialize savers and extractor
        self.html_saver = HTMLSaver(html_dir)
        self.pdf_saver = PDFSaver(pdf_dir)
        self.word_saver = WordSaver(word_dir)
        self.link_extractor = LinkExtractor(links_dir)
    
    def load_urls_from_csv(self, csv_path: Path) -> List[str]:
        """
        Read and validate URLs from CSV file.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            List of URLs
            
        Raises:
            CSVParseError: If CSV parsing fails
        """
        return CSVLoader.load_urls_from_csv(csv_path)

    
    def process_url(self, url: str) -> ProcessResult:
        """
        Process single URL through all savers.
        
        Args:
            url: URL to process
            
        Returns:
            ProcessResult with outcome details
        """
        start_time = time.time()
        result = ProcessResult(url=url, title="", success=False)
        
        try:
            # Navigate to URL
            if not self.browser_manager:
                raise BrowserConnectionError("Browser not connected")
            
            try:
                self.browser_manager.navigate_to(url)
            except BrowserConnectionError as e:
                # Try to reconnect once
                self.console.print(f"  ⚠ Browser connection lost, attempting to reconnect...", style="yellow")
                self.browser_manager.close()
                self.browser_manager = BrowserManager(
                    debug_port=self.config.chrome_debug_port,
                    timeout=self.config.timeout
                )
                self.browser_manager.connect()
                self.console.print(f"  ✓ Reconnected to browser", style="green")
                # Retry navigation
                self.browser_manager.navigate_to(url)
            
            # Get page title and content
            title = self.browser_manager.get_page_title() or "untitled"
            html_content = self.browser_manager.get_page_source()
            
            result.title = title
            
            # Save in all three formats
            errors = []
            
            # Save HTML
            try:
                result.html_path = self.html_saver.save(html_content, title, url)
                self.console.print(f"  ✓ Saved HTML: {result.html_path.name}", style="green")
            except PageSaveError as e:
                errors.append(f"HTML: {str(e)}")
                self.console.print(f"  ✗ Failed to save HTML: {str(e)}", style="red")
            
            # Save PDF
            try:
                result.pdf_path = self.pdf_saver.save(html_content, title, url)
                self.console.print(f"  ✓ Saved PDF: {result.pdf_path.name}", style="green")
            except PageSaveError as e:
                errors.append(f"PDF: {str(e)}")
                self.console.print(f"  ✗ Failed to save PDF: {str(e)}", style="red")
            
            # Save Word
            try:
                result.word_path = self.word_saver.save(html_content, title, url)
                self.console.print(f"  ✓ Saved Word: {result.word_path.name}", style="green")
            except PageSaveError as e:
                errors.append(f"Word: {str(e)}")
                self.console.print(f"  ✗ Failed to save Word: {str(e)}", style="red")
            
            # Extract and save links
            try:
                links = self.link_extractor.extract_links(html_content, url)
                result.csv_path = self.link_extractor.save_to_csv(links, title)
                self.console.print(f"  ✓ Extracted {len(links)} links: {result.csv_path.name}", style="green")
            except Exception as e:
                errors.append(f"Links: {str(e)}")
                self.console.print(f"  ✗ Failed to extract links: {str(e)}", style="red")
            
            # Mark as success if at least one format saved successfully
            result.success = any([result.html_path, result.pdf_path, result.word_path])
            
            if errors and not result.success:
                result.error = "; ".join(errors)
            
        except BrowserConnectionError as e:
            result.success = False
            result.error = f"Browser connection error: {str(e)}"
            self.console.print(f"  ✗ Browser connection error: {str(e)}", style="red")
        except Exception as e:
            result.success = False
            result.error = str(e)
            self.console.print(f"  ✗ Failed to process URL: {str(e)}", style="red")
        
        finally:
            result.processing_time = time.time() - start_time
        
        return result

    
    def _retry_with_backoff(self, func, *args, **kwargs):
        """
        Retry a function with exponential backoff.
        
        Args:
            func: Function to retry
            *args: Positional arguments for func
            **kwargs: Keyword arguments for func
            
        Returns:
            Result of func
            
        Raises:
            Last exception if all retries fail
        """
        last_exception = None
        
        for attempt in range(self.config.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < self.config.max_retries - 1:
                    # Calculate backoff delay: 2s, 4s, 8s
                    delay = self.config.retry_backoff ** (attempt + 1)
                    self.console.print(
                        f"  ⚠ Attempt {attempt + 1} failed, retrying in {delay}s...", 
                        style="yellow"
                    )
                    time.sleep(delay)
                else:
                    self.console.print(
                        f"  ✗ All {self.config.max_retries} attempts failed", 
                        style="red"
                    )
        
        raise last_exception

    
    def run(self, csv_path: Path) -> ScraperReport:
        """
        Main execution method.
        
        Args:
            csv_path: Path to CSV file with URLs
            
        Returns:
            ScraperReport with results
        """
        start_time = time.time()
        results = []
        
        try:
            # Load URLs from CSV
            self.console.print(f"\n[bold]Loading URLs from {csv_path}...[/bold]")
            urls = self.load_urls_from_csv(csv_path)
            self.console.print(f"Found {len(urls)} URLs to process\n")
            
            # Connect to browser
            self.console.print("[bold]Connecting to Chrome browser...[/bold]")
            self.browser_manager = BrowserManager(
                debug_port=self.config.chrome_debug_port,
                timeout=self.config.timeout
            )
            self.browser_manager.connect()
            self.console.print("✓ Connected to browser\n", style="green")
            
            # Process each URL
            for idx, url in enumerate(urls, 1):
                self.console.print(f"[bold cyan]Processing {idx}/{len(urls)}:[/bold cyan] {url}")
                
                try:
                    # Use retry logic for processing
                    result = self._retry_with_backoff(self.process_url, url)
                    results.append(result)
                    
                except Exception as e:
                    # If all retries failed, create failed result
                    result = ProcessResult(
                        url=url,
                        title="",
                        success=False,
                        error=str(e)
                    )
                    results.append(result)
                    self.console.print(f"  ✗ Skipping URL after retries: {str(e)}", style="red")
                
                # Delay between requests (except for last URL)
                if idx < len(urls):
                    time.sleep(self.config.delay_between_requests)
                
                self.console.print()  # Empty line for readability
            
        except CSVParseError as e:
            self.console.print(f"[bold red]CSV Error:[/bold red] {str(e)}")
            raise
        
        except BrowserConnectionError as e:
            self.console.print(f"[bold red]Browser Connection Error:[/bold red] {str(e)}")
            raise
        
        finally:
            # Clean up browser connection
            if self.browser_manager:
                self.browser_manager.close()
        
        # Generate report
        total_time = time.time() - start_time
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        
        report = ScraperReport(
            total_urls=len(results),
            successful=successful,
            failed=failed,
            results=results,
            total_time=total_time
        )
        
        return report
