# Appointment and reservation bots

Read this guide for appointments, service reservations, rentals, consultations, or other time-slot booking. A customer choosing a time is normal request handling, not a recurring background job. Add a separate scheduler only for reminders, expiry cleanup, or other work that must run without an incoming update.

## Define the product rules

Confirm the services and durations, business timezone, opening hours, breaks, buffers, booking horizon, minimum notice, capacity, cancellation policy, and owner/admin actions. If a user request leaves a decision open, ask only for details that affect these rules. Keep Telegram display times localized, while storing timezone-aware instants and the business timezone used to create the slot. Test daylight-saving transitions for affected regions.

## Make reservation state reliable

- Compute availability from current configuration and durable reservations. Recheck it inside the transaction that creates the booking.
- Prevent overlapping reservations transactionally. A prior availability query or a button click is not a reservation. Use database constraints, locking, or another provider-supported atomic mechanism appropriate to capacity and resource type.
- Keep explicit states such as `pending`, `confirmed`, `cancelled`, and `expired`. Make confirmation and callback handling idempotent.
- If checkout is part of the flow, use a bounded, expiring hold and release it after timeout or verified failure. Do not mark a booking paid from a return URL, button click, or client-supplied status.
- Persist bookings before telling the customer they are confirmed. Define cancellation, rescheduling, duplicate updates, restart recovery, retention, migration, and backup behavior.
- Check admin authority for schedule changes and privileged cancellation. Notify the owner only after the state transition succeeds.

## Deposits and other payments

Determine whether the purchase is a Telegram digital good/service or a real-world good/service. Telegram digital sales use Stars. A real-world appointment or service deposit uses a compatible external provider, selected for the user's country and currency. Verify provider notifications server-side, use idempotency keys, and persist payment and booking states separately. Read `references/safety-and-quality.md` and the provider's current official payment docs before implementation.

## Test what matters

At minimum, test two users racing for the same capacity, duplicate confirmation callbacks, payment success/failure/retry, expired holds, restart recovery, timezone conversion, daylight-saving boundaries where relevant, cancellation/rescheduling, and owner permission checks. For bilingual or multilingual UI, test every requested locale plus a defined fallback. A local database test does not establish that a live payment provider or Telegram deployment works.

There is no universal booking implementation in the starter templates. Build the selected business rules in the user's project and report the exact behavior covered by tests. Do not describe a saved request or deposit flag as a confirmed reservation or a charged payment.
