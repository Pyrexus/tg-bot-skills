FROM ruby:3.3-slim
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libsqlite3-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY Gemfile Gemfile.lock ./
RUN bundle config set without test && bundle install
COPY telegram_bot.rb main.rb ./
RUN useradd --create-home bot && mkdir -p data && chown -R bot:bot /app
USER bot
VOLUME ["/app/data"]
CMD ["bundle", "exec", "ruby", "main.rb"]
