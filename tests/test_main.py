"""
Tests for the main application.
"""

import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_main_function():
    """Test that main function runs without errors."""
    with patch('main.async_playwright') as mock_playwright:
        # Mock the playwright context manager
        mock_browser = AsyncMock()
        mock_page = AsyncMock()
        mock_page.title.return_value = "Example Domain"
        
        mock_browser.new_page.return_value = mock_page
        mock_playwright.return_value.__aenter__.return_value.chromium.launch.return_value = mock_browser
        
        # Import and run main
        from main import main
        await main()
        
        # Verify browser interactions
        mock_browser.new_page.assert_called_once()
        mock_page.goto.assert_called_once_with("https://example.com")
        mock_page.title.assert_called_once()
        mock_browser.close.assert_called_once()
