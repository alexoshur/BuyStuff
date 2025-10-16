#!/usr/bin/env python3
"""
Connect to existing Chrome without creating new instances
"""
import time
import logging
import subprocess
import json
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExistingChromeConnector:
    """Connect to existing Chrome without creating new instances"""
    
    def __init__(self):
        self.driver = None
        self.debug_port = None
        
    def find_chrome_with_debug_port(self):
        """Find Chrome instance with debug port enabled"""
        try:
            # Check common debug ports
            for port in range(9222, 9230):
                try:
                    response = requests.get(f"http://127.0.0.1:{port}/json", timeout=1)
                    if response.status_code == 200:
                        tabs = response.json()
                        logger.info(f"Found Chrome with debug port {port} - {len(tabs)} tabs")
                        return port
                except:
                    continue
            return None
        except Exception as e:
            logger.error(f"Error finding Chrome with debug port: {str(e)}")
            return None
    
    def start_chrome_with_debug_port(self, port=9222):
        """Start Chrome with debug port (only if not already running)"""
        try:
            # Check if Chrome is already running with debug port
            if self.find_chrome_with_debug_port():
                logger.info("Chrome already running with debug port")
                return True
            
            # Find Chrome executable
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(subprocess.os.getenv('USERNAME', ''))
            ]
            
            chrome_exe = None
            for path in chrome_paths:
                try:
                    if subprocess.os.path.exists(path):
                        chrome_exe = path
                        break
                except:
                    continue
            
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
            
            # Verify Chrome started
            if self.find_chrome_with_debug_port():
                logger.info("Chrome started successfully with debug port")
                return True
            else:
                logger.error("Failed to start Chrome with debug port")
                return False
                
        except Exception as e:
            logger.error(f"Error starting Chrome: {str(e)}")
            return False
    
    def connect_to_existing_chrome(self):
        """Connect to existing Chrome instance"""
        try:
            # First, ensure Chrome is running with debug port
            if not self.start_chrome_with_debug_port():
                logger.error("Failed to start Chrome with debug port")
                return False
            
            # Find the debug port
            self.debug_port = self.find_chrome_with_debug_port()
            if not self.debug_port:
                logger.error("No Chrome instance found with debug port")
                return False
            
            # Connect to existing Chrome using debug port
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{self.debug_port}")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("✅ Connected to existing Chrome instance")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to existing Chrome: {str(e)}")
            return False
    
    def create_new_tab(self, url=None):
        """Create a new tab in the existing Chrome instance"""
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
                pass
            
            return tabs
            
        except Exception as e:
            logger.error(f"Failed to list tabs: {str(e)}")
            return []
    
    def close_browser(self):
        """Close browser connection (but keep Chrome running)"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser connection closed (Chrome still running)")
            except Exception as e:
                logger.error(f"Error closing browser: {str(e)}")
            finally:
                self.driver = None

def test_existing_chrome_connector():
    """Test connecting to existing Chrome"""
    logger.info("Testing Existing Chrome Connector...")
    
    connector = ExistingChromeConnector()
    
    # Connect to existing Chrome
    logger.info("Connecting to existing Chrome...")
    if not connector.connect_to_existing_chrome():
        logger.error("Failed to connect to existing Chrome")
        return False
    
    # Create tabs
    urls = [
        "https://www.google.com",
        "https://www.bing.com", 
        "https://www.yahoo.com"
    ]
    
    for i, url in enumerate(urls, 1):
        logger.info(f"Creating tab {i}...")
        if connector.create_new_tab(url):
            info = connector.get_current_tab_info()
            if info:
                logger.info(f"  Tab {i}: {info['title']} - {info['url']}")
        else:
            logger.error(f"Failed to create tab {i}")
    
    # List all tabs
    logger.info("Listing all tabs...")
    tabs = connector.list_all_tabs()
    for i, tab in enumerate(tabs, 1):
        logger.info(f"  Tab {i}: {tab['title']} - {tab['url']}")
    
    logger.info("✅ All tests completed successfully!")
    logger.info("Chrome will remain running. Press Enter to close connection...")
    input()
    
    connector.close_browser()
    return True

if __name__ == "__main__":
    test_existing_chrome_connector()
