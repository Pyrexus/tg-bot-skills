# Database selection

Choose storage from the bot's data and runtime. Users should not need to name a database. Ask only when they must keep an existing provider, have a compliance/region requirement, or need a decision that materially changes cost or operations. State the selection, why it fits, and how to migrate or back it up.

## Defaults

| Bot and runtime | Default | Use it for | Keep in mind |
|---|---|---|---|
| No durable state | None | Stateless commands and callbacks | Do not add a database just because the bot uses Telegram. |
| One Python process on a VPS or container | SQLite | Small bots, preferences, low-volume catalogs | Store the file on a persistent volume, back it up, use migrations, and run one writer process. Move to PostgreSQL before multiple instances or sustained concurrent writes. |
| VPS/container with multiple replicas or commerce state | PostgreSQL | Orders, inventory, payments, subscriptions, and concurrent writes | Use a managed service when operations/backup/restore are not owned by the team. Keep migrations and test restore procedures. |
| Light Cloudflare Worker with relational state | D1 | Bot-owned tables and transactions using the Workers binding | Configure the D1 binding and migrations. Use `batch()` for a grouped atomic unit and verify provider limits against the current plan. |
| Cloudflare Worker with an existing PostgreSQL/MySQL service | Hyperdrive plus a supported database driver, or a provider's edge-compatible client | Reusing a database already operated by the user | Hyperdrive is a connection path and pool, not a database. Verify the specific driver, protocol, TLS, transaction mode, and provider region before generation. |
| Cloudflare per-entity coordination | Durable Objects with SQLite storage | One room, chat, user, or workflow requiring serialized state | This is an actor/state-coordination model. Do not choose it for a general relational catalog by default. |
| Small globally cached key/value data | Cloudflare KV | Feature flags, cached lookup data, infrequently changed configuration | Reads can be briefly stale across locations. It is not a relational transaction store or a payment/order ledger. |
| Telegram Serverless with relational state | Built-in SQL database | Durable bot-owned records and migrations | Use the platform schema and migrate commands. The documented database does not support foreign keys. |
| Telegram Serverless small keyed state | Built-in KV | Small per-key preferences or idempotency markers | Values are at most 64 KB, keys 1–128 characters, and TTL at most 30 days. Request consistent reads only when needed because those reads are rate-limited. |
| Disposable derived data | Cache | Recomputable response fragments and short-lived acceleration | Cache entries may be evicted. Never use cache as the only copy of an order or payment state. |
| Images, documents, exports, and other large blobs | Object storage such as R2 or the chosen provider's object store | Binary file content | Store object keys, ownership, content type, checksum, and lifecycle metadata in SQL. |
| Naturally nested, document-shaped data | MongoDB Atlas | Data whose primary access patterns fit documents and document queries | Telegram update JSON alone is not a reason to choose MongoDB. Check indexes, transactions, backups, and runtime-compatible clients. |
| Cache, rate limits, short-lived coordination | Redis | Fast expiring values and counters | Persistence and eviction vary by service and configuration. Keep durable business records in a system of record. |

## Managed database choices

- **PostgreSQL** is the default portable managed relational database for concurrent production bots. It provides constraints and transactions for related records such as orders, inventory, and payments.
- **Supabase** is managed PostgreSQL with additional services. Treat it as PostgreSQL for schema/migrations. For serverless clients, select a supported pooler mode and respect connection limits.
- **Neon** is managed/serverless PostgreSQL. Use its documented serverless driver or pooled connection mode that matches the deployment runtime. Account for database wake-up behavior and the selected plan.
- **Turso/libSQL** is SQLite-compatible distributed/edge SQL. Choose it when the SQLite model is desired with a remote/edge deployment. Use an HTTP-compatible client in edge runtimes and define replica synchronization behavior.
- **MongoDB Atlas** is a managed document database. Choose it when document queries are the natural domain model, not just because Telegram payloads are JSON.
- **MySQL/MariaDB** are reasonable when the user already runs them or an application integration requires them. PostgreSQL remains the default recommendation for a new transactional bot.

Names such as Supabase, Neon, and Turso describe hosted products or compatibility layers. They do not remove the need to choose a schema, migrations, backup/restore, and an application driver.

## Decision checks

Before selecting storage, evaluate all of these and summarize the decisive ones in plain language.

1. **Data shape**. Relational rows and constraints, flexible documents, keyed values, ephemeral cache, or binary objects.
2. **Durability**. Whether data may be recomputed, deleted, or lost. Orders, payment receipts, and inventory need a durable system of record.
3. **Concurrency and consistency**. Number of bot processes, write contention, cross-region visibility, transaction requirements, and idempotency.
4. **Latency and location**. Where webhook handlers and users run, and whether an edge-compatible driver is available.
5. **Portability and lock-in**. SQL portability, provider-specific APIs, export format, data ownership, and exit path.
6. **Migrations**. Versioned, idempotent migrations, schema deployment order, rollback/forward-fix behavior, and migration tests.
7. **Backups and retention**. Automated backup policy, restore point, retention, recovery owner, and a tested restore path.
8. **Cost and limits**. Current plan quotas, storage, reads/writes, connection limits, egress, backup cost, and growth. Verify from the provider's official docs instead of hardcoding a stale free-tier promise.
9. **Runtime compatibility**. Package/binary availability, HTTP vs TCP support, connection pooling, secrets, and supported binding/SDK APIs.

## Upgrade and migration rules

- Start with the smallest database that meets the stated durability and concurrency needs. Explain the trigger for upgrading.
- Preserve stable IDs and timestamps. Use explicit schema versions and forward migrations. Do not copy provider-specific query code into handlers.
- For commerce, use SQL as the system of record. Keep payment fulfillment idempotent and store provider charge identifiers uniquely.
- Moving from SQLite to PostgreSQL requires adapting SQL syntax, types, locking, and deployment secrets. Test the data copy and restore before switching production traffic.
- Moving between D1, Telegram Serverless SQL, Supabase, Neon, and Turso is not automatically transparent. Export data, review provider-specific SQL and limits, then run migrations and integration tests against the destination.
- KV, Redis, and cache must not quietly become the only durable source of business state. Store large files in object storage and relational metadata in SQL.

## Runtime-specific selection

Cloudflare Workers default to D1 for lightweight relational bot state. KV is for globally cached keys. Durable Objects are for per-entity serialized coordination. R2 is for files. For an existing Postgres/MySQL service, choose Hyperdrive only after verifying the actual driver and protocol. Provider HTTP drivers such as Neon or Supabase may also fit, but must be tested in the selected Worker runtime.

Telegram Serverless defaults to its built-in SQL database for durable relational state. Use its KV for small keyed state and its cache only for disposable values. Its tasks can run immediately or up to 24 hours later, but run once and do not automatically retry. Use a VPS/container or an explicit retry-capable queue for heavy work or delivery guarantees that exceed those semantics.

## Official documentation checked on 2026-12-27

- Telegram Serverless database, KV, cache, tasks, and schedules: <https://core.telegram.org/bots/serverless/>
- Cloudflare storage choices: <https://developers.cloudflare.com/workers/platform/storage-options/>
- Cloudflare database connectivity: <https://developers.cloudflare.com/workers/databases/connecting-to-databases/>
- SQLite use cases and limits: <https://www.sqlite.org/whentouse.html>
- PostgreSQL concurrency control: <https://www.postgresql.org/docs/current/mvcc.html>
- PostgreSQL transaction isolation: <https://www.postgresql.org/docs/current/transaction-iso.html>
- Supabase Postgres connections: <https://supabase.com/docs/guides/database/connecting-to-postgres>
- Neon serverless driver: <https://neon.com/docs/serverless/serverless-driver>
- Turso TypeScript SDK: <https://docs.turso.tech/sdk/ts/reference>
- MongoDB Atlas: <https://www.mongodb.com/docs/atlas/>
- Redis documentation: <https://redis.io/docs/latest/>
- Cloudflare R2: <https://developers.cloudflare.com/r2/>

