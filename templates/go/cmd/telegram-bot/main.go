package main

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"log/slog"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"

	"github.com/go-telegram/bot"
	"github.com/go-telegram/bot/models"
	_ "modernc.org/sqlite"
)

const welcomeText = "Welcome. Send /help to see the demo commands."

func main() {
	token := strings.TrimSpace(os.Getenv("BOT_TOKEN"))
	if token == "" || token == "replace-with-botfather-token" {
		slog.Error("BOT_TOKEN is required")
		os.Exit(2)
	}
	databasePath := strings.TrimSpace(os.Getenv("DATABASE_PATH"))
	if databasePath == "" {
		databasePath = "./data/bot.sqlite3"
	}
	if err := os.MkdirAll(filepath.Dir(databasePath), 0o700); err != nil {
		slog.Error("database directory setup failed", "error", err.Error())
		os.Exit(1)
	}
	database, err := openDatabase(databasePath)
	if err != nil {
		slog.Error("database setup failed", "error", err.Error())
		os.Exit(1)
	}
	defer database.Close()

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	telegramBot, err := bot.New(token, bot.WithDefaultHandler(makeHandler(database)),
		bot.WithErrorsHandler(func(err error) {
			slog.Error("Telegram polling failed", "error_type", fmt.Sprintf("%T", err))
		}))
	if err != nil {
		slog.Error("Telegram client setup failed", "error_type", fmt.Sprintf("%T", err))
		os.Exit(1)
	}
	slog.Info("bot starting", "mode", "long_polling")
	telegramBot.Start(ctx)
	slog.Info("bot stopped")
}

func openDatabase(path string) (*sql.DB, error) {
	database, err := sql.Open("sqlite", path)
	if err != nil {
		return nil, err
	}
	database.SetMaxOpenConns(1)
	for _, statement := range []string{
		`CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)`,
		`CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)`,
	} {
		if _, err := database.Exec(statement); err != nil {
			database.Close()
			return nil, err
		}
	}
	if _, err := database.Exec(`INSERT OR IGNORE INTO schema_migrations(version) VALUES (1)`); err != nil {
		database.Close()
		return nil, err
	}
	return database, nil
}

func makeHandler(database *sql.DB) bot.HandlerFunc {
	return func(ctx context.Context, telegramBot *bot.Bot, update *models.Update) {
		message := update.Message
		if message == nil {
			return
		}
		if message.From != nil {
			if _, err := database.ExecContext(ctx, `INSERT OR IGNORE INTO users(user_id) VALUES (?)`, message.From.ID); err != nil {
				slog.Error("user persistence failed", "error", err.Error())
			}
		}
		text := strings.TrimSpace(message.Text)
		var reply string
		switch text {
		case "/start":
			reply = welcomeText
		case "/help":
			reply = "Commands: /start, /help, /count. This starter stores users in SQLite."
		case "/count":
			var count int
			if err := database.QueryRowContext(ctx, `SELECT COUNT(*) FROM users`).Scan(&count); err != nil {
				slog.Error("user count query failed", "error", err.Error())
				return
			}
			reply = "Remembered users: " + strconv.Itoa(count)
		default:
			if text != "" {
				reply = "You said: " + text
			}
		}
		if reply == "" {
			return
		}
		if _, err := telegramBot.SendMessage(ctx, &bot.SendMessageParams{ChatID: message.Chat.ID, Text: reply}); err != nil {
			if errors.Is(ctx.Err(), context.Canceled) {
				return
			}
			slog.Error("Telegram send failed", "error_type", fmt.Sprintf("%T", err))
		}
	}
}
