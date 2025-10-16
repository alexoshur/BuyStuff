#!/usr/bin/env python3
"""
Chrome Tab Manager - Find existing Chrome and create new tabs
"""
import time
import logging
import subprocess
import psutil
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ChromeTabManager:
    """Manages Chrome tabs by connecting to existing Chrome instances"""
    
    def __init__(self):
        self.driver = None
        self.chrome_pid = None
        
    def find_chrome_processes(self):
        """Find all running Chrome processes"""
        chrome_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                    cmdline = proc.info['cmdline'] or []
                    chrome_processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'cmdline': cmdline
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return chrome_processes
    
    def find_chrome_with_debug_port(self, port=9222):
        """Find Chrome process with debug port enabled"""
        chrome_processes = self.find_chrome_processes()
        
        for proc in chrome_processes:
            cmdline = ' '.join(proc['cmdline'])
            if f'--remote-debugging-port={port}' in cmdline:
                logger.info(f"Found Chrome with debug port {port}: PID {proc['pid']}")
                return proc['pid']
        
        logger.info("No Chrome process found with debug port enabled")
        return None
    
    def start_chrome_with_debug_port(self, port=9222):
        """Start Chrome with debug port if not already running"""
        # Check if Chrome is already running with debug port
        if self.find_chrome_with_debug_port(port):
            logger.info(f"Chrome already running with debug port {port}")
            return True
        
        # Find Chrome executable
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(psutil.Process().username())
        ]
        
        chrome_exe = None
        for path in chrome_paths:
            try:
                if psutil.os.path.exists(path):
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
        
        try:
            logger.info(f"Starting Chrome with debug port {port}...")
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)  # Wait for Chrome to start
            
            # Verify Chrome started with debug port
            if self.find_chrome_with_debug_port(port):
                logger.info("Chrome started successfully with debug port")
                return True
            else:
                logger.error("Failed to start Chrome with debug port")
                return False
        except Exception as e:
            logger.error(f"Error starting Chrome: {str(e)}")
            return False
    
    def connect_to_chrome(self, port=9222):
        """Connect to existing Chrome instance"""
        try:
            # Ensure Chrome is running with debug port
            if not self.start_chrome_with_debug_port(port):
                logger.error("Failed to start Chrome with debug port")
                return False
            
            # Connect to Chrome using Selenium
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("Successfully connected to Chrome")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Chrome: {str(e)}")
            return False
    
    def create_new_tab(self, url=None):
        """Create a new tab in the existing Chrome window"""
        if not self.driver:
            logger.error("Not connected to Chrome")
            return False
        
        try:
            # Get current window handles
            current_handles = self.driver.window_handles
            
            # Create new tab using JavaScript
            self.driver.execute_script("window.open('', '_blank');")
            time.sleep(1)
            
            # Get new window handles
            new_handles = self.driver.window_handles
            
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
                logger.info(f"Created new tab and navigated to: {url}")
            else:
                logger.info("Created new tab")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to create new tab: {str(e)}")
            return False
    
    def get_tab_info(self):
        """Get information about current tab"""
        if not self.driver:
            return None
        
        try:
            return {
                'url': self.driver.current_url,
                'title': self.driver.title,
                'window_handle': self.driver.current_window_handle
            }
        except Exception as e:
            logger.error(f"Failed to get tab info: {str(e)}")
            return None
    
    def close_browser(self):
        """Close the browser connection"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser connection closed")
            except Exception as e:
                logger.error(f"Error closing browser: {str(e)}")
            finally:
                self.driver = None

def test_chrome_tab_manager():
    """Test the Chrome tab manager"""
    logger.info("Testing Chrome Tab Manager...")
    
    manager = ChromeTabManager()
    
    # Test 1: Find Chrome processes
    logger.info("Test 1: Finding Chrome processes...")
    processes = manager.find_chrome_processes()
    logger.info(f"Found {len(processes)} Chrome processes")
    
    # Test 2: Connect to Chrome
    logger.info("Test 2: Connecting to Chrome...")
    if not manager.connect_to_chrome():
        logger.error("Failed to connect to Chrome")
        return False
    
    logger.info("✅ Successfully connected to Chrome")
    
    # Test 3: Create first tab
    logger.info("Test 3: Creating first tab...")
    if manager.create_new_tab("https://www.google.com"):
        logger.info("✅ Successfully created first tab")
        
        # Get tab info
        info = manager.get_tab_info()
        if info:
            logger.info(f"Tab info: {info['title']} - {info['url']}")
    else:
        logger.error("Failed to create first tab")
        return False
    
    # Test 4: Create second tab
    logger.info("Test 4: Creating second tab...")
    if manager.create_new_tab("https://www.bing.com"):
        logger.info("✅ Successfully created second tab")
        
        # Get tab info
        info = manager.get_tab_info()
        if info:
            logger.info(f"Tab info: {info['title']} - {info['url']}")
    else:
        logger.error("Failed to create second tab")
        return False
    
    # Test 5: Create third tab
    logger.info("Test 5: Creating third tab...")
    if manager.create_new_tab("https://www.yahoo.com"):
        logger.info("✅ Successfully created third tab")
        
        # Get tab info
        info = manager.get_tab_info()
        if info:
            logger.info(f"Tab info: {info['title']} - {info['url']}")
    else:
        logger.error("Failed to create third tab")
        return False
    
    logger.info("✅ All tests passed!")
    
    # Keep browser open for inspection
    logger.info("Browser will remain open for inspection. Press Enter to close...")
    input()
    
    manager.close_browser()
    return True

if __name__ == "__main__":
    test_chrome_tab_manager()
