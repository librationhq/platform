# Stale openings: prospective owned writer

T0/off-cliff exchange-only source candidate, not imported or executed. Candidate02 is selected for review; candidate01 is a preserved, unfrozen draft from the older canonical escalation parent. No tests or runtime instrument are included.

Root corrected the whole-file parent after candidate01 was written: selected v3 escalation `079cad9b…` preserves a newer `lock_stale_resolution` and the `resolve_stale_task(..., with_record=False)` path. Its `_clock_minutes`, `sweep_stale` and `_open` are byte-identical to the canonical investigation basis. Candidate02 keeps all four unaffected v3 functions byte-for-byte, including the human resolution and reading functions. The historical ENTRY-FINDING remains unchanged; this paragraph corrects the selected implementation parent, not the original opening diagnosis. Candidate01 is not selected or approved.

`sweep_stale` now requires explicit `write_dsn`. Before opening another connection it rejects a missing/blank DSN, closed/non-autocommit/non-idle legacy caller, or actual tenant mismatch. Original policy and candidate reads stay on that caller, with the same SQL, clock, arm ordering and payloads. One separate `psycopg.connect(write_dsn, autocommit=True)` is held for the pass. Every `_open` establishes its own actual tenant owner, then source-S before the task INSERT/card FK; the same idempotent task/staging/axis sequence follows. The real owner enforces the writer's clean baseline when an opening is attempted; an empty sweep is not proof of owner or fence readiness.

Counters increment only after `_open` exits its owner successfully; the result returns after the writer connection closes. Later refusal/commit/close failure propagates without claiming a completed sweep, while earlier committed openings stand. No transaction surrounds the whole sweep. No inherited tenant is cleared, no ownership marker is fabricated, and no context/query/route/provider is mocked. The worker passes its existing `draft_dsn` into the new required keyword; missing configuration is an organ error, not an unconfigured or zero result.

The SQL and eligibility behavior are unchanged: no source-currentness recheck, new clock, new waiting class, order guarantee within a query, paging/send change, or human-resolution policy. The separate human resolver still needs its own source-fence/owner integration before a combined deployment; preserving its newer source is not qualifying it. A staged event is not completed sealing or proof. Existing direct `_open` calls now need a clean writer checkout; an ambient caller is refused without resetting or rolling back its work.

## Finite caller inventory and adaptation obligations

Filename-only discovery was limited to `packages/spine` for `sweep_stale`, an escalation import, or qualified `escalation._open`, followed only by matching call/import spans in the seven resulting files. No root `tests/` directory exists. This is a static named-call inventory, not dynamic-call or repository-wide completeness.

- `packages/spine/worker.py:1089`: canonical worker call; this candidate changes only its selected captured successor. Integration must select both new worker and escalation together.
- `packages/spine/tests/test_stale_clock.py:132`: test helper needs explicit DSN; its direct `_open` at425 needs a clean writer connection. Its `beat` uses need deliberate DSN adaptation when this worker is selected.
- `packages/spine/tests/test_paging.py:81,267` and `packages/spine/tests/test_console_dispatch.py:852`: direct sweep calls need explicit DSN and compatible entry state. No tests were edited.
- `packages/spine/paging.py`: matching references are comments/docstrings, not calls. `packages/spine/api/console_api.py`: imports only the stale reader/resolver here, not this sweep. `packages/spine/escalation.py`: three internal `_open` calls are the captured functions changed in candidate02.

Caller records are binding evidence, not permission to edit those files. No generic callback, factory or optional legacy execution mode was introduced.

## Static preparation and remaining evidence

AST-only comparison proves every old `cur.execute` call/parameter unchanged. Sweep AST becomes identical after removing only the added entry validation/writer context, required keyword and writer argument substitution; `_open` becomes identical after restoring its original transaction wrapper and removing source entry. The worker beat normalizes after removing its single new keyword. Exact patches are generated from the named parents. These checks do not execute the target.

Independent source review and real ordinary-role PostgreSQL tests remain owed: three arms, actual source wait before task FK, idempotence, context and ambient refusal, new connection cleanup, and a later deferred failure preserving an earlier committed opening. A notice-arm success followed by waiting-card failure can establish prefix durability without inventing an order among unordered rows. Current Python/package closure is unavailable; this packet does not repair it or inherit earlier runtime passes. No landing, production, whole-worker or full escalation qualification.
