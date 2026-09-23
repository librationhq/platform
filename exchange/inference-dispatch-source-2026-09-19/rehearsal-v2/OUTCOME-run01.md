# Independent dispatch-source run01 outcome audit

2026-09-19. T0, off-cliff, saved-evidence audit only. I authored neither the inspector, seven new tests, role fixture nor launcher. I authored unchanged retained-pass and shared-context components and performed the preceding source/test and readiness reviews; this audit is not an independent reapproval of my reused components. No rerun, target import, SQL, Docker, Git, canonical or parked-package action occurred.

**Outcome: FAILED. Seven methods entered: six passed, one errored, no assertion failures or skips.** The receipt scenario stopped in its fixture helper before the inspector assertions. Successful resource cleanup does not turn this into a passing suite.

| Independently hashed saved artifact | SHA-256 |
| --- | --- |
| `run_db-enabled.py` | `3650c9f41500a8a39df0d670765a9efa51bc449a541d1ff82a312184f5e45be9` |
| `SELECTION-enabled.json` | `892a4e3fad3f80ec0d70d826f3b8b1ad07b9fd0ff398cfc55926d407bafc4e2d` |
| `run01/parent-results.json` | `e47c8cac91c5e006169653c4102fa1d8933ae60d1049f5f8534046f57249d928` |
| `run01/child-results.json` | `e7db8accce5c07ddd6eb1ce75ba33ee87c02e08881e1765c75f9078510e851c3` |
| `run01/tests.txt` | `696e1546b515a6870c8fe039727a10a377280b6b01d12bd928ada322effc88f1` |
| `run01/child-terminal.txt` | `e16f3d906ef3930064108feef0dd4ad7d910e08134302d5fb2418f6a4c0346a3` |

I read the full test and terminal transcripts, parsed both complete results, checked actual SQL/command/cleanup records, and reread the seven test methods and relevant fixture helpers. The enabled runner differs from reviewed `e5363a81…` only in selector filename/hash. The selector enables execution, binds exactly inspector source review `8cc91056…` and readiness `49a1519d…`, adds the final schema-v5/test-v3 correction reviews, and clears fulfilled readiness items. Its explicit `separate_execution_obligations` preserves the fact that attempt-store execution is separate and no attempt pass is asserted. No executable map, guard or timing change accompanies enablement.

All 399 structured selection/preparation reference occurrences across 216 distinct paths match. Every parent output hash matches the saved file. All 140 successful application records equal the selected SQL order/hashes, including schema-v5 at index 137 and the two final fixture inputs. All 140 `psql` commands returned zero. All 30 selected module origins and digests match, including inspector `327f9533…`, unchanged dispatch tests `cb0666c5…` and inherited attempt tests `48d454ba…`. The seven recorded IDs exactly match the selected set; inherited test methods did not run.

The error is concrete: `test_real_receipt_edit_comparison_and_vocabulary_growth_preserve_distinctions` calls `receipt_report` at test line 186. Its line 152 INSERT supplies `source_channel` explicitly to `spine.intake_overflow`. PostgreSQL raises `GeneratedAlways`, stating that a non-DEFAULT value cannot be inserted into that generated column. The selected `db/migrations/0010_overflow_channel.sql` defines `source_channel GENERATED ALWAYS AS` a CASE over `payload->>'source_channel'`. The fixture payload already contains `member_web`, so the extra target column/value is both unnecessary and rejected. This is a fixture incompatibility, not evidence of an inspector failure. My earlier source/test review missed it. The saved error supersedes any expectation that this fixture could execute unchanged.

No receipt comparison, report-edit revision, or vocabulary-growth equality assertion in that method was reached. Removing the explicit generated target/value while retaining the real receipt→overflow→report transfer is the narrow proposed correction; this outcome report does not approve a successor or claim its chain passes. Actual selected receipt-link guards must continue to run.

The six completed methods provide these bounded observations:

- Empty DEK inventory and hold-scoped state remain unknown; a normal captured source is observed; a later incomplete head leaves the old pass superseded. Returned records are immutable and do not grant flow authority.
- Actual report and DEK deletion produces unavailable evidence. Actual own/origin/intermediate/current envelope shredding clears key material and is reported unavailable while retained ancestry remains visible.
- Exact captured source and same-pass dependency selection excludes an unrelated legacy run, its subsequently shredded source, and a later report not in the captured request.
- Actual report moves retain origin/ancestry. Deleting an intermediate card is unavailable; report identity/origin reassignment and protected ancestry deletion refuse; a changed DEK association is unavailable.
- Both actual reader/shred lock orders complete. Saved `PASS_BLOCKED` observations are waiter 1142→owner 1133 at `enter_case_security_admission`, and waiter 1143→owner 1137 at `enter_case_source_write`. The first reader sees the committed shred after waiting; in the reverse order the old returned observation remains non-authorizing, and a fresh read sees the subsequent shred.
- Ordinary-owner, unregistered-role and cross-tenant controls pass. The eraser is checked as non-superuser, non-bypass, non-owner with no privileged membership and FORCE RLS; its fixture-only DELETE rights do not extend to `spine_app`, and a foreign-tenant deletion affects zero rows.

The projection method completed all four real positive controls: report prose, wrapped key/salt commitment, implicated references, and source-reference strings. Its connection-local row factory delegates the real tuple decoder and returns unchanged tuples, raising on protected sentinels; the controls demonstrate that detector before the actual inspector reads. The saved projection record reports 25 observed row constructions in total, including the four controls, not 25 inspector-only queries. The successful inspector path transfers the narrow metadata and preserves elevated/implicated presence without those sentinel values. Factory restoration and IDLE transaction state pass. This is query-transfer evidence, not a database role that cannot read sensitive columns.

The child recorded 412 module origins, 373 observed runtime files and 14 native images before subject loading / 15 afterward, adding actual Pydantic core. I independently rehashed all 373 runtime files and 15 final native files with zero changes; actual binary psycopg and Pydantic origins are present. Both exact macOS system image names retain their explicit host-trust basis, not invented standalone hashes. Host identity was revalidated. The three public-CA observations agree; no TLS or CA-directory-content qualification follows.

The twelve forbidden code identities remained installed, including fold, provider/router construction, transport and pipeline/legacy-health execution. Forbidden-call and audit-refusal lists are empty; profiles were restored, no unexpected live threads survived, and all input/startup/runtime drift and cache observations are empty. Test elapsed time was 4.284 seconds, child 5.474323 seconds, parent 24.069571 seconds. Both results say `passed: false`; the child exited 1 and was reaped. No timeout or interruption is recorded.

Both saved container inspections match ID `0f6273c47c94574eb8878bf440456ee292c74b61d420fd352c321a50aa061f73`, name `libration-source-fence-72a833256b1f4705b384fbb3e26026fc`, owner label `72a833256b1f4705b384fbb3e26026fc`, cached PostgreSQL 18.6 ARM image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` and `127.0.0.1:9877` binding. Ownership-checked `rm -f -v` returned zero; the final exact-name listing is empty and parent records the owned container absent. This audits saved cleanup, without a fresh Docker action.

The failed run remains preserved. Even its six successful methods do not establish lawful provider-flow authority, complete protection history, all malformed/bounds/dependency cases, actual dispatch, accepted-output integration, production retention or full-platform readiness. The missing receipt/edit/growth scenario requires a separately reviewed fixture successor and fresh actual execution.
