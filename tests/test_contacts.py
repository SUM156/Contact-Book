"""
test_contacts.py
=================
Unit tests for Contact Book Manager.

Run with:
    python -m pytest tests/ -v

Covers:
  - contact.py         : validation, to_dict/from_dict
  - csv_storage.py     : save/load/export
  - contact_manager.py : CRUD, search, duplicates, stats
"""

import os
import pytest
from src.contact import Contact
from src.csv_storage import CSVStorage
from src.contact_manager import ContactManager, DuplicateContactError


# ─────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def tmp_storage(tmp_path):
    """Create a CSVStorage backed by a temporary file."""
    filepath = tmp_path / "test_contacts.csv"
    return CSVStorage(filepath=str(filepath))


@pytest.fixture
def manager(tmp_storage):
    """Create a ContactManager backed by temporary storage."""
    return ContactManager(storage=tmp_storage)


# ─────────────────────────────────────────────
# 1. Contact Model Tests
# ─────────────────────────────────────────────

class TestContactModel:

    def test_contact_creation(self):
        """A new Contact should store all fields correctly."""
        c = Contact(contact_id=1, name="Ali Khan", phone="03001234567")
        assert c.contact_id == 1
        assert c.name == "Ali Khan"
        assert c.category == "General"  # default

    def test_strips_whitespace(self):
        """Name and phone should have leading/trailing whitespace stripped."""
        c = Contact(contact_id=1, name="  Ali  ", phone=" 03001234567 ")
        assert c.name == "Ali"
        assert c.phone == "03001234567"

    def test_valid_phone_accepted(self):
        """A properly formatted phone number should be valid."""
        assert Contact.is_valid_phone("0300-1234567") is True
        assert Contact.is_valid_phone("+92 300 1234567") is True

    def test_invalid_phone_rejected(self):
        """Too-short or letter-containing phone numbers should be invalid."""
        assert Contact.is_valid_phone("123") is False
        assert Contact.is_valid_phone("abc-defg") is False
        assert Contact.is_valid_phone("") is False

    def test_valid_email_accepted(self):
        """A properly formatted email should be valid."""
        assert Contact.is_valid_email("ali@example.com") is True

    def test_invalid_email_rejected(self):
        """A malformed email should be invalid."""
        assert Contact.is_valid_email("not-an-email") is False
        assert Contact.is_valid_email("missing@domain") is False

    def test_empty_email_is_valid(self):
        """Empty email should be considered valid (it's optional)."""
        assert Contact.is_valid_email("") is True

    def test_to_dict_and_from_dict_roundtrip(self):
        """Converting to dict and back should preserve all data."""
        original = Contact(
            contact_id=5, name="Sara Ahmed", phone="03219876543",
            email="sara@example.com", category="Work", notes="Manager"
        )
        data = original.to_dict()
        restored = Contact.from_dict(data)
        assert restored.name == original.name
        assert restored.phone == original.phone
        assert restored.email == original.email

    def test_equality_based_on_id(self):
        """Two contacts with the same ID should be equal."""
        c1 = Contact(contact_id=1, name="A", phone="1234567")
        c2 = Contact(contact_id=1, name="B", phone="7654321")
        assert c1 == c2


# ─────────────────────────────────────────────
# 2. CSV Storage Tests
# ─────────────────────────────────────────────

class TestCSVStorage:

    def test_save_and_load(self, tmp_storage):
        """Contacts saved should be loadable with same data."""
        contacts = [
            Contact(contact_id=1, name="Ali", phone="03001234567"),
            Contact(contact_id=2, name="Sara", phone="03219876543"),
        ]
        tmp_storage.save(contacts)
        loaded = tmp_storage.load()
        assert len(loaded) == 2
        assert loaded[0].name == "Ali"

    def test_empty_storage_returns_empty_list(self, tmp_storage):
        """A fresh storage file should load as an empty list."""
        assert tmp_storage.load() == []

    def test_file_created_with_headers(self, tmp_storage):
        """The CSV file should exist immediately after init."""
        assert os.path.exists(tmp_storage.filepath)

    def test_export_to_creates_separate_file(self, tmp_storage, tmp_path):
        """export_to() should write to a different file without touching main storage."""
        contacts = [Contact(contact_id=1, name="Ali", phone="03001234567")]
        export_path = str(tmp_path / "export.csv")

        result = tmp_storage.export_to(contacts, export_path)
        assert result is True
        assert os.path.exists(export_path)

        # Load the exported file independently to verify content
        export_storage = CSVStorage(filepath=export_path)
        loaded = export_storage.load()
        assert len(loaded) == 1
        assert loaded[0].name == "Ali"


# ─────────────────────────────────────────────
# 3. ContactManager — Add Tests
# ─────────────────────────────────────────────

class TestAddContact:

    def test_add_simple_contact(self, manager):
        """Adding a contact should return it with an assigned ID."""
        contact = manager.add_contact("Ali Khan", "03001234567")
        assert contact.contact_id == 1
        assert contact.name == "Ali Khan"

    def test_ids_increment(self, manager):
        """Each new contact should get the next sequential ID."""
        c1 = manager.add_contact("A", "03001111111")
        c2 = manager.add_contact("B", "03002222222")
        assert c2.contact_id == c1.contact_id + 1

    def test_add_empty_name_raises(self, manager):
        """Empty name should raise ValueError."""
        with pytest.raises(ValueError, match="name"):
            manager.add_contact("", "03001234567")

    def test_add_empty_phone_raises(self, manager):
        """Empty phone should raise ValueError."""
        with pytest.raises(ValueError, match="Phone"):
            manager.add_contact("Ali", "")

    def test_add_invalid_phone_raises(self, manager):
        """Invalid phone format should raise ValueError."""
        with pytest.raises(ValueError, match="valid phone"):
            manager.add_contact("Ali", "abc")

    def test_add_invalid_email_raises(self, manager):
        """Invalid email format should raise ValueError."""
        with pytest.raises(ValueError, match="valid email"):
            manager.add_contact("Ali", "03001234567", email="not-valid")

    def test_duplicate_phone_raises_by_default(self, manager):
        """Adding a contact with an existing phone should raise DuplicateContactError."""
        manager.add_contact("Ali", "03001234567")
        with pytest.raises(DuplicateContactError):
            manager.add_contact("Different Name", "03001234567")

    def test_duplicate_phone_allowed_when_flagged(self, manager):
        """allow_duplicate=True should bypass the duplicate check."""
        manager.add_contact("Ali", "03001234567")
        contact = manager.add_contact("Ali Backup", "03001234567", allow_duplicate=True)
        assert contact.phone == "03001234567"


# ─────────────────────────────────────────────
# 4. ContactManager — Search / Filter Tests
# ─────────────────────────────────────────────

class TestSearchAndFilter:

    def test_search_by_name(self, manager):
        """Search should find contacts by partial name match."""
        manager.add_contact("Ali Khan", "03001111111")
        manager.add_contact("Sara Ahmed", "03002222222")
        results = manager.search("ali")
        assert len(results) == 1
        assert results[0].name == "Ali Khan"

    def test_search_by_phone(self, manager):
        """Search should find contacts by phone substring."""
        manager.add_contact("Ali Khan", "03001234567")
        results = manager.search("1234567")
        assert len(results) == 1

    def test_search_by_category(self, manager):
        """Search should also match category."""
        manager.add_contact("Ali", "03001111111", category="Work")
        results = manager.search("work")
        assert len(results) == 1

    def test_search_empty_returns_empty(self, manager):
        """Empty search keyword should return an empty list."""
        manager.add_contact("Ali", "03001111111")
        assert manager.search("") == []

    def test_filter_by_category(self, manager):
        """Filter should return only contacts in the given category."""
        manager.add_contact("Ali", "03001111111", category="Family")
        manager.add_contact("Sara", "03002222222", category="Work")
        results = manager.get_by_category("Family")
        assert len(results) == 1
        assert results[0].name == "Ali"

    def test_get_categories_unique_sorted(self, manager):
        """get_categories should return unique, sorted category names."""
        manager.add_contact("A", "03001111111", category="Work")
        manager.add_contact("B", "03002222222", category="Family")
        manager.add_contact("C", "03003333333", category="Work")
        categories = manager.get_categories()
        assert categories == ["Family", "Work"]


# ─────────────────────────────────────────────
# 5. ContactManager — Edit / Delete Tests
# ─────────────────────────────────────────────

class TestEditDelete:

    def test_edit_name(self, manager):
        """Editing name should update it and persist."""
        c = manager.add_contact("Old Name", "03001234567")
        updated = manager.edit_contact(c.contact_id, name="New Name")
        assert updated.name == "New Name"

    def test_edit_none_keeps_value(self, manager):
        """Passing None for fields should leave them unchanged."""
        c = manager.add_contact("Ali", "03001234567", category="Work")
        updated = manager.edit_contact(c.contact_id, name=None, category=None)
        assert updated.name == "Ali"
        assert updated.category == "Work"

    def test_edit_invalid_phone_raises(self, manager):
        """Editing with an invalid phone should raise ValueError."""
        c = manager.add_contact("Ali", "03001234567")
        with pytest.raises(ValueError):
            manager.edit_contact(c.contact_id, phone="bad")

    def test_edit_nonexistent_raises(self, manager):
        """Editing a non-existent ID should raise ValueError."""
        with pytest.raises(ValueError, match="not found"):
            manager.edit_contact(999, name="Ghost")

    def test_delete_contact(self, manager):
        """Deleting a contact should remove it from storage."""
        c = manager.add_contact("Ali", "03001234567")
        manager.delete_contact(c.contact_id)
        assert manager.get_by_id(c.contact_id) is None

    def test_delete_nonexistent_raises(self, manager):
        """Deleting a non-existent ID should raise ValueError."""
        with pytest.raises(ValueError, match="not found"):
            manager.delete_contact(999)


# ─────────────────────────────────────────────
# 6. Duplicate Detection Tests
# ─────────────────────────────────────────────

class TestDuplicateDetection:

    def test_find_duplicates_detects_matching_phones(self, manager):
        """find_duplicates should group contacts sharing the same phone."""
        manager.add_contact("Ali", "03001234567")
        manager.add_contact("Ali Backup", "03001234567", allow_duplicate=True)
        manager.add_contact("Sara", "03009999999")

        groups = manager.find_duplicates()
        assert len(groups) == 1
        assert len(groups[0]) == 2

    def test_find_duplicates_ignores_formatting(self, manager):
        """Duplicate detection should normalize phone formatting (dashes/spaces)."""
        manager.add_contact("Ali", "0300-123-4567")
        manager.add_contact("Ali Two", "0300 123 4567", allow_duplicate=True)

        groups = manager.find_duplicates()
        assert len(groups) == 1

    def test_no_duplicates_in_clean_book(self, manager):
        """A contact book with all unique phones should have no duplicates."""
        manager.add_contact("Ali", "03001111111")
        manager.add_contact("Sara", "03002222222")
        assert manager.find_duplicates() == []


# ─────────────────────────────────────────────
# 7. Stats Tests
# ─────────────────────────────────────────────

class TestStats:

    def test_stats_empty_book(self, manager):
        """Stats on an empty contact book should show all zeros."""
        stats = manager.get_stats()
        assert stats["total"] == 0
        assert stats["with_email"] == 0
        assert stats["duplicate_groups"] == 0

    def test_stats_counts_correctly(self, manager):
        """Stats should accurately reflect contact data."""
        manager.add_contact("Ali", "03001111111", email="ali@test.com", category="Work")
        manager.add_contact("Sara", "03002222222", category="Family")

        stats = manager.get_stats()
        assert stats["total"] == 2
        assert stats["with_email"] == 1
        assert stats["by_category"]["Work"] == 1
        assert stats["by_category"]["Family"] == 1
        