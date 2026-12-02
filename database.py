import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("reviews.db")


def connect():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY, requirement TEXT NOT NULL, plan TEXT NOT NULL,
        cases TEXT NOT NULL, saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    return conn


def save(requirement, plan, cases):
    with closing(connect()) as conn, conn:
        return conn.execute("INSERT INTO reviews(requirement, plan, cases) VALUES (?, ?, ?)",
                            (requirement, json.dumps(plan), json.dumps(cases))).lastrowid


def history():
    with closing(connect()) as conn:
        return conn.execute("SELECT id, requirement, saved_at FROM reviews ORDER BY id DESC").fetchall()


def load(review_id):
    with closing(connect()) as conn:
        requirement, plan, cases = conn.execute(
            "SELECT requirement, plan, cases FROM reviews WHERE id = ?", (review_id,)).fetchone()
    return requirement, json.loads(plan), json.loads(cases)
