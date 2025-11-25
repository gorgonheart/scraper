# Xiaobot Web Scraper

A web scraping tool that connects to an existing Chrome browser session to download and save web pages in multiple formats.

## Features

- Connect to existing Chrome browser (preserves authentication)
- Save pages in Word, PDF, and HTML formats
- Extract links from page content
- Process multiple URLs from CSV file
- Error handling and retry logic
- Progress reporting

## Installation

### Prerequisites

On macOS, WeasyPrint requires system libraries:

```bash
brew install pango cairo glib
```

### Python Dependencies

```bash
# Activate conda environment
conda activate python311

# Install dependencies
pip install -r requirements.txt
```

**Note for macOS users:** The library path for WeasyPrint is automatically set by `main.py`. If you encounter issues, you can manually set it:
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
```

## Chrome Setup

Before running the scraper, you need to start Chrome with remote debugging enabled.

### Quick Start (macOS)

Use the provided script:
```bash
./start_chrome.sh
```

Or verify your setup:
```bash
./check_chrome.sh
```

### Manual Setup

**Important:** You MUST completely quit Chrome first!

#### macOS
```bash
# 1. Quit Chrome completely
killall "Google Chrome"

# 2. Start Chrome with debugging (keeps your login sessions)
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222
```

#### Linux
```bash
google-chrome --remote-debugging-port=9222
```

#### Windows
```bash
chrome.exe --remote-debugging-port=9222
```

**Important:** Do NOT use `--user-data-dir` parameter if you want to keep your login sessions!

### Verification

Test if Chrome is properly configured:
```bash
curl http://127.0.0.1:9222/json/version
```

You should see JSON output with Chrome version info.

**Common Issues:**
- ❌ Just opening a new Chrome window won't work
- ❌ Chrome must be completely quit first
- ✅ Don't use `--user-data-dir` if you want to keep login sessions
- ✅ Use `--user-data-dir` only if you want a separate profile

## Usage

### Basic Usage

1. Create a CSV file with URLs (see `example_urls.csv`):
```csv
url
https://xiaobot.net/post/123456
https://xiaobot.net/post/789012
```

2. Start Chrome with remote debugging (see Chrome Setup above)

3. Run the scraper:
```bash
# Using Python directly
python main.py example_urls.csv

# Or using the convenience script (automatically activates conda env)
./run.sh example_urls.csv
```

### Advanced Options

```bash
# Custom Chrome debug port
python main.py urls.csv --port 9223

# Custom output directory
python main.py urls.csv --output ./my_output

# Adjust delay between requests (in seconds)
python main.py urls.csv --delay 3.0

# Adjust timeout and retries
python main.py urls.csv --timeout 60 --retries 5

# Combine options
python main.py urls.csv --port 9223 --output ./output --delay 2.5
```

### Command-Line Options

- `csv_file` - Path to CSV file containing URLs (required)
- `--port` - Chrome remote debugging port (default: 9222)
- `--output` - Output directory for saved files (default: ./output)
- `--delay` - Delay between requests in seconds (default: 2.0)
- `--timeout` - Page load timeout in seconds (default: 30)
- `--retries` - Maximum number of retries for failed requests (default: 3)
- `--backoff` - Exponential backoff base for retries (default: 2.0)

## Output Structure

The scraper creates the following directory structure:

```
output/
├── html/           # HTML files
│   ├── page_title_1.html
│   └── page_title_2.html
├── pdf/            # PDF files
│   ├── page_title_1.pdf
│   └── page_title_2.pdf
├── word/           # Word documents
│   ├── page_title_1.docx
│   └── page_title_2.docx
└── links/          # Extracted links as CSV
    ├── page_title_1.csv
    └── page_title_2.csv
```

## CSV Format

The input CSV file should have a column named `url` containing the URLs to scrape:

```csv
url
https://xiaobot.net/post/123456
https://xiaobot.net/post/789012
https://xiaobot.net/post/345678
```

## Error Handling

- If a page fails to load, the scraper will retry up to 3 times with exponential backoff
- If one format fails to save, the scraper will continue with other formats
- Failed URLs are reported in the final summary
- The scraper continues processing remaining URLs even if some fail

## Development

This project is being developed following the spec-driven development methodology.

See `.kiro/specs/xiaobot-web-scraper/` for requirements, design, and implementation tasks.

## Quick Reference

### One-Command Start
```bash
./scrape.sh example_urls.csv
```

### Troubleshooting
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.

### Helper Scripts
- `./scrape.sh` - One-click scraping (handles everything)
- `./start_chrome.sh` - Start Chrome with debugging
- `./check_chrome.sh` - Verify Chrome setup
- `./run.sh` - Run scraper (requires Chrome already running)

## License

MIT
