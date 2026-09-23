# Deterministic machine-tail contract tests — prepared, not run

T0/off-cliff, fictional exchange preparation. Five real-PostgreSQL test methods
are authored for the frozen `tail-candidate01/walk.py` helper, with the actual
route, criteria, draft, template, owned-transaction and source-fence code. The
same author made the tail implementation; these are **maker-authored regression
tests**, not independent implementation approval. Independent source/fixture
review and a separately reviewed complete runtime remain required.

| Case | Observable contract |
| --- | --- |
| Populated Assignment | Advance, route, snapshot, audience and draft commit together; highest-ranked entity alone is used; real urgency/safety fields and IDs agree; the helper's fresh connection is closed and the legacy context stays intact. |
| Zero recipients | Real assessment records zero, the discarded populated candidate is not included, and no audience or notice is inserted. |
| Routing exception | Actual unmatched graph relation commits `routing_exception` and its event, without assessment or draft. No human contact or assigned operator is claimed. |
| Late SQL and deferred COMMIT faults | Exact real trigger failures occur only after prior tail writes are visible inside the transaction. All observed tail rows/state roll back; the earlier completion ID/payload survives. Actual existing narrow recovery then advances only to unclaimed `triaged`, without adding completion, AI, route, snapshot or notice rows. |
| Duplicate concurrency | First helper visibly blocks on a notices relation read/write (not necessarily INSERT); second visibly blocks on that first session's source-X entry before advance. No partial advance/staging is committed. After release, the first succeeds and the second loses the unchanged advance CAS; there is only one complete tail. |

`fictional_claims` supplies only `leaf`, candidate `rank`/`entity_ref`, `urgency`
and `safety_adjacent`, using ordinary structural objects. This qualifies no
model output, parser, Pydantic contract, confidence gate or provider. The
preexisting completion is an administrative synthetic staging fixture, not a
pipeline run, immutable fold, current-pass identity or valid proof chain.
Graph/membership shapes derive from the bound earlier ratified-tail fixture;
all selected guards stay enabled. This suite never sends or approves a notice.

The final fixture uses the first **132 ordered SQL inputs** of the bound
case-access SQL-v2 manifest, excluding its old test fixture, then this packet's
`fixture.sql` (133 inputs). The shared role is the actual ordinary `spine_app`:
its isolated fictional password changes, and the already-used minimal fence
privileges are added. The two invoker trigger faults apply only to the exact
fixture card IDs, seat, synthetic tenant prefix and connection application
names. Their distinct error messages require successful earlier advance,
route, snapshot and audience writes; the deferred fault additionally requires
the notice and draft event. They create no product policy or trigger bypass.
Run only in a disposable isolated database; serial suite execution is required.

A future root-owned instrument must supply explicit admin/ordinary loopback
DSNs through `configure`, exact selected modules listed in `PREPARATION.json`,
and these bounded extractions (never import full walk/worker):

- `machine_tail_owner`: exact `_finish_machine_tail_owned` and
  `_advance_to_triaged` from tail walk `9cf0ab7b…`, retaining future annotations;
  real psycopg, selected tenant owner/guard/error, source-X, route, draft,
  Assignment and actual statespec `Base`, `CardState`, `actions` globals.
- `worker_recovery_owner`: exact `_require_draft_database`,
  `_recover_sealed_strand`, `_recover_sealed_strand_owned` from frozen recovery
  worker `142679e…`; real psycopg, same owner/guard/error, source-S, and the exact
  `machine_tail_owner._advance_to_triaged` object. The advance is byte-identical
  to the earlier canonical extraction. No `_understand`/queue/provider is loaded.
- Test module alias `machine_tail_contracts`; discover exactly five methods,
  run with zero skips, retain every failure. Module-object assertions check
  actual selected dependencies. The connection spy delegates to real psycopg;
  no owner, route, draft, cursor, SQL result or result object is replaced.

The root still owes the complete finite transitive import/schema manifest and
an intact authorized runtime. This preparation supplies no service runner,
port/container allocation, install or dependency repair. Worker threads have
unique application names, observed PostgreSQL blocker identities, bounded SQL
waits, joins and cancellation of only their own connections; the future parent
must also bound and dispose its owned process/service. Timeouts alone cannot
satisfy the concurrency assertions.

No target module has been imported; no test, SQL, provider, service or full
oracle has run. Static checks parse syntax, count five methods, bind finite
input bytes and exact extraction text only. Existing precursor tests and
source packets remain unchanged. Sticky/human/public-entry orchestration,
provider continuation/cancellation, counters, every caller migration, graph or
claim freshness, elevation/shield breadth, full source closure, release/lease
races, uncertain commit/close outcomes and waiting-clock operation remain
explicit later integration obligations. Recovery here proves only its narrow
state transition after a definite rollback, not automatic retry or completed
human responsibility. No landing/production/whole-platform claim follows.
