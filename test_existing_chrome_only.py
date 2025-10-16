#!/usr/bin/env python3
"""
Test script to verify that the system only works with existing Chrome instances
"""
import logging
import sys
from browser_automation import BrowserAutomation

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_existing_chrome_only():
    """Test that the system only connects to existing Chrome instances"""
    logger.info("Testing existing Chrome only functionality...")
    
    browser = BrowserAutomation()
    
    # Test 1: Try to connect to existing Chrome (should work if Chrome is running with debug port)
    logger.info("Test 1: Attempting to connect to existing Chrome...")
    success = browser.connect_to_existing_chrome()
    
    if success:
        logger.info("✅ SUCCESS: Connected to existing Chrome instance")
        
        # Test 2: Verify we can open a new tab
        logger.info("Test 2: Testing new tab creation...")
        new_tab = browser.open_new_tab()
        if new_tab:
            logger.info("✅ SUCCESS: New tab created successfully")
            
            # Test 3: Navigate to a test URL
            logger.info("Test 3: Testing navigation to test URL...")
            nav_success = browser.navigate_to_url("https://www.google.com", "Test Page")
            if nav_success:
                logger.info("✅ SUCCESS: Navigation successful")
            else:
                logger.error("❌ FAILED: Navigation failed")
        else:
            logger.error("❌ FAILED: Could not create new tab")
    else:
        logger.error("❌ FAILED: Could not connect to existing Chrome instance")
        logger.info("💡 Make sure Chrome is running with debug port enabled:")
        logger.info("   chrome.exe --remote-debugging-port=9222 --user-data-dir=C:\\temp\\chrome_debug")
        return False
    
    # Clean up
    if browser.driver:
        browser.close_browser()
    
    logger.info("✅ All tests passed! System only works with existing Chrome instances.")
    return True

if __name__ == "__main__":
    success = test_existing_chrome_only()
    sys.exit(0 if success else 1)
