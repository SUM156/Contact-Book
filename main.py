"""
main.py  —  Contact Book Manager
====================================================
Day 5 of 60 · Python Portfolio Project

HOW TO RUN:
    python main.py

WHAT IT DOES:
    1. Add, edit, delete contacts (name, phone, email, category, notes)
    2. Search and filter contacts
    3. Detect duplicate phone numbers
    4. Export contacts to a separate CSV file
    5. View statistics about your contact book
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.contact_manager import ContactManager
from src.cli import CLI


def main():
    """Application entry point."""
    try:
        manager = ContactManager()
        cli = CLI(manager)
        cli.run()
    except KeyboardInterrupt:
        print("\n\n  👋 Goodbye! Your contacts are saved.\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n  ❌ Something went wrong: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()