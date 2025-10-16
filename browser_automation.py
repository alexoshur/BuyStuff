"""
Chrome browser automation module using Selenium with RPA capabilities
"""
import time
import logging
from typing import Optional, Dict, Any, List, Union
from selenium.webdriver.remote.webelement import WebElement
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from config import CHROME_OPTIONS, DEFAULT_TIMEOUT, SEARCH_TIMEOUT, CART_TIMEOUT
from rpa_automation import RPAAutomation

logger = logging.getLogger(__name__)

class BrowserAutomation:
    """Handles Chrome browser automation for online shopping"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
        self.current_tab = None
        self.tabs = {}  # Store tab information
        self.rpa = None  # RPA automation instance
        
    def connect_to_existing_chrome(self, debug_port: int = 9222) -> bool:
        """Connect to an existing Chrome instance - this is the only way to start the browser"""
        try:
            # First, try to start Chrome with debug port if not already running
            self._start_chrome_with_debug_port(debug_port)
            
            # Wait a moment for Chrome to start
            time.sleep(2)
            
            # Connect to existing Chrome instance
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            logger.info(f"Attempting to connect to existing Chrome instance on port {debug_port}")
            
            # Set up Chrome driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set up wait
            self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
            
            # Store initial tab
            self.current_tab = self.driver.current_window_handle
            self.tabs[self.current_tab] = {
                'url': self.driver.current_url,
                'title': self.driver.title,
                'product': None
            }
            
            # Initialize RPA automation
            self.rpa = RPAAutomation(self.driver)
            
            logger.info("Successfully connected to existing Chrome instance with RPA capabilities")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to existing Chrome instance: {str(e)}")
            return False
    
    def find_existing_chrome_instances(self) -> List[Dict[str, Any]]:
        """Find existing Chrome instances that can be connected to"""
        import subprocess
        import json
        import re
        
        instances = []
        
        try:
            # Get Chrome processes
            result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq chrome.exe'], 
                                  capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[3:]:  # Skip header lines
                    if 'chrome.exe' in line:
                        parts = line.split()
                        if len(parts) >= 2:
                            pid = parts[1]
                            instances.append({
                                'pid': pid,
                                'process': 'chrome.exe'
                            })
            
            # Try to find Chrome instances with debug port
            for port in range(9222, 9230):  # Check common debug ports
                try:
                    import requests
                    response = requests.get(f"http://127.0.0.1:{port}/json", timeout=1)
                    if response.status_code == 200:
                        tabs = response.json()
                        instances.append({
                            'port': port,
                            'tabs': len(tabs),
                            'url': f"http://127.0.0.1:{port}"
                        })
                except:
                    continue
                    
        except Exception as e:
            logger.warning(f"Could not find Chrome instances: {str(e)}")
        
        return instances
    
    
    def _start_chrome_with_debug_port(self, debug_port: int = 9222) -> bool:
        """Start Chrome with debug port enabled if not already running"""
        import subprocess
        import os
        import requests
        
        try:
            # First check if Chrome is already running with debug port
            try:
                response = requests.get(f"http://127.0.0.1:{debug_port}/json", timeout=1)
                if response.status_code == 200:
                    logger.info(f"Chrome already running with debug port {debug_port}")
                    return True
            except:
                pass  # Chrome not running with debug port, continue to start it
            
            # Chrome executable paths to try
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(os.getenv('USERNAME', '')),
            ]
            
            chrome_exe = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_exe = path
                    break
            
            if not chrome_exe:
                logger.error("Chrome executable not found")
                return False
            
            # Start Chrome with debug port and options to prevent new windows
            cmd = [
                chrome_exe,
                f"--remote-debugging-port={debug_port}",
                "--user-data-dir=C:\\temp\\chrome_debug",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-popup-blocking",
                "--disable-extensions",
                "--disable-plugins"
            ]
            
            # Start Chrome in background
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info(f"Started Chrome with debug port {debug_port}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start Chrome with debug port: {str(e)}")
            return False
    
    def navigate_to_url(self, url: str, product_name: str = None) -> bool:
        """Navigate to a specific URL in the current tab"""
        try:
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            
            # Update current tab info
            self.tabs[self.current_tab] = {
                'url': url,
                'title': self.driver.title,
                'product': product_name
            }
            
            logger.info(f"Navigated to: {url}")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {str(e)}")
            return False
    
    def open_url_in_new_tab(self, url: str, product_name: str = None) -> bool:
        """Open a URL in a new tab and switch to it"""
        try:
            # Store current tab before opening new one
            original_tab = self.current_tab
            
            # Open new tab
            self.driver.execute_script("window.open('');")
            
            # Get all window handles
            all_handles = self.driver.window_handles
            
            # Find the new tab (should be the last one)
            new_tab = None
            for handle in all_handles:
                if handle not in self.tabs:
                    new_tab = handle
                    break
            
            if not new_tab:
                logger.error("Failed to create new tab")
                return False
            
            # Switch to new tab
            self.driver.switch_to.window(new_tab)
            self.current_tab = new_tab
            
            # Navigate to URL
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            
            # Store tab info
            self.tabs[new_tab] = {
                'url': url,
                'title': self.driver.title,
                'product': product_name
            }
            
            logger.info(f"Opened new tab and navigated to: {url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to open new tab for {url}: {str(e)}")
            return False
    
    def open_new_tab(self, product_name: str = None) -> Optional[str]:
        """Open a new empty tab and return its handle"""
        try:
            # Store current tab before opening new one
            original_tab = self.current_tab
            
            # Method 1: Use Chrome DevTools Protocol to create a new tab
            try:
                import requests
                
                # Get the debug port from the current driver
                debug_port = 9222  # Default port
                
                # Create new tab using Chrome DevTools Protocol
                response = requests.post(f"http://127.0.0.1:{debug_port}/json/new", timeout=5)
                
                if response.status_code == 200:
                    tab_info = response.json()
                    new_tab_id = tab_info.get('id')
                    
                    if new_tab_id:
                        # Wait a moment for the tab to be created
                        time.sleep(1)
                        
                        # Get all window handles to find the new one
                        all_handles = self.driver.window_handles
                        
                        # Find the new tab (should be the last one)
                        new_tab = None
                        for handle in all_handles:
                            if handle not in self.tabs:
                                new_tab = handle
                                break
                        
                        if new_tab:
                            # Switch to new tab
                            self.driver.switch_to.window(new_tab)
                            self.current_tab = new_tab
                            
                            # Store tab info
                            self.tabs[new_tab] = {
                                'url': self.driver.current_url,
                                'title': self.driver.title,
                                'product': product_name,
                                'devtools_id': new_tab_id
                            }
                            
                            logger.info(f"Opened new tab using DevTools Protocol for: {product_name or 'Unknown'}")
                            return new_tab
                            
            except Exception as e:
                logger.debug(f"DevTools Protocol method failed: {str(e)}")
            
            # Method 2: Try using Ctrl+T (most reliable for tab creation)
            try:
                from selenium.webdriver.common.keys import Keys
                from selenium.webdriver.common.action_chains import ActionChains
                
                # Send Ctrl+T to create new tab
                ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('t').key_up(Keys.CONTROL).perform()
                time.sleep(1)
                
                # Get all window handles
                all_handles = self.driver.window_handles
                
                # Find the new tab (should be the last one)
                new_tab = None
                for handle in all_handles:
                    if handle not in self.tabs:
                        new_tab = handle
                        break
                
                if new_tab:
                    # Switch to new tab
                    self.driver.switch_to.window(new_tab)
                    self.current_tab = new_tab
                    
                    # Store tab info
                    self.tabs[new_tab] = {
                        'url': self.driver.current_url,
                        'title': self.driver.title,
                        'product': product_name
                    }
                    
                    logger.info(f"Opened new tab using Ctrl+T for: {product_name or 'Unknown'}")
                    return new_tab
                    
            except Exception as e:
                logger.debug(f"Ctrl+T method failed: {str(e)}")
            
            # Method 3: Fallback to window.open with specific parameters
            try:
                # Open new tab with specific parameters to ensure it's a tab, not window
                self.driver.execute_script("window.open('', '_blank', 'noopener,noreferrer');")
                time.sleep(1)
                
                # Get all window handles
                all_handles = self.driver.window_handles
                
                # Find the new tab (should be the last one)
                new_tab = None
                for handle in all_handles:
                    if handle not in self.tabs:
                        new_tab = handle
                        break
                
                if new_tab:
                    # Switch to new tab
                    self.driver.switch_to.window(new_tab)
                    self.current_tab = new_tab
                    
                    # Store tab info
                    self.tabs[new_tab] = {
                        'url': self.driver.current_url,
                        'title': self.driver.title,
                        'product': product_name
                    }
                    
                    logger.info(f"Opened new tab using window.open for: {product_name or 'Unknown'}")
                    return new_tab
                    
            except Exception as e:
                logger.debug(f"window.open method failed: {str(e)}")
            
            logger.error("All methods failed to create new tab")
            return None
            
        except Exception as e:
            logger.error(f"Failed to open new tab: {str(e)}")
            return None
    
    def navigate_tab_to_url(self, tab_handle: str, url: str) -> bool:
        """Navigate a specific tab to a URL"""
        try:
            # Store current tab
            original_tab = self.current_tab
            
            # Switch to target tab
            if not self.switch_to_tab(tab_handle):
                return False
            
            # Navigate to URL
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            
            # Update tab info
            self.tabs[tab_handle] = {
                'url': url,
                'title': self.driver.title,
                'product': self.tabs[tab_handle].get('product')
            }
            
            logger.info(f"Navigated tab {tab_handle} to: {url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to navigate tab {tab_handle} to {url}: {str(e)}")
            return False
    
    def switch_to_tab(self, tab_handle: str) -> bool:
        """Switch to a specific tab"""
        try:
            if tab_handle in self.tabs:
                self.driver.switch_to.window(tab_handle)
                self.current_tab = tab_handle
                logger.info(f"Switched to tab: {self.tabs[tab_handle].get('product', 'Unknown')}")
                return True
            else:
                logger.error(f"Tab handle not found: {tab_handle}")
                return False
        except Exception as e:
            logger.error(f"Failed to switch to tab: {str(e)}")
            return False
    
    def get_tab_info(self, tab_handle: str = None) -> Optional[Dict[str, Any]]:
        """Get information about a specific tab or current tab"""
        if tab_handle is None:
            tab_handle = self.current_tab
        
        return self.tabs.get(tab_handle)
    
    def get_all_tabs(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all tabs"""
        return self.tabs.copy()
    
    def close_tab(self, tab_handle: str = None) -> bool:
        """Close a specific tab or current tab"""
        try:
            if tab_handle is None:
                tab_handle = self.current_tab
            
            if tab_handle not in self.tabs:
                logger.error(f"Tab handle not found: {tab_handle}")
                return False
            
            # Don't close the last tab
            if len(self.tabs) <= 1:
                logger.warning("Cannot close the last tab")
                return False
            
            # Switch to another tab before closing
            other_tab = None
            for handle in self.tabs:
                if handle != tab_handle:
                    other_tab = handle
                    break
            
            if other_tab:
                self.switch_to_tab(other_tab)
            
            # Close the tab
            self.driver.switch_to.window(tab_handle)
            self.driver.close()
            
            # Remove from tracking
            del self.tabs[tab_handle]
            
            logger.info(f"Closed tab: {tab_handle}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to close tab: {str(e)}")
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
    
    def add_to_cart(self, product_element=None, quantity: int = 1) -> bool:
        """Enhanced add to cart with multiple strategies - searches entire page"""
        try:
            logger.info("Starting enhanced add to cart process...")
            
            # Wait for page to fully load
            time.sleep(3)
            
            # Scroll down to make sure we can see the button
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            # Strategy 1: Try common CSS selectors on entire page
            logger.info("Strategy 1: Trying common CSS selectors...")
            css_selectors = [
                "button[data-testid*='add-to-cart']",
                "button[class*='add-to-cart']",
                "button[class*='addToCart']",
                "button[class*='add_cart']",
                "button[class*='cart-button']",
                "button[class*='buy-button']",
                "button[class*='purchase']",
                "input[type='submit'][value*='cart']",
                "input[type='button'][value*='cart']",
                "a[class*='add-to-cart']",
                "a[class*='cart']",
                ".add-to-cart",
                ".addToCart",
                ".cart-button",
                ".buy-button",
                "[data-action='add-to-cart']",
                "[data-testid='add-to-cart']"
            ]
            
            for selector in css_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            logger.info(f"Found clickable element with selector: {selector}")
                            element.click()
                            time.sleep(2)
                            logger.info("Successfully clicked add to cart button!")
                            
                            # Try to capture the amount/weight after adding to cart
                            amount_info = self._capture_cart_amount()
                            if amount_info:
                                logger.info(f"Cart amount captured: {amount_info}")
                                print(f"SUCCESS: Added to cart: {amount_info}")
                            
                            return True
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue
            
            # Strategy 2: Find by text content (Russian and English)
            logger.info("Strategy 2: Searching by text content...")
            texts = [
                "Добавить в корзину",
                "В корзину", 
                "Купить",
                "Заказать",
                "Добавить",
                "Купить сейчас",
                "Добавить в корзину сейчас",
                "Add to Cart",
                "Add to Bag",
                "Add to Basket",
                "Buy Now",
                "Purchase"
            ]
            
            for text in texts:
                try:
                    # Try different XPath approaches
                    xpath_selectors = [
                        f"//*[contains(text(), '{text}')]",
                        f"//*[normalize-space(text())='{text}']",
                        f"//button[contains(text(), '{text}')]",
                        f"//a[contains(text(), '{text}')]",
                        f"//input[@value='{text}']",
                        f"//*[@title='{text}']",
                        f"//*[@aria-label='{text}']"
                    ]
                    
                    for xpath in xpath_selectors:
                        try:
                            elements = self.driver.find_elements(By.XPATH, xpath)
                            for element in elements:
                                if element.is_displayed() and element.is_enabled():
                                    logger.info(f"Found clickable element with text: {text}")
                                    element.click()
                                    time.sleep(2)
                                    logger.info("Successfully clicked add to cart button!")
                                    
                                    # Try to capture the amount/weight after adding to cart
                                    amount_info = self._capture_cart_amount()
                                    if amount_info:
                                        logger.info(f"Cart amount captured: {amount_info}")
                                        print(f"SUCCESS: Added to cart: {amount_info}")
                                    
                                    return True
                        except Exception as e:
                            logger.debug(f"XPath {xpath} failed: {str(e)}")
                            continue
                except Exception as e:
                    logger.debug(f"Text search for '{text}' failed: {str(e)}")
                    continue
            
            # Strategy 3: Find all buttons and check their text
            logger.info("Strategy 3: Checking all buttons...")
            try:
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                logger.info(f"Found {len(buttons)} buttons on the page")
                
                for i, button in enumerate(buttons):
                    try:
                        text = button.text.strip()
                        if text and any(keyword in text.lower() for keyword in 
                                      ["корзину", "купить", "добавить", "заказать", "cart", "buy", "add"]):
                            logger.info(f"Found potential add to cart button {i+1}: '{text}'")
                            if button.is_displayed() and button.is_enabled():
                                button.click()
                                time.sleep(2)
                                logger.info("Successfully clicked add to cart button!")
                                
                                # Try to capture the amount/weight after adding to cart
                                amount_info = self._capture_cart_amount()
                                if amount_info:
                                    logger.info(f"Cart amount captured: {amount_info}")
                                    print(f"SUCCESS: Added to cart: {amount_info}")
                                
                                return True
                    except Exception as e:
                        logger.debug(f"Button {i+1} check failed: {str(e)}")
                        continue
            except Exception as e:
                logger.error(f"Error checking buttons: {str(e)}")
            
            # Strategy 4: Find all clickable elements
            logger.info("Strategy 4: Checking all clickable elements...")
            try:
                clickable_elements = self.driver.find_elements(By.XPATH, 
                    "//*[@onclick or @href or self::button or self::input[@type='button'] or self::input[@type='submit'] or self::a]")
                logger.info(f"Found {len(clickable_elements)} clickable elements")
                
                for i, elem in enumerate(clickable_elements):
                    try:
                        text = elem.text.strip()
                        value = elem.get_attribute("value") or ""
                        onclick = elem.get_attribute("onclick") or ""
                        title = elem.get_attribute("title") or ""
                        aria_label = elem.get_attribute("aria-label") or ""
                        
                        combined_text = (text + value + onclick + title + aria_label).lower()
                        if any(keyword in combined_text for keyword in 
                              ["корзину", "купить", "добавить", "заказать", "cart", "buy", "add"]):
                            logger.info(f"Found potential add to cart element {i+1}: {elem.tag_name} - '{text}'")
                            if elem.is_displayed() and elem.is_enabled():
                                elem.click()
                                time.sleep(2)
                                logger.info("Successfully clicked add to cart button!")
                                
                                # Try to capture the amount/weight after adding to cart
                                amount_info = self._capture_cart_amount()
                                if amount_info:
                                    logger.info(f"Cart amount captured: {amount_info}")
                                    print(f"SUCCESS: Added to cart: {amount_info}")
                                
                                return True
                    except Exception as e:
                        logger.debug(f"Clickable element {i+1} check failed: {str(e)}")
                        continue
            except Exception as e:
                logger.error(f"Error checking clickable elements: {str(e)}")
            
            # Strategy 5: Try JavaScript execution
            logger.info("Strategy 5: Trying JavaScript execution...")
            try:
                # Try to find and click using JavaScript
                js_code = """
                var buttons = document.querySelectorAll('button, input[type="button"], input[type="submit"], a');
                for (var i = 0; i < buttons.length; i++) {
                    var btn = buttons[i];
                    var text = (btn.textContent || btn.value || btn.title || btn.getAttribute('aria-label') || '').toLowerCase();
                    if (text.includes('корзину') || text.includes('купить') || text.includes('добавить') || 
                        text.includes('заказать') || text.includes('cart') || text.includes('buy') || text.includes('add')) {
                        if (btn.offsetParent !== null) { // Check if visible
                            btn.click();
                            return true;
                        }
                    }
                }
                return false;
                """
                
                result = self.driver.execute_script(js_code)
                if result:
                    time.sleep(2)
                    logger.info("Successfully clicked add to cart button using JavaScript!")
                    
                    # Try to capture the amount/weight after adding to cart
                    amount_info = self._capture_cart_amount()
                    if amount_info:
                        logger.info(f"Cart amount captured: {amount_info}")
                        print(f"✅ Added to cart: {amount_info}")
                    
                    return True
            except Exception as e:
                logger.error(f"JavaScript execution failed: {str(e)}")
            
            logger.error("Could not find or click the add to cart button using any strategy")
            return False
            
        except Exception as e:
            logger.error(f"Enhanced add to cart failed: {str(e)}")
            return False
    
    def _capture_cart_amount(self) -> str:
        """Capture the amount/weight of items added to cart"""
        try:
            # Wait a bit for the page to update after adding to cart
            time.sleep(2)
            
            # Common selectors for cart amount/quantity indicators
            amount_selectors = [
                # Cart icon with count
                ".cart-count",
                ".cart-quantity", 
                ".cart-amount",
                ".cart-items-count",
                "[data-testid*='cart-count']",
                "[data-testid*='cart-quantity']",
                ".header-cart-count",
                ".basket-count",
                ".shopping-cart-count",
                
                # Quantity indicators
                ".quantity",
                ".qty",
                ".amount",
                ".weight",
                ".weight-value",
                ".product-quantity",
                ".item-quantity",
                
                # Success messages
                ".success-message",
                ".added-to-cart",
                ".cart-success",
                ".notification",
                ".alert-success",
                
                # General text patterns
                "//*[contains(text(), 'кг')]",  # Russian for kg
                "//*[contains(text(), 'г')]",   # Russian for g
                "//*[contains(text(), 'kg')]",
                "//*[contains(text(), 'g')]",
                "//*[contains(text(), 'шт')]",  # Russian for pieces
                "//*[contains(text(), 'pcs')]",
                "//*[contains(text(), 'items')]",
                "//*[contains(text(), 'добавлено')]",  # Russian for "added"
                "//*[contains(text(), 'в корзину')]",  # Russian for "to cart"
            ]
            
            for selector in amount_selectors:
                try:
                    if selector.startswith("//"):
                        # XPath selector
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        # CSS selector
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for element in elements:
                        if element.is_displayed():
                            text = element.text.strip()
                            if text and any(keyword in text.lower() for keyword in 
                                          ['кг', 'г', 'kg', 'g', 'шт', 'pcs', 'items', 'добавлено', 'корзину', 'cart']):
                                logger.info(f"Found cart amount info: '{text}'")
                                return text
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue
            
            # Try to find any text that might contain quantity/weight info
            try:
                # Look for common patterns in the page text
                page_text = self.driver.find_element(By.TAG_NAME, "body").text
                
                # Search for weight/quantity patterns
                import re
                patterns = [
                    r'(\d+[\.,]?\d*\s*(кг|г|kg|g|шт|pcs|items))',
                    r'(добавлено\s*[^\n]*)',
                    r'(в корзину[^\n]*)',
                    r'(\d+[\.,]?\d*\s*добавлено)',
                    r'(\d+[\.,]?\d*\s*в корзину)',
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, page_text, re.IGNORECASE)
                    if matches:
                        # Return the first match
                        match_text = matches[0] if isinstance(matches[0], str) else ' '.join(matches[0])
                        logger.info(f"Found cart amount via regex: '{match_text}'")
                        return match_text
                        
            except Exception as e:
                logger.debug(f"Regex search failed: {str(e)}")
            
            # If nothing specific found, try to get any updated text that might indicate success
            try:
                # Look for elements that might have changed after adding to cart
                changed_elements = self.driver.find_elements(By.XPATH, 
                    "//*[contains(@class, 'cart') or contains(@class, 'basket') or contains(@class, 'quantity') or contains(@class, 'amount')]")
                
                for element in changed_elements:
                    if element.is_displayed():
                        text = element.text.strip()
                        if text and len(text) < 100:  # Reasonable length for amount info
                            logger.info(f"Found potential cart info: '{text}'")
                            return text
            except Exception as e:
                logger.debug(f"Changed elements search failed: {str(e)}")
            
            logger.debug("Could not capture specific cart amount information")
            return "Item added to cart (amount not detected)"
            
        except Exception as e:
            logger.error(f"Failed to capture cart amount: {str(e)}")
            return "Item added to cart (amount capture failed)"
    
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
        """Close the browser and cleanup tab tracking"""
        if self.driver:
            self.driver.quit()
            self.tabs.clear()
            self.current_tab = None
            self.rpa = None
            logger.info("Browser closed")
    
    # RPA Automation Methods
    def click_element_rpa(self, 
                         element: Union[WebElement, str, Dict[str, Any]], 
                         method: str = "selenium",
                         timeout: int = 10,
                         retry_count: int = 3) -> bool:
        """Click element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.click_element(element, method, timeout, retry_count)
    
    def type_text_rpa(self, 
                      element: Union[WebElement, str, Dict[str, Any]], 
                      text: str,
                      clear_first: bool = True,
                      method: str = "selenium") -> bool:
        """Type text using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.type_text(element, text, clear_first, method)
    
    def wait_for_element_rpa(self, 
                            selector: str, 
                            timeout: int = 10,
                            condition: str = "presence") -> Optional[WebElement]:
        """Wait for element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return None
        return self.rpa.wait_for_element(selector, timeout, condition)
    
    def scroll_to_element_rpa(self, element: Union[WebElement, str]) -> bool:
        """Scroll to element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.scroll_to_element(element)
    
    def hover_element_rpa(self, element: Union[WebElement, str]) -> bool:
        """Hover over element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.hover_element(element)
    
    def double_click_element_rpa(self, element: Union[WebElement, str]) -> bool:
        """Double click element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.double_click_element(element)
    
    def right_click_element_rpa(self, element: Union[WebElement, str]) -> bool:
        """Right click element using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.right_click_element(element)
    
    def drag_and_drop_rpa(self, source: Union[WebElement, str], target: Union[WebElement, str]) -> bool:
        """Drag and drop using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.drag_and_drop(source, target)
    
    def select_dropdown_option_rpa(self, 
                                  dropdown: Union[WebElement, str], 
                                  option_text: str = None,
                                  option_value: str = None,
                                  option_index: int = None) -> bool:
        """Select dropdown option using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.select_dropdown_option(dropdown, option_text, option_value, option_index)
    
    def execute_task_sequence_rpa(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute a sequence of tasks using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return {'successful': [], 'failed': [], 'total_tasks': 0}
        return self.rpa.execute_task_sequence(tasks)
    
    def save_screenshot_rpa(self, filename: str = None) -> str:
        """Save screenshot using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return None
        return self.rpa.save_screenshot(filename)
    
    def click_by_coordinates_rpa(self, x: int, y: int) -> bool:
        """Click at specific coordinates using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.click_element((x, y), method="coordinates")
    
    def click_by_visual_rpa(self, template_path: str, confidence: float = 0.8) -> bool:
        """Click element by visual template matching using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.click_element({
            'template_path': template_path,
            'confidence': confidence
        }, method="visual")
    
    def click_by_text_rpa(self, text: str, timeout: int = 10) -> bool:
        """Click element by text content using RPA automation"""
        if not self.rpa:
            logger.error("RPA automation not initialized")
            return False
        return self.rpa.click_element(text, method="text", timeout=timeout)

