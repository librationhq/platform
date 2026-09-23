# Terminal-meter run01: failed, evidence preserved

**The exact reviewed run failed.** All 22 selected methods ran: 20 completed cleanly, two methods each had one subcase error, with zero assertion failures or skips. Both errors were real graph-fixture INSERT refusals; they do not establish a terminal-product defect, and they leave the affected obligations incomplete. This report audits saved evidence only. I did not rerun targets, import them, execute SQL/Docker/network operations or alter source, tests or the launcher.

I authored none of the terminal product changes, these tests/compatibility successors, relay, new SQL fixture or instrument. I previously authored unchanged retained-pass/helper and fixture ancestry. This is an independent audit of the actual new composition and evidence, not a self-review of those earlier subjects.

## Exact execution and evidence

The root reported consumed session `42559`. Saved parent and child both record `passed=false`; child exit code is 1. Tests took 100.047 seconds, child 101.442052 seconds and parent 123.102624 seconds, within the unchanged 240/360-second limits.

| Artifact | SHA-256 |
| --- | --- |
| `run_db-enabled.py` | `20c4a72984cd3a9204fc51ef958ad4032cd60013febf50d87362b3de2bed8bba` |
| `SELECTION-enabled.json` | `4d5592f73fa64180d3bb8c4871bb5a5178fafc1cc7a9fb77975fc45efd86d162` |
| `enable.patch` | `4e207011f068810b32ce5cd95b4f5a3c0a5f326b6481c5d9ebf33babebdb1b09` |
| `run01/parent-results.json` | `debe341230d04be98b569aea735ed6396f85df38ac5f05ca5b06bd71d1774e8b` |
| `run01/child-results.json` | `bb5534a632715b288a249cab130c313cd1ad9f04a8b9888de76cf638636a8011` |
| `run01/tests.txt` | `6707e89666f2db3e6d593bc4fe7dda1a88866c6ee666337231d58e48635e1ce0` |
| `run01/child-terminal.txt` | `759593b9c1ef0ec4000ea1b6a9c6e25aac4e195e61922a84110d5e6458dcebf3` |

I read both complete transcripts and audited the structured records. Parent output hashes match the actual child/transcript files. Its runner, selection and runtime hashes match the reviewed enabling successor, which changed only the allowed docstring/selector constants and three exact review bindings/enable state. Disabled originals and prior reports remain preserved.

## Actual failures and their boundary

Both traces end in `psycopg.errors.CheckViolation` naming `graph_nodes_node_id_is_not_a_way_to_reach_a_person`:

1. `CompositionContracts.test_ordinary_receipt_edits_and_growth_keep_captured_bytes`, subcase `moment='after_prepared'`: `test_composition_regression.py:299` calls `edit_and_grow`; line 285 calls the real node INSERT helper with `'fictional-'+uuid4().hex`. The graph INSERT fails before releasing the planned prepared-phase pause and before the remaining captured-request/settlement assertions for that subcase.
2. `TerminalContracts.test_restart_nonpositive_projection_retains_time_identity_and_history`, subcase `mode='socket'`: `test_terminal.py:154` calls the same helper. Its actual socket-failure dispatch and initial terminal observations have occurred, but the fixture graph growth fails before this subcase's later supersession/shred/fresh-connection historical projection assertions.

The selected migration `db/migrations/0111_a_node_id_is_not_a_way_to_reach_a_person.sql` explicitly rejects person-address/telephone shapes in graph node IDs, including digit sequences inside a hex-shaped ID. The inherited random hex suffix can generate such a sequence. Thus the fixture does not guarantee an admissible place identifier. The exact rejected IDs and which regex branch matched are not retained in these traces; I do not infer a particular value or claim a separate SQL reproduction. The separately committed report edit precedes graph growth; it must not be described as a successful completed growth transaction.

This is a concrete gap in my prior static test review: unchanged test-method ASTs and an earlier pass did not establish that the inherited random graph-ID generator always satisfies the actual graph constraint. A narrow preserved fixture successor should generate an admissible unique place identifier while keeping the graph constraint, product source, all method bodies and assertions intact. It still needs independent review and a fresh bounded run. This outcome is not retroactively changed by that future correction.

## What completed in this failed run

All eight inherited acceptance methods completed cleanly, as did eight of nine composition methods and four of five terminal methods. The passing methods retain their finite assertion evidence, but they do not make the full selection pass.

- Actual original-clock observations show the prepared ACK wait ending at approximately 6.012 seconds with no provider accept, and the post-connect/startup wait at approximately 6.104 seconds with transport started, no request write and the preserved first-progress negative health sample. The initial claim race records actual holder/winner/loser PIDs and one request.
- Four original dispatch ACK-loss observations retain real COMMIT/idle correlation. The terminal-settlement observation additionally retains its actual six reserved IDs. The original PX981/PX982 rollback/reconciliation assertions completed, as did the new meter/settlement fault family and its same-snapshot owner race, exact retry, changed-ID refusal and one-sample assertions.
- Original positive acceptance recorded a 415 ms owned completion before its deadline and accepted later after the actual delayed settlement ACK. Both identity-limit schedules retained their distinct observed usage: unknown NULL/NULL before usage versus reported 17/5 after usage, with 32 identities and no terminal marker.
- Terminal restart observations completed for refusal, truncation and mismatched identity. Their printed causes are respectively `refusal`, `transport_error` and `qualification_unavailable`. The socket restart subcase remains incomplete as described above. After that subcase error, the method continued and completed its separately correlated nonpositive-projection ACK-loss assertions, including exact result/run/event IDs, one stored trio and unchanged health on retry.
- Both deliberate missing-input cases completed through real terminal storage: missing observation retained estimated input and unresolved output; missing prompt retained unresolved input and estimated output. Their output explicitly says `natural_coordinator_loss=false`. Per-field zero/missing/int64/invalid/overflow and no-transport controls completed.
- Cause-integrity and ordinary SQL/role/reservation controls completed, including actual global NOWAIT unwind, withdrawal ordering, expiry, production-entry refusal, immutable terminal table privileges and nonpositive current-use rejection. Eight `PASS_BLOCKED` records name real owner/waiter PIDs and actual source-admission or attempt-lock statements.

The timestamp/UTC-month assertions establish original terminal attribution under another session timezone, not passage across a calendar-month boundary. Direct structural SQL and fixture state changes retain their declared provenance. No source mutation was accepted merely to make a failing test pass.

## Binding, runtime and cleanup audit

I independently rehashed 470 bound reference occurrences across 248 resolved paths with zero mismatches. All 146 SQL inputs match the selected order and hashes; all 146 actual `psql -X ... ON_ERROR_STOP=1` commands exited 0. The only nonzero setup commands were three initial `pg_isready` readiness probes, followed by successful readiness. New terminal schema and fixture therefore applied before the test errors.

All 42 selected whole-module origins match the exact source paths/hashes, including four real empty initializers. The saved child has 427 observed module origins. I independently rehashed all 387 observed runtime files and all selected native image files with no change; native observations are 14 before/15 after, retaining actual Pydantic-core and the qualified driver. Host OS identity was revalidated. The two macOS shared-cache OpenSSL names retain their declared host-trust basis, not invented standalone file hashes. Public CA observations match before subjects, after subjects and finally; this is not a TLS test.

There are no recorded forbidden calls, audit refusals, source/input/runtime/startup drift, bytecode-cache creation, unexpected live threads or profile-restoration failure. The call guard remained intact through cleanup. These are the instrument's measured checks, not a universal descriptor census or native-network isolation claim.

Saved initial and final container inspections identify the same owned container `b846853c7ce66fe21b947865e5d262a678603e3dc6dd46ed76937840073dd756`, owner label `ed1006a3795b4ca3a6d937a38308628e`, cached ARM64 image and `127.0.0.1:9878` mapping. The exact-ID `rm -f -v` command exited 0; the subsequent exact-name lookup returned empty. Parent records the child reaped, owned container absent, no interruption and its finalization signal cutoff. Cleanup succeeded despite the failed test result.

The unchanged limitation remains: this is fictional U1 terminal accounting/projection and compatibility evidence. It does not establish complete priced spend, late adjustments, cap/window integration, worker recovery, queue/late safety, production identity, activation, a landing or full-platform completion. The overall qualification remains **failed pending the reviewed fixture correction and fresh run**.
