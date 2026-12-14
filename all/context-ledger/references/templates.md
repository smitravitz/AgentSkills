# Ledger file templates

Copy the template for the file being created. Replace every `<...>` placeholder; delete sections that would stay empty. The examples describe an invented order-processing service.

## INDEX.md

```markdown
# Agent context ledger

Read this file first, then only the files the task needs. Run `ledger_check.py` to see which are stale.

| File | Covers | Read when |
|---|---|---|
| architecture.md | Services, queues and data flow for order processing | Touching more than one service |
| invariants.md | Idempotency, money units, ordering guarantees | Changing writes, retries or amounts |
| decisions.md | Why the queue, the schema and the retry policy are as they are | Proposing a redesign |
| ruled-out.md | Fixes and designs already tried and why they failed | Before any fix or redesign |
| glossary.md | Domain terms | Meeting an unfamiliar term |
| open-questions.md | Unverified beliefs and how to settle them | Planning investigation |
```

## architecture.md

```markdown
---
covers: Components and data flow of order processing
sources: [src/api/, src/worker/, src/queue.py]
verified_at: <commit>
---

# Architecture

## Components
- **API** (`src/api/orders.py:create_order`): validates and enqueues; never writes orders directly.
- **Worker** (`src/worker/apply.py:apply`): the only writer to the orders table.

## Flow
1. `create_order` → `queue.publish("orders", event)` with a fresh `event_id`.
2. Worker consumes, calls `apply(event)`, acknowledges only after commit.

## Non-obvious couplings
- `src/api/refunds.py` reads the worker's dedupe table to reject duplicate refunds.
```

## invariants.md

```markdown
---
covers: Rules that must hold, and what breaks if they don't
sources: [src/worker/apply.py, src/money.py]
verified_at: <commit>
---

# Invariants

- **`apply()` is idempotent on `event_id`.** Enforced by the unique key on `dedupe.event_id` (`migrations/0007.sql`). Retries depend on it; removing it double-charges.
- **Amounts are integer minor units**, except `export/api.py`, which emits decimals for a partner format.
```

## decisions.md

```markdown
---
covers: Design choices, their reasons and the alternatives rejected
sources: [src/queue.py, src/worker/]
verified_at: <commit>
---

# Decisions

- **At-least-once queue plus idempotent worker**, not exactly-once delivery: the broker cannot do exactly-once across the database commit. Rejected: two-phase commit (no broker support).
```

## ruled-out.md

```markdown
---
covers: Approaches tried and why they failed
sources: [src/worker/, src/auth/]
verified_at: <commit>
---

# Ruled out

- **Client-side token caching to cut auth calls**: breaks refresh after rotation (`src/auth/token.py:88` assumes a fresh token per request). Tried at <commit>.
- **Raising worker concurrency above 8**: deadlocks on `orders_pkey` under load test `tests/load/burst.py`.
```

## glossary.md

```markdown
---
covers: Domain terms and their meaning in this project
sources: [src/]
verified_at: <commit>
---

# Glossary

- **Settlement**: the nightly batch that moves captured payments to payouts; not the same as capture.
```

## open-questions.md

```markdown
---
covers: Unverified beliefs and how to settle them
sources: [src/]
verified_at: <commit>
---

# Open questions

- Does `export/api.py` ever receive refunds? Settle by: search the partner logs for negative amounts, or ask the user.
```
