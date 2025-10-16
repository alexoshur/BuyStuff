# BuyStuff - Automated Cart Collection for Food Online Stores

BuyStuff is an automated application that reads product data from Excel spreadsheets and automatically adds items to your online shopping cart using existing Chrome browser instances. **Important: This application requires an existing Chrome browser with debug port enabled - it will not create new browser instances.**

## Features

- 📊 **Excel Integration**: Reads product data from Excel files with product names, links, amounts, and units
- 🤖 **Browser Automation**: Uses Chrome browser with Selenium for automated shopping
- 🛒 **Smart Cart Management**: Automatically estimates quantities and adds products to cart
- 🏪 **Multi-Store Support**: Works with Amazon, Walmart, Target, Kroger, Safeway, and more
- 📝 **Comprehensive Logging**: Detailed logs for monitoring and debugging
- ⚡ **Error Handling**: Robust error handling with detailed failure reporting

## Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd BuyStuff
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start Chrome with debug port enabled**
   - **Windows**: Run Chrome with `--remote-debugging-port=9222` flag
   - **Command**: `chrome.exe --remote-debugging-port=9222 --user-data-dir=C:\temp\chrome_debug`
   - **Alternative**: Use the provided batch file `start_chrome_debug.bat` (if available)

## Usage

### Basic Usage

```bash
python main.py sample_products.xlsx
```

### Verbose Logging

```bash
python main.py sample_products.xlsx --verbose
```

### Excel File Format

Your Excel file should contain the following columns:

| Column Name | Description | Example |
|-------------|-------------|---------|
| Product Name | Name of the product | "Organic Bananas" |
| Product Link | URL to product page or store search | "https://www.amazon.com/s?k=organic+bananas" |
| Amount | Quantity needed | 500 |
| Unit | Unit of measurement | "grams", "items", "liters", "kg" |
| Store | Store name | "amazon", "walmart", "target" |

### Supported Units

- **Weight**: grams, g, kg, kilograms
- **Volume**: ml, milliliters, l, liters  
- **Count**: items, pieces, units, pcs

### Supported Stores

- Amazon
- Walmart
- Target
- Kroger
- Safeway

## How It Works

1. **Excel Reading**: The application reads your Excel file and extracts product information
2. **Chrome Connection**: The app connects to an existing Chrome browser instance with debug port enabled
3. **New Tab Creation**: For each product, the app opens a new tab in the existing Chrome browser
4. **Product Navigation**: The app navigates to the specified URL or store in the new tab
5. **Product Search**: If needed, the app searches for the product on the store website
6. **Quantity Estimation**: The app estimates how many items to buy based on the amount and unit specified
7. **Cart Addition**: Products are automatically added to the shopping cart
8. **Results Reporting**: Detailed results are displayed showing successful and failed operations

## Configuration

You can modify `config.py` to adjust:

- Browser settings and timeouts
- Excel column mappings
- Supported stores
- Logging levels

## Sample Excel File

A sample Excel file (`sample_products.xlsx`) is included with example products to get you started.

## Troubleshooting

### Common Issues

1. **Chrome Connection Issues**: 
   - Ensure Chrome is running with debug port enabled: `chrome.exe --remote-debugging-port=9222`
   - Check that no other application is using port 9222
   - Restart Chrome with debug port if connection fails
2. **Chrome Driver Issues**: The app automatically downloads the correct Chrome driver version
3. **Product Not Found**: Check that product names are accurate and stores are supported
4. **Excel Format Issues**: Ensure your Excel file has the correct column names
5. **Network Issues**: Check your internet connection and store website availability

### Logs

Check the `buystuff.log` file for detailed execution logs and error messages.

## Requirements

- Python 3.7+
- Chrome browser
- Windows, macOS, or Linux

## Dependencies

- selenium: Browser automation
- pandas: Excel file processing
- openpyxl: Excel file reading
- webdriver-manager: Chrome driver management
- python-dotenv: Environment configuration
- beautifulsoup4: HTML parsing
- requests: HTTP requests

## License

This project is for educational and personal use. Please respect the terms of service of the online stores you're automating.

## Contributing

Feel free to submit issues and enhancement requests!

## Disclaimer

This tool is for educational purposes. Please use responsibly and in accordance with the terms of service of the websites you're automating. The authors are not responsible for any misuse of this software.

