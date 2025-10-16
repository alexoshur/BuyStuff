"""
Tests for Selenium browser automation.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from selenium.webdriver.common.by import By
from src.selenium_browser import SeleniumBrowser, create_selenium_browser


class TestSeleniumBrowser:
    """Test cases for SeleniumBrowser class."""
    
    def test_initialization(self):
        """Test SeleniumBrowser initialization."""
        browser = SeleniumBrowser(headless=True, timeout=5)
        assert browser.headless is True
        assert browser.timeout == 5
        assert browser.driver is None
        assert browser.wait is None
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_start_browser(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test starting the browser."""
        # Setup mocks
        mock_chrome_manager.return_value.install.return_value = "/path/to/chromedriver"
        mock_service_instance = Mock()
        mock_service.return_value = mock_service_instance
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        
        browser = SeleniumBrowser(headless=True)
        browser.start()
        
        # Verify browser was started
        assert browser.driver is not None
        assert browser.wait is not None
        mock_chrome.assert_called_once()
    
    def test_stop_browser(self):
        """Test stopping the browser."""
        browser = SeleniumBrowser()
        browser.driver = Mock()
        browser.wait = Mock()
        
        browser.stop()
        
        # Verify browser was stopped
        assert browser.driver is None
        assert browser.wait is None
    
    def test_navigate_to_without_start(self):
        """Test navigate_to without starting browser."""
        browser = SeleniumBrowser()
        
        with pytest.raises(RuntimeError, match="Browser not started"):
            browser.navigate_to("https://example.com")
    
    def test_get_title_without_start(self):
        """Test get_title without starting browser."""
        browser = SeleniumBrowser()
        
        with pytest.raises(RuntimeError, match="Browser not started"):
            browser.get_title()
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_navigate_to(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test navigation to URL."""
        # Setup mocks
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        mock_wait = Mock()
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        browser.wait = mock_wait
        
        browser.navigate_to("https://example.com")
        
        mock_driver.get.assert_called_once_with("https://example.com")
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_get_title(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test getting page title."""
        # Setup mocks
        mock_driver = Mock()
        mock_driver.title = "Test Page"
        mock_chrome.return_value = mock_driver
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        
        title = browser.get_title()
        
        assert title == "Test Page"
    
    @patch('src.selenium_browser.WebDriverWait')
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_find_element(self, mock_chrome_manager, mock_service, mock_chrome, mock_webdriver_wait):
        """Test finding an element."""
        # Setup mocks
        mock_driver = Mock()
        mock_element = Mock()
        mock_wait_instance = Mock()
        mock_wait_instance.until.return_value = mock_element
        mock_webdriver_wait.return_value = mock_wait_instance
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        browser.wait = Mock()  # This won't be used, but needed for the check
        
        element = browser.find_element(By.ID, "test-id")
        
        assert element == mock_element
        mock_wait_instance.until.assert_called_once()
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_find_elements(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test finding multiple elements."""
        # Setup mocks
        mock_driver = Mock()
        mock_elements = [Mock(), Mock()]
        mock_driver.find_elements.return_value = mock_elements
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        
        elements = browser.find_elements(By.CLASS_NAME, "test-class")
        
        assert elements == mock_elements
        mock_driver.find_elements.assert_called_once_with(By.CLASS_NAME, "test-class")
    
    @patch('src.selenium_browser.WebDriverWait')
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_click_element(self, mock_chrome_manager, mock_service, mock_chrome, mock_webdriver_wait):
        """Test clicking an element."""
        # Setup mocks
        mock_driver = Mock()
        mock_element = Mock()
        mock_wait_instance = Mock()
        mock_wait_instance.until.return_value = mock_element
        mock_webdriver_wait.return_value = mock_wait_instance
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        browser.wait = Mock()  # This won't be used, but needed for the check
        
        browser.click_element(By.ID, "test-id")
        
        mock_element.click.assert_called_once()
    
    @patch('src.selenium_browser.WebDriverWait')
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_send_keys(self, mock_chrome_manager, mock_service, mock_chrome, mock_webdriver_wait):
        """Test sending keys to an element."""
        # Setup mocks
        mock_driver = Mock()
        mock_element = Mock()
        mock_wait_instance = Mock()
        mock_wait_instance.until.return_value = mock_element
        mock_webdriver_wait.return_value = mock_wait_instance
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        browser.wait = Mock()  # This won't be used, but needed for the check
        
        browser.send_keys(By.ID, "test-id", "test text")
        
        mock_element.clear.assert_called_once()
        mock_element.send_keys.assert_called_once_with("test text")
    
    @patch('src.selenium_browser.WebDriverWait')
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_get_text(self, mock_chrome_manager, mock_service, mock_chrome, mock_webdriver_wait):
        """Test getting text from an element."""
        # Setup mocks
        mock_driver = Mock()
        mock_element = Mock()
        mock_element.text = "test text"
        mock_wait_instance = Mock()
        mock_wait_instance.until.return_value = mock_element
        mock_webdriver_wait.return_value = mock_wait_instance
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        browser.wait = Mock()  # This won't be used, but needed for the check
        
        text = browser.get_text(By.ID, "test-id")
        
        assert text == "test text"
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_take_screenshot(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test taking a screenshot."""
        # Setup mocks
        mock_driver = Mock()
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        
        browser.take_screenshot("test.png")
        
        mock_driver.save_screenshot.assert_called_once_with("test.png")
    
    @patch('src.selenium_browser.webdriver.Chrome')
    @patch('src.selenium_browser.Service')
    @patch('src.selenium_browser.ChromeDriverManager')
    def test_execute_javascript(self, mock_chrome_manager, mock_service, mock_chrome):
        """Test executing JavaScript."""
        # Setup mocks
        mock_driver = Mock()
        mock_driver.execute_script.return_value = "test result"
        
        browser = SeleniumBrowser()
        browser.driver = mock_driver
        
        result = browser.execute_javascript("return 'test';")
        
        assert result == "test result"
        mock_driver.execute_script.assert_called_once_with("return 'test';")
    
    def test_context_manager(self):
        """Test context manager functionality."""
        with patch('src.selenium_browser.webdriver.Chrome'), \
             patch('src.selenium_browser.Service'), \
             patch('src.selenium_browser.ChromeDriverManager'):
            
            with SeleniumBrowser() as browser:
                assert browser.driver is not None
                assert browser.wait is not None
            
            # Browser should be stopped after context exit
            assert browser.driver is None
            assert browser.wait is None


def test_create_selenium_browser():
    """Test factory function for creating Selenium browser."""
    browser = create_selenium_browser(headless=True, timeout=5)
    
    assert isinstance(browser, SeleniumBrowser)
    assert browser.headless is True
    assert browser.timeout == 5
