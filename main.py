#!/usr/bin/env python3
"""
Main application entry point for BuyStuff browser automation.
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    """Main application function."""
    print("BuyStuff - Browser Automation Starting...")
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        # Navigate to a sample page
        await page.goto("https://example.com")
        
        # Get page title
        title = await page.title()
        print(f"Page title: {title}")
        
        # Wait a bit to see the page
        await page.wait_for_timeout(3000)
        
        # Close browser
        await browser.close()
    
    print("Browser automation completed!")


if __name__ == "__main__":
    asyncio.run(main())
