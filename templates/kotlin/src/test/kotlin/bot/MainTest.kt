package bot

import kotlin.test.Test
import kotlin.test.assertFailsWith
import kotlin.test.assertEquals
import kotlin.test.assertTrue
import java.nio.file.Path
import java.sql.DriverManager
import org.junit.jupiter.api.io.TempDir

class MainTest {
    @Test fun persistsUsersAcrossRestartAndRejectsNewerSchema(@TempDir directory: Path) {
        val path = directory.resolve("db/bot.sqlite3").toString()
        val userId = 5_000_000_123L
        Database(path).rememberUser(userId)
        Database(path).rememberUser(userId)
        DriverManager.getConnection("jdbc:sqlite:$path").use { connection ->
            connection.createStatement().use { statement ->
                statement.executeQuery("SELECT COUNT(*), MIN(user_id), (SELECT COUNT(*) FROM schema_migrations) FROM users").use {
                    assertTrue(it.next())
                    assertEquals(1, it.getInt(1))
                    assertEquals(userId, it.getLong(2))
                    assertEquals(1, it.getInt(3))
                }
                statement.execute("INSERT INTO schema_migrations(version) VALUES (2)")
            }
        }
        assertFailsWith<IllegalStateException> { Database(path) }
    }

    @Test fun rejectsPlaceholderToken() {
        assertFailsWith<IllegalArgumentException> { BotClient("replace-with-botfather-token", 2) }
    }

    @Test fun rejectsMissingEnvironmentValue() {
        assertFailsWith<IllegalStateException> { requiredEnv("MISSING_TEST_VALUE") }
    }
}
