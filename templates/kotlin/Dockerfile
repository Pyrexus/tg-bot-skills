FROM eclipse-temurin:17-jre
WORKDIR /app
COPY build/install/telegram-kotlin-bot/ /app/
ENV DATABASE_PATH=/data/bot.sqlite3
VOLUME ["/data"]
ENTRYPOINT ["/app/bin/telegram-kotlin-bot"]
