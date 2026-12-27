use rusqlite::Connection;
use std::{
    env,
    sync::{Arc, Mutex},
};
use telegram_bot_rust::{open_database, remember_and_count};
use teloxide::{prelude::*, utils::command::BotCommands};

#[derive(BotCommands, Clone)]
#[command(rename_rule = "lowercase", description = "Available commands:")]
enum Command {
    #[command(description = "start the bot")]
    Start,
    #[command(description = "show help")]
    Help,
    #[command(description = "count remembered users")]
    Count,
}

fn database_path() -> String {
    env::var("DATABASE_PATH").unwrap_or_else(|_| "./data/bot.sqlite3".to_owned())
}

async fn answer(
    bot: Bot,
    message: Message,
    command: Command,
    database: Arc<Mutex<Connection>>,
) -> ResponseResult<()> {
    let user_id = message.from.as_ref().map(|user| user.id.0);
    let result = tokio::task::spawn_blocking(move || {
        let connection = database.lock().ok()?;
        remember_and_count(&connection, user_id).ok()
    })
    .await;
    let Ok(Some(count)) = result else {
        eprintln!("database operation failed");
        return Ok(());
    };
    let text = match command {
        Command::Start => "Welcome. Send /help to see the demo commands.".to_owned(),
        Command::Help => Command::descriptions().to_string(),
        Command::Count => format!("Remembered users: {count}"),
    };
    bot.send_message(message.chat.id, text).await?;
    Ok(())
}

#[tokio::main]
async fn main() {
    let token = env::var("BOT_TOKEN").unwrap_or_default();
    let token = token.trim();
    if token.is_empty() || token == "replace-with-botfather-token" {
        eprintln!("BOT_TOKEN is required");
        std::process::exit(2);
    }
    let database = match open_database(&database_path()) {
        Ok(connection) => Arc::new(Mutex::new(connection)),
        Err(_) => {
            eprintln!("database setup failed");
            std::process::exit(1);
        }
    };
    let bot = Bot::new(token);
    let handler = Update::filter_message()
        .filter_command::<Command>()
        .endpoint(answer);
    Dispatcher::builder(bot, handler)
        .dependencies(dptree::deps![database])
        .enable_ctrlc_handler()
        .build()
        .dispatch()
        .await;
}
