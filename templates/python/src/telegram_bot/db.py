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
            applied = {
                row[0] for row in connection.execute("SELECT version FROM schema_migrations")
            }
            for version, statement in self._migrations():
                if version in applied:
                    continue
                connection.execute(statement)
                connection.execute("INSERT INTO schema_migrations (version) VALUES (?)", (version,))

    @staticmethod
    def _migrations() -> list[tuple[int, str]]:
        return [
            (
                1,
                "CREATE TABLE IF NOT EXISTS users "
                "(user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)",
            ),
            (
                2,
                "CREATE TABLE IF NOT EXISTS star_payments "
                "(telegram_charge_id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, "
                "invoice_payload TEXT NOT NULL, total_amount INTEGER NOT NULL, currency TEXT NOT NULL, "
                "received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)",
            ),
            (
                3,
                "CREATE TABLE IF NOT EXISTS fruits "
                "(fruit_id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL, "
                "price_cents INTEGER NOT NULL CHECK(price_cents > 0), unit TEXT NOT NULL, "
                "available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0, 1)))",
            ),
            (
                4,
                "CREATE TABLE IF NOT EXISTS orders "
                "(order_id INTEGER PRIMARY KEY AUTOINCREMENT, buyer_user_id INTEGER NOT NULL, "
                "chat_id INTEGER NOT NULL, fruit_id INTEGER NOT NULL, fruit_name TEXT NOT NULL, "
                "quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 99), unit_price_cents INTEGER NOT NULL, "
                "status TEXT NOT NULL CHECK(status IN ('pending', 'confirmed', 'cancelled', 'fulfilled')), "
                "request_key TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, "
                "confirmed_at TEXT, cancelled_at TEXT, fulfilled_at TEXT)",
            ),
            (
                5,
                "INSERT OR IGNORE INTO fruits(fruit_id, name, description, price_cents, unit) VALUES "
                "(1, 'Apples', 'Crisp local apples', 250, 'kg'), "
                "(2, 'Bananas', 'Ripe bananas', 180, 'kg'), "
                "(3, 'Oranges', 'Juicy seasonal oranges', 220, 'kg')",
            ),
            (
                6,
                "CREATE TABLE IF NOT EXISTS moderation_actions (chat_id INTEGER NOT NULL, "
                "message_id INTEGER NOT NULL, target_id INTEGER NOT NULL, "
                "action TEXT NOT NULL CHECK(action IN ('/warn', '/clearwarnings')), PRIMARY KEY(chat_id, message_id))",
            ),
            (7, "CREATE INDEX IF NOT EXISTS moderation_by_target ON moderation_actions(chat_id, target_id, message_id)"),
        ]

    def warning_count(self, chat_id: int, target_id: int, command: str, message_id: int) -> int:
        with sqlite3.connect(self.path) as connection:
            if command in {"/warn", "/clearwarnings"}:
                connection.execute("INSERT OR IGNORE INTO moderation_actions VALUES (?, ?, ?, ?)",
                                   (chat_id, message_id, target_id, command))
            return connection.execute(
                "SELECT count(*) FROM moderation_actions WHERE chat_id = ? AND target_id = ? "
                "AND action = '/warn' AND message_id > (SELECT coalesce(max(message_id), 0) FROM moderation_actions "
                "WHERE chat_id = ? AND target_id = ? AND action = '/clearwarnings')",
                (chat_id, target_id, chat_id, target_id),
            ).fetchone()[0]

    def remember_user(self, user_id: int) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))

    def record_star_payment(self, user_id: int, payment: dict[str, object]) -> bool:
        charge_id = payment.get("telegram_payment_charge_id")
        payload = payment.get("invoice_payload")
        total_amount = payment.get("total_amount")
        currency = payment.get("currency")
        if not isinstance(charge_id, str) or not charge_id:
            raise ValueError("Telegram Stars payment charge ID is required")
        if not isinstance(payload, str) or not payload:
            raise ValueError("Telegram Stars payment payload is required")
        if not isinstance(total_amount, int) or isinstance(total_amount, bool) or total_amount < 1:
            raise ValueError("Telegram Stars payment amount is invalid")
        if not isinstance(currency, str) or not currency:
            raise ValueError("Telegram Stars payment currency is required")
        with sqlite3.connect(self.path) as connection:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO star_payments "
                "(telegram_charge_id, user_id, invoice_payload, total_amount, currency) "
                "VALUES (?, ?, ?, ?, ?)",
                (charge_id, user_id, payload, total_amount, currency),
            )
            return cursor.rowcount == 1

    def list_fruits(self) -> list[dict[str, object]]:
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(
                "SELECT fruit_id, name, description, price_cents, unit FROM fruits WHERE available = 1 ORDER BY fruit_id"
            )]

    def get_fruit(self, fruit_id: int) -> dict[str, object] | None:
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT fruit_id, name, description, price_cents, unit FROM fruits WHERE fruit_id = ? AND available = 1",
                (fruit_id,),
            ).fetchone()
            return dict(row) if row else None

    def create_order(self, buyer_user_id: int, chat_id: int, fruit_id: int, request_key: str, quantity: int = 1) -> int | None:
        if not 1 <= quantity <= 99:
            raise ValueError("Quantity must be between 1 and 99")
        if not request_key.strip():
            raise ValueError("An idempotency key is required")
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            fruit = connection.execute(
                "SELECT fruit_id, name, price_cents FROM fruits WHERE fruit_id = ? AND available = 1", (fruit_id,)
            ).fetchone()
            if fruit is None:
                return None
            existing = connection.execute("SELECT order_id FROM orders WHERE request_key = ?", (request_key,)).fetchone()
            if existing:
                return int(existing[0])
            cursor = connection.execute(
                "INSERT OR IGNORE INTO orders(buyer_user_id, chat_id, fruit_id, fruit_name, quantity, unit_price_cents, status, request_key) "
                "VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)",
                (buyer_user_id, chat_id, fruit["fruit_id"], fruit["name"], quantity, fruit["price_cents"], request_key),
            )
            if cursor.rowcount == 0:
                existing = connection.execute("SELECT order_id FROM orders WHERE request_key = ?", (request_key,)).fetchone()
                return int(existing[0]) if existing else None
            return int(cursor.lastrowid)

    def get_order(self, order_id: int) -> dict[str, object] | None:
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
            return dict(row) if row else None

    def set_order_status(self, order_id: int, status: str, *, actor_user_id: int | None = None, owner_id: int | None = None) -> bool:
        if status not in {"confirmed", "cancelled", "fulfilled"}:
            raise ValueError("Unsupported order status")
        if type(actor_user_id) is not int or actor_user_id <= 0:
            return False
        if status == "fulfilled" and (type(owner_id) is not int or actor_user_id != owner_id):
            return False
        # Check ownership and prior status in the same write, including under concurrent callbacks.
        guard = "status = 'confirmed'" if status == "fulfilled" else "status = 'pending' AND buyer_user_id = ?"
        parameters = (status, order_id) if status == "fulfilled" else (status, order_id, actor_user_id)
        with sqlite3.connect(self.path) as connection:
            timestamp_column = {"confirmed": "confirmed_at", "cancelled": "cancelled_at", "fulfilled": "fulfilled_at"}[status]
            result = connection.execute(
                f"UPDATE orders SET status = ?, {timestamp_column} = CURRENT_TIMESTAMP WHERE order_id = ? AND {guard}",
                parameters,
            )
            return result.rowcount == 1

    def list_orders(self, *, statuses: tuple[str, ...] = ("pending", "confirmed")) -> list[dict[str, object]]:
        placeholders = ",".join("?" for _ in statuses)
        with sqlite3.connect(self.path) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(
                f"SELECT * FROM orders WHERE status IN ({placeholders}) ORDER BY order_id LIMIT 10", statuses
            )]
