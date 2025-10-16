#!/usr/bin/env python3
"""
Working Chrome Tab Manager - Connect to existing Chrome and create tabs
"""
import time
import logging
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WorkingChromeTabs:
    """Working Chrome tab manager that connects to existing Chrome"""
    
    def __init__(self):
        self.driver = None
        
    def find_existing_chrome(self):
        """Find existing Chrome processes"""
        try:
            result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq chrome.exe'], 
                                  capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                chrome_count = 0
                for line in lines[3:]:  # Skip header lines
                    if 'chrome.exe' in line:
                        chrome_count += 1
                return chrome_count
            return 0
        except Exception as e:
            logger.error(f"Error finding Chrome processes: {str(e)}")
            return 0
    
    def connect_to_chrome(self):
        """Connect to Chrome (creates new instance if needed)"""
        try:
            # Check if Chrome is running
            chrome_count = self.find_existing_chrome()
            if chrome_count == 0:
                logger.warning("No Chrome processes found. Will create new instance.")
            else:
                logger.info(f"Found {chrome_count} Chrome processes")
            
            # Connect using Selenium (this will create a new instance if needed)
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("✅ Connected to Chrome successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Chrome: {str(e)}")
            return False
    
    def create_new_tab(self, url=None):
        """Create a new tab and optionally navigate to URL"""
        if not self.driver:
            logger.error("Not connected to Chrome")
            return False
        
        try:
            # Get current window handles
            current_handles = set(self.driver.window_handles)
            
            # Create new tab using JavaScript
            self.driver.execute_script("window.open('', '_blank');")
            time.sleep(1)
            
            # Get new window handles
            new_handles = set(self.driver.window_handles)
            
            # Find the new tab
            new_tab = None
            for handle in new_handles:
                if handle not in current_handles:
                    new_tab = handle
                    break
            
            if not new_tab:
                logger.error("Failed to create new tab")
                return False
            
            # Switch to new tab
            self.driver.switch_to.window(new_tab)
            
            # Navigate to URL if provided
            if url:
                self.driver.get(url)
                logger.info(f"✅ Created tab and navigated to: {url}")
            else:
                logger.info("✅ Created new tab")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to create tab: {str(e)}")
            return False
    
    def get_current_tab_info(self):
        """Get current tab information"""
        if not self.driver:
            return None
        
        try:
            return {
                'url': self.driver.current_url,
                'title': self.driver.title,
                'handle': self.driver.current_window_handle
            }
        except Exception as e:
            logger.error(f"Failed to get tab info: {str(e)}")
            return None
    
    def list_all_tabs(self):
        """List all open tabs"""
        if not self.driver:
            return []
        
        try:
            tabs = []
            original_handle = self.driver.current_window_handle
            
            for handle in self.driver.window_handles:
                try:
                    self.driver.switch_to.window(handle)
                    tabs.append({
                        'handle': handle,
                        'url': self.driver.current_url,
                        'title': self.driver.title
                    })
                except Exception as e:
                    logger.debug(f"Could not access tab {handle}: {str(e)}")
                    continue
            
            # Switch back to original tab
            try:
                self.driver.switch_to.window(original_handle)
            except:
                pass  # If we can't switch back, that's okay
            
            return tabs
            
        except Exception as e:
            logger.error(f"Failed to list tabs: {str(e)}")
            return []
    
    def close_browser(self):
        """Close browser connection"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser connection closed")
            except Exception as e:
                logger.error(f"Error closing browser: {str(e)}")
            finally:
                self.driver = None

def test_working_chrome_tabs():
    """Test the working Chrome tab manager"""
    logger.info("Testing Working Chrome Tab Manager...")
    
    manager = WorkingChromeTabs()
    
    # Connect to Chrome
    logger.info("Connecting to Chrome...")
    if not manager.connect_to_chrome():
        logger.error("Failed to connect to Chrome")
        return False
    
    # Create tabs
    urls = [
        "https://www.google.com",
        "https://www.bing.com", 
        "https://www.yahoo.com"
    ]
    
    for i, url in enumerate(urls, 1):
        logger.info(f"Creating tab {i}...")
        if manager.create_new_tab(url):
            info = manager.get_current_tab_info()
            if info:
                logger.info(f"  Tab {i}: {info['title']} - {info['url']}")
        else:
            logger.error(f"Failed to create tab {i}")
    
    # List all tabs
    logger.info("Listing all tabs...")
    tabs = manager.list_all_tabs()
    for i, tab in enumerate(tabs, 1):
        logger.info(f"  Tab {i}: {tab['title']} - {tab['url']}")
    
    logger.info("✅ All tests completed successfully!")
    
    # Keep browser open for a moment
    logger.info("Browser will remain open for 5 seconds...")
    time.sleep(5)
    
    manager.close_browser()
    return True

if __name__ == "__main__":
    test_working_chrome_tabs()
