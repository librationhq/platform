# Budget-only run01 — independent saved-outcome audit

**FAILED: eight methods passed; one method errored in the sealed-source budget reader. No budget-cohort qualification is established.**

2026-09-23; delegated T0/off-cliff audit of root's completed fictional runtime. This reviewer read/hash-checked saved evidence and selected source; no target import, SQL, test or Docker was executed. I authored the Q5 predecessor source, so this is an independent saved-outcome/instrument audit, not independent product approval of that source.

## Exact saved evidence

| `run01/` file | Bytes | SHA256 |
| --- | ---: | --- |
| `parent-results.json` | 166280 | `c7c7a64a76fcb17c77a0d2984db6c756015a20a56315f68eb051c9a3bfa84609` |
| `child-results.json` | 276346 | `ab65e5e9befc52d2110c334da5f4fa038ea95ba40bbb652665a724c47aff7179` |
| `tests.txt` | 4878 | `aa69f2f529d8b8552f34025d2c2b4a7702b91d886c3a6b7eb91bcb814d8f4642` |
| `child-terminal.txt` | 876 | `93f7d8ea7725e8fd720781455720ed0d94bc62730b6c4d2fa754eec1d02fa347` |

The three parent-recorded output hashes match the actual saved bytes. Recorded runner `c3d65d653fd4b491f7cd9e80fd2364c9f363efba959b5fef44f67f841c9ecb52` and selector `292567bea05969aec5967c310a9c70184da066ef4bf03cad9de34926f0b65035` are the exact approved enabling successor. Parent and child both say `passed: false`; child exit is 1. Test duration is 58.934 seconds, child elapsed 60.64321233308874, parent elapsed 89.1007107909536, within the unchanged 480/600-second main-work bounds. There is no timeout explanation for the error.

## What failed and what was reached

The selected `BudgetContracts.test_exact_replay_survives_policy_human_head_and_sealed_raw_cleanup` errored at `test_budget_v1.py:400`, inside `erase`, before its actual DELETE. Its first call to `read_fictional_budget_stop` entered the sealed-receipt branch and PostgreSQL raised `psycopg.errors.AmbiguousColumn`: `column reference "payload" is ambiguous`. The saved database context identifies `read_fictional_budget_stop(uuid,uuid,uuid,uuid,bigint,uuid)` line 27, at the proof predicate `proof.payload=payload-'_actor'`.

The exact selected `schema.sql`, SHA256 `1cff592d382ee72683a96141398be2243dfdd5a7247e270505626e95dcf7ecf3`, declares local `payload jsonb` at source line 244 and uses that unqualified name in the query over `spine.events proof` at line 276. The observed ambiguity is a product SQL name-resolution defect. Successful schema installation did not establish execution of this branch. This report preserves the failed selection and does not judge an unexecuted cure.

Before that failure, this method completed its assertions for the initial stop; changed cap/prices; newer same-card pass; withdrawn U1 qualification; actual human ratification and unchanged human card; exact pending-source replay and stored image; rejection/rollback of an unproven raw-source DELETE; and recovery of the original pending record after that rollback. The actual fold then returned zero quarantines and at least one sealed event, and the exact `FoldBinding` resolved to a sealed receipt. One actual fold entry is independently recorded under this test's original thread, tenant and connection, through the reviewed `_fold_owned`/`fold_unit` ancestry.

The later raw DELETE in `erase` was **not reached**. Neither were the subsequent post-cleanup replay/image comparison, retained-basis read, recorded-U1-gate assertion, final zero-run/attempt/result and unchanged-health/card checks, empty-raw check, or wrong-card receipt refusal. Fold success and an exact sealed receipt therefore do not prove the budget reader survives lawful raw cleanup.

## Remaining eight results and actual witnesses

All nine exact selected IDs appear once in the full test output and agree with the child/selector identities. Eight end `ok`; the named method ends `ERROR`. Counts are nine tests, zero assertion failures, one error, and zero skips, expected failures or unexpected successes. The last identity/scope test ran and passed after the error, rather than being skipped by an aborted suite.

The eight passing methods establish their actual selected assertions for exact NUMERIC/cap-boundary accounting with zero dispatch; missing-cap/nonfinite-price precedence; unavailable real pre-upgrade history; unsettled accounting without a new floor; both budget/population owner orders; rollback and fresh intent after proved rollback; actual lost-COMMIT-ACK recovery without repricing; and identity/scope/role/existing-population refusal. They remain partial cohort evidence, not a replacement for the failed method.

The terminal contains four actual `RATIFICATION_OBSERVATION` blocking witnesses, all with transaction-ID waits and the named owner in the blocker list:

| Schedule | Owner PID | Waiting PID |
| --- | ---: | ---: |
| `budget-population-run` | 1310 | 1311 |
| `budget-budget-run` | 1312 | 1313 |
| `budget-population-attempt` | 1314 | 1315 |
| `budget-budget-attempt` | 1316 | 1317 |

The actual-ACK-loss method also emits `BUDGET_UNIT` with actual commit, exact read, no repricing and zero provider calls. Its selected assertions check the real relay's exact tenant/card/pass/scope/generation/conclusion identity, one observed COMMIT, idle ReadyForQuery and dropped acknowledgment before the fresh direct read and unchanged-record replay. This is the selected completed-commit/lost-ACK witness; it does not resolve a still-live unknown earlier owner.

## Input identity, guards and cleanup

I matched all 86 actual loaded module origins/files/hashes and the parent's selected imports to the approved inventory; eleven package files are empty. The actual budget helper is `46e5bc23982c39ddda0995a9c5130c2877ff2786c66c44d01bebcda710aea547`, selected tests `16ec6c038fd454c8796e0a4d48121a175ba5edda7eccd6fe04c976114db09b08`, and relay `44f11d118a438f1815093865183833c9b42ce41bba4332485906ff9fdb3e3da3`. All 165 ordered applied SQL identities and current hashes match. Exactly 165 saved `psql` applications succeeded with `ON_ERROR_STOP=1` and no SQL stderr. Four initial readiness probes reported no response; the later probe accepted connections. No command timed out.

All 430 recorded runtime-file hashes match current bytes. The child records intact native/runtime/origin and public-CA identity checks, final host revalidation, no startup/runtime/input drift and no cache creation. These identity observations are not provider/TLS qualification.

There are exactly nine assembly entries, one per selected method, and eighteen correctly paired lifecycle start/stop entries. The sole fold entry matches its allowed method, thread, tenant and connection. `unit_entries_complete` is true. All 32 forbidden identities are present; forbidden calls, audit refusals and unit-scope violations are empty, with no scope overflow. The profile guard remained intact through cleanup; test profiles were restored; no unexpected or surviving test threads are recorded. The permitted relay/database scope remains numeric loopback 9891/9878; native libpq scope relies on the selected DSNs/runtime, not universal Python audit interception.

The parent records child reaping, no signals, no cleanup error and owned-container absence. Both saved inspections agree on exact container ID `33a4c6a3b3aaf1fd6343698d4d62d5b419681311df60a3d99b986d6212476b32`, generated owner/name, pinned image and sole loopback database mapping. The final commands successfully remove that exact owned ID and return an empty exact-name listing. The failure thus remains a genuine test error despite successful containment and cleanup.

## Consequence and limits

Preserve this failed run. A separately reviewed source correction and exact successor selection must earn a new outcome; this audit authorizes no rerun itself. Nothing here establishes successful sealed/raw-cleaned budget replay, pipeline/card/restart integration, persistent or unknown-owner recovery, broader Q5/F2 completion, performance, a landing or complete-platform acceptance. The eight passing methods and intact cleanup must not be summarized as a passing nine-test qualification.
