"""
Product management module for handling product search and cart operations
"""
import logging
import time
from typing import List, Dict, Any, Optional
from browser_automation import BrowserAutomation
from config import SUPPORTED_STORES

logger = logging.getLogger(__name__)

class ProductManager:
    """Manages product search, quantity estimation, and cart operations"""
    
    def __init__(self):
        self.browser = BrowserAutomation()
        self.cart_items = []
        
    def process_products(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Process a list of products and add them to cart"""
        results = {
            'successful': [],
            'failed': [],
            'total_processed': len(products),
            'cart_count': 0
        }
        
        # Connect to existing Chrome instance
        if not self.browser.connect_to_existing_chrome():
            logger.error("Failed to connect to existing Chrome instance. Please ensure Chrome is running with debug port enabled.")
            return results
        
        try:
            for product in products:
                logger.info(f"Processing product: {product['name']}")
                
                # Navigate to product page or store
                if not self._navigate_to_product(product):
                    results['failed'].append({
                        'product': product,
                        'error': 'Failed to navigate to product page'
                    })
                    continue
                
                # Search for product if needed
                if not self._search_for_product(product):
                    results['failed'].append({
                        'product': product,
                        'error': 'Failed to find product in search results'
                    })
                    continue
                
                # Estimate quantity needed
                estimated_quantity = self._estimate_quantity(product)
                logger.info(f"Estimated quantity for {product['name']}: {estimated_quantity}")
                
                # Add to cart
                if self._add_product_to_cart(product, estimated_quantity):
                    results['successful'].append({
                        'product': product,
                        'quantity': estimated_quantity
                    })
                    self.cart_items.append({
                        'product': product,
                        'quantity': estimated_quantity
                    })
                else:
                    results['failed'].append({
                        'product': product,
                        'error': 'Failed to add product to cart'
                    })
                
                # Small delay between products
                time.sleep(2)
            
            # Get final cart count
            results['cart_count'] = self.browser.get_cart_count()
            
        except Exception as e:
            logger.error(f"Error processing products: {str(e)}")
            results['error'] = str(e)
        
        finally:
            self.browser.close_browser()
        
        return results
    
    def _navigate_to_product(self, product: Dict[str, Any]) -> bool:
        """Navigate to product page in a new tab"""
        try:
            # If product has a direct link, open it in a new tab
            if product['link'] and product['link'].startswith('http'):
                return self.browser.open_url_in_new_tab(product['link'], product['name'])
            
            # Otherwise, navigate to store homepage based on store name
            store_url = self._get_store_url(product['store'])
            if store_url:
                return self.browser.open_url_in_new_tab(store_url, product['name'])
            
            logger.warning(f"No valid URL for product: {product['name']}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to navigate to product: {str(e)}")
            return False
    
    def _get_store_url(self, store_name: str) -> Optional[str]:
        """Get store URL based on store name"""
        store_urls = {
            'amazon': 'https://www.amazon.com',
            'walmart': 'https://www.walmart.com',
            'target': 'https://www.target.com',
            'kroger': 'https://www.kroger.com',
            'safeway': 'https://www.safeway.com'
        }
        
        return store_urls.get(store_name.lower())
    
    def _search_for_product(self, product: Dict[str, Any]) -> bool:
        """Search for product on the current page"""
        try:
            # If we're on a product page, we might not need to search
            if self._is_product_page():
                return True
            
            # Search for the product
            return self.browser.find_product(product['name'])
            
        except Exception as e:
            logger.error(f"Failed to search for product: {str(e)}")
            return False
    
    def _is_product_page(self) -> bool:
        """Check if current page is a product page"""
        try:
            # Look for common product page indicators
            product_indicators = [
                "[data-testid*='product']",
                ".product-title",
                ".product-name",
                "[class*='product-title']",
                "h1[class*='product']"
            ]
            
            for indicator in product_indicators:
                try:
                    if self.browser.driver.find_element("css selector", indicator):
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.warning(f"Error checking if product page: {str(e)}")
            return False
    
    def _estimate_quantity(self, product: Dict[str, Any]) -> int:
        """Estimate quantity needed based on product specifications"""
        try:
            amount = product['amount']
            unit = product['unit'].lower()
            
            # If unit is 'items' or 'pieces', return the amount directly
            if unit in ['items', 'pieces', 'units', 'pcs']:
                return max(1, int(amount))
            
            # For weight-based products, we need to estimate based on typical package sizes
            # This is a simplified estimation - in practice, you'd need more sophisticated logic
            if unit in ['grams', 'g', 'kg', 'kilograms']:
                # Convert to grams if needed
                if unit in ['kg', 'kilograms']:
                    amount_grams = amount * 1000
                else:
                    amount_grams = amount
                
                # Estimate based on typical package sizes
                # This is a rough estimation - adjust based on your needs
                if amount_grams <= 100:
                    return 1
                elif amount_grams <= 500:
                    return 2
                elif amount_grams <= 1000:
                    return 3
                else:
                    return max(1, int(amount_grams / 500))  # Assume 500g packages
            
            # For volume-based products
            elif unit in ['ml', 'milliliters', 'l', 'liters']:
                if unit in ['l', 'liters']:
                    amount_ml = amount * 1000
                else:
                    amount_ml = amount
                
                # Estimate based on typical bottle sizes
                if amount_ml <= 250:
                    return 1
                elif amount_ml <= 500:
                    return 2
                elif amount_ml <= 1000:
                    return 3
                else:
                    return max(1, int(amount_ml / 500))  # Assume 500ml bottles
            
            # Default fallback - treat as pieces if no specific unit
            return max(1, int(amount))
            
        except Exception as e:
            logger.warning(f"Error estimating quantity for {product['name']}: {str(e)}")
            return 1
    
    def _add_product_to_cart(self, product: Dict[str, Any], quantity: int) -> bool:
        """Add product to cart with estimated quantity using enhanced RPA methods"""
        try:
            # First try RPA text-based clicking for better reliability
            if self.browser.rpa:
                logger.info(f"Trying RPA text-based clicking for product: {product['name']}")
                
                # Try Russian add to cart texts first
                rpa_texts = [
                    "Добавить в корзину",  # Russian "Add to cart"
                    "В корзину",           # Russian short
                    "Купить",              # Russian "Buy"
                    "Заказать",            # Russian "Order"
                    "Добавить",            # Russian "Add"
                    "Add to Cart",         # English
                    "Add to Bag",          # English variant
                    "Add to Basket"        # English variant
                ]
                
                for text in rpa_texts:
                    logger.info(f"Trying to click text: '{text}'")
                    success = self.browser.rpa.click_element(text, method="text", timeout=5)
                    if success:
                        logger.info(f"Successfully clicked '{text}' using RPA")
                        time.sleep(2)
                        return True
                    else:
                        logger.warning(f"Failed to click '{text}' using RPA")
            
            # Fallback to traditional method
            logger.info("RPA text clicking failed, trying traditional method...")
            
            # If we're on a product page, add directly
            if self._is_product_page():
                # Find the product container (usually the main product area)
                product_container = self.browser.driver.find_element("css selector", "body")
                return self.browser.add_to_cart(product_container, quantity)
            
            # If we're on search results, find the product first
            product_match = self.browser.find_product_in_results(product['name'])
            if product_match:
                return self.browser.add_to_cart(product_match['element'], quantity)
            
            logger.warning(f"Could not find product to add to cart: {product['name']}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to add product to cart: {str(e)}")
            return False
    
    def get_cart_summary(self) -> Dict[str, Any]:
        """Get summary of items in cart"""
        return {
            'total_items': len(self.cart_items),
            'items': self.cart_items,
            'total_estimated_cost': self._calculate_estimated_cost()
        }
    
    def get_tab_summary(self) -> Dict[str, Any]:
        """Get summary of all open tabs"""
        tabs = self.browser.get_all_tabs()
        return {
            'total_tabs': len(tabs),
            'tabs': tabs,
            'current_tab': self.browser.current_tab
        }
    
    def _calculate_estimated_cost(self) -> float:
        """Calculate estimated total cost (placeholder - would need price extraction)"""
        # This is a placeholder - in a real implementation, you'd extract prices
        # from the product pages and calculate the total
        return 0.0

