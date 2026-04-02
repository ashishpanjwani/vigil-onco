import sqlite3
import json
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "vigil.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS survivors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            treatment_history TEXT NOT NULL,
            guardian_name TEXT,
            guardian_email TEXT,
            survivor_email TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS screening_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            survivor_id INTEGER NOT NULL,
            test_name TEXT NOT NULL,
            system TEXT NOT NULL,
            frequency_months INTEGER NOT NULL,
            due_date TEXT NOT NULL,
            last_completed TEXT,
            status TEXT NOT NULL DEFAULT 'current',
            rationale TEXT,
            guideline_ref TEXT,
            FOREIGN KEY (survivor_id) REFERENCES survivors(id)
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            survivor_id INTEGER NOT NULL,
            channel TEXT NOT NULL DEFAULT 'email',
            sent_at TEXT DEFAULT (datetime('now')),
            message_body TEXT,
            status TEXT DEFAULT 'sent',
            FOREIGN KEY (survivor_id) REFERENCES survivors(id)
        );
    """)
    conn.commit()
    conn.close()


def row_to_dict(row):
    return dict(row) if row else None


def parse_treatment(raw: str):
    try:
        return json.loads(raw)
    except Exception:
        return []
