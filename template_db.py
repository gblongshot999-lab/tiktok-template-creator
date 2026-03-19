"""Database for saved templates — SQLite storage."""

import sqlite3
import os
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "templates.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS saved_templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            template_type TEXT NOT NULL,
            config JSON NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_template(name, category, template_type, config):
    conn = get_connection()
    conn.execute(
        "INSERT INTO saved_templates (name, category, template_type, config) VALUES (?, ?, ?, ?)",
        (name, category, template_type, json.dumps(config)),
    )
    conn.commit()
    conn.close()


def get_templates(category=None):
    conn = get_connection()
    if category:
        rows = conn.execute("SELECT * FROM saved_templates WHERE category = ? ORDER BY updated_at DESC", (category,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM saved_templates ORDER BY updated_at DESC").fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        d["config"] = json.loads(d["config"])
        result.append(d)
    return result


def get_template_by_id(template_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM saved_templates WHERE id = ?", (template_id,)).fetchone()
    conn.close()
    if row:
        d = dict(row)
        d["config"] = json.loads(d["config"])
        return d
    return None


def update_template(template_id, name, config):
    conn = get_connection()
    conn.execute(
        "UPDATE saved_templates SET name = ?, config = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (name, json.dumps(config), template_id),
    )
    conn.commit()
    conn.close()


def delete_template(template_id):
    conn = get_connection()
    conn.execute("DELETE FROM saved_templates WHERE id = ?", (template_id,))
    conn.commit()
    conn.close()


init_db()
