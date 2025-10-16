"""
Excel reader module for processing product data
"""
import pandas as pd
import logging
from typing import List, Dict, Any
from config import PRODUCT_COLUMNS, EXCEL_SHEET_NAME

logger = logging.getLogger(__name__)

class ExcelReader:
    """Handles reading and processing Excel files with product data"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = None
        
    def read_excel(self) -> bool:
        """Read Excel file and load product data"""
        try:
            # Try to read the specified sheet, fallback to first sheet
            try:
                self.data = pd.read_excel(self.file_path, sheet_name=EXCEL_SHEET_NAME)
            except ValueError:
                self.data = pd.read_excel(self.file_path, sheet_name=0)
                logger.warning(f"Sheet '{EXCEL_SHEET_NAME}' not found, using first sheet")
            
            # Validate required columns
            required_columns = list(PRODUCT_COLUMNS.values())
            missing_columns = [col for col in required_columns if col not in self.data.columns]
            
            if missing_columns:
                logger.error(f"Missing required columns: {missing_columns}")
                return False
                
            logger.info(f"Successfully loaded {len(self.data)} products from Excel file")
            return True
            
        except Exception as e:
            logger.error(f"Error reading Excel file: {str(e)}")
            return False
    
    def get_products(self) -> List[Dict[str, Any]]:
        """Get list of products as dictionaries"""
        if self.data is None:
            logger.error("No data loaded. Call read_excel() first.")
            return []
        
        products = []
        for _, row in self.data.iterrows():
            product = {
                'name': str(row[PRODUCT_COLUMNS['name']]).strip(),
                'link': str(row[PRODUCT_COLUMNS['link']]).strip(),
                'amount': self._parse_amount(row[PRODUCT_COLUMNS['amount']]),
                'unit': str(row[PRODUCT_COLUMNS['unit']]).strip().lower(),
                'store': str(row[PRODUCT_COLUMNS['store']]).strip().lower()
            }
            
            # Validate product data
            if product['name'] and product['link'] and product['amount'] > 0:
                products.append(product)
            else:
                logger.warning(f"Skipping invalid product: {product}")
        
        return products
    
    def _parse_amount(self, amount) -> float:
        """Parse amount value, handling different formats"""
        try:
            if pd.isna(amount):
                return 0.0
            
            # Convert to string and clean
            amount_str = str(amount).strip()
            
            # Remove common non-numeric characters except decimal point
            import re
            amount_str = re.sub(r'[^\d.]', '', amount_str)
            
            return float(amount_str) if amount_str else 0.0
            
        except (ValueError, TypeError):
            logger.warning(f"Could not parse amount: {amount}")
            return 0.0
    
    def validate_products(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and filter products"""
        valid_products = []
        
        for product in products:
            # Check if product has valid data
            if not product['name'] or not product['link']:
                logger.warning(f"Skipping product with missing name or link: {product}")
                continue
                
            # Validate URL format
            if not (product['link'].startswith('http://') or product['link'].startswith('https://')):
                logger.warning(f"Invalid URL format for product: {product['name']}")
                continue
            
            # Validate amount
            if product['amount'] <= 0:
                logger.warning(f"Invalid amount for product: {product['name']}")
                continue
            
            valid_products.append(product)
        
        logger.info(f"Validated {len(valid_products)} out of {len(products)} products")
        return valid_products

