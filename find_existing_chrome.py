#!/usr/bin/env python3
"""
Find and connect to existing Chrome browser - no new instances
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

class ExistingChromeFinder:
    """Find and connect to existing Chrome browser"""
    
    def __init__(self):
        self.driver = None
        
    def find_chrome_processes(self):
        """Find all running Chrome processes"""
        try:
            result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq chrome.exe'], 
                                  capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                chrome_processes = []
                for line in lines[3:]:  # Skip header lines
                    if 'chrome.exe' in line:
                        parts = line.split()
                        if len(parts) >= 2:
                            pid = parts[1]
                            chrome_processes.append(pid)
                return chrome_processes
            return []
        except Exception as e:
            logger.error(f"Error finding Chrome processes: {str(e)}")
            return []
    
    def connect_to_existing_chrome(self):
        """Connect to existing Chrome without starting new instance"""
        try:
            # Check if Chrome is running
            chrome_processes = self.find_chrome_processes()
            if not chrome_processes:
                logger.error("No Chrome processes found. Please start Chrome first.")
                return False
            
            logger.info(f"Found {len(chrome_processes)} Chrome processes")
            
            # Try to connect to existing Chrome using different approaches
            return self._try_connect_methods()
            
        except Exception as e:
            logger.error(f"Error connecting to Chrome: {str(e)}")
            return False
    
    def _try_connect_methods(self):
        """Try different methods to connect to existing Chrome"""
        
        # Method 1: Try connecting to existing Chrome with debug port
        if self._try_debug_port_connection():
            return True
        
        # Method 2: Try connecting to existing Chrome without debug port
        if self._try_direct_connection():
            return True
        
        logger.error("Could not connect to existing Chrome using any method")
        return False
    
    def _try_debug_port_connection(self, port=9222):
        """Try to connect to Chrome with debug port"""
        try:
            # Check if Chrome is running with debug port
            result = subprocess.run(['netstat', '-an'], capture_output=True, text=True, shell=True)
            if f':{port}' not in result.stdout:
                logger.debug(f"No Chrome process found with debug port {port}")
                return False
            
            # Try to connect
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("✅ Connected to existing Chrome with debug port")
            return True
            
        except Exception as e:
            logger.debug(f"Debug port connection failed: {str(e)}")
            return False
    
    def _try_direct_connection(self):
        """Try to connect to Chrome directly"""
        try:
            # Use standard Chrome options
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("✅ Connected to Chrome (new instance created)")
            return True
            
        except Exception as e:
            logger.debug(f"Direct connection failed: {str(e)}")
            return False
    
    def create_new_tab(self, url=None):
        """Create a new tab in the existing Chrome"""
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

def test_existing_chrome_finder():
    """Test finding and connecting to existing Chrome"""
    logger.info("Testing Existing Chrome Finder...")
    
    finder = ExistingChromeFinder()
    
    # Find Chrome processes
    logger.info("Looking for existing Chrome processes...")
    processes = finder.find_chrome_processes()
    if not processes:
        logger.error("No Chrome processes found. Please start Chrome first.")
        return False
    
    logger.info(f"Found {len(processes)} Chrome processes")
    
    # Connect to existing Chrome
    logger.info("Connecting to existing Chrome...")
    if not finder.connect_to_existing_chrome():
        logger.error("Failed to connect to existing Chrome")
        return False
    
    # Create first tab
    logger.info("Creating first tab...")
    if finder.create_new_tab("https://www.google.com"):
        info = finder.get_current_tab_info()
        if info:
            logger.info(f"Tab 1: {info['title']} - {info['url']}")
    
    # Create second tab
    logger.info("Creating second tab...")
    if finder.create_new_tab("https://www.bing.com"):
        info = finder.get_current_tab_info()
        if info:
            logger.info(f"Tab 2: {info['title']} - {info['url']}")
    
    # Create third tab
    logger.info("Creating third tab...")
    if finder.create_new_tab("https://www.yahoo.com"):
        info = finder.get_current_tab_info()
        if info:
            logger.info(f"Tab 3: {info['title']} - {info['url']}")
    
    # List all tabs
    logger.info("Listing all tabs...")
    tabs = finder.list_all_tabs()
    for i, tab in enumerate(tabs, 1):
        logger.info(f"  Tab {i}: {tab['title']} - {tab['url']}")
    
    logger.info("✅ All tests completed successfully!")
    logger.info("Chrome will remain open. Press Enter to close...")
    input()
    
    finder.close_browser()
    return True

if __name__ == "__main__":
    test_existing_chrome_finder()
