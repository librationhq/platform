# Candidate03 — classify the newest claim's declared actor before routing

2026-09-19. T0 exchange-only preparation of a prospective T2 integrity cure.
No target import, test, SQL, database, provider or Git operation was performed.
This packet is ready for independent source review, not runtime-qualified or
approved for landing. Candidate02's producer review remains separate.

## Exact change and basis

Only `worker.py` changes from retention-candidate02; `worker.py.patch` is that
exact diff. `schema.sql` and `ratify.py` are byte-identical copies. Static AST
comparison finds only `_ratified_claims` and `_route_ratified` changed, with
`_declares_named_human` added and the shared metadata SQL constant replaced.
Imports, source-X ownership, route/draft writes and unrelated organ diagnostics
are unchanged.

The existing 0123 contract describes a named human's ratification. Public
`store/fold.py` lines 383–401 deliberately preserve an explicitly declared
machine actor so a consumer can refuse it. Candidate02's worker instead used
the claim literal alone. A newer machine-attributed claim could therefore
displace a human claim and still supply routing payload.

The shared lateral query now selects the actual greatest claim `seq`, with
actor metadata and without payload. Neither its WHERE clause nor its ordering
filters actors. Python then requires `actor_type == 'human'`, a string actor
reference and the existing `has_visible_character` predicate. An invalid newest
declaration defers the card; an older human event cannot substitute for it.
These are checks of the recorded declaration, **not proof of authentication,
seat membership or current case authority**.

The Python predicate is intentional. The SQL helper in migrations 0107/0109
rejects some mixed visible/control or bidi strings that this Python helper
accepts, and their Unicode classification is not equivalent. This cure does
not silently impose that stricter SQL rule or invent another actor vocabulary.

## Queue observation and owned use

The queue streams one ordered metadata statement. Each triaged candidate is
classified in that statement's snapshot: no folded claim is `unclaimed`; an
existing claim with unknown coverage, unresolved capture or an invalid newest
actor is `deferred_at_queue`; otherwise the first ten IDs are retained in
`created_at, card_id` order. The entire stream is consumed for truthful,
disjoint backlog counts. Invalid candidates cannot consume the ready window.

The query performs O(candidate-card) server/transfer work and holds at most ten
eligible IDs in the application list. It uses psycopg 3.3.4's default single-row
`Cursor.stream` mode; this is a source-inspected mechanism, not a measured
latency or memory claim. No actor-reference array, second queue snapshot or
payload transfer is needed. Counts already required a complete candidate scan;
this design adds per-candidate metadata transfer, which needs scale testing.

The generator is explicitly closed in `finally`, before any routing owner is
opened. The inspected psycopg implementation cancels/drains unfinished results
on close. Stream or classifier errors propagate before routing begins; no
partially selected queue is acted on. Actual transaction cleanup, failure
behavior and checkout reuse must still be exercised in the qualified runtime.

Inside the unchanged routing owner, actual source X is acquired before
`_ratified_claims`. That read rechecks the current triaged card, positive
coverage, unresolved source state and the actual newest actor. Deferred paths
return no claims and issue no payload query. Only an accepted identity permits
a second query for its exact tenant/card/event ID/sequence/literal payload.
Missing exact identity defers rather than selecting another event. This relies
on the existing X exclusion for supported source/card writers and the immutable
published event/outcome contracts; it does not qualify a whole publisher.
Queue observations and later owned deferrals remain separate counts.

## Required qualification

- Newest machine/AI, blank or invisible-only actor over an older valid human:
  deferred in both queue and owned read, no fallback and no payload/route/draft.
  Cover valid human references and the existing Python predicate's mixed
  visible/control behavior without substituting the SQL helper.
- More than ten invalid newest actors before at least twelve valid cards:
  the first ten valid IDs are selected in stable order; unclaimed, deferred and
  eligible populations remain disjoint, including no-claim pending sources.
- Coverage false, unresolved/quarantined/erased source and a queue-to-owner
  newer invalid publication: all existing holds remain effective; owned X
  prevents a supported writer from overtaking the metadata-to-payload interval.
- Instrument the owned queries to establish that ordinary deferred paths never
  request payload and that an accepted read uses only its exact reviewed event.
  Preserve current-card and exact identity loss behavior without fallback.
- Inject stream/classifier failure and explicitly close a partially consumed
  stream. Confirm no routing writes, no active result left behind, cleanup to
  idle through the surrounding owner/connection lifecycle, and reusable checkout.
  Exercise the selected real psycopg API and actual non-pipeline runtime path.
- Qualify actual role/RLS access to the projected actor columns and metadata
  predicate, the finite source-writer concurrency schedules, and realistic
  candidate populations. No role grant or caller lifecycle is changed here.

All inherited retention/source-capture limitations remain: no historical
completeness repair, initial coverage self-certification, quarantine discharge,
new literal, purge authority, retention duration, UI recovery policy, full fold
integration or P0 storage work. Schema and producer correctness still require
their own independent review and execution evidence. Source hashes and the
finite inspected psycopg implementation are recorded in `SOURCE-BINDINGS.json`.
