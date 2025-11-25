"""Configuration data models for the scraper."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List


@dataclass
class ScraperConfig:
    """Configuration for the web scraper."""
    
    chrome_debug_port: int = 9222
    output_base_dir: Path = Path("./output")
    delay_between_requests: float = 2.0
    max_retries: int = 3
    retry_backoff: float = 2.0
    timeout: int = 30
    
    def __post_init__(self):
        """Ensure output_base_dir is a Path object."""
        if not isinstance(self.output_base_dir, Path):
            self.output_base_dir = Path(self.output_base_dir)


@dataclass
class ProcessResult:
    """Result of processing a single URL."""
    
    url: str
    title: str
    success: bool
    html_path: Optional[Path] = None
    pdf_path: Optional[Path] = None
    word_path: Optional[Path] = None
    csv_path: Optional[Path] = None
    error: Optional[str] = None
    processing_time: float = 0.0


@dataclass
class ScraperReport:
    """Summary report of scraping operation."""
    
    total_urls: int
    successful: int
    failed: int
    results: List[ProcessResult] = field(default_factory=list)
    total_time: float = 0.0
    
    def print_summary(self):
        """Print formatted summary report."""
        print("\n" + "=" * 70)
        print("SCRAPING SUMMARY")
        print("=" * 70)
        print(f"Total URLs processed: {self.total_urls}")
        print(f"Successful: {self.successful}")
        print(f"Failed: {self.failed}")
        print(f"Success rate: {(self.successful / self.total_urls * 100):.1f}%")
        print(f"Total time: {self.total_time:.2f} seconds")
        print(f"Average time per URL: {(self.total_time / self.total_urls):.2f} seconds")
        
        if self.failed > 0:
            print("\nFailed URLs:")
            for result in self.results:
                if not result.success:
                    print(f"  - {result.url}")
                    print(f"    Error: {result.error}")
        
        print("=" * 70 + "\n")
