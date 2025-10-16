"""
File reader module for processing product data from Excel and CSV files
"""
import pandas as pd
import logging
import os
from typing import List, Dict, Any
from config import PRODUCT_COLUMNS, EXCEL_SHEET_NAME

logger = logging.getLogger(__name__)

class FileReader:
    """Handles reading and processing Excel and CSV files with product data"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = None
        self.file_type = self._detect_file_type()
    
    def _detect_file_type(self) -> str:
        """Detect file type based on extension"""
        _, ext = os.path.splitext(self.file_path.lower())
        if ext == '.csv':
            return 'csv'
        elif ext in ['.xlsx', '.xls']:
            return 'excel'
        else:
            # Default to CSV if extension is not recognized
            return 'csv'
        
    def read_file(self) -> bool:
        """Read file (Excel or CSV) and load product data"""
        try:
            if self.file_type == 'csv':
                return self._read_csv()
            else:
                return self._read_excel()
        except Exception as e:
            logger.error(f"Error reading file: {str(e)}")
            return False
    
    def _read_csv(self) -> bool:
        """Read CSV file and load product data"""
        try:
            self.data = pd.read_csv(self.file_path)
            
            # Validate required columns
            required_columns = list(PRODUCT_COLUMNS.values())
            missing_columns = [col for col in required_columns if col not in self.data.columns]
            
            if missing_columns:
                logger.error(f"Missing required columns: {missing_columns}")
                return False
                
            logger.info(f"Successfully loaded {len(self.data)} products from CSV file")
            return True
            
        except Exception as e:
            logger.error(f"Error reading CSV file: {str(e)}")
            return False
    
    def _read_excel(self) -> bool:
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
    
    def read_excel(self) -> bool:
        """Backward compatibility method - calls read_file()"""
        return self.read_file()
    
    def get_products(self) -> List[Dict[str, Any]]:
        """Get list of products as dictionaries"""
        if self.data is None:
            logger.error("No data loaded. Call read_file() first.")
            return []
        
        products = []
        for _, row in self.data.iterrows():
            product = {
                'name': str(row[PRODUCT_COLUMNS['name']]).strip(),
                'link': str(row[PRODUCT_COLUMNS['link']]).strip(),
                'amount': self._parse_amount(row[PRODUCT_COLUMNS['amount']])
            }
            
            # Extract store from URL if possible
            product['store'] = self._extract_store_from_url(product['link'])
            
            # Parse amount and unit from the combined field
            amount_str = str(row[PRODUCT_COLUMNS['amount']]).strip()
            product['unit'] = self._extract_unit_from_amount(amount_str)
            product['amount'] = self._parse_amount_from_string(amount_str)
            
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
    
    def _extract_store_from_url(self, url: str) -> str:
        """Extract store name from URL"""
        try:
            url_lower = url.lower()
            if 'amazon' in url_lower:
                return 'amazon'
            elif 'walmart' in url_lower:
                return 'walmart'
            elif 'target' in url_lower:
                return 'target'
            elif 'kroger' in url_lower:
                return 'kroger'
            elif 'safeway' in url_lower:
                return 'safeway'
            elif 'auchan' in url_lower:
                return 'auchan'
            else:
                # Try to extract domain name
                from urllib.parse import urlparse
                parsed = urlparse(url)
                domain = parsed.netloc.lower()
                # Remove www. prefix and common suffixes
                domain = domain.replace('www.', '').split('.')[0]
                return domain
        except Exception as e:
            logger.warning(f"Could not extract store from URL {url}: {str(e)}")
            return 'unknown'
    
    def _extract_unit_from_amount(self, amount_str: str) -> str:
        """Extract unit from amount string (e.g., '500g' -> 'grams')"""
        try:
            amount_str = amount_str.lower().strip()
            
            # Common unit patterns
            if any(unit in amount_str for unit in ['kg', 'kilogram', 'kilograms']):
                return 'kg'
            elif any(unit in amount_str for unit in ['g', 'gram', 'grams', 'gr']):
                return 'grams'
            elif any(unit in amount_str for unit in ['l', 'liter', 'liters', 'litre', 'litres']):
                return 'liters'
            elif any(unit in amount_str for unit in ['ml', 'milliliter', 'milliliters', 'millilitre', 'millilitres']):
                return 'ml'
            elif any(unit in amount_str for unit in ['pcs', 'pieces', 'items', 'units']):
                return 'pieces'
            else:
                # Default to pieces if no unit detected
                return 'pieces'
        except Exception as e:
            logger.warning(f"Could not extract unit from amount string {amount_str}: {str(e)}")
            return 'pieces'
    
    def _parse_amount_from_string(self, amount_str: str) -> float:
        """Parse numeric amount from string that may contain units"""
        try:
            if pd.isna(amount_str) or not amount_str:
                return 0.0
            
            amount_str = str(amount_str).strip()
            
            # Remove common non-numeric characters except decimal point
            import re
            # Extract number (including decimal point)
            match = re.search(r'(\d+\.?\d*)', amount_str)
            if match:
                return float(match.group(1))
            else:
                return 0.0
                
        except (ValueError, TypeError) as e:
            logger.warning(f"Could not parse amount from string {amount_str}: {str(e)}")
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

