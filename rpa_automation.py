"""
Advanced RPA (Robotic Process Automation) module for browser automation
Provides comprehensive clicking, interaction, and task automation capabilities
"""
import time
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from selenium.webdriver.remote.webelement import WebElement

# Optional imports for advanced RPA features
try:
    import cv2
    import numpy as np
    from PIL import Image
    import pyautogui
    import io
    ADVANCED_RPA_AVAILABLE = True
except ImportError as e:
    ADVANCED_RPA_AVAILABLE = False
    cv2 = None
    np = None
    Image = None
    pyautogui = None
    io = None

logger = logging.getLogger(__name__)

class RPAAutomation:
    """Advanced RPA automation class with comprehensive browser interaction capabilities"""
    
    def __init__(self, driver: webdriver.Chrome):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.actions = ActionChains(driver)
        self.screenshot_path = "screenshots"
        self.template_path = "templates"
        self.advanced_rpa_available = ADVANCED_RPA_AVAILABLE
        
        # Create directories if they don't exist
        import os
        os.makedirs(self.screenshot_path, exist_ok=True)
        os.makedirs(self.template_path, exist_ok=True)
        
        # Configure pyautogui if available
        if ADVANCED_RPA_AVAILABLE and pyautogui:
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.5
    
    def click_element(self, 
                     element: Union[WebElement, str, Dict[str, Any]], 
                     method: str = "selenium",
                     timeout: int = 10,
                     retry_count: int = 3) -> bool:
        """
        Click an element using various methods
        
        Args:
            element: WebElement, selector string, or element config dict
            method: 'selenium', 'javascript', 'coordinates', 'visual', 'text'
            timeout: Maximum time to wait for element
            retry_count: Number of retry attempts
        """
        for attempt in range(retry_count):
            try:
                if method == "selenium":
                    return self._click_selenium(element, timeout)
                elif method == "javascript":
                    return self._click_javascript(element, timeout)
                elif method == "coordinates":
                    return self._click_coordinates(element)
                elif method == "visual":
                    return self._click_visual(element)
                elif method == "text":
                    return self._click_by_text(element, timeout)
                else:
                    logger.error(f"Unknown click method: {method}")
                    return False
                    
            except Exception as e:
                logger.warning(f"Click attempt {attempt + 1} failed: {str(e)}")
                if attempt < retry_count - 1:
                    time.sleep(1)
                else:
                    logger.error(f"All click attempts failed for element: {element}")
                    return False
        
        return False
    
    def _click_selenium(self, element: Union[WebElement, str, Dict[str, Any]], timeout: int) -> bool:
        """Click element using Selenium WebDriver"""
        try:
            if isinstance(element, str):
                # Try multiple selector strategies
                element = self._find_element_smart(element, timeout)
            elif isinstance(element, dict):
                element = self._find_element_by_config(element, timeout)
            
            if not element:
                return False
            
            # Scroll element into view
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # Try different click methods
            try:
                element.click()
            except ElementClickInterceptedException:
                # Try JavaScript click if regular click fails
                self.driver.execute_script("arguments[0].click();", element)
            except Exception:
                # Try ActionChains click
                self.actions.move_to_element(element).click().perform()
            
            logger.info("Element clicked successfully using Selenium")
            return True
            
        except Exception as e:
            logger.error(f"Selenium click failed: {str(e)}")
            return False
    
    def _click_javascript(self, element: Union[WebElement, str, Dict[str, Any]], timeout: int) -> bool:
        """Click element using JavaScript"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element, timeout)
            elif isinstance(element, dict):
                element = self._find_element_by_config(element, timeout)
            
            if not element:
                return False
            
            # Scroll into view
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # JavaScript click
            self.driver.execute_script("arguments[0].click();", element)
            
            logger.info("Element clicked successfully using JavaScript")
            return True
            
        except Exception as e:
            logger.error(f"JavaScript click failed: {str(e)}")
            return False
    
    def _click_coordinates(self, coordinates: Union[Tuple[int, int], Dict[str, int]]) -> bool:
        """Click at specific screen coordinates using pyautogui"""
        if not ADVANCED_RPA_AVAILABLE:
            logger.error("Coordinate clicking requires pyautogui. Install with: pip install pyautogui")
            return False
            
        try:
            if isinstance(coordinates, dict):
                x, y = coordinates.get('x', 0), coordinates.get('y', 0)
            else:
                x, y = coordinates
            
            # Get browser window position
            window_pos = self.driver.get_window_position()
            window_size = self.driver.get_window_size()
            
            # Calculate absolute screen coordinates
            abs_x = window_pos['x'] + x
            abs_y = window_pos['y'] + y + 80  # Account for browser chrome
            
            # Click at coordinates
            pyautogui.click(abs_x, abs_y)
            
            logger.info(f"Clicked at coordinates ({abs_x}, {abs_y})")
            return True
            
        except Exception as e:
            logger.error(f"Coordinate click failed: {str(e)}")
            return False
    
    def _click_visual(self, template_config: Dict[str, Any]) -> bool:
        """Click element using visual template matching"""
        if not ADVANCED_RPA_AVAILABLE:
            logger.error("Visual clicking requires opencv-python and pyautogui. Install with: pip install opencv-python pyautogui")
            return False
            
        try:
            template_path = template_config.get('template_path')
            confidence = template_config.get('confidence', 0.8)
            region = template_config.get('region')
            
            # Take screenshot
            screenshot = self._take_screenshot()
            
            # Load template image
            template = cv2.imread(template_path, cv2.IMREAD_COLOR)
            if template is None:
                logger.error(f"Template image not found: {template_path}")
                return False
            
            # Find template in screenshot
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= confidence:
                # Calculate center of matched region
                h, w = template.shape[:2]
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                
                # Click at center
                pyautogui.click(center_x, center_y)
                
                logger.info(f"Visual click successful at ({center_x}, {center_y}) with confidence {max_val:.2f}")
                return True
            else:
                logger.warning(f"Template match confidence too low: {max_val:.2f} < {confidence}")
                return False
                
        except Exception as e:
            logger.error(f"Visual click failed: {str(e)}")
            return False
    
    def _click_by_text(self, text: str, timeout: int) -> bool:
        """Click element by visible text content"""
        try:
            # Try different text-based selectors
            text_selectors = [
                f"//*[contains(text(), '{text}')]",
                f"//*[normalize-space(text())='{text}']",
                f"//button[contains(text(), '{text}')]",
                f"//a[contains(text(), '{text}')]",
                f"//span[contains(text(), '{text}')]",
                f"//div[contains(text(), '{text}')]"
            ]
            
            for selector in text_selectors:
                try:
                    element = self.wait.until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    element.click()
                    logger.info(f"Clicked element with text: {text}")
                    return True
                except TimeoutException:
                    continue
            
            logger.warning(f"No clickable element found with text: {text}")
            return False
            
        except Exception as e:
            logger.error(f"Text-based click failed: {str(e)}")
            return False
    
    def _find_element_smart(self, selector: str, timeout: int) -> Optional[WebElement]:
        """Find element using multiple selector strategies"""
        strategies = [
            (By.CSS_SELECTOR, selector),
            (By.XPATH, selector),
            (By.ID, selector),
            (By.CLASS_NAME, selector),
            (By.TAG_NAME, selector),
            (By.NAME, selector),
            (By.LINK_TEXT, selector),
            (By.PARTIAL_LINK_TEXT, selector)
        ]
        
        for by, value in strategies:
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((by, value))
                )
                return element
            except TimeoutException:
                continue
        
        return None
    
    def _find_element_by_config(self, config: Dict[str, Any], timeout: int) -> Optional[WebElement]:
        """Find element using configuration object"""
        try:
            by = getattr(By, config.get('by', 'CSS_SELECTOR').upper())
            value = config['value']
            
            element = self.wait.until(
                EC.presence_of_element_located((by, value))
            )
            return element
            
        except Exception as e:
            logger.error(f"Failed to find element by config: {str(e)}")
            return None
    
    def _take_screenshot(self) -> Optional[Any]:
        """Take screenshot and return as OpenCV image"""
        if not ADVANCED_RPA_AVAILABLE:
            logger.error("Screenshot functionality requires opencv-python and Pillow. Install with: pip install opencv-python Pillow")
            return None
            
        try:
            # Take screenshot using Selenium
            screenshot = self.driver.get_screenshot_as_png()
            
            # Convert to OpenCV format
            image = Image.open(io.BytesIO(screenshot))
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            return image_cv
            
        except Exception as e:
            logger.error(f"Screenshot failed: {str(e)}")
            return None
    
    def type_text(self, 
                  element: Union[WebElement, str, Dict[str, Any]], 
                  text: str,
                  clear_first: bool = True,
                  method: str = "selenium") -> bool:
        """Type text into an element"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element)
            elif isinstance(element, dict):
                element = self._find_element_by_config(element)
            
            if not element:
                return False
            
            # Scroll into view
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # Click element first
            element.click()
            time.sleep(0.2)
            
            if clear_first:
                element.clear()
            
            if method == "selenium":
                element.send_keys(text)
            elif method == "javascript":
                self.driver.execute_script("arguments[0].value = arguments[1];", element, text)
            elif method == "pyautogui":
                if not ADVANCED_RPA_AVAILABLE:
                    logger.error("PyAutoGUI typing requires pyautogui. Install with: pip install pyautogui")
                    return False
                pyautogui.typewrite(text)
            
            logger.info(f"Typed text: {text}")
            return True
            
        except Exception as e:
            logger.error(f"Type text failed: {str(e)}")
            return False
    
    def wait_for_element(self, 
                        selector: str, 
                        timeout: int = 10,
                        condition: str = "presence") -> Optional[WebElement]:
        """Wait for element with various conditions"""
        try:
            by = By.CSS_SELECTOR if not selector.startswith('//') else By.XPATH
            
            if condition == "presence":
                element = self.wait.until(
                    EC.presence_of_element_located((by, selector))
                )
            elif condition == "clickable":
                element = self.wait.until(
                    EC.element_to_be_clickable((by, selector))
                )
            elif condition == "visible":
                element = self.wait.until(
                    EC.visibility_of_element_located((by, selector))
                )
            else:
                element = self.wait.until(
                    EC.presence_of_element_located((by, selector))
                )
            
            return element
            
        except TimeoutException:
            logger.warning(f"Element not found within {timeout}s: {selector}")
            return None
        except Exception as e:
            logger.error(f"Wait for element failed: {str(e)}")
            return None
    
    def scroll_to_element(self, element: Union[WebElement, str]) -> bool:
        """Scroll to make element visible"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element)
            
            if not element:
                return False
            
            # Scroll element into view
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
            time.sleep(1)
            
            return True
            
        except Exception as e:
            logger.error(f"Scroll to element failed: {str(e)}")
            return False
    
    def hover_element(self, element: Union[WebElement, str]) -> bool:
        """Hover over an element"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element)
            
            if not element:
                return False
            
            # Scroll into view first
            self.scroll_to_element(element)
            
            # Hover using ActionChains
            self.actions.move_to_element(element).perform()
            time.sleep(0.5)
            
            return True
            
        except Exception as e:
            logger.error(f"Hover element failed: {str(e)}")
            return False
    
    def double_click_element(self, element: Union[WebElement, str]) -> bool:
        """Double click an element"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element)
            
            if not element:
                return False
            
            # Scroll into view
            self.scroll_to_element(element)
            
            # Double click
            self.actions.double_click(element).perform()
            
            return True
            
        except Exception as e:
            logger.error(f"Double click failed: {str(e)}")
            return False
    
    def right_click_element(self, element: Union[WebElement, str]) -> bool:
        """Right click an element"""
        try:
            if isinstance(element, str):
                element = self._find_element_smart(element)
            
            if not element:
                return False
            
            # Scroll into view
            self.scroll_to_element(element)
            
            # Right click
            self.actions.context_click(element).perform()
            
            return True
            
        except Exception as e:
            logger.error(f"Right click failed: {str(e)}")
            return False
    
    def drag_and_drop(self, source: Union[WebElement, str], target: Union[WebElement, str]) -> bool:
        """Drag and drop from source to target"""
        try:
            if isinstance(source, str):
                source = self._find_element_smart(source)
            if isinstance(target, str):
                target = self._find_element_smart(target)
            
            if not source or not target:
                return False
            
            # Scroll both elements into view
            self.scroll_to_element(source)
            self.scroll_to_element(target)
            
            # Perform drag and drop
            self.actions.drag_and_drop(source, target).perform()
            
            return True
            
        except Exception as e:
            logger.error(f"Drag and drop failed: {str(e)}")
            return False
    
    def select_dropdown_option(self, 
                              dropdown: Union[WebElement, str], 
                              option_text: str = None,
                              option_value: str = None,
                              option_index: int = None) -> bool:
        """Select option from dropdown"""
        try:
            if isinstance(dropdown, str):
                dropdown = self._find_element_smart(dropdown)
            
            if not dropdown:
                return False
            
            # Scroll into view
            self.scroll_to_element(dropdown)
            
            # Click dropdown to open it
            dropdown.click()
            time.sleep(0.5)
            
            # Find and click option
            if option_text:
                option = dropdown.find_element(By.XPATH, f".//option[text()='{option_text}']")
            elif option_value:
                option = dropdown.find_element(By.XPATH, f".//option[@value='{option_value}']")
            elif option_index is not None:
                options = dropdown.find_elements(By.TAG_NAME, "option")
                option = options[option_index]
            else:
                logger.error("No option selection criteria provided")
                return False
            
            option.click()
            
            return True
            
        except Exception as e:
            logger.error(f"Select dropdown option failed: {str(e)}")
            return False
    
    def execute_task_sequence(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute a sequence of tasks"""
        results = {
            'successful': [],
            'failed': [],
            'total_tasks': len(tasks)
        }
        
        for i, task in enumerate(tasks):
            try:
                task_type = task.get('type')
                task_config = task.get('config', {})
                
                logger.info(f"Executing task {i+1}/{len(tasks)}: {task_type}")
                
                success = False
                if task_type == 'click':
                    success = self.click_element(**task_config)
                elif task_type == 'type':
                    success = self.type_text(**task_config)
                elif task_type == 'wait':
                    element = self.wait_for_element(**task_config)
                    success = element is not None
                elif task_type == 'scroll':
                    success = self.scroll_to_element(task_config.get('element'))
                elif task_type == 'hover':
                    success = self.hover_element(task_config.get('element'))
                elif task_type == 'double_click':
                    success = self.double_click_element(task_config.get('element'))
                elif task_type == 'right_click':
                    success = self.right_click_element(task_config.get('element'))
                elif task_type == 'drag_drop':
                    success = self.drag_and_drop(
                        task_config.get('source'),
                        task_config.get('target')
                    )
                elif task_type == 'select_dropdown':
                    success = self.select_dropdown_option(**task_config)
                else:
                    logger.error(f"Unknown task type: {task_type}")
                    success = False
                
                if success:
                    results['successful'].append({
                        'task_index': i,
                        'task_type': task_type,
                        'config': task_config
                    })
                else:
                    results['failed'].append({
                        'task_index': i,
                        'task_type': task_type,
                        'config': task_config,
                        'error': f"Task execution failed"
                    })
                
                # Add delay between tasks
                time.sleep(task.get('delay', 1))
                
            except Exception as e:
                logger.error(f"Task {i+1} failed with exception: {str(e)}")
                results['failed'].append({
                    'task_index': i,
                    'task_type': task.get('type', 'unknown'),
                    'config': task.get('config', {}),
                    'error': str(e)
                })
        
        return results
    
    def save_screenshot(self, filename: str = None) -> str:
        """Save screenshot to file"""
        try:
            if not filename:
                filename = f"screenshot_{int(time.time())}.png"
            
            filepath = f"{self.screenshot_path}/{filename}"
            self.driver.save_screenshot(filepath)
            
            logger.info(f"Screenshot saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Save screenshot failed: {str(e)}")
            return None
