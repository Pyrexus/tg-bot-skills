FROM php:8.3-cli-bookworm
RUN php -r 'if (!extension_loaded("curl") || !extension_loaded("pdo_sqlite")) exit(1);'
WORKDIR /app
COPY src ./src
RUN useradd --create-home bot && mkdir -p data && chown -R bot:bot /app
USER bot
VOLUME ["/app/data"]
CMD ["php", "src/main.php"]
