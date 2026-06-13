"""
database.py - NayePankh Foundation Management System
All SQLite database operations: setup, CRUD, and stats.
"""

import sqlite3
from datetime import datetime

DB_NAME = "nayepankh.db"


def get_connection():
    """Return a database connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS volunteers (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            email     TEXT    UNIQUE,
            phone     TEXT,
            skills    TEXT,
            join_date TEXT    NOT NULL,
            status    TEXT    NOT NULL DEFAULT 'Active'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS beneficiaries (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            age       INTEGER,
            location  TEXT,
            program   TEXT,
            join_date TEXT    NOT NULL,
            status    TEXT    NOT NULL DEFAULT 'Active'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_name  TEXT    NOT NULL,
            amount      REAL    NOT NULL,
            date        TEXT    NOT NULL,
            purpose     TEXT,
            receipt_no  TEXT    UNIQUE
        )
    """)

    conn.commit()
    conn.close()


# ─── Volunteer Operations ───────────────────────────────────────────────────

def add_volunteer(name, email, phone, skills):
    """Insert a new volunteer. Returns (success: bool, message: str)."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO volunteers (name, email, phone, skills, join_date) VALUES (?,?,?,?,?)",
            (name, email, phone, skills, datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        return True, "Volunteer added successfully!"
    except sqlite3.IntegrityError:
        return False, "A volunteer with that email already exists."
    finally:
        conn.close()


def get_volunteers(search="", status_filter="All"):
    """Return volunteers filtered by optional search text and status."""
    conn = get_connection()
    like = f"%{search}%"
    query = """
        SELECT * FROM volunteers
        WHERE (name LIKE ? OR email LIKE ? OR skills LIKE ?)
    """
    params = [like, like, like]

    if status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)

    query += " ORDER BY id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def delete_volunteer(vol_id):
    """Delete a volunteer by id."""
    conn = get_connection()
    conn.execute("DELETE FROM volunteers WHERE id = ?", (vol_id,))
    conn.commit()
    conn.close()


# ─── Beneficiary Operations ─────────────────────────────────────────────────

def add_beneficiary(name, age, location, program):
    """Insert a new beneficiary. Returns (success: bool, message: str)."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO beneficiaries (name, age, location, program, join_date) VALUES (?,?,?,?,?)",
        (name, age, location, program, datetime.now().strftime("%Y-%m-%d"))
    )
    conn.commit()
    conn.close()
    return True, "Beneficiary added successfully!"


def get_beneficiaries(search="", program_filter="All"):
    """Return beneficiaries filtered by optional search text and program."""
    conn = get_connection()
    like = f"%{search}%"
    query = "SELECT * FROM beneficiaries WHERE (name LIKE ? OR location LIKE ?)"
    params = [like, like]

    if program_filter != "All":
        query += " AND program = ?"
        params.append(program_filter)

    query += " ORDER BY id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def delete_beneficiary(ben_id):
    """Delete a beneficiary by id."""
    conn = get_connection()
    conn.execute("DELETE FROM beneficiaries WHERE id = ?", (ben_id,))
    conn.commit()
    conn.close()


# ─── Donation Operations ────────────────────────────────────────────────────

def add_donation(donor_name, amount, purpose, receipt_no):
    """Insert a donation record. Returns (success: bool, message: str)."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO donations (donor_name, amount, date, purpose, receipt_no) VALUES (?,?,?,?,?)",
            (donor_name, amount, datetime.now().strftime("%Y-%m-%d"), purpose, receipt_no)
        )
        conn.commit()
        return True, "Donation recorded successfully!"
    except sqlite3.IntegrityError:
        return False, "A donation with that receipt number already exists."
    finally:
        conn.close()


def get_donations(search=""):
    """Return donation records filtered by optional search text."""
    conn = get_connection()
    like = f"%{search}%"
    rows = conn.execute(
        "SELECT * FROM donations WHERE (donor_name LIKE ? OR purpose LIKE ?) ORDER BY id DESC",
        (like, like)
    ).fetchall()
    conn.close()
    return rows


def get_total_donations():
    """Return the sum of all donation amounts."""
    conn = get_connection()
    total = conn.execute("SELECT SUM(amount) FROM donations").fetchone()[0]
    conn.close()
    return total or 0.0


def delete_donation(don_id):
    """Delete a donation record by id."""
    conn = get_connection()
    conn.execute("DELETE FROM donations WHERE id = ?", (don_id,))
    conn.commit()
    conn.close()


# ─── Dashboard Statistics ────────────────────────────────────────────────────

def get_stats():
    """Return a dict of summary statistics for the dashboard."""
    conn = get_connection()
    stats = {
        "total_volunteers":    conn.execute("SELECT COUNT(*) FROM volunteers").fetchone()[0],
        "active_volunteers":   conn.execute("SELECT COUNT(*) FROM volunteers WHERE status='Active'").fetchone()[0],
        "total_beneficiaries": conn.execute("SELECT COUNT(*) FROM beneficiaries").fetchone()[0],
        "total_donations":     conn.execute("SELECT SUM(amount) FROM donations").fetchone()[0] or 0.0,
        "recent_volunteers":   conn.execute(
            "SELECT name, join_date FROM volunteers ORDER BY id DESC LIMIT 5"
        ).fetchall(),
        "recent_donations":    conn.execute(
            "SELECT donor_name, amount, date FROM donations ORDER BY id DESC LIMIT 5"
        ).fetchall(),
    }
    conn.close()
    return stats
