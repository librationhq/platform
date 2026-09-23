# Independent review one — dispatch recovery, frozen historical candidate

**REFUSED.** A new measured P2 permits false activation after a real lock wait. The independently supplied strict post-entry wire-fence refusal also still applies. This report is T0/off-cliff evidence, not a formal door or permission to land, activate, or deploy.

I authored none of the four reviewed dispatch targets. I read the full attached goal, the candidate README and four-target delta, the current selected runtime, and the relevant parent freeze, receipt, signed-content, worker and architecture contracts. I did not read another reviewer's conclusions. The review treats complete delivery/recovery/proof journeys as the destination; this packet is an incomplete step toward it.

## Subject and reconstruction

| Artifact | SHA-256 |
|---|---|
| Frozen 61-source manifest | `7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291` |
| Four-target own delta | `3d06df1aff13bc391a53779a32ad85a266e124cc84372ced6356bf79a6ce3836` |
| Cumulative 61-target patch | `52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98` |
| dispatch.py | `e5a3f61d7ce0159a352c805cf11941c29ca69174693a2910e86380e07287daea` |
| send.py | `50cbaf4b73c191bb7c5fe87fd2b4a786bfc4cfc7d67fce7411d90155d4892430` |
| worker.py | `41a3cc02f0c111732c3a9ac983ca14a212ce0556cafd0299115f810de34e88fa` |
| test_dispatch_recovery.py | `1479119f7d5d654c3a7d3a5f1b301bd51c0cd1240cef37acac5373d9f26b0600` |

`verify_sources.py` checked all 61 declared candidate hashes, both parent manifests, Python syntax, all applicable predecessor hashes, and reconstructed both patches into owned directories without Git. Every reconstructed target matches the frozen manifest. Result: `source-verification.json`, SHA `205dfb4dfa1b08cb25a362048555e66b33e133610e53445a12f8addcda3beee7`.

The founder subsequently renamed a live migration and adjusted its version assertion. I did not restore or alter that live state. Both PG runs resolve only the two historical logical inputs through root's explicit alias manifest `exchange/migration-numbering-successor-2026-09-15/historical-inputs.json`, SHA `3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f`. Each run records actual resolved paths and hashes. These results qualify the historical 128-migration candidate, not the new numbering successor or P0.

## New finding F1 — P2: activation uses a pre-wait delivery snapshot

In `files/packages/spine/notify/send.py:985`, `_activate` performs one `UPDATE notices ... AND NOT EXISTS (sending delivery)` statement. Its delivery predicate can be evaluated before the statement waits on the notice row. A delivery entry holds that notice `FOR SHARE` while recording `queued → sending`; the notice row need not itself change. Once that entry commits, the waiting activation can continue using the earlier delivery observation.

Two actual PostgreSQL witnesses reproduced it:

1. Prepare an ordinary fictional notice and its actual queued delivery. Hold the notice's SHARE lock on another connection. Start actual `_activate`, observe its backend waiting for a lock, then commit the actual `_move(queued → sending)` under that lock. `_activate` returns `True`; stored states are `notice_active` and `sending`.
2. Exercise the actual regular `continue_dispatching` entry. Start with a queued delivery whose real one-second deferral has not elapsed, so it is legitimately eligible for the initial continuation scan. The activation statement waits behind the same notice SHARE lock. Let the deferral elapse and commit the actual sending transition. Continuation returns `{'continued': 'notice_active'}` while the row remains `sending`.

These witnesses use an actual concurrent SQL lock, observed through `pg_stat_activity`, and the production transition function. They do not call a provider or replace the activation query. The second witness rules out a finding confined to an artificial private caller.

This contradicts the candidate's stated behavior that an unresolved sending row keeps a dispatching notice open, and publishes a completed activation result at exactly that unresolved boundary. The independent receipt check nevertheless returns `proof=sealed, handoff=incomplete`; I did **not** reproduce a false outbox acknowledgment or extra provider call from F1. Existing already-active notices may legitimately carry later deferred work; that different lifecycle does not justify prematurely activating this still-dispatching notice.

First repair direction: acquire the notice lock in the owned activation transaction, then make a fresh READ COMMITTED observation of the required delivery state after the wait, and decide/write activation while retaining that lock. Keep the existing distinctions between deferred work, dispatching work, and later callbacks; do not redefine activation or acknowledge sending to make the probe green. The maintained witnesses and appropriate caller controls must re-run on the successor. I made no cure.

## Actual independent execution

| Run | Result | Test-run time | Evidence |
|---|---|---|---|
| Four independent probes | 3 pass, F1 fails; zero errors | 17.376 s | `pg-run02-driver.txt`; `pg-run01/results.json` |
| Strengthened regular-continuation witness | F1 fails; zero errors | 17.548 s | `continuation-run01-driver.txt`; `continuation-run01/results.json` |

The three passing probes establish, within their fixtures:

- Two concurrent consumers of the same actual sealed receipt produce one acknowledged result and one no-acquisition result, with one original fake adapter call.
- An expired old claimant, after reaping and a fresh same-worker-label claim, cannot release or consume the new claim; the new claimant remains able to proceed.
- Failure after the actual staging INSERT rolls back that staging row, its outbox association, all delivery rows and the notice transition; retry gets a different actual staging ID and later earns its own sealed receipt.

Each real run used Python 3.12.14, 128 historical migrations and pinned existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker `spine-intake-test-pg-4317` exposed only loopback port 9818, with no pull, 1 GiB memory, 2 CPUs and 256 PIDs. Both captured 278 unchanged input hashes and finished with label-checked container/volume removal and an absence assertion. Wall times including final checks were 17.429 s and 17.600 s.

An earlier reviewer runner adaptation failed before container creation because an explicitly named public wording input is outside the repository and the path recorder initially required repository-relative paths. Its original runner and `pg-run01-driver.txt` are retained. The correction only records that named input's absolute path; no source mismatch was ignored. This setup failure is not a candidate failure or a passed test.

## Known refusal and remaining engineering

I inspected `post-entry-gap01/results.json`: all three zero-call assertions fail for STOP, supported freeze and token revocation committed between entry and adapter invocation, and each observation retains a `notice.dispatched` staging row. I did not rerun or count those maker tests as my own. `wire-evidence-binding.json` independently verifies byte equality of dispatch.py and AST equality of `_begin_delivery`, `_drive_queued`, `_move` and `run_send` against the captured failing source. The liveness refinement therefore does not retire that refusal. `ARCHITECTURE.md` §5.7 requires both zero provider calls and zero dispatch records when invalidation wins before the wire.

The durable preparation transaction, unique per-attempt claimant and producer-bound staging reference address real recovery failures without a new store or generic recovery framework. Original signed content, recipient identities, correction anchor checks and human authority are still the source of the send; a fold receipt supplies evidence, not authorization. I found no additional content substitution or new audience grant in the reviewed delta. That source conclusion is not a full access, callback, retention or policy matrix qualification.

The receipt sweep avoids the measured oldest-100 starvation but its limit bounds successful acknowledgments, not scanned rows, total queries or beat duration. It scans the blocked historical cohort again on each beat. The README discloses this accurately; sustained cohort cost and the effect on downstream last-inch/fold work still need measured acceptance. A bounded progress design should be evaluated against those needs before adding persistent cursors or another framework. Full provider ambiguity reconciliation, lawful retry/failover, poison thresholds and actual paging, legacy executed-orphan recovery, all invalidation writers, transport bounds and AC2/AC10 remain unfinished. Fixing F1 alone does not discharge any of them.

## Independent D10 copy classification

The following nine newly added strings are factual internal diagnostics, within the selected bounded routine-wording category. They describe a missing row, changed/CAS-refused state, or invalid numeric input; they introduce no outward instruction, approval consequence, privacy assurance, policy permission or founder attribution. This is classification for the exact implementation branches, not enactment of the reserved wording/guard authority.

| Exact string | Branch basis |
|---|---|
| No dispatch claim is readable in this tenant. | Initial tenant-scoped outbox lookup has no row. |
| The dispatch claim changed before preparation. | Locked claim no longer has the expected state, claimant or target. |
| Dispatch authority changed during preparation. | Fresh canonical authorization differs from the claimed epoch. |
| The dispatch lease expired during preparation. | The owned executed claim fails the final live-lease check. |
| Recovery batch size must be a positive integer. | Reject bool, non-integer and values below one. |
| The dispatch preparation reference could not be recorded. | Own reference update did not affect exactly one eligible row; preparation rolls back. |
| The notice is unavailable at delivery entry. | Tenant-scoped locked notice read has no row. |
| The delivery changed before this attempt entered. | Locked delivery no longer matches queued state, notice, person, channel or endpoint. |
| The delivery changed before its withholding was recorded. | Withholding CAS did not record this attempt's transition. |

The internal `pending`, `unavailable`, `not_acquired`, `incomplete` and recovery-debt values must retain their narrow meaning. They do not establish absence of prior effects. In particular, this packet's acknowledgment is only the exact recorded initial handoff with no currently queued/sending/ambiguous work; it is not delivery, reading, comprehension, successful protection or completed human responsibility. No member-facing notice text changes in these four targets.

Next work: preserve this refusal, cure F1 on an explicitly coherent successor, independently recheck it, and carry the strict wire/event obligation forward as an actual implementation obligation. No canon, product source, Git state, protected scanner, parked package, secret, account, provider, or real-person data was touched by this review.

REFUSED
