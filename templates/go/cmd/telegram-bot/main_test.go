package main

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"testing"

	"github.com/go-telegram/bot"
	"github.com/go-telegram/bot/models"
)

func TestOpenDatabaseMigrationsAreIdempotent(t *testing.T) {
	path := filepath.Join(t.TempDir(), "bot.sqlite3")
	database, err := openDatabase(path)
	if err != nil {
		t.Fatal(err)
	}
	defer database.Close()
	reopened, err := openDatabase(path)
	if err != nil {
		t.Fatal(err)
	}
	defer reopened.Close()
	var version int
	if err := database.QueryRow(`SELECT MAX(version) FROM schema_migrations`).Scan(&version); err != nil {
		t.Fatal(err)
	}
	if version != 1 {
		t.Fatalf("migration version = %d, want 1", version)
	}
}

func TestRememberUserUsesUniqueID(t *testing.T) {
	database, err := openDatabase(filepath.Join(t.TempDir(), "bot.sqlite3"))
	if err != nil {
		t.Fatal(err)
	}
	defer database.Close()
	replies := make(chan string, 2)
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if err := r.ParseMultipartForm(1024); err != nil {
			t.Errorf("parse sendMessage: %v", err)
		}
		replies <- r.FormValue("text")
		fmt.Fprint(w, `{"ok":true,"result":{"message_id":1}}`)
	}))
	defer server.Close()
	client, err := bot.New("test", bot.WithSkipGetMe(), bot.WithServerURL(server.URL))
	if err != nil {
		t.Fatal(err)
	}
	handle := makeHandler(database)
	for range 2 {
		handle(context.Background(), client, &models.Update{Message: &models.Message{
			From: &models.User{ID: 42}, Chat: models.Chat{ID: 42}, Text: "/count",
		}})
		select {
		case text := <-replies:
			if text != "Remembered users: 1" {
				t.Errorf("unexpected count response: %q", text)
			}
		default:
			t.Fatal("expected sendMessage")
		}
	}
	var count int
	if err := database.QueryRow(`SELECT COUNT(*) FROM users WHERE user_id = ?`, 42).Scan(&count); err != nil {
		t.Fatal(err)
	}
	if count != 1 {
		t.Fatalf("matching user rows = %d, want 1", count)
	}
}
