"""
cli.py  —  The INTERFACE LAYER for the Contact Book app.

Handles all user input, menu navigation, and calls the
ContactManager (business logic) to perform actions.
"""

from src.contact_manager import ContactManager, DuplicateContactError
from src.display import (
    print_banner, print_menu, print_contacts, print_contact_detail,
    print_duplicates, print_stats, print_success, print_error,
    print_info
)


class CLI:
    """Interactive command-line interface for the Contact Book."""

    def __init__(self, manager: ContactManager):
        self._manager = manager

    def run(self):
        """Start the interactive CLI loop."""
        print_banner()
        print_info(f"Loaded {len(self._manager.get_all())} contact(s) from storage.")

        handlers = {
            "1": self._handle_add,
            "2": self._handle_list,
            "3": self._handle_search,
            "4": self._handle_edit,
            "5": self._handle_delete,
            "6": self._handle_filter_category,
            "7": self._handle_duplicates,
            "8": self._handle_export,
            "9": self._handle_stats,
            "0": self._handle_exit,
        }

        while True:
            print_menu()
            choice = self._ask("  👉 Enter your choice: ")

            handler = handlers.get(choice)
            if handler:
                try:
                    handler()
                except KeyboardInterrupt:
                    print()
                    print_info("Action cancelled.")
            else:
                print_error("Invalid choice. Please enter a number from the menu.")

    # ------------------------------------------------------------------ #
    # Handlers
    # ------------------------------------------------------------------ #

    def _handle_add(self):
        print()
        print("  ➕  Add New Contact")
        name  = self._ask("  Name: ").strip()
        phone = self._ask("  Phone: ").strip()
        email = self._ask("  Email (optional): ").strip()
        category = self._ask("  Category [General]: ").strip() or "General"
        notes = self._ask("  Notes (optional): ").strip()

        try:
            contact = self._manager.add_contact(name, phone, email, category, notes)
            print_success(f"Contact #{contact.contact_id} added: {contact.name}")
            print_contact_detail(contact)
        except DuplicateContactError as e:
            print_error(str(e))
            retry = self._ask("  Add anyway with duplicate phone? (yes/no): ").lower()
            if retry == "yes":
                contact = self._manager.add_contact(
                    name, phone, email, category, notes, allow_duplicate=True
                )
                print_success(f"Contact #{contact.contact_id} added: {contact.name}")
        except ValueError as e:
            print_error(str(e))

    def _handle_list(self):
        print()
        sort_by = self._ask("  Sort by: name / id / category [name]: ").strip().lower() or "name"
        contacts = self._manager.get_all(sort_by=sort_by)
        print_contacts(contacts, title=f"All Contacts (sorted by {sort_by})")

    def _handle_search(self):
        keyword = self._ask("  🔍 Search (name/phone/email/category): ").strip()
        if not keyword:
            print_error("Please enter a search keyword.")
            return
        results = self._manager.search(keyword)
        print_contacts(results, title=f"Search results for '{keyword}'")

    def _handle_edit(self):
        self._print_quick_list()
        contact_id = self._ask_id("  Enter contact ID to edit: ")
        if contact_id is None:
            return

        contact = self._manager.get_by_id(contact_id)
        if not contact:
            print_error(f"Contact #{contact_id} not found.")
            return

        print_contact_detail(contact)
        print_info("Leave field blank to keep current value.")

        new_name  = self._ask(f"  New name [{contact.name}]: ").strip() or None
        new_phone = self._ask(f"  New phone [{contact.phone}]: ").strip() or None
        new_email = self._ask(f"  New email [{contact.email or 'none'}]: ").strip() or None
        new_cat   = self._ask(f"  New category [{contact.category}]: ").strip() or None
        new_notes = self._ask(f"  New notes [{contact.notes or 'none'}]: ").strip() or None

        try:
            updated = self._manager.edit_contact(
                contact_id, name=new_name, phone=new_phone,
                email=new_email, category=new_cat, notes=new_notes
            )
            print_success(f"Contact #{updated.contact_id} updated.")
            print_contact_detail(updated)
        except ValueError as e:
            print_error(str(e))

    def _handle_delete(self):
        self._print_quick_list()
        contact_id = self._ask_id("  Enter contact ID to delete: ")
        if contact_id is None:
            return

        contact = self._manager.get_by_id(contact_id)
        if not contact:
            print_error(f"Contact #{contact_id} not found.")
            return

        print_info(f"You are about to delete: {contact.name} ({contact.phone})")
        confirm = self._ask("  Type 'yes' to confirm: ").lower()
        if confirm != "yes":
            print_info("Delete cancelled.")
            return

        deleted = self._manager.delete_contact(contact_id)
        print_success(f"Contact #{deleted.contact_id} deleted.")

    def _handle_filter_category(self):
        categories = self._manager.get_categories()
        if categories:
            print_info(f"Available categories: {', '.join(categories)}")
        category = self._ask("  Enter category: ").strip()
        contacts = self._manager.get_by_category(category)
        print_contacts(contacts, title=f"Category: '{category}'")

    def _handle_duplicates(self):
        groups = self._manager.find_duplicates()
        print_duplicates(groups)

    def _handle_export(self):
        path = self._ask("  Export filename [contacts_export.csv]: ").strip() or "contacts_export.csv"
        contacts = self._manager.get_all()
        success = self._manager.export_filtered(contacts, path)
        if success:
            print_success(f"Exported {len(contacts)} contacts to '{path}'")
        else:
            print_error("Export failed. Check the file path and permissions.")

    def _handle_stats(self):
        stats = self._manager.get_stats()
        print_stats(stats)

    def _handle_exit(self):
        print()
        print_success("Thanks for using Contact Book! Stay connected. 📇")
        raise SystemExit(0)

    # ------------------------------------------------------------------ #
    # Input Helpers
    # ------------------------------------------------------------------ #

    def _ask(self, prompt: str) -> str:
        try:
            return input(prompt)
        except EOFError:
            return ""

    def _ask_id(self, prompt: str):
        raw = self._ask(prompt).strip()
        if not raw:
            print_error("No ID entered.")
            return None
        if not raw.isdigit():
            print_error(f"'{raw}' is not a valid ID.")
            return None
        return int(raw)

    def _print_quick_list(self):
        contacts = self._manager.get_all()
        if contacts:
            print_contacts(contacts, title="All Contacts")
        else:
            print_info("No contacts yet.")
            