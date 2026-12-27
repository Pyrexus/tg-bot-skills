from __future__ import annotations

import sqlite3
from pathlib import Path


class Database:
    def __init__(self, path: str) -> None:
        self.path = Path(path)

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations "
                "(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            applied = {row[0] for row in connection.execute("SELECT version FROM schema_migrations")}
            if any(version > 1 for version in applied):
                raise RuntimeError("Database schema is newer than this starter")
            if 1 not in applied:
                connection.execute(
                    "CREATE TABLE IF NOT EXISTS processed_messages "
                    "(message_id INTEGER PRIMARY KEY, peer_id INTEGER NOT NULL, processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
                )
                connection.execute("INSERT INTO schema_migrations(version) VALUES (1)")

    def remember_message(self, message_id: int, peer_id: int) -> bool:
        with sqlite3.connect(self.path) as connection:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO processed_messages(message_id, peer_id) VALUES (?, ?)",
                (message_id, peer_id),
            )
            return cursor.rowcount == 1
