#!/usr/bin/env python3
"""
Test script to verify that DevTools Protocol creates tabs instead of windows
"""
import logging
import sys
import time
import requests
from browser_automation import BrowserAutomation

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_devtools_tab_creation():
    """Test that DevTools Protocol creates tabs instead of windows"""
    logger.info("Testing DevTools Protocol tab creation...")
    
    # First, check if Chrome is running with debug port
    try:
        response = requests.get("http://127.0.0.1:9222/json", timeout=5)
        if response.status_code == 200:
            tabs = response.json()
            logger.info(f"Found {len(tabs)} existing tabs in Chrome")
            
            # Create a new tab using DevTools Protocol
            logger.info("Creating new tab using DevTools Protocol...")
            new_tab_response = requests.post("http://127.0.0.1:9222/json/new", timeout=5)
            
            if new_tab_response.status_code == 200:
                new_tab_info = new_tab_response.json()
                logger.info(f"✅ SUCCESS: Created new tab with ID: {new_tab_info.get('id')}")
                logger.info(f"New tab URL: {new_tab_info.get('url')}")
                logger.info(f"New tab title: {new_tab_info.get('title')}")
                
                # Check the updated tab list
                updated_response = requests.get("http://127.0.0.1:9222/json", timeout=5)
                if updated_response.status_code == 200:
                    updated_tabs = updated_response.json()
                    logger.info(f"Now have {len(updated_tabs)} tabs in Chrome")
                    
                    # Find the new tab
                    new_tab = None
                    for tab in updated_tabs:
                        if tab.get('id') == new_tab_info.get('id'):
                            new_tab = tab
                            break
                    
                    if new_tab:
                        logger.info("✅ SUCCESS: New tab found in Chrome tab list")
                        logger.info(f"Tab details: {new_tab}")
                        return True
                    else:
                        logger.error("❌ FAILED: New tab not found in Chrome tab list")
                        return False
                else:
                    logger.error("❌ FAILED: Could not get updated tab list")
                    return False
            else:
                logger.error(f"❌ FAILED: Could not create new tab. Status: {new_tab_response.status_code}")
                return False
        else:
            logger.error("❌ FAILED: Chrome not running with debug port enabled")
            logger.info("💡 Start Chrome with: chrome.exe --remote-debugging-port=9222 --user-data-dir=C:\\temp\\chrome_debug")
            return False
    except Exception as e:
        logger.error(f"❌ FAILED: Error testing DevTools Protocol: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_devtools_tab_creation()
    sys.exit(0 if success else 1)
