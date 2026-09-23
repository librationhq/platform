# Publication recovery preparation — proposed interface

T0/off-cliff exchange-only maker work, 2026-09-23. No product import, execution,
SQL application, selection, landing, Git or parked-package action is authorized
by this packet. Root approved this interface before source preparation. Source08
and Q5 candidate03/candidate02 evidence are the preserved baseline.

The existing evidence functions remain unchanged. The evidence successor adds
`ObservationCursor(recorded_at: aware datetime, observation_id: UUID)` and
`page_unpublished_fictional_observations(conn, tenant_id, scope_id, after=None,
limit=32) -> tuple[ObservationCursor, ...]`. It uses the existing scoped ordered
anti-join and exact paired keyset comparison. The original UUID-list API remains
available with its existing signature and behavior.

New alias `inference_observation_recovery` owns `PublicationRecovery` (one cursor,
scope binding, nonblocking mutex and custody of its own connection only when
cleanup is uncertain) and `sweep_fictional_publications(state, persistence_dsn,
tenant_id, scope_id) -> safe result dictionary`. No protected observation body,
receipt, DSN, extra durable queue or status ledger enters this state or result.
Result identities are original observation UUIDs; phases and error classes are
bounded, with no exception sentences or database content.

The fictional runtime gets a separate init-false publication state field. Its
existing receipt/round/lease owner is unchanged. Worker `_understand` invokes one
sweep before its existing RAM reconciliation and early return. Its existing count
dictionary is preserved; an optional invocation-owned status output lets `beat`
expose `inference_publication` separately. No public/card/send/health authority
changes and no second unbounded sweep are introduced.

One shared five-second monotonic budget covers discovery, per-item first read,
at most one same-ID publication, fresh uncertainty read and owned cleanup.
Each operation has a separate existing `_DeadlineConnection` and actual tenant
transaction. No owner starts after the budget expires. Mandatory socket cleanup
still runs on unwinding; a failed close retains only that exact connection and
prevents another owner until closure is confirmed. First process-control objects
survive secondary cleanup controls.

At most 32 items are visited per invocation. The cursor moves only after an
item's first connection attempt actually starts (including refusal/uncertainty),
never to a page's unvisited tail. End-of-range wraps the cursor so failed older
items and later commits below the cursor are revisited. Restart starts at the
beginning; publication is exact-ID idempotent. Cursor progress is scheduling,
never consumption, delivery, or a claim that durable debt disappeared.

The result distinguishes an empty scan snapshot, end of a scanned page, a full
page, exhausted budget, unavailable scan/cleanup, busy ownership and scoped
configuration refusal. Per-item outcomes distinguish already published, newly
published, confirmed after uncertainty, explicit refusal, read unavailability
and unconfirmed publication. No ongoing global drained assertion is made.

New source copies and disabled integration tests need independent review and an
exact finite runtime selection. Root owns combination with other candidates.
The responsible-human consumer, UI, delivery and timing acceptance remain open.
