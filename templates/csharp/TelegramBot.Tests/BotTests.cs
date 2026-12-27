using TelegramBot;
using Xunit;
using Microsoft.Data.Sqlite;

namespace TelegramBot.Tests;

public sealed class BotTests
{
    [Fact]
    public void PersistsUsersAcrossRestartAndRejectsNewerSchema()
    {
        var path = Path.Combine(Path.GetTempPath(), $"{Guid.NewGuid()}.sqlite3");
        const long userId = 5_000_000_123L;
        try
        {
            new Database(path).RememberUser(userId);
            new Database(path).RememberUser(userId);
            var settings = new SqliteConnectionStringBuilder { DataSource = path, Pooling = false };
            using (var connection = new SqliteConnection(settings.ToString()))
            {
                connection.Open();
                using var command = connection.CreateCommand();
                command.CommandText = "SELECT COUNT(*), MIN(user_id), (SELECT COUNT(*) FROM schema_migrations) FROM users";
                using (var row = command.ExecuteReader())
                {
                    Assert.True(row.Read());
                    Assert.Equal(1, row.GetInt32(0));
                    Assert.Equal(userId, row.GetInt64(1));
                    Assert.Equal(1, row.GetInt32(2));
                }
                command.CommandText = "INSERT INTO schema_migrations(version) VALUES (2)";
                command.ExecuteNonQuery();
            }
            Assert.Throws<InvalidOperationException>(() => new Database(path));
        }
        finally { File.Delete(path); }
    }

    [Fact]
    public void RejectsPlaceholderToken() => Assert.Throws<ArgumentException>(() => new BotClient("replace-with-botfather-token"));

    [Fact]
    public void RejectsMissingEnvironmentValue() => Assert.Throws<InvalidOperationException>(() => Program.RequiredEnv("MISSING_TEST_VALUE"));
}
