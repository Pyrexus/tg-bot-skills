FROM golang:1.27.5-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY cmd ./cmd
RUN mkdir /data && chown 65532:65532 /data
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/telegram-bot ./cmd/telegram-bot

FROM gcr.io/distroless/static-debian12:nonroot
WORKDIR /app
COPY --from=build /out/telegram-bot /telegram-bot
COPY --from=build --chown=65532:65532 /data /data
VOLUME ["/data"]
ENV DATABASE_PATH=/data/bot.sqlite3
ENTRYPOINT ["/telegram-bot"]
