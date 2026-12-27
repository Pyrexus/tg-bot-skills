FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish TelegramBot.csproj -c Release -o /publish
FROM mcr.microsoft.com/dotnet/runtime:10.0
WORKDIR /app
COPY --from=build /publish .
ENV DATABASE_PATH=/data/bot.sqlite3
VOLUME ["/data"]
ENTRYPOINT ["dotnet", "TelegramBot.dll"]
