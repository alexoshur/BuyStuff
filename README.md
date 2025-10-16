# BuyStuff - Browser Automation Project

A Python project for browser automation using both Playwright and Selenium, with database management using Alembic.

## Features

- 🎭 Browser automation with Playwright
- 🔧 Browser automation with Selenium
- 🗄️ Database migrations with Alembic
- 🧪 Testing with pytest and pytest-asyncio
- 📦 Dependency management with Poetry
- 🏗️ SQLite database with SQLAlchemy ORM
- 🚀 Dual browser automation support

## Quick Start

### Prerequisites

- Python 3.10 or higher
- Poetry (for dependency management)

### Installation

1. **Install Poetry** (if not already installed):
   ```bash
   # Windows (PowerShell)
   (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

   # macOS/Linux
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Clone and setup the project**:
   ```bash
   git clone <your-repo-url>
   cd BuyStuff
   poetry install
   poetry run python setup.py
   ```

### Manual Setup

If you prefer to set up manually:

```bash
# Install dependencies
poetry install

# Install Playwright browsers
poetry run playwright install

# Run database migrations
poetry run alembic upgrade head

# Run tests
poetry run pytest
```

## Usage

```bash
# Run the main application
poetry run python main.py

# Run tests
poetry run pytest

# Create new database migration
poetry run alembic revision --autogenerate -m "Description of changes"

# Apply migrations
poetry run alembic upgrade head

# Run setup script (installs browsers, runs migrations, tests)
poetry run python setup.py
```

## Project Structure

```
BuyStuff/
├── alembic/                    # Database migrations
│   ├── versions/              # Migration files
│   ├── env.py                 # Alembic environment
│   └── script.py.mako         # Migration template
├── src/                       # Source code
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database models and setup
│   └── selenium_browser.py    # Selenium browser automation
├── tests/                     # Test files
│   ├── __init__.py
│   ├── test_main.py           # Main application tests
│   └── test_selenium.py       # Selenium tests
├── alembic.ini                # Alembic configuration
├── main.py                    # Main application entry point
├── setup.py                   # Setup script
├── pyproject.toml             # Poetry configuration
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## Browser Automation

This project supports both Playwright and Selenium for browser automation, giving you flexibility in choosing the right tool for your needs.

### Playwright

Playwright is a modern browser automation library that supports multiple browsers (Chromium, Firefox, WebKit) and provides excellent performance and reliability.

**Key Features:**
- Multi-browser support
- Auto-waiting for elements
- Network interception
- Mobile device emulation
- Screenshot and video recording

**Usage Example:**
```python
from playwright.async_api import async_playwright

async with async_playwright() as p:
    browser = await p.chromium.launch(headless=False)
    page = await browser.new_page()
    await page.goto("https://example.com")
    title = await page.title()
    await browser.close()
```

### Selenium

Selenium is the industry standard for web browser automation with extensive community support and documentation.

**Key Features:**
- Wide browser support
- Mature ecosystem
- Extensive documentation
- Grid support for distributed testing
- Mobile testing capabilities

**Usage Example:**
```python
from src.selenium_browser import create_selenium_browser
from selenium.webdriver.common.by import By

with create_selenium_browser() as browser:
    browser.navigate_to("https://example.com")
    title = browser.get_title()
    element = browser.find_element(By.ID, "my-element")
    browser.click_element(By.CLASS_NAME, "button")
```

### Choosing Between Playwright and Selenium

**Use Playwright when:**
- You need modern browser automation features
- Performance is critical
- You want built-in auto-waiting
- You need mobile device emulation
- You're working with modern web applications

**Use Selenium when:**
- You need maximum browser compatibility
- You're working with legacy applications
- You need extensive community resources
- You're integrating with existing Selenium-based tools
- You need Selenium Grid for distributed testing

## Database

The project uses SQLite with SQLAlchemy ORM. The database file (`buystuff.db`) will be created automatically when you run migrations.

### Models

- **Product**: Stores product information with fields for name, description, price, URL, and timestamps

### Migrations

```bash
# Create a new migration
poetry run alembic revision --autogenerate -m "Add new field"

# Apply migrations
poetry run alembic upgrade head

# Check migration status
poetry run alembic current
```

## Development

### Adding Dependencies

```bash
# Add a new dependency
poetry add package-name

# Add a development dependency
poetry add --group dev package-name
```

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run tests with verbose output
poetry run pytest -v

# Run specific test file
poetry run pytest tests/test_main.py
```

## Configuration

Configuration is managed through environment variables and the `src/config.py` file:

- `DATABASE_URL`: Database connection string (default: `sqlite:///./buystuff.db`)
- `BROWSER_HEADLESS`: Run browser in headless mode (default: `false`)
- `BROWSER_TIMEOUT`: Browser timeout in milliseconds (default: `30000`)
- `DEBUG`: Enable debug mode (default: `false`)
- `LOG_LEVEL`: Logging level (default: `INFO`)

## GitHub Setup

To push this project to GitHub:

1. **Create a new repository on GitHub**:
   - Go to https://github.com/new
   - Repository name: `BuyStuff` (or your preferred name)
   - Description: "Browser automation project using Playwright and Alembic"
   - Make it public or private as desired
   - **Don't** initialize with README, .gitignore, or license (we already have these)

2. **Add the remote and push**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/BuyStuff.git
   git branch -M main
   git push -u origin main
   ```

3. **Verify the push**:
   - Check your GitHub repository to ensure all files are uploaded
   - The repository should show the commit history and all project files

## License

This project is open source and available under the [MIT License](LICENSE).
