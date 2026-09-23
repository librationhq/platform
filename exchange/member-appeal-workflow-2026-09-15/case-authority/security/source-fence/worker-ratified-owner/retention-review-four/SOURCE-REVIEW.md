# Independent source review — retention candidate 03 consumer

2026-09-19 · `/root/dispatch_db_runner`. T0/off-cliff review of a prospective T2 correction. I authored none of the retention source. Only this report was written; no target import, test, SQL, Docker, dependency action, Git, product mutation, private or parked-package access occurred.

**PASS for finite consumer qualification preparation.** No material logic defect was established in the newest-actor check, payload gate, queue ordering or count changes by this static review. One server-cost claim exceeds the evidence and is narrowed below. This is not a runtime readiness, complete authority, recovery-policy or landing verdict.

## Frozen inputs

Under `worker-ratified-owner/retention-candidate03/`:

| File | Verified SHA-256 |
|---|---|
| `worker.py` | `c0941fd7aec81fb741b64389eb386755214d247ec6fefcc9bbafd8c32127f219` |
| `SOURCE-BINDINGS.json` | `927a5bb903703e87063a968eb0b208f87f7f075f6f1a526121ec15b6f3488bfd` |
| `README.md` | `731b12a88f3ed0f95f5b042d2b5f21af828f7ef3f706b84d3f4fa036a859de71` |
| `worker.py.patch` | `cf920b1d65529fbe179c2e350c3de9946afcfbc9a3ce8fe6915581d292d4324f` |
| `schema.sql` | `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be` |
| `ratify.py` | `80d372bd03f02376a95f19d6b8b142bcf97ba9628fb0301464fd02df649ddf9b` |

I read the full patch, README/bindings, changed functions and unchanged routing owner; the selected psycopg `Cursor.stream` and `_stream_send_gen`/`_stream_fetchone_gen` implementations; and the named 0107/0109 predicate definitions. The preceding producer review supplied the full selected source-capture schema, source-X interface, public 0123/0002 contracts and exact-origin 0128/fold reading; their hashes remain verified. All candidate-declared input/output hashes match. Stdlib AST/diff inspection independently confirms exactly two existing function changes, one added predicate, the declared constant replacement, unchanged imports and byte-identical schema/producer. No target code was imported.

## What the correction establishes statically

1. **Newest means newest.** `_RATIFICATION_LATEST_SQL` takes greatest claim `seq` without filtering actor type or reference. Both queue and owned consumer use it. `_declares_named_human` applies the existing Python visibility predicate to a string reference and requires `human`. A newer machine, AI, blank or invisible declaration therefore cannot expose an older human claim as the current one. This classifies the recorded declaration; it does not authenticate the actor or establish current seat/case authority.
2. **No payload on the ordinary deferred branch.** The first owned query selects card/capture/event identity and actor metadata only. Unknown coverage, unresolved sources and invalid newest actors return with `claims=None` before the payload query. An accepted identity permits one query bound to the same tenant, card, event ID, sequence and literal. Exact identity absence defers, with no fallback. The fetch is protected-claim access; metadata projection alone does not create a database privilege boundary against arbitrary SQL by the same role.
3. **The two-statement read has a stated, coherent dependency.** The unchanged `_route_ratified_owned` acquires actual source X before calling this reader, within a typed tenant transaction. X excludes the supported new claim/card writers and coverage invalidation; event/outcome immutability protects the accepted identity. X does not magically stop publication of every existing raw source. Instead, any captured unpublished predecessor makes the first metadata read unresolved and thus ineligible. Once that read is eligible in a genuinely covered population, the selected exact-origin contract leaves no pending captured source able to publish a newer event in the gap. This argument depends on the actual capture/publisher/coverage invariants and supported caller order, not merely a marker or a prior queue snapshot. Those dependencies remain unexecuted here.
4. **Queue counts and selection remain distinct.** One ordered statement emits each triaged candidate once. No folded claim increments `unclaimed`, including first-only pending sources; a claim with unknown coverage, unresolved capture or an invalid newest actor increments `deferred_at_queue`; only eligible IDs enter the first-ten list. Invalid early cards cannot consume that window. The full stream is consumed after ten IDs to finish backlog counts. Later owned deferrals remain separate observations, and success counters still follow completed owner calls.
5. **Metadata failure cannot act on a partial queue.** The routing loop starts after the stream loop, its `finally: rows.close()`, and cursor exit. SQL, row decoding, classification or close failure escapes before opening the first routing owner. There is no per-row exception handler that turns partial enumeration into a usable queue. The actual psycopg generator defaults to single-row mode, rejects pipeline mode and attempts cancellation/draining when closed with an ACTIVE result. Its cleanup catches some errors and is best effort; source inspection does not prove an IDLE, healthy or reusable connection after every fault. The unchanged caller lifecycle and actual runtime must establish that result or discard the connection.

The choice of the Python visibility predicate is supported by the public source: SQL 0107/0109 additionally rejects some controls or bidi characters mixed into otherwise visible text. Substituting that SQL helper would silently strengthen this consumer's existing declaration rule. No such rule change occurs here.

## Evidence limit and required qualification

**P2 evidence wording: total server work is not established as O(cards).** The worker comment and README use that bound. The source proves one result row per candidate and at most ten retained eligible IDs. The server also performs correlated latest-event/source-history work and ordering; its cost depends on history sizes, indexes and the plan. Row streaming does not bound sorting memory, event-search work, actor-reference length or wall time. The supported wording is “one metadata row per candidate, with server cost requiring measurement.” This does not require a different algorithm before obtaining evidence, but a linear server-cost claim must not be carried forward as proven.

Finite runtime obligations for this consumer are:

- Exact ordinary-role cases for valid, machine/AI, blank, invisible-only and mixed visible/control references, with an older valid event behind each invalid newest event. Observe both queue and owned outcomes, no fallback, no payload statement on defer and no route/draft writes. A deny-payload fixture can establish the deferred path; admitted paths still need the real payload privilege and payload binding.
- More than ten invalid early cards followed by at least twelve eligible cards, tied creation times and separate no-claim/unknown/unresolved populations. Prove exact ordered first ten, disjoint snapshot counts and distinct queue-to-owner deferral counts. Keep first-only pending cards classified as unclaimed under the existing contract.
- Both queue-to-owner and metadata-to-payload schedules: newer invalid publication before ownership, supported new claim/card mutation/coverage invalidation behind owned X, and an existing pending source publishing while the reader runs. Measure actual blockers and committed results. The pending-source schedule must never use an older claim after an unresolved observation. Test absence of exact identity without a fallback claim; any fixture that suppresses immutable data visibility must disclose that mechanism.
- Actual psycopg stream failure after several rows, classifier failure, explicit early close and normal complete exhaustion, using the selected non-pipeline API. Confirm zero routing writes before complete enumeration, no active results after successful cleanup, and either safe checkout reuse or explicit connection disposal after cleanup failure. Use bounded cancellation/deadlines rather than assuming `close()` cannot stall.
- Actual RLS and column/function grants for actor metadata, shared capture predicate and accepted payload access. No ordinary role gains coverage-enable, witness mutation or historical-repair authority through this correction. Test cross/null tenant and insufficient-grant refusals.
- Representative and stress populations with varied per-card event/source histories: inspect query plans and measure time to first row, full scan time, server/client memory, transferred metadata and effect on the worker beat. The ten-ID cap alone is not a responsiveness claim.

The prior schema and producer qualification obligations remain separate. This source correction addresses the previously missing consumer actor-declaration check; it does not establish complete authenticated authority. Pending founder recovery/discharge choices, historical completeness, metadata purpose/retention, full publisher integration, operator recovery surfaces, role seating and deployment remain unqualified. The unrelated function-local dispatch dependency gaps do not change this finite source verdict or become qualified by it.

SOURCE REVIEW PASS — CONSUMER CORRECTION PREPARATION ONLY; NO EXECUTION OR LANDING VERDICT
