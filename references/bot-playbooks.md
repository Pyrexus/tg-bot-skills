# Common bot playbooks

Use only the playbook that matches the request. These are design prompts, not feature claims about every starter. Check the generated project's README and tests before describing a feature as supported.

## Store and marketplace

Keep product catalog, prices, stock, orders, payment state, and fulfillment separate. Authorize catalog changes, calculate totals on the server, make checkout idempotent, and store a durable receipt before fulfillment. Telegram digital goods must use Telegram Stars. External gateways such as Razorpay may be used for physical goods or real-world services, with signed server-side payment verification. Read `references/database-selection.md`, `references/safety-and-quality.md`, and the payment provider's current official docs.

## AI chatbot

Define the provider, model, data handling, maximum prompt/output, per-user rate, timeout, cost boundary, context retention, and cancellation behavior. Keep each provider behind one small interface. Stream only when the provider and runtime can cancel work safely. Use a private owner-only local model for the starter's Ollama mode. Gemini and xAI/Grok integrations are experimental until a generated adapter is tested against their current official APIs. Read `references/ai-providers.md`.

## Games and RPGs

Treat game state as server-owned. Define player/session boundaries, action validation, turn order, state expiry, restart behavior, and concurrency rules before writing handlers. Keep callback payloads short and opaque, verify that the acting user is allowed to make the move, and apply a turn exactly once. Use a database when progress must survive restarts. Decide whether random results must be auditable. Never imply an external random source is certified when it is not.

## Group moderation and administration

Verify the bot's current administrator rights and the caller's authority on every privileged action. Respect group privacy mode, handle anonymous administrators carefully, acknowledge callbacks, deduplicate updates, and use an audit record for destructive actions. Add per-group rate limits and an appeal or undo path where the feature needs one. Read `references/safety-and-quality.md` and `templates/python/README.md` for the tested moderation example's scope.

## Appointments and reservations

Treat bookings as durable, concurrency-sensitive state. Define timezones, service durations, business hours, capacity, cancellation, and owner controls. Recheck and reserve availability atomically, and only confirm after the durable state transition succeeds. A deposit for a real-world service needs a compatible external payment provider with verified server-side notifications. Read `references/booking.md` before implementation.

## Scheduled reminders and maintenance

Separate periodic background work from a user choosing an appointment slot. Prefer native scheduler features for short idempotent jobs when their timezone, delay, missed-run, overlap, and retry behavior match the request. Store user-specific due times durably and define recovery after missed ticks or restarts. Route work requiring long execution, stronger delivery guarantees, or heavy processing to a queue or long-running host. Read `RESEARCH/hosting.md` and verify current host limits.

## File transfer

Clarify whether the bot receives, forwards, transforms, or stores files. Then use `references/media.md` to choose the method and transport. Enforce size, type, access, retention, storage, and processing-time limits. Prevent path traversal, do not expose local file paths, and avoid public download URLs unless the user explicitly wants them and the storage policy supports them.

## Button and click-driven bots

Choose inline keyboards for actions attached to a message, reply keyboards for persistent input shortcuts, and rich-message buttons when the user asks for rich blocks and the selected client supports them. Keep callback data compact and validated, acknowledge every callback, derive outcomes from server state, and apply state changes idempotently. Use visual styles by meaning and preserve a classic fallback when required. Do not implement artificial engagement, click fraud, or unsolicited mass actions.

## Study and reuse

For a nontrivial bot type, search for two or three actively maintained repositories that implement similar logic. Check the upstream repository, recent releases or commits, documented API/library compatibility, and license. Inspect architecture and behavior only to learn patterns. Do not paste code or old presentation patterns. Prefer the user's requested rich/classic/hybrid UI, use current Telegram docs for API behavior, and record any reused dependency or attribution requirement in the generated README. If no maintained reference exists, say so and rely on official docs plus a tested implementation.

## Unlisted bot types

Decompose the request into Telegram capabilities, runtime work, state, external services, security boundaries, and user-visible flows. Search the feature index, then official Telegram docs, the selected dependency's upstream docs/releases, and reliable sources. Build the feature-specific modules and tests in the project. If the platform cannot do the requested behavior, explain the exact limit and offer the closest working behavior.

## Telegram-specific optional capabilities

Treat inline mode, Business connections, managed or guest bot arrangements, and multiple UI languages as explicit feature requirements. Verify the current Bot API update types, BotFather settings, ownership/permission rules, and selected library/client support. For multilingual UI, keep strings in a translation catalog and test a default plus at least one requested locale. Mark a capability experimental when its end-to-end behavior is not covered by a test.
