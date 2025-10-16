"""
Selenium browser automation module for BuyStuff.
"""

import time
from typing import Optional, List, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

logger = logging.getLogger(__name__)


class SeleniumBrowser:
    """Selenium-based browser automation class."""
    
    def __init__(self, headless: bool = False, timeout: int = 10):
        """
        Initialize Selenium browser.
        
        Args:
            headless: Whether to run browser in headless mode
            timeout: Default timeout for element waits
        """
        self.headless = headless
        self.timeout = timeout
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
        
    def start(self) -> None:
        """Start the browser and initialize WebDriver."""
        try:
            # Configure Chrome options
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            # Set up Chrome driver with webdriver-manager
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, self.timeout)
            
            logger.info("Selenium browser started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start Selenium browser: {e}")
            raise
    
    def stop(self) -> None:
        """Stop the browser and clean up resources."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Selenium browser stopped")
            except Exception as e:
                logger.error(f"Error stopping Selenium browser: {e}")
            finally:
                self.driver = None
                self.wait = None
    
    def navigate_to(self, url: str) -> None:
        """
        Navigate to a URL.
        
        Args:
            url: The URL to navigate to
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            self.driver.get(url)
            logger.info(f"Navigated to: {url}")
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {e}")
            raise
    
    def get_title(self) -> str:
        """
        Get the current page title.
        
        Returns:
            The page title
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self.driver.title
    
    def find_element(self, by: By, value: str, timeout: Optional[int] = None):
        """
        Find a single element on the page.
        
        Args:
            by: Selenium By selector (e.g., By.ID, By.CLASS_NAME)
            value: The selector value
            timeout: Optional timeout override
            
        Returns:
            WebElement if found
            
        Raises:
            TimeoutException: If element not found within timeout
        """
        if not self.driver or not self.wait:
            raise RuntimeError("Browser not started. Call start() first.")
        
        wait_timeout = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_timeout)
        
        try:
            element = wait.until(EC.presence_of_element_located((by, value)))
            return element
        except TimeoutException:
            logger.error(f"Element not found: {by}={value}")
            raise
    
    def find_elements(self, by: By, value: str) -> List:
        """
        Find multiple elements on the page.
        
        Args:
            by: Selenium By selector
            value: The selector value
            
        Returns:
            List of WebElements
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            elements = self.driver.find_elements(by, value)
            logger.debug(f"Found {len(elements)} elements with {by}={value}")
            return elements
        except Exception as e:
            logger.error(f"Error finding elements {by}={value}: {e}")
            return []
    
    def click_element(self, by: By, value: str, timeout: Optional[int] = None) -> None:
        """
        Click an element.
        
        Args:
            by: Selenium By selector
            value: The selector value
            timeout: Optional timeout override
        """
        element = self.find_element(by, value, timeout)
        try:
            element.click()
            logger.info(f"Clicked element: {by}={value}")
        except Exception as e:
            logger.error(f"Failed to click element {by}={value}: {e}")
            raise
    
    def send_keys(self, by: By, value: str, text: str, timeout: Optional[int] = None) -> None:
        """
        Send text to an input element.
        
        Args:
            by: Selenium By selector
            value: The selector value
            text: Text to send
            timeout: Optional timeout override
        """
        element = self.find_element(by, value, timeout)
        try:
            element.clear()
            element.send_keys(text)
            logger.info(f"Sent keys to element {by}={value}: {text}")
        except Exception as e:
            logger.error(f"Failed to send keys to element {by}={value}: {e}")
            raise
    
    def get_text(self, by: By, value: str, timeout: Optional[int] = None) -> str:
        """
        Get text from an element.
        
        Args:
            by: Selenium By selector
            value: The selector value
            timeout: Optional timeout override
            
        Returns:
            Element text
        """
        element = self.find_element(by, value, timeout)
        try:
            text = element.text
            logger.debug(f"Got text from element {by}={value}: {text}")
            return text
        except Exception as e:
            logger.error(f"Failed to get text from element {by}={value}: {e}")
            raise
    
    def wait_for_element_visible(self, by: By, value: str, timeout: Optional[int] = None) -> None:
        """
        Wait for an element to be visible.
        
        Args:
            by: Selenium By selector
            value: The selector value
            timeout: Optional timeout override
        """
        if not self.driver or not self.wait:
            raise RuntimeError("Browser not started. Call start() first.")
        
        wait_timeout = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_timeout)
        
        try:
            wait.until(EC.visibility_of_element_located((by, value)))
            logger.debug(f"Element became visible: {by}={value}")
        except TimeoutException:
            logger.error(f"Element not visible within timeout: {by}={value}")
            raise
    
    def scroll_to_element(self, by: By, value: str) -> None:
        """
        Scroll to an element.
        
        Args:
            by: Selenium By selector
            value: The selector value
        """
        element = self.find_element(by, value)
        try:
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            logger.debug(f"Scrolled to element: {by}={value}")
        except Exception as e:
            logger.error(f"Failed to scroll to element {by}={value}: {e}")
            raise
    
    def take_screenshot(self, filename: str) -> None:
        """
        Take a screenshot.
        
        Args:
            filename: Path to save the screenshot
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            self.driver.save_screenshot(filename)
            logger.info(f"Screenshot saved: {filename}")
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            raise
    
    def get_page_source(self) -> str:
        """
        Get the current page source.
        
        Returns:
            Page source HTML
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self.driver.page_source
    
    def execute_javascript(self, script: str, *args) -> Any:
        """
        Execute JavaScript on the page.
        
        Args:
            script: JavaScript code to execute
            *args: Arguments to pass to the script
            
        Returns:
            Result of the JavaScript execution
        """
        if not self.driver:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            result = self.driver.execute_script(script, *args)
            logger.debug(f"Executed JavaScript: {script}")
            return result
        except Exception as e:
            logger.error(f"Failed to execute JavaScript: {e}")
            raise
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


def create_selenium_browser(headless: bool = False, timeout: int = 10) -> SeleniumBrowser:
    """
    Factory function to create a Selenium browser instance.
    
    Args:
        headless: Whether to run in headless mode
        timeout: Default timeout for element waits
        
    Returns:
        SeleniumBrowser instance
    """
    return SeleniumBrowser(headless=headless, timeout=timeout)
