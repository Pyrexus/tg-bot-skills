use telegram_bot_rust::{migrate, open_database, remember_and_count};

#[test]
fn migrations_preserve_users_and_run_once() {
    let connection = open_database(":memory:").unwrap();
    assert_eq!(remember_and_count(&connection, Some(42)).unwrap(), 1);
    migrate(&connection).unwrap();
    let versions: i64 = connection
        .query_row("SELECT COUNT(*) FROM schema_migrations", [], |row| {
            row.get(0)
        })
        .unwrap();
    assert_eq!(versions, 1);
    assert_eq!(remember_and_count(&connection, None).unwrap(), 1);
}

#[test]
fn count_includes_the_current_user_once() {
    let connection = open_database(":memory:").unwrap();
    assert_eq!(remember_and_count(&connection, None).unwrap(), 0);
    assert_eq!(remember_and_count(&connection, Some(42)).unwrap(), 1);
    assert_eq!(remember_and_count(&connection, Some(42)).unwrap(), 1);
    assert_eq!(remember_and_count(&connection, Some(1 << 40)).unwrap(), 2);
    assert!(remember_and_count(&connection, Some(u64::MAX)).is_err());
}
