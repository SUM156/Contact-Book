# 📇 Contact Book Manager

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Day](https://img.shields.io/badge/Portfolio-Day%205%20of%2060-orange?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-39%20Passing-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-success?style=for-the-badge)

> A full CRUD contact management system with CSV persistence —
> the same data pattern behind every CRM and address book app.

---

## 🎯 Problem It Solves

Everyone needs a place to store contacts with more structure than a
phone's basic address book — categories, notes, duplicate detection,
and the ability to export and back up data. This tool demonstrates
the core CRUD (Create, Read, Update, Delete) pattern used in real
CRM systems, built from scratch with clean OOP design.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| ➕ **Full CRUD** | Add, view, edit, and delete contacts |
| 🔍 **Smart Search** | Search across name, phone, email, AND category at once |
| 🏷️ **Categories** | Organize contacts as Work, Family, Friend, etc. |
| 🔁 **Duplicate Detection** | Finds contacts sharing the same phone number (ignores formatting) |
| 📤 **CSV Export** | Export filtered or full contact lists to a new file |
| ✅ **Validation** | Rejects invalid phone numbers and malformed emails |
| 📊 **Statistics** | Visual breakdown by category, email coverage, duplicates |
| 💾 **CSV Persistence** | Every change auto-saves — no data loss |

---

## 🏗️ Architecture

```
User Input (Terminal)
        ↓
   CLI Layer (cli.py)              ← Menus, input collection
        ↓
Business Logic (contact_manager.py) ← Validation, CRUD, search, duplicates
        ↓
   Data Model (contact.py)         ← Contact class + validation rules
        ↓
  Storage Layer (csv_storage.py)   ← Reads/writes contacts.csv
        ↓
   contacts.csv                    ← Persistent CSV storage
```

This is a classic **4-layer architecture** — the same pattern used
in Day 1's To-Do Manager, applied to a different domain.

---

## 📁 Project Structure

```
contact-book/
│
├── src/
│   ├── __init__.py
│   ├── contact.py            # Contact class + validation (phone/email regex)
│   ├── csv_storage.py        # CSV read/write/export operations
│   ├── contact_manager.py    # CRUD logic, search, duplicate detection
│   └── display.py            # Terminal colors and formatted tables
│
├── tests/
│   ├── __init__.py
│   └── test_contacts.py      # 39 unit tests (pytest)
│
├── main.py                    # Application entry point
├── sample_contacts.csv        # Demo data to try the app with
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/contact-book.git
cd contact-book

# (Optional) Install pytest for running tests
pip install -r requirements.txt

# Run — zero dependencies needed!
python main.py
```

---

## 🎮 Usage

```
╔══════════════════════════════════════════════════╗
║         📇  Contact Book Manager  📇              ║
║          Day 5 of 60 · Python Portfolio          ║
╚══════════════════════════════════════════════════╝

  📌 MAIN MENU
  ────────────────────────────────────────────
  [1]  ➕  Add Contact
  [2]  📋  List All Contacts
  [3]  🔍  Search Contacts
  [4]  ✏️   Edit Contact
  [5]  🗑️   Delete Contact
  [6]  🏷️   Filter by Category
  [7]  🔁  Find Duplicates
  [8]  📤  Export to CSV
  [9]  📊  View Statistics
  [0]  👋  Exit
```

### Example: Adding a Contact

```
➕  Add New Contact
Name: Ali Khan
Phone: 0300-1234567
Email (optional): ali@example.com
Category [General]: Work
Notes (optional): Team lead

✅  Contact #1 added: Ali Khan
```

### Example: Duplicate Detection

```
🔁 Duplicate Phone Numbers
────────────────────────────────────────
Group 1 — phone matches:
  #1  Ali Khan  (0300-1234567)
  #4  Ali K.    (0300 123 4567)
```

Notice it catches duplicates even with **different formatting**
(dashes vs spaces) — the phone numbers are normalized before comparing.

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

```
test_contacts.py::TestContactModel::test_valid_phone_accepted PASSED
test_contacts.py::TestDuplicateDetection::test_find_duplicates_ignores_formatting PASSED
...
====== 39 passed in 0.2s ======
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core language |
| **csv** | Persistent storage (DictReader/DictWriter) |
| **re** | Phone and email validation |
| **OOP (classes)** | Contact model with static validation methods |
| **pytest** | 39 unit tests |

---

## 🔮 Future Improvements

- [ ] Import contacts from phone export (vCard/.vcf format)
- [ ] Birthday reminders with date tracking
- [ ] Merge duplicate contacts automatically
- [ ] Web UI with Flask
- [ ] Contact photos (local file references)
- [ ] Group SMS/email via contact categories

---

## 📊 Project Scores

| Metric | Score |
|--------|-------|
| Portfolio Value | 6/10 |
| Recruiter Interest | 6/10 |
| Learning Value | 7/10 |
| Code Quality | 9/10 |

---

## 📄 License

MIT License — free to use in your own portfolio!

---

## 🚀 Part of 60-Day Python AI Portfolio Challenge

**Day 5 of 60** — one real-world project every day.

> *"Every CRM in the world starts with this exact same pattern."*
