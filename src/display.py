"""
display.py  —  Colored terminal output for the Contact Book app.
"""

from typing import List
from src.contact import Contact


class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    RED    = "\033[91m"
    YELLOW = "\033[93m"
    GREEN  = "\033[92m"
    CYAN   = "\033[96m"
    GRAY   = "\033[90m"
    BLUE   = "\033[94m"
    MAGENTA= "\033[95m"


def _line(width=64):
    print(C.GRAY + "─" * width + C.RESET)


def print_banner():
    """Print the app welcome banner."""
    print(C.CYAN + C.BOLD + """
╔══════════════════════════════════════════════════╗
║         📇  Contact Book Manager  📇              ║
║          Day 5 of 60 · Python Portfolio          ║
╚══════════════════════════════════════════════════╝
""" + C.RESET)


def print_menu():
    """Print the main menu."""
    print()
    print(C.CYAN + C.BOLD + "  📌 MAIN MENU" + C.RESET)
    _line()
    print(f"  {C.CYAN}[1]{C.RESET}  ➕  Add Contact")
    print(f"  {C.CYAN}[2]{C.RESET}  📋  List All Contacts")
    print(f"  {C.CYAN}[3]{C.RESET}  🔍  Search Contacts")
    print(f"  {C.CYAN}[4]{C.RESET}  ✏️   Edit Contact")
    print(f"  {C.CYAN}[5]{C.RESET}  🗑️   Delete Contact")
    print(f"  {C.CYAN}[6]{C.RESET}  🏷️   Filter by Category")
    print(f"  {C.CYAN}[7]{C.RESET}  🔁  Find Duplicates")
    print(f"  {C.CYAN}[8]{C.RESET}  📤  Export to CSV")
    print(f"  {C.CYAN}[9]{C.RESET}  📊  View Statistics")
    print(f"  {C.CYAN}[0]{C.RESET}  👋  Exit")
    _line()


def print_contacts(contacts: List[Contact], title: str = "Contacts"):
    """Print a formatted table of contacts."""
    print()
    print(C.CYAN + C.BOLD + f"  📇 {title}" + C.RESET)
    _line()

    if not contacts:
        print(f"  {C.GRAY}No contacts found.{C.RESET}\n")
        return

    header = f"  {'ID':<4} {'Name':<20} {'Phone':<16} {'Category':<12} {'Email':<20}"
    print(C.BOLD + header + C.RESET)
    _line()

    for c in contacts:
        id_str    = C.CYAN + f"#{c.contact_id:<3}" + C.RESET
        name_str  = c.name[:18] + ".." if len(c.name) > 20 else c.name
        cat_str   = C.MAGENTA + c.category[:12] + C.RESET
        email_str = c.email[:18] + ".." if len(c.email) > 20 else (c.email or C.GRAY + "—" + C.RESET)

        print(f"  {id_str}  {name_str:<20} {c.phone:<16} {cat_str:<20} {email_str}")

    _line()
    print(f"  {C.GRAY}Total: {len(contacts)} contact(s){C.RESET}\n")


def print_contact_detail(contact: Contact):
    """Print full details of a single contact."""
    print()
    print(C.CYAN + C.BOLD + "  📌 Contact Detail" + C.RESET)
    _line()
    print(f"  {C.GRAY}ID      :{C.RESET} {contact.contact_id}")
    print(f"  {C.GRAY}Name    :{C.RESET} {C.BOLD}{contact.name}{C.RESET}")
    print(f"  {C.GRAY}Phone   :{C.RESET} {contact.phone}")
    print(f"  {C.GRAY}Email   :{C.RESET} {contact.email or '—'}")
    print(f"  {C.GRAY}Category:{C.RESET} {C.MAGENTA}{contact.category}{C.RESET}")
    print(f"  {C.GRAY}Notes   :{C.RESET} {contact.notes or '—'}")
    _line()


def print_duplicates(groups: List[List[Contact]]):
    """Print groups of duplicate contacts."""
    print()
    print(C.YELLOW + C.BOLD + "  🔁 Duplicate Phone Numbers" + C.RESET)
    _line()

    if not groups:
        print(f"  {C.GREEN}No duplicates found! Your contact book is clean.{C.RESET}\n")
        return

    for i, group in enumerate(groups, 1):
        print(f"  {C.YELLOW}Group {i}{C.RESET} — phone matches:")
        for c in group:
            print(f"    {C.CYAN}#{c.contact_id}{C.RESET}  {c.name}  ({c.phone})")
        print()

    _line()


def print_stats(stats: dict):
    """Print summary statistics."""
    print()
    print(C.CYAN + C.BOLD + "  📊 Statistics" + C.RESET)
    _line()
    print(f"  {C.GRAY}Total contacts   :{C.RESET} {C.BOLD}{stats['total']}{C.RESET}")
    print(f"  {C.GRAY}With email       :{C.RESET} {stats['with_email']}")
    print(f"  {C.GRAY}Duplicate groups :{C.RESET} "
          f"{(C.YELLOW if stats['duplicate_groups'] > 0 else C.GREEN)}{stats['duplicate_groups']}{C.RESET}")
    print()
    print(f"  {C.GRAY}By Category:{C.RESET}")
    for cat, count in sorted(stats["by_category"].items()):
        bar = "█" * min(count, 20)
        print(f"    {C.MAGENTA}{cat:<15}{C.RESET} {C.GREEN}{bar}{C.RESET} {count}")
    _line()


def print_error(message: str):
    print(C.RED + C.BOLD + f"\n  ❌  {message}" + C.RESET)


def print_info(message: str):
    print(C.BLUE + f"\n  ℹ️   {message}" + C.RESET)


def print_success(message: str):
    print(C.GREEN + C.BOLD + f"\n  ✅  {message}" + C.RESET)
    