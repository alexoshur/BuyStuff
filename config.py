"""
Configuration settings for BuyStuff application
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Browser settings
CHROME_OPTIONS = [
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-blink-features=AutomationControlled',
    '--disable-extensions',
    '--disable-plugins',
    '--disable-images',  # Faster loading
    '--disable-javascript',  # Only if needed for basic operations
]

# Timeout settings (in seconds)
DEFAULT_TIMEOUT = 10
SEARCH_TIMEOUT = 15
CART_TIMEOUT = 20

# Excel settings
EXCEL_SHEET_NAME = 'Products'  # Default sheet name
PRODUCT_COLUMNS = {
    'name': 'Product Name',
    'link': 'Product Link', 
    'amount': 'Amount',
    'unit': 'Unit',  # grams, items, etc.
    'store': 'Store'  # Store name for identification
}

# Supported stores
SUPPORTED_STORES = {
    'amazon': 'Amazon',
    'walmart': 'Walmart',
    'target': 'Target',
    'kroger': 'Kroger',
    'safeway': 'Safeway'
}

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'buystuff.log'

