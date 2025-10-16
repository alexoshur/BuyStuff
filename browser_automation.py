"""
Chrome browser automation module using Selenium
"""
import time
import logging
from typing import Optional, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from config import CHROME_OPTIONS, DEFAULT_TIMEOUT, SEARCH_TIMEOUT, CART_TIMEOUT

logger = logging.getLogger(__name__)

class BrowserAutomation:
    """Handles Chrome browser automation for online shopping"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def start_browser(self) -> bool:
        """Initialize Chrome browser with configured options"""
        try:
            chrome_options = Options()
            
            # Add all configured options
            for option in CHROME_OPTIONS:
                chrome_options.add_argument(option)
            
            # Additional stealth options
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Set up Chrome driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set up wait
            self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
            
            logger.info("Chrome browser started successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start browser: {str(e)}")
            return False
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to a specific URL"""
        try:
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            logger.info(f"Navigated to: {url}")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {str(e)}")
            return False
    
    def find_product(self, product_name: str, search_timeout: int = SEARCH_TIMEOUT) -> bool:
        """Search for a product on the current page"""
        try:
            # Common search selectors for different stores
            search_selectors = [
                "input[name='q']",  # Google-style search
                "input[name='search']",  # Generic search
                "input[type='search']",  # HTML5 search
                "input[placeholder*='search']",  # Placeholder search
                "input[aria-label*='search']",  # Aria label search
                "#search",  # ID search
                ".search-input",  # Class search
            ]
            
            search_input = None
            for selector in search_selectors:
                try:
                    search_input = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not search_input:
                logger.error("Could not find search input field")
                return False
            
            # Clear and enter search term
            search_input.clear()
            search_input.send_keys(product_name)
            
            # Find and click search button
            search_button_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button[aria-label*='search']",
                ".search-button",
                "#search-button"
            ]
            
            search_button = None
            for selector in search_button_selectors:
                try:
                    search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if search_button:
                search_button.click()
            else:
                # Try pressing Enter
                from selenium.webdriver.common.keys import Keys
                search_input.send_keys(Keys.RETURN)
            
            # Wait for search results
            time.sleep(3)
            logger.info(f"Search completed for: {product_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to search for product {product_name}: {str(e)}")
            return False
    
    def find_product_in_results(self, product_name: str) -> Optional[Dict[str, Any]]:
        """Find the best matching product in search results"""
        try:
            # Common product container selectors
            product_selectors = [
                "[data-testid*='product']",
                ".product",
                ".item",
                "[class*='product']",
                "[class*='item']"
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        products = elements
                        break
                except NoSuchElementException:
                    continue
            
            if not products:
                logger.warning("No products found in search results")
                return None
            
            # Find best matching product
            best_match = None
            best_score = 0
            
            for product in products[:10]:  # Check first 10 results
                try:
                    # Get product text content
                    product_text = product.text.lower()
                    product_name_lower = product_name.lower()
                    
                    # Simple scoring based on name similarity
                    score = self._calculate_similarity(product_text, product_name_lower)
                    
                    if score > best_score:
                        best_score = score
                        best_match = product
                        
                except Exception as e:
                    logger.warning(f"Error processing product element: {str(e)}")
                    continue
            
            if best_match and best_score > 0.3:  # Minimum similarity threshold
                return {
                    'element': best_match,
                    'score': best_score,
                    'text': best_match.text
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to find product in results: {str(e)}")
            return None
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two strings"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def add_to_cart(self, product_element, quantity: int = 1) -> bool:
        """Add product to cart"""
        try:
            # Find add to cart button
            add_to_cart_selectors = [
                "button[aria-label*='add to cart']",
                "button[class*='add-to-cart']",
                "button[class*='addToCart']",
                "input[value*='add to cart']",
                "button:contains('Add to Cart')",
                "button:contains('Add to Bag')",
                "button:contains('Add to Basket')"
            ]
            
            add_button = None
            for selector in add_to_cart_selectors:
                try:
                    add_button = product_element.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not add_button:
                # Try to find button with text content
                buttons = product_element.find_elements(By.TAG_NAME, "button")
                for button in buttons:
                    if any(phrase in button.text.lower() for phrase in 
                          ['add to cart', 'add to bag', 'add to basket']):
                        add_button = button
                        break
            
            if not add_button:
                logger.error("Could not find add to cart button")
                return False
            
            # Set quantity if needed
            if quantity > 1:
                self._set_quantity(product_element, quantity)
            
            # Click add to cart button
            add_button.click()
            time.sleep(2)
            
            logger.info(f"Added product to cart (quantity: {quantity})")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add product to cart: {str(e)}")
            return False
    
    def _set_quantity(self, product_element, quantity: int):
        """Set quantity for a product"""
        try:
            # Common quantity selector patterns
            quantity_selectors = [
                "input[type='number']",
                "select[name*='quantity']",
                "input[name*='quantity']",
                ".quantity-input"
            ]
            
            for selector in quantity_selectors:
                try:
                    quantity_input = product_element.find_element(By.CSS_SELECTOR, selector)
                    quantity_input.clear()
                    quantity_input.send_keys(str(quantity))
                    return
                except NoSuchElementException:
                    continue
            
            logger.warning("Could not find quantity input field")
            
        except Exception as e:
            logger.warning(f"Failed to set quantity: {str(e)}")
    
    def get_cart_count(self) -> int:
        """Get current number of items in cart"""
        try:
            cart_selectors = [
                "[data-testid*='cart']",
                ".cart-count",
                ".shopping-cart-count",
                "[class*='cart-count']"
            ]
            
            for selector in cart_selectors:
                try:
                    cart_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    cart_text = cart_element.text.strip()
                    
                    # Extract number from text
                    import re
                    numbers = re.findall(r'\d+', cart_text)
                    if numbers:
                        return int(numbers[0])
                except NoSuchElementException:
                    continue
            
            return 0
            
        except Exception as e:
            logger.warning(f"Failed to get cart count: {str(e)}")
            return 0
    
    def close_browser(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")

