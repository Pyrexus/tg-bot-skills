package bot;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.nio.file.Files;
import java.nio.file.Path;

public final class Database {
    private final String url;

    public Database(String path) throws java.io.IOException, SQLException {
        Path file = Path.of(path).toAbsolutePath();
        Files.createDirectories(file.getParent());
        this.url = "jdbc:sqlite:" + file;
        migrate();
    }

    private Connection connect() throws SQLException { return DriverManager.getConnection(url); }

    private void migrate() throws SQLException {
        try (Connection connection = connect(); var statement = connection.createStatement()) {
            connection.setAutoCommit(false);
            try {
                statement.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)");
                int version;
                try (var result = statement.executeQuery("SELECT COALESCE(MAX(version), 0) FROM schema_migrations")) {
                    result.next();
                    version = result.getInt(1);
                }
                if (version > 1) throw new SQLException("Database schema is newer than this bot");
                if (version == 0) {
                    statement.execute("CREATE TABLE users (user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)");
                    statement.execute("INSERT INTO schema_migrations(version) VALUES (1)");
                }
                connection.commit();
            } catch (SQLException error) {
                connection.rollback();
                throw error;
            }
        }
    }

    public void rememberUser(long userId) throws SQLException {
        try (Connection connection = connect(); var statement = connection.prepareStatement("INSERT OR IGNORE INTO users(user_id) VALUES (?)")) {
            statement.setLong(1, userId);
            statement.executeUpdate();
        }
    }
}
