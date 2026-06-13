# 🕊 NayePankh Foundation — Management System

A lightweight desktop application built with **Python 3** to help the NayePankh Foundation
manage its volunteers, beneficiaries, and donation records — entirely offline, with zero
external dependencies.

---

## 📋 Features

| Module | Capabilities |
|---|---|
| 📊 Dashboard | Real-time stats: total volunteers, active volunteers, beneficiaries, total donations. Recent activity feed. |
| 👥 Volunteers | Add, view, search, filter by status (Active / Inactive), delete. |
| 🎯 Beneficiaries | Add, view, search, filter by programme (Education, Skill Dev, Health, etc.), delete. |
| 💰 Donations | Record donations with auto-generated receipt IDs, search by donor/purpose, running total, delete. |
| 📄 Reports | Export Volunteers, Beneficiaries, Donations, or Full Summary to **CSV** files with one click. |

---

## 🗂 Project Structure

```
nayepankh_system/
├── main.py        # Tkinter GUI — all tabs and user interactions
├── database.py    # SQLite layer — all CRUD operations and stats
├── nayepankh.db   # Auto-created SQLite database on first run
└── README.md      # This file
```

---

## 🚀 How to Run

**Requirements:** Python 3.x (Tkinter and sqlite3 are part of the standard library — nothing to install)

```bash
# Navigate to the project folder
cd nayepankh_system

# Run the application
python main.py
```

On Windows you can also double-click `main.py` if Python is associated with `.py` files.

---

## 💾 Data Storage

All data is stored in **`nayepankh.db`**, a local SQLite database created automatically
the first time you run the application.

Three tables are used:

- `volunteers` — name, email, phone, skills, join date, status
- `beneficiaries` — name, age, location, programme, join date
- `donations` — donor name, amount, date, purpose, receipt number

---

## 📤 Exporting Reports

Go to the **Reports** tab and click any export button.
CSV files are saved in the same folder as `main.py`:

- `volunteers_report.csv`
- `beneficiaries_report.csv`
- `donations_report.csv`
- `summary_report.csv`

These can be opened in Microsoft Excel, Google Sheets, or LibreOffice Calc.

---

## 🏗 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3 |
| GUI | Tkinter + ttk (built-in) |
| Database | SQLite via `sqlite3` (built-in) |
| Reports | CSV via `csv` module (built-in) |
| External libs | **None** |

---

## 👤 About

Built as part of the **NayePankh Foundation Python Development Internship** task.

NayePankh Foundation is an NGO dedicated to empowering youth and building futures
through education, skill development, and community support programmes.
