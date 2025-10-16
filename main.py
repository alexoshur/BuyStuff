"""
Main application entry point for BuyStuff
"""
import logging
import sys
import argparse
from pathlib import Path
from excel_reader import ExcelReader
from product_manager import ProductManager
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
        self.excel_reader = None
        self.product_manager = ProductManager()
    
    def run(self, excel_file_path: str) -> bool:
        """Run the main application"""
        try:
            logger.info("Starting BuyStuff application")
            
            # Step 1: Read Excel file
            logger.info(f"Reading Excel file: {excel_file_path}")
            self.excel_reader = ExcelReader(excel_file_path)
            
            if not self.excel_reader.read_excel():
                logger.error("Failed to read Excel file")
                return False
            
            # Step 2: Get and validate products
            products = self.excel_reader.get_products()
            if not products:
                logger.error("No products found in Excel file")
                return False
            
            logger.info(f"Found {len(products)} products in Excel file")
            
            # Step 3: Validate products
            valid_products = self.excel_reader.validate_products(products)
            if not valid_products:
                logger.error("No valid products found")
                return False
            
            logger.info(f"Validated {len(valid_products)} products")
            
            # Step 4: Process products and add to cart
            logger.info("Starting product processing and cart collection")
            results = self.product_manager.process_products(valid_products)
            
            # Step 5: Display results
            self._display_results(results)
            
            return results['successful'] > 0
            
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
            print("\n✅ SUCCESSFULLY ADDED TO CART:")
            for item in results['successful']:
                product = item['product']
                quantity = item['quantity']
                print(f"  • {product['name']} (Qty: {quantity})")
        
        if results['failed']:
            print("\n❌ FAILED TO PROCESS:")
            for item in results['failed']:
                product = item['product']
                error = item['error']
                print(f"  • {product['name']}: {error}")
        
        if 'error' in results:
            print(f"\n⚠️  Application Error: {results['error']}")
        
        print("="*50)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='BuyStuff - Automated Cart Collection for Food Online Stores')
    parser.add_argument('excel_file', help='Path to Excel file containing product data')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Set verbose logging if requested
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Check if Excel file exists
    excel_path = Path(args.excel_file)
    if not excel_path.exists():
        print(f"Error: Excel file not found: {excel_path}")
        sys.exit(1)
    
    # Run application
    app = BuyStuffApp()
    success = app.run(str(excel_path))
    
    if success:
        print("\n🎉 BuyStuff completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 BuyStuff completed with errors.")
        sys.exit(1)

if __name__ == "__main__":
    main()

