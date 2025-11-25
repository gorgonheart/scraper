"""Command-line interface for the xiaobot web scraper."""

import argparse
import sys
from pathlib import Path

from src.config import ScraperConfig
from src.scraper_controller import ScraperController
from src.browser_manager import BrowserConnectionError
from src.csv_loader import CSVParseError


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure argument parser.
    
    Returns:
        Configured ArgumentParser
    """
    parser = argparse.ArgumentParser(
        prog='xiaobot-scraper',
        description='Web scraper for xiaobot.net that connects to existing Chrome browser',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with CSV file
  python main.py urls.csv
  
  # Specify custom Chrome debug port
  python main.py urls.csv --port 9223
  
  # Custom output directory and delay
  python main.py urls.csv --output ./my_output --delay 3.0
  
  # Adjust timeout and retries
  python main.py urls.csv --timeout 60 --retries 5

Chrome Setup:
  Before running, start Chrome with remote debugging:
  
  macOS:
    /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222
  
  Linux:
    google-chrome --remote-debugging-port=9222
  
  Windows:
    chrome.exe --remote-debugging-port=9222
"""
    )
    
    # Required arguments
    parser.add_argument(
        'csv_file',
        type=Path,
        help='Path to CSV file containing URLs to scrape'
    )
    
    # Optional arguments
    parser.add_argument(
        '--port',
        type=int,
        default=9222,
        help='Chrome remote debugging port (default: 9222)'
    )
    
    parser.add_argument(
        '--output',
        type=Path,
        default=Path('./output'),
        help='Output directory for saved files (default: ./output)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=2.0,
        help='Delay between requests in seconds (default: 2.0)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Page load timeout in seconds (default: 30)'
    )
    
    parser.add_argument(
        '--retries',
        type=int,
        default=3,
        help='Maximum number of retries for failed requests (default: 3)'
    )
    
    parser.add_argument(
        '--backoff',
        type=float,
        default=2.0,
        help='Exponential backoff base for retries (default: 2.0)'
    )
    
    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Validate CSV file exists
    if not args.csv_file.exists():
        print(f"Error: CSV file not found: {args.csv_file}")
        sys.exit(1)
    
    # Create configuration
    config = ScraperConfig(
        chrome_debug_port=args.port,
        output_base_dir=args.output,
        delay_between_requests=args.delay,
        max_retries=args.retries,
        retry_backoff=args.backoff,
        timeout=args.timeout
    )
    
    # Create and run scraper
    try:
        controller = ScraperController(config)
        report = controller.run(args.csv_file)
        
        # Print summary
        report.print_summary()
        
        # Exit with appropriate code
        sys.exit(0 if report.failed == 0 else 1)
        
    except BrowserConnectionError as e:
        print(f"\n{str(e)}")
        sys.exit(2)
        
    except CSVParseError as e:
        print(f"\nCSV Parse Error: {str(e)}")
        sys.exit(3)
        
    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user")
        sys.exit(130)
        
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
