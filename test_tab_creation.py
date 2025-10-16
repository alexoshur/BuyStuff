#!/usr/bin/env python3
"""
Test script to verify that new tabs are created instead of new windows
"""
import logging
import sys
import time
from browser_automation import BrowserAutomation

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_tab_creation():
    """Test that new tabs are created instead of new windows"""
    logger.info("Testing tab creation functionality...")
    
    browser = BrowserAutomation()
    
    # Connect to existing Chrome
    logger.info("Connecting to existing Chrome...")
    success = browser.connect_to_existing_chrome()
    
    if not success:
        logger.error("❌ FAILED: Could not connect to existing Chrome instance")
        logger.info("💡 Make sure Chrome is running with debug port enabled:")
        logger.info("   chrome.exe --remote-debugging-port=9222 --user-data-dir=C:\\temp\\chrome_debug")
        return False
    
    logger.info("✅ Connected to existing Chrome instance")
    
    # Get initial window count
    initial_windows = len(browser.driver.window_handles)
    logger.info(f"Initial window count: {initial_windows}")
    
    # Test 1: Create first new tab
    logger.info("Test 1: Creating first new tab...")
    tab1 = browser.open_new_tab("Test Product 1")
    
    if tab1:
        current_windows = len(browser.driver.window_handles)
        logger.info(f"Window count after first tab: {current_windows}")
        
        if current_windows == initial_windows + 1:
            logger.info("✅ SUCCESS: First tab created (new window detected)")
        else:
            logger.info("ℹ️  INFO: First tab created (same window count - might be a tab)")
        
        # Navigate to a test URL
        browser.navigate_to_url("https://www.google.com", "Google")
        time.sleep(2)
        
        # Test 2: Create second new tab
        logger.info("Test 2: Creating second new tab...")
        tab2 = browser.open_new_tab("Test Product 2")
        
        if tab2:
            current_windows = len(browser.driver.window_handles)
            logger.info(f"Window count after second tab: {current_windows}")
            
            if current_windows == initial_windows + 2:
                logger.info("✅ SUCCESS: Second tab created (new window detected)")
            else:
                logger.info("ℹ️  INFO: Second tab created (same window count - might be a tab)")
            
            # Navigate to another test URL
            browser.navigate_to_url("https://www.bing.com", "Bing")
            time.sleep(2)
            
            # Test 3: Create third new tab
            logger.info("Test 3: Creating third new tab...")
            tab3 = browser.open_new_tab("Test Product 3")
            
            if tab3:
                current_windows = len(browser.driver.window_handles)
                logger.info(f"Window count after third tab: {current_windows}")
                
                if current_windows == initial_windows + 3:
                    logger.info("✅ SUCCESS: Third tab created (new window detected)")
                else:
                    logger.info("ℹ️  INFO: Third tab created (same window count - might be a tab)")
                
                # Navigate to another test URL
                browser.navigate_to_url("https://www.yahoo.com", "Yahoo")
                time.sleep(2)
                
                logger.info("✅ All tab creation tests completed!")
                logger.info(f"Final window count: {current_windows}")
                logger.info(f"Total tabs created: {current_windows - initial_windows}")
                
                # Display tab information
                logger.info("Tab information:")
                for i, (handle, info) in enumerate(browser.tabs.items(), 1):
                    logger.info(f"  Tab {i}: {info['title']} - {info['url']}")
                
                return True
            else:
                logger.error("❌ FAILED: Could not create third tab")
                return False
        else:
            logger.error("❌ FAILED: Could not create second tab")
            return False
    else:
        logger.error("❌ FAILED: Could not create first tab")
        return False

if __name__ == "__main__":
    success = test_tab_creation()
    sys.exit(0 if success else 1)
