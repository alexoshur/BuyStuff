# BuyStuff - Browser Automation Project

A Python project for browser automation using Alembic and Playwright.

## Features

- Browser automation with Playwright
- Database migrations with Alembic
- Testing with pytest

## Setup

1. Install Poetry if you haven't already:
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. Install dependencies:
   ```bash
   poetry install
   ```

3. Install Playwright browsers:
   ```bash
   poetry run playwright install
   ```

## Usage

```bash
# Run the application
poetry run python main.py

# Run tests
poetry run pytest

# Run database migrations
poetry run alembic upgrade head
```

## Project Structure

```
buy-stuff/
├── alembic/              # Database migrations
├── src/                  # Source code
├── tests/                # Test files
├── pyproject.toml        # Poetry configuration
└── README.md            # This file
```
