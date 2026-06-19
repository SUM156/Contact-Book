"""
contact.py  —  Defines the Contact data model.

This is a plain OOP class (not a dataclass this time) to show
both styles across the 60-day portfolio. Every contact in the
app is represented as a Contact object.
"""

import re
from typing import Dict, Optional


class Contact:
    """
    Represents a single contact entry.

    Attributes:
        contact_id : Unique integer ID.
        name       : Full name (required).
        phone      : Phone number (required).
        email      : Email address (optional).
        category   : Tag like 'Family', 'Work', 'Friend' (default 'General').
        notes      : Free-text notes (optional).
    """

    def __init__(
        self,
        contact_id : int,
        name       : str,
        phone      : str,
        email      : str = "",
        category   : str = "General",
        notes      : str = "",
    ):
        self.contact_id = contact_id
        self.name       = name.strip()
        self.phone      = phone.strip()
        self.email      = email.strip()
        self.category   = category.strip() or "General"
        self.notes      = notes.strip()

    # ------------------------------------------------------------------ #
    # Validation
    # ------------------------------------------------------------------ #

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """
        Check if a phone number looks valid.

        Accepts digits, spaces, dashes, parentheses, and an optional
        leading '+'. Must contain at least 7 digits total.

        Args:
            phone: Phone number string to validate.

        Returns:
            True if the phone number format looks valid.
        """
        if not phone:
            return False
        # Remove formatting characters, count remaining digits
        digits_only = re.sub(r"[^\d]", "", phone)
        if len(digits_only) < 7:
            return False
        # Make sure the original string only contains allowed characters
        return bool(re.fullmatch(r"[\d\s\-\(\)\+]+", phone))

    @staticmethod
    def is_valid_email(email: str) -> bool:
        """
        Check if an email address looks valid.

        Empty string is considered valid (email is optional).

        Args:
            email: Email string to validate.

        Returns:
            True if email is empty OR matches a basic email pattern.
        """
        if not email:
            return True  # email is optional
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email))

    # ------------------------------------------------------------------ #
    # Conversion helpers
    # ------------------------------------------------------------------ #

    def to_dict(self) -> Dict:
        """Convert Contact to a plain dictionary (for CSV storage)."""
        return {
            "id"      : self.contact_id,
            "name"    : self.name,
            "phone"   : self.phone,
            "email"   : self.email,
            "category": self.category,
            "notes"   : self.notes,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Contact":
        """Recreate a Contact object from a dictionary (loaded from CSV)."""
        return cls(
            contact_id = int(data["id"]),
            name       = data.get("name", ""),
            phone      = data.get("phone", ""),
            email      = data.get("email", ""),
            category   = data.get("category", "General"),
            notes      = data.get("notes", ""),
        )

    def __repr__(self) -> str:
        return f"Contact(id={self.contact_id}, name='{self.name}', phone='{self.phone}')"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Contact):
            return False
        return self.contact_id == other.contact_id