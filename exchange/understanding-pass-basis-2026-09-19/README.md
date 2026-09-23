# Retained understanding pass — prospective component

T0 off-cliff preparation for a prospective T2 integrity change. The accepted
PROPOSAL-v2.md supersedes the initial four-table proposal. These sources and
nine database methods are prepared, not executed or landed. No schema number,
production privileges, provider access, model qualification or activation is
claimed. Independent source/test review and a separately reviewed bounded
database instrument remain required.

The component keeps three relations: a mutable monotonic card head, immutable
started passes containing captured source IDs/revisions, and one immutable
conclusion/map per pass. An optional immutable `ai_runs.understanding_pass_id`
binds the newly inserted observation directly to its pass in the existing
record_step transaction. There is no duplicate run ledger. Multiple genuine
observations can remain under one pass/step; the conclusion explicitly names
the selected run IDs. Legacy calls keep NULL association and cannot enter an
exact pass conclusion.

The basis copies no report prose, model output, graph labels or content hash.
It retains the actual report/receipt/DEK revisions, ancestry, graph node IDs
and taxonomy leaf IDs used by capture. No stored source-currentness or
authorization clearance is created. This is trusted internal producer
provenance, not authentication of arbitrary application-role SQL: the actual
reviewed INSERT path supplies the association, while SQL checks exact
tenant/card/pass and run-source consistency. A caller-constructed object or a
declared producer name is not a new authority grant.

## Integration interface

Select the whole module as `packages.spine.understand.pass_basis`. All functions
take a connection then keyword-only arguments. UUID fields require actual UUID
objects. Every result remains pending the caller's outer transaction commit.

- `begin_pass(conn, tenant_id, card_id, captured)` returns
  `PassHandle(tenant_id, card_id, pass_id, generation)`. `captured` is the exact
  CapturedInputs type or None for an explicitly unavailable attempt. Commit the
  new head before any provider call; failure to capture must not revive an old
  complete head. Root's pipeline owns capture/start/card-CAS atomicity.
- `runs.record_step(..., pass_handle=None)` preserves the existing parse,
  metering and stage transaction. A supplied handle travels in the actual
  ai_runs INSERT. Late or stale observations remain with their original pass.
- `assert_current_effect(conn, pass_handle)` locks/rechecks the actual head and
  returns bool. It does not qualify inputs or grant card authority.
- `finish_pass(conn, pass_handle, run_refs, literal, payload, route,
  conclusion_id)` owns the actual existing-literal staging INSERT/RETURNING
  and exact immutable conclusion/map. It returns
  `PendingConclusion(staging_id, current, source_status)`.
- `read_current_pass_basis(conn, tenant_id, card_id)` returns
  `CurrentPassBasis(status, handle, staging_id, run_refs, route,
  receipt_status, literal)`. `run_refs` is a sorted tuple of (step, UUID).
  A newer incomplete head is returned as incomplete; no earlier pass is used.

All storage entry points require a clean actual typed tenant owner, acquire
source admission before card/head locks and keep them through outer commit.
Actual run recording retains its existing source-write owner. Current-source
comparison takes the one captured taxonomy release row FOR UPDATE NOWAIT
after admission, then reads leaves in a fresh statement. A 55P03 is not caught:
the caller must unwind the whole short owner, releasing tenant X, before any
bounded fresh-owner retry with the original pass/map/conclusion identity and
without repeating providers. There is one release per pass; sorting multiple
release locks is unnecessary in this interface.

An existing pipeline_degraded/triage_review payload with a nonempty build_failed
records error history without taking the global taxonomy lock and returns
source_status unavailable. A later reader recomputes factual source status;
that same degraded history can have current source inputs. This is not a
successful pipeline verdict. Consumers must check exact literal, route, map,
receipt and their own required claims/qualification. In particular root's
worker recovery additionally requires pipeline_completed; a current source
status alone never grants routing. Unavailable capture accepts only an empty
map and that degraded human-error conclusion, and can never gain run
association or a current captured basis.

Repeated finalization must match the original UUID, literal, complete payload,
map and route against actual pending or sealed source. Quarantine, erased
pending payload, unknown binding, or changed intention refuses; there is no
restaging or automatic recovery. The original source is reserved within its
tenant even if pending raw data is deleted. The invoker/RLS guard deliberately
does not claim global raw-UUID reservation: another tenant may reuse an erased
raw UUID, but cannot satisfy the original tenant-bound receipt. Global UNIQUE
on retained conclusion staging_id prevents a second retained conclusion, not
all other-literal raw use in another tenant.

The source guard runs after raw unique-key arbitration and requires READ
COMMITTED for new staging identities. All admitted raw writers consequently
need SELECT on the new conclusion metadata within their tenant. This is a
real compatibility obligation, not a silent privilege grant. New relations
force RLS, reject history mutation/truncation, and revoke default app/PUBLIC
privileges. The disposable fixture grants exact ordinary-role rights,
including lock-related UPDATE columns and a separate eraser/race role. Runtime
role seating and all affected producer composition still require qualification.

## Prepared finite checks

tests/PREPARATION.json pins 16 complete modules (four actual empty package
files), the first 132 existing schema inputs plus this schema and two actual
fixtures (135 SQL inputs), the qualified runtime, and nine exact test IDs on
proposed loopback port 9870. The corrected capture v4 module supplies only
setup/helpers; its ten methods are not rerun or counted here. Its v3 report
priority correction and v4 integer-cast correction are retained unchanged.

The nine methods exercise actual ordinary-role run insertion and association,
legacy NULL exclusion, pending/sealed exact retry via the actual publisher,
erasure, newer unavailable/incomplete heads, map splicing and mutation refusal,
source changes without self-invalidation, real insert and deferred COMMIT
faults, taxonomy NOWAIT owner unwind and reverse actual blockers, late-run
and new-head ordering, and pending identity reuse commit/rollback schedules.
Blocker evidence is pg_blocking_pids plus PostgreSQL Lock state, not sleeps.
Thread connections are bounded, cancelled and joined. Raw erasure is done by
explicit ordinary fictional roles; spine_app receives no DELETE grant.

This suite does not exercise orchestration, provider calls, worker heartbeat,
card jurisdiction, HTTP authentication, model accuracy, whole retention,
checkpoint proof, real data or public acceptance. Root separately owns all
pipeline deadline/error/final effects, worker recovery and walk-tail guards.
The fixture has NULL intake receipts and tests source mechanics rather than
claiming an authentic intake history. BEGIN helpers and RETURNING values do
not prove COMMIT; the deferred failure test specifically preserves that limit.
