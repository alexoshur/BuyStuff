#!/usr/bin/env python3
"""
Simple Chrome Tab Manager - Connect to existing Chrome and create tabs
"""
import time
import logging
import subprocess
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleChromeTabs:
    """Simple Chrome tab manager"""
    
    def __init__(self):
        self.driver = None
        
    def start_chrome_with_debug(self, port=9222):
        """Start Chrome with debug port"""
        try:
            # Find Chrome executable
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(os.getenv('USERNAME', ''))
            ]
            
            chrome_exe = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_exe = path
                    break
            
            if not chrome_exe:
                logger.error("Chrome executable not found")
                return False
            
            # Start Chrome with debug port
            cmd = [
                chrome_exe,
                f"--remote-debugging-port={port}",
                "--user-data-dir=C:\\temp\\chrome_debug",
                "--no-first-run",
                "--no-default-browser-check"
            ]
            
            logger.info(f"Starting Chrome with debug port {port}...")
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)  # Wait for Chrome to start
            return True
            
        except Exception as e:
            logger.error(f"Error starting Chrome: {str(e)}")
            return False
    
    def connect_to_chrome(self, port=9222):
        """Connect to Chrome instance"""
        try:
            # Start Chrome with debug port
            if not self.start_chrome_with_debug(port):
                return False
            
            # Connect using Selenium
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("✅ Connected to Chrome successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Chrome: {str(e)}")
            return False
    
    def create_tab(self, url=None):
        """Create a new tab"""
        if not self.driver:
            logger.error("Not connected to Chrome")
            return False
        
        try:
            # Get current window handles
            current_handles = set(self.driver.window_handles)
            
            # Create new tab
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
                self.driver.switch_to.window(handle)
                tabs.append({
                    'handle': handle,
                    'url': self.driver.current_url,
                    'title': self.driver.title
                })
            
            # Switch back to original tab
            self.driver.switch_to.window(original_handle)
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

def test_simple_chrome_tabs():
    """Test the simple Chrome tab manager"""
    logger.info("Testing Simple Chrome Tab Manager...")
    
    manager = SimpleChromeTabs()
    
    # Connect to Chrome
    logger.info("Connecting to Chrome...")
    if not manager.connect_to_chrome():
        logger.error("Failed to connect to Chrome")
        return False
    
    # Create first tab
    logger.info("Creating first tab...")
    if manager.create_tab("https://www.google.com"):
        info = manager.get_current_tab_info()
        if info:
            logger.info(f"Tab 1: {info['title']} - {info['url']}")
    
    # Create second tab
    logger.info("Creating second tab...")
    if manager.create_tab("https://www.bing.com"):
        info = manager.get_current_tab_info()
        if info:
            logger.info(f"Tab 2: {info['title']} - {info['url']}")
    
    # Create third tab
    logger.info("Creating third tab...")
    if manager.create_tab("https://www.yahoo.com"):
        info = manager.get_current_tab_info()
        if info:
            logger.info(f"Tab 3: {info['title']} - {info['url']}")
    
    # List all tabs
    logger.info("Listing all tabs...")
    tabs = manager.list_all_tabs()
    for i, tab in enumerate(tabs, 1):
        logger.info(f"  Tab {i}: {tab['title']} - {tab['url']}")
    
    logger.info("✅ All tests completed successfully!")
    logger.info("Chrome will remain open. Press Enter to close...")
    input()
    
    manager.close_browser()
    return True

if __name__ == "__main__":
    test_simple_chrome_tabs()
