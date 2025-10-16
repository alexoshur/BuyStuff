#!/usr/bin/env python3
"""
Main application entry point for BuyStuff browser automation.
Demonstrates both Playwright and Selenium browser automation.
"""

import asyncio
import time
from playwright.async_api import async_playwright
from src.selenium_browser import create_selenium_browser
from src.config import BROWSER_HEADLESS, BROWSER_TIMEOUT


async def playwright_demo():
    """Demonstrate Playwright browser automation."""
    print("\n🎭 Playwright Demo Starting...")
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=BROWSER_HEADLESS)
        page = await browser.new_page()
        
        # Navigate to a sample page
        await page.goto("https://example.com")
        
        # Get page title
        title = await page.title()
        print(f"Playwright - Page title: {title}")
        
        # Get page content
        content = await page.content()
        print(f"Playwright - Page content length: {len(content)} characters")
        
        # Wait a bit to see the page
        await page.wait_for_timeout(2000)
        
        # Close browser
        await browser.close()
    
    print("✅ Playwright demo completed!")


def selenium_demo():
    """Demonstrate Selenium browser automation."""
    print("\n🔧 Selenium Demo Starting...")
    
    with create_selenium_browser(headless=BROWSER_HEADLESS, timeout=BROWSER_TIMEOUT) as browser:
        # Navigate to a sample page
        browser.navigate_to("https://example.com")
        
        # Get page title
        title = browser.get_title()
        print(f"Selenium - Page title: {title}")
        
        # Get page source
        page_source = browser.get_page_source()
        print(f"Selenium - Page source length: {len(page_source)} characters")
        
        # Try to find and interact with elements
        try:
            # Look for the main heading
            from selenium.webdriver.common.by import By
            heading_text = browser.get_text(By.TAG_NAME, "h1")
            print(f"Selenium - Found heading: {heading_text}")
        except Exception as e:
            print(f"Selenium - Could not find heading: {e}")
        
        # Wait a bit to see the page
        time.sleep(2)
    
    print("✅ Selenium demo completed!")


async def main():
    """Main application function."""
    print("🚀 BuyStuff - Browser Automation Starting...")
    print("=" * 50)
    
    # Run Playwright demo
    await playwright_demo()
    
    # Run Selenium demo
    selenium_demo()
    
    print("\n" + "=" * 50)
    print("🎉 All browser automation demos completed!")
    print("\nBoth Playwright and Selenium are now available for use.")
    print("Check the src/ directory for browser automation modules.")


if __name__ == "__main__":
    asyncio.run(main())
