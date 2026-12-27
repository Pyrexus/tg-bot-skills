package bot;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.sql.DriverManager;
import java.sql.SQLException;
import static org.junit.jupiter.api.Assertions.*;

class MainTest {
    @Test void persistsUsersAcrossRestartAndRejectsNewerSchema(@TempDir Path directory) throws Exception {
        String path = directory.resolve("db/bot.sqlite3").toString();
        long userId = 5_000_000_123L;
        new Database(path).rememberUser(userId);
        new Database(path).rememberUser(userId);
        try (var connection = DriverManager.getConnection("jdbc:sqlite:" + path);
             var statement = connection.createStatement()) {
            try (var row = statement.executeQuery("SELECT COUNT(*), MIN(user_id), (SELECT COUNT(*) FROM schema_migrations) FROM users")) {
                assertTrue(row.next());
                assertEquals(1, row.getInt(1));
                assertEquals(userId, row.getLong(2));
                assertEquals(1, row.getInt(3));
            }
            statement.execute("INSERT INTO schema_migrations(version) VALUES (2)");
        }
        assertThrows(SQLException.class, () -> new Database(path));
    }

    @Test void rejectsPlaceholderToken() {
        assertThrows(IllegalArgumentException.class, () -> new BotClient("replace-with-botfather-token", 2));
    }

    @Test void rejectsMissingEnvironmentValue() {
        assertThrows(IllegalStateException.class, () -> Main.requiredEnv("MISSING_TEST_VALUE"));
    }
}
