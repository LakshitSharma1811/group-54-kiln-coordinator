"""Store synthetic records and session state in one SQLite database."""
import json
import sqlite3
from pathlib import Path


def connect(path):
    db = sqlite3.connect(path, timeout=3)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY, spec TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS batches(id TEXT PRIMARY KEY, data TEXT NOT NULL,
                                           released INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, focus TEXT, pending TEXT, awaiting TEXT);
    """)
    catalog = json.loads(Path(__file__).with_name("catalog.json").read_text())
    with db:
        for table, column in [("profiles", "spec"), ("batches", "data")]:
            db.executemany(f"INSERT OR IGNORE INTO {table}(id,{column}) VALUES(?,?)",
                           [(key, json.dumps(value)) for key, value in catalog[table].items()])
    return db
