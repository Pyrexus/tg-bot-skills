use rusqlite::Connection;
use std::{error::Error, fs, path::Path};

pub fn open_database(path: impl AsRef<Path>) -> Result<Connection, Box<dyn Error>> {
    if let Some(parent) = path.as_ref().parent() {
        fs::create_dir_all(parent)?;
    }
    let connection = Connection::open(path)?;
    migrate(&connection)?;
    Ok(connection)
}

pub fn migrate(connection: &Connection) -> rusqlite::Result<()> {
    connection.execute_batch(
        "BEGIN IMMEDIATE;
         CREATE TABLE IF NOT EXISTS schema_migrations (
             version INTEGER PRIMARY KEY,
             applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
         );
         CREATE TABLE IF NOT EXISTS users (
             user_id INTEGER PRIMARY KEY,
             first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
         );
         INSERT OR IGNORE INTO schema_migrations(version) VALUES (1);
         COMMIT;",
    )
}

pub fn remember_and_count(connection: &Connection, user_id: Option<u64>) -> rusqlite::Result<i64> {
    if let Some(id) = user_id {
        let id = i64::try_from(id)
            .map_err(|error| rusqlite::Error::ToSqlConversionFailure(Box::new(error)))?;
        connection.execute("INSERT OR IGNORE INTO users(user_id) VALUES (?1)", [id])?;
    }
    connection.query_row("SELECT COUNT(*) FROM users", [], |row| row.get(0))
}
