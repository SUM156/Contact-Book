"""
csv_storage.py  —  Handles reading and writing contacts to a CSV file.

This is the DATA LAYER. All disk I/O lives here — nowhere else
in the app touches files directly.
"""

import csv
import os
from typing import List
from src.contact import Contact

CSV_HEADERS = ["id", "name", "phone", "email", "category", "notes"]

DEFAULT_CSV_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "contacts.csv"
)


class CSVStorage:
    """
    Manages persistent storage of contacts in a CSV file.

    Usage:
        storage  = CSVStorage()
        contacts = storage.load()
        storage.save(contacts)
    """

    def __init__(self, filepath: str = DEFAULT_CSV_FILE):
        """
        Args:
            filepath: Path to the CSV file used for storage.
                      Created automatically (with headers) if missing.
        """
        self.filepath = filepath
        self._ensure_file_exists()

    def load(self) -> List[Contact]:
        """
        Load all contacts from the CSV file.

        Returns:
            List of Contact objects. Empty list if file is empty,
            missing, or contains only headers.
        """
        contacts = []
        try:
            with open(self.filepath, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        contacts.append(Contact.from_dict(row))
                    except (ValueError, KeyError):
                        # Skip corrupted rows instead of crashing the app
                        continue
        except FileNotFoundError:
            return []
        return contacts

    def save(self, contacts: List[Contact]) -> bool:
        """
        Save all contacts to the CSV file (overwrites existing content).

        Args:
            contacts: List of Contact objects to persist.

        Returns:
            True on success, False on failure.
        """
        try:
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
                writer.writeheader()
                for contact in contacts:
                    writer.writerow(contact.to_dict())
            return True
        except OSError:
            return False

    def export_to(self, contacts: List[Contact], export_path: str) -> bool:
        """
        Export a (possibly filtered) list of contacts to a different CSV file.
        Used for "export search results" or backups.

        Args:
            contacts  : List of Contact objects to export.
            export_path: Destination file path.

        Returns:
            True on success, False on failure.
        """
        try:
            with open(export_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
                writer.writeheader()
                for contact in contacts:
                    writer.writerow(contact.to_dict())
            return True
        except OSError:
            return False

    def _ensure_file_exists(self):
        """Create the CSV file with headers if it does not exist."""
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
                writer.writeheader()