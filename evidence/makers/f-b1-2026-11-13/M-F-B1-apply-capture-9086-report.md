*Saved verbatim from the report of maker 9086 on F-B1; nothing below this line is added or removed.*

# Apply capture witness — source-only maker9086

Prepared 2026-11-12 for root and independent checker9071. Requested Sol/high; served model identity/effort was not directly observed. **UNRUN candidate; no runtime SAFE or acceptance claim.** No application imports, compilation, tests, Docker/DB/process/network probes, commits or publication were performed. Product clone was read only; writes were confined to execution and this report folder.

## Frozen candidate

- Current `execution/run_apply_isolated.py`: `1643fdb61fadc26eb6d1dc1a7a59d862f4c2f95f6d6708c09ac86e98d694de83`.
- Exact preserved `execution/run_apply_isolated-v3.py`: `c570702f7ecb068c90652ee0f997f3ebb142bb784f3e74a65d4ca9f3490379c9`.
- Complete `execution/apply-source-sha256.json`: `0b76f2c5ec65a15565326f9b30a67c2be10a8ecc1eb8023037bf711b1d1edabf`; 139 paths = db package, apply harness, bootstrap module, canonical SQL and all 135 current migrations.
- `FULL.diff`: `94275bf336a237224621222eef944487bba67c7d6e11e78192b8042e31b3646b`, exact candidate versus preserved V3. `SOURCE.sha256` freezes these artifacts, this report and auxiliary review/control inputs.

Read both review SOURCE-v1 reports whole, the whole adapter, actual harness run/psql/main capture/apply/return/finally seams, bootstrap module whole, and the prior control witness/aggregate whole. Both pre/post expected inventories now include executable `db/__init__.py`. The complete source pin JSON did not previously exist and is supplied here. Closed product artifact hashes still match the reviewed core manifest values.

## Real consumer witness prepared

One actual, unchanged `module.main()` invocation runs every existing assertion and probe. Before it, the adapter creates a unique private `apply-mutation-9086-*` directory under execution, copies each pinned migration without changing its name/bytes, verifies each source SHA, and points only `module.MIGRATIONS` at those copies. The wrapper calls the original actual `bootstrap.capture` exactly once and returns that original capture unchanged. After that capture, it changes only the private final migration by appending committed `CREATE TABLE public.apply_capture_mutation_9086 (witness integer)` SQL. This is an observable persistent effect if those changed bytes are submitted; it also violates the harness's existing non-global table RLS census.

The existing run seam hashes every actual postgres psql stdin buffer before forwarding it unchanged to the original run function and records its result. At normal final cleanup, after a successful final-migration submission, it requires exactly the captured migration SHAs in order, all successful, and checks the entire private input set: all original except that one changed final file. The real harness `psql` then queries PostgreSQL for mutation-table absence and the final ledger value; both must equal `t` and the original captured final SHA. `execution/apply-mutation-witness.json` records original input hashes, capture digest, changed final hash, mutation SQL hash, ordered actual stdin hashes/results, exact owned container ID and actual query output. Its presence alone does not establish full harness success or current-run identity; root must bind it to that run's ID/raw log/exit and archive it between runs.

No SQL, database or subprocess result is replaced. The bridge/canonical SQL and every harness assertion remain unchanged. Original SQL children keep their default 60s timeout; image/readiness/claim/cleanup bounds remain V3's. The extra real observation uses that same 60s psql bound. The mutated private-file bytes are derived only from the pinned final migration plus the hardcoded payload, so the adapter hash and 139-path manifest freeze all source inputs; private paths/hashes are generated and checked only during separately authorized execution.

## Lifecycle and prior evidence limits

The V3 no-initial-delete, atomic name claim, registered exact-ID deletion, deferred controlled INT/TERM during claim, journal enclosure and outer signal-protected fallback cleanup remain. Added witness verification is inside a try/finally that attempts exact-ID removal even if verification/query/evidence writing fails. Runs that fail before a successful final migration have no complete mutation witness; existing failure and cleanup proceed. TemporaryDirectory encloses input preparation plus the one main call and removes its own copied files on controlled exit. Its cleanup occurs before the outer fallback resource cleanup, which remains enclosed even if temporary-file cleanup fails.

Hard kill, daemon/admin loss, or Docker losing its reply before returning a registered ID still require root's explicit resource investigation; no name-based deletion is authorized. Hard kill can also leave the uniquely named private directory. Source reading cannot establish actual child/backend termination, real cleanup or runtime bounds.

The retained aggregate reports 5 V3 control cases passing on Python312 and Python314. Those results apply only to exact preserved V3, not this candidate. The existing control witness has an exact V3 SHA and exact one-statement enclosure contract; it will refuse this changed adapter. Claim/signal logic is retained, but the new hook and temporary-input enclosure require independent review and separately authorized applicable control/runtime verification. Nothing was rerun here. Actual public direct-script/API packaging remains separately owed; this import-based adapter does not satisfy it.
