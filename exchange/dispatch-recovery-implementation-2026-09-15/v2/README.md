# Dispatch recovery v2 — two bounded review cures

T0/off-cliff, fictional exchange candidate. **Ready for two maker-distinct reviews of this narrow cure; full dispatch remains REFUSED.** The original strict post-entry STOP/freeze/token witnesses remain 3/3 RED: one provider call and a pre-provider `notice.dispatched` preparation record after each winning mutation. V2 does not close that wire fence or fix the event-meaning mismatch. It does not enact a gate, approval, migration, policy, or deployment.

The frozen v1 package and both refusal reports remain unchanged. Reviewer ONE (`independent-review.md`, `e4b2262e…e6bc`) found activation using a pre-lock-wait delivery snapshot. Reviewer TWO (`REPORT.md`, `fca73390…62d`) found a lawful missing-signed-body record repeatedly aborting release before independent receipt/debt work. These two defects are the entire runtime scope here.

## Exact subject

| Artifact | SHA-256 |
|---|---|
| `source-manifest.json` | `e9efa42a5d27b7007850fa4c8a1fde8c0e53c84b7c65f642572c54c6742d1d4e` |
| `own-delta.patch` — two targets over frozen v1 | `7b99b29be59c1b9c948d56959aad043e80e27af8b4f3342663f23b09f7708b78` |
| `candidate.patch` — cumulative 61 targets, historical originals | `c9201a3a75941db04cc14cea631eacfdc1064ce7434712bbb12b99354429d8c2` |
| `files/packages/spine/notify/send.py` | `ab32443e3b8529dda26885d7c11d89ff9278078e975e75359ebabfbba687fa7a` |
| `files/packages/spine/tests/test_dispatch_recovery.py` | `7cce76dad19e1dd32f7e7a3adddf06326aaadeb8aabb29a40cc1791ee7fc4066` |

One runtime file changes. The other target adds seven tests; all eighteen prior test methods and helpers remain unchanged. Fifty-nine composed targets remain byte-identical, including dispatch.py, worker.py, the shared receipt implementation and all migrations. `verification.json` records exact no-fuzz/no-offset reconstruction of both patches and all 61 resulting targets. It reconstructs historical originals by reversing the frozen v1 cumulative patch into disposable copies, checking every recorded original hash; it never applies to product or Git.

The runtime still uses the **historical 128-migration sequence**. `historical-inputs.json` (`3d62e914…c72f`) supplies the exact old 0124 bootstrap and original approval-test inputs; the latter also matches the reverse reconstruction. The bootstrap is a separately bound dependency, not one of the 61 patched targets. Root owns the numbering successor and P0 ordering. Nothing here qualifies the successor sequence or permits reading/advancing P0.

## Runtime changes and bounds

1. **Activation owns its transaction and observes after waiting.** `_activate` at send.py:986 enforces the existing idle-autocommit READ COMMITTED contract, takes the notice `FOR NO KEY UPDATE`, then reads current sending rows in a separate statement. Delivery entry's existing notice `FOR SHARE` conflicts with that lock; FK `KEY SHARE` remains compatible. If a sending row won the wait, the notice stays dispatching and returns false. No delivery row lock is added, and the existing child-before-parent deferred-guard order remains intact.

   The callers are `run_send`, `resume_send`, and `continue_dispatching`; each reaches activation outside its preceding owned transaction. No adapter executes inside activation. An already-active notice still returns true even if its **later** deferred attempt is sending; this is an initial activation guard, not a new permanent ban on active-notice work. Sending/callback/ambiguity and receipt meanings are unchanged. The lock claim concerns supported delivery entry, not arbitrary privileged SQL bypassing its notice lock.

2. **A known approval-record refusal stays local and visible.** `ApprovalRecordRefused(ValueError)` at send.py:756 marks six existing explicit pre-wire validation refusals: absent artifact, absent signed body, broken rendering hash, wrong frozen content, wrong correction anchor, and absent signed snapshot. Their sentences and predicates are unchanged. `release_deferred` at :1153 returns `{"notice_id": ..., "record_refused": <existing reason>}` and continues to the next notice. It does not change that approval, queued row, outbox, audience, delivery identity, attempt count, or event history.

   Migration 0079 defines `delivery.release_refused` as the **epoch-check** refusal. It is not reused for this different fact. No new event, schema field, retry ceiling, paging deadline, or recovery authority is invented. The recorded duty stays queued, while the current worker result names its notice and exact reason. Worker `_dispatch` retains the release result, `beat` retains the dispatch result, and `_log_beat` serializes it; two actual-function projections of captured worker results preserve both refusal and debt. This is a log-sink simulation, not a logging-service or operator-page qualification.

   Other `ValueError` and database faults are not swallowed by the subtype catch. A deliberately unrelated engine ValueError and an actual PostgreSQL division error still propagate; work stays unchanged and a later healthy release succeeds. This is not a blanket claim that every malformed historical record or every adapter failure is isolated. Existing outer-beat handling continues other organs after a dispatch-organ error; the earlier defect did **not** stop all folding.

## Actual evidence, including unsuccessful attempts

All PostgreSQL runs used Python 3.12.14 and the existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, worker4320 on `127.0.0.1:9821`, 1 GiB/2 CPUs/256 PIDs, `--pull=never`, absence/port/image preflight, exclusive label and label-checked removal. Every completed capture reports unchanged inputs and the owned worker absent. There were no provider, account, model, or full-oracle calls.

| Capture | Actual result | Meaning |
|---|---|---|
| `baseline02/` | 3 tests: 3 failures, 0 errors; 18.75 s including cleanup; 280 inputs | Frozen v1 reproduces direct activation, ordinary continuation, and two-beat legacy isolation failures. |
| `candidate01/` | 20 tests: 19 pass, 1 fixture error; 50.64 s; 282 inputs | Both activation witnesses and receipt/debt isolation pass. New neighbor fixture reused a persistent membership key before its assertions. All thirteen maintained compatibility methods pass. |
| `candidate02/` | 7 tests: 6 pass, 1 fixture assertion failure; 18.02 s; 281 inputs | Unique fictional graph/member identity cures the collision. Retained prior bad rows invalidate the neighbor test's assumption that its row must be globally first. |
| `candidate03/` | 2 tests: 2 pass; 17.47 s; 281 inputs | Final two affected tests use bad-before-good ordering and preserve earlier records. Both independent receipt/debt progress and later queued-neighbor release pass. |

The runtime send.py bytes are identical across all three v2 captures. `evidence-summary.json` binds the five unchanged final new test bodies to candidate02 and the two affected final bodies/helpers to candidate03. Twenty **distinct** methods have passing evidence on these runtime bytes; this is **not** a claim of one final 20/20 run. The test class now contains 25 methods; this task did not run the full class or the full oracle.

The seven additions cover both actual notice-lock waits, two-beat independent receipt/debt progress, a later healthy queued neighbor, unrelated engine/database failure visibility, owned transaction/snapshot refusal, and FK compatibility plus already-active later work. The thirteen maintained checks cover receipt identity/quarantine/unfinished work, activation after later freeze, late callback after acknowledgement, signed/missing/tampered words, STOP, emergency override, and harm-correction restraint. No test converts an ambiguous outcome into successful recovery or remints work.

Both original lock-wait method bodies are retained. Reviewer TWO's original direct-resolver control expects to acknowledge a still-executed healthy item; after the cure the worker has already acknowledged it, so that final direct call correctly returns none. The successor preserves the two worker beats, real legacy insertion, no-call assertion and progress requirement; it observes the already-acknowledged state instead of requiring a second acknowledgement. The original reviewer proof remains unchanged.

## Instrument corrections and source attribution

- `baseline01-driver.txt` is a pre-Docker stopped preflight. Copied reviewer ONE `run_env.py:90–93` unconditionally overrode the selected candidate approval-test source with the historical original. V2 now validates the historical original separately and gives a selected candidate precedence. `reviewer-alias-inspection.json` records an import-only replay of the exact reviewer probe imports: the approval-test module was not imported, and all four actual subject modules resolve to the frozen hashes. Historical inputs capture both paths but do not separately prove import provenance. The dormant configured-overlay mismatch does not justify discarding the measured races or claiming every configured source was exact. Reviewer TWO's runner lacks that override.
- Both new fixture failures remain preserved with their source copies. The cure supplies unique fictional graph/member identities and asserts ordering relative to this test's healthy neighbor. It neither clears persisted history nor weakens refusal/progress assertions. No runtime source changed during these fixture corrections.
- `freeze-driver.txt` preserves a stopped freeze preflight that incorrectly tried to reverse-reconstruct the unpatched 0124 bootstrap. `freeze02-driver.txt` corrects that scope and verifies the patched overlap plus the separate pinned bootstrap. Product was never touched. `run-before-neighbor-selection.reconstructed.py` is explicitly a later reconstruction matching the earlier runner hashes, not a claimed contemporaneous capture.

For a fresh bounded reviewer run, inspect `run_env.py` first and allocate an independently owned worker; do not reuse another active fixture. Maker commands used the supplied Python executable with `run.py --candidate --compat`, or `--legacy-neighbors`, and a new `--output` directory. `--v1 --witnesses` selects the historical red comparison. No installs or image pulls are necessary.

## Copy and final disposition

No operator-facing sentence was added or changed. The subtype preserves the six existing diagnostics; `record_refused` is an internal structured-result key. The old missing-words sentence's reference to fresh re-approval does not establish a newly implemented legacy-repair workflow. Classification of this bounded copy/result treatment remains available to the two independent reviewers; D10 enactment is separate.

Strict post-entry wire/event P0 RED remains controlling. Provider ambiguity/reconciliation, transport bounds, supported writer coverage through adapter entry, legacy orphan repair, retry/dead-letter/operator recovery, the full AC2/AC10 populations and actual numbering composition remain owed. The wire-loop AST changes only six explicit exception types; `run_send`, `_begin_delivery` and `_move` remain unchanged. The original three strict gap failures were not rerun or cured in v2. This packet stops at the two reviewed recovery defects; no source landing, formal door, independent approval, gate, or comprehensive-pass completion is claimed.
