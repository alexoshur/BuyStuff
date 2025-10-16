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
    'name': 'Name of product',
    'link': 'Link to product in a store', 
    'amount': 'Required amount/weight'
}

# Supported stores
SUPPORTED_STORES = {
    'auchan': 'Auchan',

}

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'buystuff.log'

