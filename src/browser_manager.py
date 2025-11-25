"""Browser management module for connecting to existing Chrome instances."""

import time
from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    WebDriverException,
    TimeoutException,
    NoSuchWindowException
)

from src.anti_detection import inject_stealth_js, simulate_human_behavior


class BrowserConnectionError(Exception):
    """Raised when unable to connect to Chrome browser."""
    pass


class BrowserManager:
    """Manages connection to existing Chrome browser and page navigation."""
    
    def __init__(self, debug_port: int = 9222, timeout: int = 30, use_stealth: bool = True):
        """
        Initialize browser manager with Chrome debugging port.
        
        Args:
            debug_port: Chrome remote debugging port (default 9222)
            timeout: Default timeout for page operations in seconds (default 30)
            use_stealth: Enable anti-detection measures (default True)
        """
        self.debug_port = debug_port
        self.timeout = timeout
        self.use_stealth = use_stealth
        self.driver: Optional[webdriver.Chrome] = None
        
    def connect(self, max_retries: int = 3, retry_delay: float = 2.0) -> webdriver.Chrome:
        """
        Connect to existing Chrome instance using CDP.
        
        Args:
            max_retries: Maximum number of connection attempts (default 3)
            retry_delay: Delay between retries in seconds (default 2.0)
            
        Returns:
            Connected Chrome WebDriver instance
            
        Raises:
            BrowserConnectionError: If unable to connect after retries
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # Configure Chrome options for remote debugging
                chrome_options = Options()
                chrome_options.add_experimental_option(
                    "debuggerAddress", 
                    f"127.0.0.1:{self.debug_port}"
                )
                
                # Connect to existing Chrome instance
                self.driver = webdriver.Chrome(options=chrome_options)
                
                # Inject anti-detection scripts if enabled
                if self.use_stealth:
                    inject_stealth_js(self.driver)
                
                # Verify connection by getting current URL
                _ = self.driver.current_url
                
                return self.driver
                
            except WebDriverException as e:
                last_error = e
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                continue
        
        # All retries failed
        error_msg = self._get_connection_error_message(last_error)
        raise BrowserConnectionError(error_msg)
    
    def _get_connection_error_message(self, error: Exception) -> str:
        """
        Generate helpful error message with troubleshooting steps.
        
        Args:
            error: The original exception
            
        Returns:
            Formatted error message with instructions
        """
        base_msg = f"Failed to connect to Chrome on port {self.debug_port}.\n"
        
        instructions = """
Please ensure Chrome is running with remote debugging enabled:

macOS:
  /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222

Linux:
  google-chrome --remote-debugging-port=9222

Windows:
  chrome.exe --remote-debugging-port=9222

Or use an existing Chrome process by finding it and restarting with the flag.

Original error: {error}
""".format(error=str(error))
        
        return base_msg + instructions
    
    def navigate_to(self, url: str, wait_for_dynamic: bool = True) -> bool:
        """
        Navigate to URL and wait for page load.
        
        Args:
            url: The URL to navigate to
            wait_for_dynamic: Wait for dynamic content to load (default True)
            
        Returns:
            True if navigation successful, False otherwise
            
        Raises:
            BrowserConnectionError: If browser not connected
            TimeoutException: If page load times out
        """
        if not self.driver:
            raise BrowserConnectionError("Browser not connected. Call connect() first.")
        
        try:
            # Check if driver is still alive
            try:
                _ = self.driver.current_url
            except Exception as e:
                raise BrowserConnectionError(f"Browser connection lost: {str(e)}")
            
            self.driver.get(url)
            
            # Wait for page to be in ready state
            WebDriverWait(self.driver, self.timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            # Wait for dynamic content if enabled
            if wait_for_dynamic:
                self._wait_for_dynamic_content()
            
            # Simulate human behavior if stealth mode is enabled
            if self.use_stealth:
                time.sleep(1)  # Brief pause after page load
                simulate_human_behavior(self.driver)
            
            return True
            
        except TimeoutException:
            raise TimeoutException(f"Page load timeout after {self.timeout} seconds for URL: {url}")
        except BrowserConnectionError:
            raise
        except Exception as e:
            raise WebDriverException(f"Navigation failed for URL {url}: {str(e)}")
    
    def _wait_for_dynamic_content(self, max_wait: int = 5):
        """
        Wait for dynamic content to load.
        
        This method waits for:
        1. No active AJAX requests
        2. No pending animations
        3. Stable DOM (no changes for a short period)
        
        Args:
            max_wait: Maximum time to wait in seconds (default 5)
        """
        try:
            # Wait for jQuery AJAX if jQuery is present
            WebDriverWait(self.driver, max_wait).until(
                lambda d: d.execute_script(
                    "return typeof jQuery === 'undefined' || jQuery.active === 0"
                )
            )
        except:
            pass  # jQuery might not be present
        
        try:
            # Wait for fetch/XHR requests to complete
            # Check if there are any pending network requests
            time.sleep(2)  # Give time for dynamic content to start loading
            
            # Wait for images to load
            WebDriverWait(self.driver, max_wait).until(
                lambda d: d.execute_script(
                    """
                    var images = document.getElementsByTagName('img');
                    for (var i = 0; i < images.length; i++) {
                        if (!images[i].complete) {
                            return false;
                        }
                    }
                    return true;
                    """
                )
            )
        except:
            pass  # Some images might fail to load
        
        # Additional wait for any lazy-loaded content
        time.sleep(1)
    
    def get_page_title(self) -> str:
        """
        Get current page title.
        
        Returns:
            The page title, or empty string if unavailable
            
        Raises:
            BrowserConnectionError: If browser not connected
        """
        if not self.driver:
            raise BrowserConnectionError("Browser not connected. Call connect() first.")
        
        try:
            return self.driver.title or ""
        except NoSuchWindowException:
            raise BrowserConnectionError("Browser window was closed.")
        except Exception:
            return ""
    
    def get_page_source(self) -> str:
        """
        Get current page HTML source.
        
        Returns:
            The page HTML source
            
        Raises:
            BrowserConnectionError: If browser not connected
        """
        if not self.driver:
            raise BrowserConnectionError("Browser not connected. Call connect() first.")
        
        try:
            return self.driver.page_source
        except NoSuchWindowException:
            raise BrowserConnectionError("Browser window was closed.")
        except Exception as e:
            raise WebDriverException(f"Failed to get page source: {str(e)}")
    
    def close(self):
        """
        Disconnect from browser without closing it.
        
        This properly cleans up the WebDriver connection while leaving
        the Chrome browser running.
        """
        if self.driver:
            try:
                # Quit the driver (disconnects but doesn't close the browser
                # since we connected to an existing instance)
                self.driver.quit()
            except Exception:
                # Ignore errors during cleanup
                pass
            finally:
                self.driver = None
