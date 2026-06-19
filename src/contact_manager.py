"""
contact_manager.py  —  Core BUSINESS LOGIC layer.

Handles all operations on contacts:
  - Add, edit, delete
  - Search and filter
  - Duplicate detection
  - Sorting and export

Uses CSVStorage for persistence and works with Contact objects.
The CLI layer calls this manager — it never touches the CSV file directly.
"""

from typing import List, Optional
from src.contact import Contact
from src.csv_storage import CSVStorage


class DuplicateContactError(Exception):
    """Raised when adding a contact that matches an existing phone number."""
    pass


class ContactManager:
    """
    Manages all contact operations with full CSV persistence.

    Every method that changes data calls self._save() automatically.
    """

    def __init__(self, storage: Optional[CSVStorage] = None):
        """
        Args:
            storage: Optional custom CSVStorage instance (useful for testing).
        """
        self._storage  = storage or CSVStorage()
        self._contacts: List[Contact] = self._storage.load()

    # ------------------------------------------------------------------ #
    # CREATE
    # ------------------------------------------------------------------ #

    def add_contact(
        self,
        name    : str,
        phone   : str,
        email   : str = "",
        category: str = "General",
        notes   : str = "",
        allow_duplicate: bool = False,
    ) -> Contact:
        """
        Add a new contact.

        Args:
            name    : Full name (required).
            phone   : Phone number (required, validated).
            email   : Email address (optional, validated if provided).
            category: Tag like 'Family', 'Work', 'Friend'.
            notes   : Free-text notes.
            allow_duplicate: If False, raises error when phone already exists.

        Returns:
            The newly created Contact object.

        Raises:
            ValueError: If name/phone is empty or invalid format.
            DuplicateContactError: If phone number already exists and
                                    allow_duplicate is False.
        """
        name  = name.strip()
        phone = phone.strip()

        if not name:
            raise ValueError("Contact name cannot be empty.")
        if not phone:
            raise ValueError("Phone number cannot be empty.")
        if not Contact.is_valid_phone(phone):
            raise ValueError(f"'{phone}' is not a valid phone number.")
        if email and not Contact.is_valid_email(email):
            raise ValueError(f"'{email}' is not a valid email address.")

        if not allow_duplicate:
            existing = self.find_by_phone(phone)
            if existing:
                raise DuplicateContactError(
                    f"A contact with phone '{phone}' already exists: {existing.name}"
                )

        next_id = max((c.contact_id for c in self._contacts), default=0) + 1

        contact = Contact(
            contact_id=next_id,
            name=name,
            phone=phone,
            email=email,
            category=category,
            notes=notes,
        )
        self._contacts.append(contact)
        self._save()
        return contact

    # ------------------------------------------------------------------ #
    # READ
    # ------------------------------------------------------------------ #

    def get_all(self, sort_by: str = "name") -> List[Contact]:
        """
        Return all contacts, sorted.

        Args:
            sort_by: 'name' | 'id' | 'category'

        Returns:
            Sorted list of Contact objects.
        """
        contacts = list(self._contacts)
        if sort_by == "id":
            contacts.sort(key=lambda c: c.contact_id)
        elif sort_by == "category":
            contacts.sort(key=lambda c: (c.category.lower(), c.name.lower()))
        else:
            contacts.sort(key=lambda c: c.name.lower())
        return contacts

    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Find a contact by its ID. Returns None if not found."""
        for contact in self._contacts:
            if contact.contact_id == contact_id:
                return contact
        return None

    def find_by_phone(self, phone: str) -> Optional[Contact]:
        """Find a contact by exact phone number match."""
        normalized = _normalize_phone(phone)
        for contact in self._contacts:
            if _normalize_phone(contact.phone) == normalized:
                return contact
        return None

    def search(self, keyword: str) -> List[Contact]:
        """
        Search contacts by keyword in name, phone, email, or category.

        Args:
            keyword: Search string (case-insensitive).

        Returns:
            List of matching Contact objects.
        """
        kw = keyword.lower().strip()
        if not kw:
            return []
        return [
            c for c in self._contacts
            if kw in c.name.lower()
            or kw in c.phone.lower()
            or kw in c.email.lower()
            or kw in c.category.lower()
        ]

    def get_by_category(self, category: str) -> List[Contact]:
        """Return contacts matching a specific category (case-insensitive)."""
        return [c for c in self._contacts if c.category.lower() == category.lower()]

    def get_categories(self) -> List[str]:
        """Return sorted list of all unique categories in use."""
        return sorted(set(c.category for c in self._contacts))

    def find_duplicates(self) -> List[List[Contact]]:
        """
        Find groups of contacts that share the same phone number.

        Returns:
            List of groups; each group is a list of 2+ Contact objects
            sharing the same normalized phone number.
        """
        phone_groups: dict = {}
        for contact in self._contacts:
            normalized = _normalize_phone(contact.phone)
            phone_groups.setdefault(normalized, []).append(contact)

        return [group for group in phone_groups.values() if len(group) > 1]

    # ------------------------------------------------------------------ #
    # UPDATE
    # ------------------------------------------------------------------ #

    def edit_contact(
        self,
        contact_id: int,
        name      : Optional[str] = None,
        phone     : Optional[str] = None,
        email     : Optional[str] = None,
        category  : Optional[str] = None,
        notes     : Optional[str] = None,
    ) -> Contact:
        """
        Edit one or more fields of an existing contact.

        Only pass the fields you want to change; None keeps current value.

        Raises:
            ValueError: If contact not found, or new value is invalid.
        """
        contact = self._get_or_raise(contact_id)

        if name is not None:
            name = name.strip()
            if not name:
                raise ValueError("Name cannot be empty.")
            contact.name = name

        if phone is not None:
            phone = phone.strip()
            if not phone:
                raise ValueError("Phone cannot be empty.")
            if not Contact.is_valid_phone(phone):
                raise ValueError(f"'{phone}' is not a valid phone number.")
            contact.phone = phone

        if email is not None:
            if email and not Contact.is_valid_email(email):
                raise ValueError(f"'{email}' is not a valid email address.")
            contact.email = email

        if category is not None:
            contact.category = category.strip() or contact.category

        if notes is not None:
            contact.notes = notes

        self._save()
        return contact

    # ------------------------------------------------------------------ #
    # DELETE
    # ------------------------------------------------------------------ #

    def delete_contact(self, contact_id: int) -> Contact:
        """
        Permanently delete a contact.

        Returns:
            The deleted Contact object.

        Raises:
            ValueError: If contact not found.
        """
        contact = self._get_or_raise(contact_id)
        self._contacts.remove(contact)
        self._save()
        return contact

    def clear_all(self) -> int:
        """
        Delete every contact.

        Returns:
            Number of contacts deleted.
        """
        count = len(self._contacts)
        self._contacts = []
        self._storage.save([])
        return count

    # ------------------------------------------------------------------ #
    # EXPORT / STATS
    # ------------------------------------------------------------------ #

    def export_filtered(self, contacts: List[Contact], export_path: str) -> bool:
        """Export a filtered list of contacts to a separate CSV file."""
        return self._storage.export_to(contacts, export_path)

    def get_stats(self) -> dict:
        """
        Return summary statistics about the contact book.

        Returns:
            Dict with total, by_category, duplicate_groups count.
        """
        by_category = {}
        for c in self._contacts:
            by_category[c.category] = by_category.get(c.category, 0) + 1

        return {
            "total"            : len(self._contacts),
            "by_category"      : by_category,
            "duplicate_groups" : len(self.find_duplicates()),
            "with_email"       : sum(1 for c in self._contacts if c.email),
        }

    # ------------------------------------------------------------------ #
    # Private Helpers
    # ------------------------------------------------------------------ #

    def _get_or_raise(self, contact_id: int) -> Contact:
        """Find contact by ID or raise ValueError."""
        contact = self.get_by_id(contact_id)
        if contact is None:
            raise ValueError(f"Contact #{contact_id} not found.")
        return contact

    def _save(self):
        """Persist current contact list to storage."""
        self._storage.save(self._contacts)


def _normalize_phone(phone: str) -> str:
    """Strip all non-digit characters for duplicate comparison."""
    return "".join(ch for ch in phone if ch.isdigit())
