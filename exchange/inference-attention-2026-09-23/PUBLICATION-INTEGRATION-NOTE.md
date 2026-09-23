# Minimal durable observation-publication integration

2026-09-23 · `/root/whole_pass_independent_review` · T0/off-cliff static investigation only. No product, test, SQL or runtime changes. Basis: selected source08 (pipeline candidate07 and worker candidate04), Q5 candidate03 SQL and unchanged candidate02/evidence.py. This proposes integration, not authority, implementation or qualification.

The durable work list already exists: scoped `inference_attempt_observations` rows lacking `inference_observation_publications`. No additional queue/table, observation UUID, wire call, reconstructed final snapshot or health sample is needed.

The current seams leave three distinct gaps:

- Pipeline `_retain_receipt` retains only an unconfirmed terminal or late-observation write. A receipt whose terminal and late observation both committed is not in that RAM map.
- `_reconcile_receipt` lines 264–304 legitimately exits after its first exact read finds both existing rows. Publication placed only inside `write=True` will never run for that case, including a lost write-ack whose row already exists.
- Worker `_understand` lines 501 onward returns immediately on live recovery debt, and card recovery enumerates current unfinished heads. Neither is a durable observation scan. A finished, superseded or human-owned card and a restarted process with an empty receipt map still need their committed historical observations published.

The smallest reliable foundation is a separate bounded publication sweep at `_understand` entry, independent of whether its runtime has RAM debt or pending cards. It uses the runtime's explicit fictional scope and tenant and the configured ordinary runner DSN. Terminal/late persistence reconciliation keeps its existing meaning and owner. A second bounded publication opportunity after reconciliation can include observations just recovered on this beat before a backpressure return; otherwise they must remain explicitly eligible for the next beat/restart. This is a latency choice to verify against the eventual consumer requirement, not permission to claim immediate publication.

Do not condition the sweep on `fictional_recovery_status(runtime)` being nonempty. Do not put it solely in `_reconcile_receipt`'s write arm. Do not infer that an empty RAM owner means all durable publication work is drained. It is also unnecessary to retain a fully persisted protected receipt merely to remember an unpublished durable row. Keep publication pending/refusal outcomes separate from terminal/late uncertainty and thread/lease recovery; otherwise the new mechanism can accidentally change existing transport backpressure or falsely clear it.

Reusable interfaces already present in `candidate02/evidence.py`:

| Operation | Existing interface and meaning |
| --- | --- |
| Bounded discovery | `list_unpublished_fictional_observations(conn, tenant_id=UUID, scope_id=UUID, limit=32)`; admits only integer limits 1–100, ordinary fictional role, actual tenant admission and explicit scope. Returns exact original observation UUIDs ordered by recorded time/UUID. |
| Exact historical lookup | `read_fictional_publication(conn, tenant_id=UUID, observation_id=UUID)`; validates observation scope even if publication is absent. `None` means no association in that read, not no original wire activity. |
| Exact idempotent publication | `publish_fictional_observation(conn, tenant_id=UUID, observation_id=UUID)`; SQL locks the original attempt, constructs the event from retained facts and uses observation UUID as staging UUID. Existing immutable association returns unchanged. |
| Fold evidence | `observation_receipt(...)`; uses the existing exact fold binding. Pending, sealed, quarantined and unavailable are distinct from responsible-human receipt or delivery. |

Each scan/read/write must own a short `tenant_transaction` and source admission, using the existing bounded `_DeadlineConnection` for this fictional scope. Enumeration is nonbinding metadata. Publish each selected UUID in a separate transaction, so one failed identity cannot roll back other successes or create a multi-card lock-order dependency. Keep publication outside open card/pass/attempt owners, the live wire, profile callbacks and the fold/publisher chain lock. The existing SQL does historical scope checks without requiring current model qualification or current pass head; preserve that property. Production wrappers still refuse, and the unit fixture grants are not production deployment grants.

Use a shared finite sweep deadline plus the existing page bound, checking before each new owner. The existing five-second recovery-owner allowance is a concrete reusable candidate, not a new provider clock; its adequacy must be measured. Thirty-two independent five-second waits are bounded but could postpone every later beat organ for 160 seconds, so a row cap alone is insufficient for useful operational boundedness. Do not quietly alter the product's 6/30 clocks or current cleanup guarantees.

Failure states should be truthful and content-free:

- Confirmed exact association: publication complete, even if raw staging was later lawfully cleaned. Never reconstruct staging or resend after an association exists.
- Missing association after a successful scoped read: eligible for exact same-ID publication; SQL independently rechecks and serializes a concurrent publisher.
- Unknown write/COMMIT/close: retain `publication_unconfirmed`; use a fresh short exact read, and if necessary a later same-ID idempotent publication. A failed read is not proof of absence. No new observation identity or model call.
- Explicit structural/scope refusal from the exact helper: bounded refused identity plus safe error class/phase; do not turn arbitrary SQL/transport errors into a policy verdict or copy database sentences/payloads into beat logs.
- Scan unavailable or deadline/page exhausted: report unavailable/incomplete, not zero work. Controls propagate unchanged after owned cleanup; catch ordinary exceptions only for per-item progress. Do not broaden shutdown recovery in a way that masks the first process-control exception or closes another owner's connection.
- Existing publication whose fold receipt later becomes unavailable: retained publication remains complete; delivery/receipt recovery is a separate duty, not authority to republish.

One concrete limitation remains in the existing scan API: it has no continuation key. Persistently refused oldest rows filling the page can starve later observations on every beat. Continuing after a single failed row within a page is necessary but does not solve that page-level case. Qualification must include a full poison page plus a later valid row; if sustained fairness is required, extend this same bounded scan with an exact `(recorded_at, observation_id)` continuation and periodic wrap, rather than introducing another durable queue or evicting failed evidence. Restart can safely rescan from the beginning because publication is exact-ID idempotent. That extension and cursor semantics are not implemented or proven here.

Minimum integration witnesses: already-stored observation with a receipt that reconciles on its first read; fully committed late receipt never retained in RAM; restart with no RAM debt and a completed/superseded/human-owned pass; one live unresolved receipt alongside a different publishable observation; real publication COMMIT-ACK loss; concurrent exact publication; scoped refusal plus later valid progress/page fairness; controls with bounded cleanup; and unchanged no-extra-POST/no-health/no-card-change/no-duplicate-event assertions. Queue-basis retention, the absent attempted-use producer and responsible-human consumption/delivery remain separate essential integration work.

Fairness clarification after root's review direction: keyset progress must follow entries actually visited, including a refused identity or an uncertain publication write, rather than advancing only after success. Unvisited entries must not be skipped when the shared wall budget expires. Wrap is required both to retry old failures and to discover transactions that commit later with keys below the current cursor. Advancing the scheduling cursor never means that the failed observation was consumed, published or delivered; bounded failure identities remain visible and the immutable unpublished query remains the source of debt. This is a small extension to the existing ordered query, still requiring its own implementation and actual poison-page/wrap/late-commit witnesses.
