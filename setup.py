#!/usr/bin/env python3
"""
Setup script for BuyStuff project.
"""

import subprocess
import sys
import os


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return result
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None


def main():
    """Main setup function."""
    print("Setting up BuyStuff project...")
    
    # Install Playwright browsers
    print("\n1. Installing Playwright browsers...")
    run_command("poetry run playwright install", "Installing Playwright browsers")
    
    # Run database migrations
    print("\n2. Running database migrations...")
    run_command("poetry run alembic upgrade head", "Running database migrations")
    
    # Run tests
    print("\n3. Running tests...")
    run_command("poetry run pytest", "Running tests")
    
    print("\n✓ Setup completed!")
    print("\nTo run the application:")
    print("  poetry run python main.py")
    print("\nTo run tests:")
    print("  poetry run pytest")
    print("\nTo create new database migrations:")
    print("  poetry run alembic revision --autogenerate -m 'Description of changes'")


if __name__ == "__main__":
    main()
