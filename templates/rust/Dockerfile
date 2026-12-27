FROM rust:1.100.1-slim-bookworm AS build
WORKDIR /src
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --locked

FROM debian:bookworm-slim
RUN useradd --system --uid 10001 --create-home bot && mkdir /data && chown bot /data
USER bot
WORKDIR /app
COPY --from=build /src/target/release/telegram-bot-rust /usr/local/bin/telegram-bot-rust
VOLUME ["/data"]
ENV DATABASE_PATH=/data/bot.sqlite3
ENTRYPOINT ["telegram-bot-rust"]
