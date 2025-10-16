"""
Main application entry point for BuyStuff with RPA automation capabilities
"""
import logging
import sys
import argparse
from pathlib import Path
from excel_reader import FileReader
from product_manager import ProductManager
from task_automation import TaskAutomation, WorkflowTemplates
from config import LOG_LEVEL, LOG_FILE

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class BuyStuffApp:
    """Main application class for BuyStuff"""
    
    def __init__(self):
        self.file_reader = None
        self.product_manager = ProductManager()
        self.task_automation = None
    
    def run(self, file_path: str) -> bool:
        """Run the main application"""
        try:
            logger.info("Starting BuyStuff application")
            
            # Step 1: Read file (Excel or CSV)
            file_type = "CSV" if file_path.lower().endswith('.csv') else "Excel"
            logger.info(f"Reading {file_type} file: {file_path}")
            self.file_reader = FileReader(file_path)
            
            if not self.file_reader.read_file():
                logger.error(f"Failed to read {file_type} file")
                return False
            
            # Step 2: Get and validate products
            products = self.file_reader.get_products()
            if not products:
                logger.error(f"No products found in {file_type} file")
                return False
            
            logger.info(f"Found {len(products)} products in {file_type} file")
            
            # Step 3: Validate products
            valid_products = self.file_reader.validate_products(products)
            if not valid_products:
                logger.error("No valid products found")
                return False
            
            logger.info(f"Validated {len(valid_products)} products")
            
            # Step 4: Initialize task automation
            self.task_automation = TaskAutomation(self.product_manager.browser)
            
            # Step 5: Process products and add to cart
            logger.info("Starting product processing and cart collection")
            results = self.product_manager.process_products(valid_products)
            
            # Step 6: Display results
            self._display_results(results)
            
            # Step 7: Display tab information
            self._display_tab_info()
            
            # Step 8: Display RPA capabilities info
            self._display_rpa_info()
            
            return len(results['successful']) > 0
            
        except Exception as e:
            logger.error(f"Application error: {str(e)}")
            return False
    
    def _display_results(self, results: dict):
        """Display processing results"""
        print("\n" + "="*50)
        print("BUYSTUFF PROCESSING RESULTS")
        print("="*50)
        
        print(f"Total products processed: {results['total_processed']}")
        print(f"Successfully added to cart: {len(results['successful'])}")
        print(f"Failed to process: {len(results['failed'])}")
        print(f"Final cart count: {results['cart_count']}")
        
        if results['successful']:
            print("\nSUCCESSFULLY ADDED TO CART:")
            for item in results['successful']:
                product = item['product']
                quantity = item['quantity']
                print(f"  - {product['name']} (Qty: {quantity})")
        
        if results['failed']:
            print("\nFAILED TO PROCESS:")
            for item in results['failed']:
                product = item['product']
                error = item['error']
                print(f"  - {product['name']}: {error}")
        
        if 'error' in results:
            print(f"\nApplication Error: {results['error']}")
        
        print("="*50)
    
    def _display_tab_info(self):
        """Display information about open tabs"""
        try:
            tab_summary = self.product_manager.get_tab_summary()
            
            print("\n" + "="*50)
            print("BROWSER TABS INFORMATION")
            print("="*50)
            print(f"Total tabs open: {tab_summary['total_tabs']}")
            
            if tab_summary['tabs']:
                print("\nOpen tabs:")
                for i, (tab_handle, tab_info) in enumerate(tab_summary['tabs'].items(), 1):
                    product_name = tab_info.get('product', 'Unknown')
                    url = tab_info.get('url', 'Unknown')
                    title = tab_info.get('title', 'Unknown')
                    
                    print(f"  {i}. {product_name}")
                    print(f"     URL: {url}")
                    print(f"     Title: {title}")
                    if tab_handle == tab_summary['current_tab']:
                        print(f"     Status: CURRENT TAB")
                    print()
            
            print("="*50)
            
        except Exception as e:
            logger.warning(f"Failed to display tab information: {str(e)}")
    
    def _display_rpa_info(self):
        """Display information about RPA capabilities"""
        try:
            print("\n" + "="*50)
            print("RPA AUTOMATION CAPABILITIES")
            print("="*50)
            print("Available RPA Methods:")
            print("  - Click elements (selenium, javascript, coordinates, visual, text)")
            print("  - Type text with multiple methods")
            print("  - Wait for elements with various conditions")
            print("  - Scroll, hover, double-click, right-click")
            print("  - Drag and drop operations")
            print("  - Dropdown selection")
            print("  - Screenshot capture")
            print("  - Data extraction")
            print("  - Conditional task execution")
            print("  - Loop-based task execution")
            print("  - Custom workflow execution")
            
            print("\nPredefined Workflows:")
            print("  - Product Search Workflow")
            print("  - Add to Cart Workflow")
            print("  - Login Workflow")
            
            print("\nExample Usage:")
            print("  browser.click_element_rpa('button#submit', method='selenium')")
            print("  browser.type_text_rpa('input[name=\"search\"]', 'product name')")
            print("  browser.click_by_text_rpa('Add to Cart')")
            print("  browser.click_by_coordinates_rpa(100, 200)")
            print("  browser.click_by_visual_rpa('templates/button.png', 0.8)")
            
            print("="*50)
            
        except Exception as e:
            logger.warning(f"Failed to display RPA information: {str(e)}")
    
    def run_workflow(self, workflow: dict) -> dict:
        """Run a custom workflow using task automation"""
        if not self.task_automation:
            logger.error("Task automation not initialized")
            return {'success': False, 'error': 'Task automation not initialized'}
        
        return self.task_automation.execute_workflow(workflow)
    
    def run_predefined_workflow(self, workflow_name: str, **kwargs) -> dict:
        """Run a predefined workflow"""
        if workflow_name == 'product_search':
            workflow = WorkflowTemplates.product_search_workflow(
                kwargs.get('product_name', ''),
                kwargs.get('store_url', '')
            )
        elif workflow_name == 'add_to_cart':
            workflow = WorkflowTemplates.add_to_cart_workflow(
                kwargs.get('product_selector', ''),
                kwargs.get('quantity', 1)
            )
        elif workflow_name == 'login':
            workflow = WorkflowTemplates.login_workflow(
                kwargs.get('username', ''),
                kwargs.get('password', ''),
                kwargs.get('login_url', '')
            )
        else:
            return {'success': False, 'error': f'Unknown workflow: {workflow_name}'}
        
        return self.run_workflow(workflow)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='BuyStuff - Automated Cart Collection for Food Online Stores (Connects to existing Chrome browser and creates new tabs)')
    parser.add_argument('file', help='Path to Excel (.xlsx) or CSV (.csv) file containing product data')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Set verbose logging if requested
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Check if file exists
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    
    # Check if file has supported extension
    if not file_path.suffix.lower() in ['.xlsx', '.xls', '.csv']:
        print(f"Error: Unsupported file format. Please use .xlsx, .xls, or .csv files.")
        sys.exit(1)
    
    # Run application
    app = BuyStuffApp()
    success = app.run(str(file_path))
    
    if success:
        print("\nBuyStuff completed successfully!")
        sys.exit(0)
    else:
        print("\nBuyStuff completed with errors.")
        sys.exit(1)

if __name__ == "__main__":
    main()

