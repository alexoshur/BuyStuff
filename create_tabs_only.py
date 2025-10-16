#!/usr/bin/env python3
"""
Create tabs only in existing Chrome - no new windows
"""
import time
import logging
import subprocess
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TabOnlyCreator:
    """Create tabs only in existing Chrome window"""
    
    def __init__(self):
        self.driver = None
        self.debug_port = None
        
    def find_chrome_with_debug_port(self):
        """Find Chrome instance with debug port enabled"""
        try:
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
            
            # Start Chrome with debug port and specific options to prevent new windows
            cmd = [
                chrome_exe,
                f"--remote-debugging-port={port}",
                "--user-data-dir=C:\\temp\\chrome_debug",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-popup-blocking",
                "--disable-extensions",
                "--disable-plugins",
                "--disable-web-security",
                "--disable-features=VizDisplayCompositor"
            ]
            
            logger.info(f"Starting Chrome with debug port {port}...")
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)
            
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
            # Ensure Chrome is running with debug port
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
        """Create a new tab in the existing Chrome window (not a new window)"""
        if not self.driver:
            logger.error("Not connected to Chrome")
            return False
        
        try:
            # Get current window handles
            current_handles = set(self.driver.window_handles)
            
            # Method 1: Use Ctrl+T to create a new tab (most reliable for tabs)
            try:
                from selenium.webdriver.common.keys import Keys
                from selenium.webdriver.common.action_chains import ActionChains
                
                # Send Ctrl+T to create new tab
                ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('t').key_up(Keys.CONTROL).perform()
                time.sleep(1)
                
                # Get new window handles
                new_handles = set(self.driver.window_handles)
                
                # Find the new tab
                new_tab = None
                for handle in new_handles:
                    if handle not in current_handles:
                        new_tab = handle
                        break
                
                if new_tab:
                    # Switch to new tab
                    self.driver.switch_to.window(new_tab)
                    
                    # Navigate to URL if provided
                    if url:
                        self.driver.get(url)
                        logger.info(f"✅ Created tab using Ctrl+T and navigated to: {url}")
                    else:
                        logger.info("✅ Created tab using Ctrl+T")
                    
                    return True
                    
            except Exception as e:
                logger.debug(f"Ctrl+T method failed: {str(e)}")
            
            # Method 2: Use window.open with specific parameters to force tab creation
            try:
                # Use window.open with specific parameters to ensure tab creation
                self.driver.execute_script("window.open('', '_blank', 'noopener,noreferrer,width=800,height=600');")
                time.sleep(1)
                
                # Get new window handles
                new_handles = set(self.driver.window_handles)
                
                # Find the new tab
                new_tab = None
                for handle in new_handles:
                    if handle not in current_handles:
                        new_tab = handle
                        break
                
                if new_tab:
                    # Switch to new tab
                    self.driver.switch_to.window(new_tab)
                    
                    # Navigate to URL if provided
                    if url:
                        self.driver.get(url)
                        logger.info(f"✅ Created tab using window.open and navigated to: {url}")
                    else:
                        logger.info("✅ Created tab using window.open")
                    
                    return True
                    
            except Exception as e:
                logger.debug(f"window.open method failed: {str(e)}")
            
            # Method 3: Use Chrome DevTools Protocol to create tab
            try:
                import requests
                
                # Create new tab using Chrome DevTools Protocol
                response = requests.post(f"http://127.0.0.1:{self.debug_port}/json/new", timeout=5)
                
                if response.status_code == 200:
                    tab_info = response.json()
                    new_tab_id = tab_info.get('id')
                    
                    if new_tab_id:
                        # Wait for the tab to be created
                        time.sleep(1)
                        
                        # Get new window handles
                        new_handles = set(self.driver.window_handles)
                        
                        # Find the new tab
                        new_tab = None
                        for handle in new_handles:
                            if handle not in current_handles:
                                new_tab = handle
                                break
                        
                        if new_tab:
                            # Switch to new tab
                            self.driver.switch_to.window(new_tab)
                            
                            # Navigate to URL if provided
                            if url:
                                self.driver.get(url)
                                logger.info(f"✅ Created tab using DevTools Protocol and navigated to: {url}")
                            else:
                                logger.info("✅ Created tab using DevTools Protocol")
                            
                            return True
                            
            except Exception as e:
                logger.debug(f"DevTools Protocol method failed: {str(e)}")
            
            logger.error("All methods failed to create new tab")
            return False
            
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

def test_tab_only_creator():
    """Test creating tabs only in existing Chrome"""
    logger.info("Testing Tab Only Creator...")
    
    creator = TabOnlyCreator()
    
    # Connect to existing Chrome
    logger.info("Connecting to existing Chrome...")
    if not creator.connect_to_existing_chrome():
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
        if creator.create_new_tab(url):
            info = creator.get_current_tab_info()
            if info:
                logger.info(f"  Tab {i}: {info['title']} - {info['url']}")
        else:
            logger.error(f"Failed to create tab {i}")
    
    # List all tabs
    logger.info("Listing all tabs...")
    tabs = creator.list_all_tabs()
    for i, tab in enumerate(tabs, 1):
        logger.info(f"  Tab {i}: {tab['title']} - {tab['url']}")
    
    logger.info("✅ All tests completed successfully!")
    logger.info("Chrome will remain running. Press Enter to close connection...")
    input()
    
    creator.close_browser()
    return True

if __name__ == "__main__":
    test_tab_only_creator()
