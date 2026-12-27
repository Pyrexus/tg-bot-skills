CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  unit TEXT NOT NULL,
  cents INTEGER NOT NULL CHECK (cents BETWEEN 1 AND 100000000),
  available INTEGER NOT NULL DEFAULT 1 CHECK (available IN (0, 1))
);

INSERT OR IGNORE INTO products (id, name, unit, cents) VALUES
  (1, 'Apples', 'kg', 250),
  (2, 'Bananas', 'kg', 180),
  (3, 'Oranges', 'kg', 220);

CREATE TABLE IF NOT EXISTS pickup_orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  request_id TEXT NOT NULL UNIQUE,
  buyer INTEGER NOT NULL,
  product_id INTEGER NOT NULL REFERENCES products(id),
  name TEXT NOT NULL,
  unit TEXT NOT NULL,
  cents INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'cancelled', 'fulfilled')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS pickup_queue ON pickup_orders(status, id);
