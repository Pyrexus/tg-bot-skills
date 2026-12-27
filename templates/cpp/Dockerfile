FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends g++ cmake make libcurl4-openssl-dev libsqlite3-dev nlohmann-json3-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY CMakeLists.txt ./
COPY include ./include
COPY src ./src
COPY tests ./tests
RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build && ctest --test-dir build --output-on-failure
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends libcurl4 libsqlite3-0 ca-certificates && rm -rf /var/lib/apt/lists/* && useradd --create-home bot
WORKDIR /app
RUN mkdir data && chown bot:bot data
COPY --from=build /src/build/telegram_bot /usr/local/bin/telegram_bot
USER bot
VOLUME ["/app/data"]
CMD ["telegram_bot"]
