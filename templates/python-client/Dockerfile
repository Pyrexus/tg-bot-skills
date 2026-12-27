FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md requirements.lock ./
COPY src ./src
RUN pip install --no-cache-dir -r requirements.lock && pip install --no-deps .
RUN useradd --create-home --uid 10001 bot && mkdir -p /data && chown -R bot:bot /app /data
USER bot
ENV TELEGRAM_SESSION_PATH=/data/telegram-client DATABASE_PATH=/data/client.sqlite3
VOLUME ["/data"]
ENTRYPOINT ["telegram-client"]
