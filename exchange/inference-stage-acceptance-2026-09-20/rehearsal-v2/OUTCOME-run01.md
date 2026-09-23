# Acceptance rehearsal v2, run01: failed

2026-09-20. Independent saved-evidence audit, T0/off-cliff. I did not author the selected acceptance products, new tests, relay, fixture or launcher. Prior authorship of unchanged retained-pass helpers and older fixture ancestry is disclosed in the source/test/readiness reviews; this audit is not their independent reapproval. I performed only static file reads, parsing and hashing, with no rerun, target import, SQL, Docker or network action.

**The run failed.** Both saved parent and child say `passed: false`; the child exited 1. All 17 selected methods ran in 68.910 seconds: the original nine composition methods completed successfully, while all eight new acceptance families remained incomplete. The unittest result contains 19 error records and four assertion failures, including subcases; these are not 23 separate test methods. There were zero skips, expected failures or unexpected successes. Child elapsed time was 70.2935 seconds and parent elapsed time 91.7245 seconds. Clean instrument cleanup does not convert this product/test failure to a pass.

| Saved file or exact executable input | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `0093bae75290ae8831998aa730f68f5cdf3f0132440f753aa07ef536acbc5102` |
| `run01/child-results.json` | `f2b3300e6ffb5a6d3025b5cbfd27024374791a52df204e443073b945fd959d03` |
| `run01/tests.txt` | `d59b65d3c6cc742cc71e7a337e57709e6fee3159fae5846745526bcd6c8b79a3` |
| `run01/child-terminal.txt` | `b6aedca67816c768c8cad40ea652801ee26a92312c2b3e7bc894c2e5d015bae0` |
| `run_db-enabled.py` | `e3340e0d33e2d7c0a394923c56b32df83044807a958193fa974fcc549bc5afce` |
| `SELECTION-enabled.json` | `696dc764a09967e7b67a9d0d3c2448853dabb25def33311312316bc6e958561a` |

I verified every parent output hash against actual bytes. The executed runner/selection match the independently checked enabling-only successor: operational function/class ASTs unchanged, three exact review bindings, enabled flag and empty unmet list. The original disabled and enabled inputs remain preserved.

## Actual failures and their limits

The structural positive-control trace directly records PostgreSQL `AmbiguousColumn`, SQLSTATE 42702: `column reference "reports" is ambiguous`. Its actual query is the card-union query in `check_fictional_result_sources`, including `FROM spine.reports ... report_id=ANY(reports)`. The selected function declares a local `reports uuid[]`, creating the shown ambiguity with the table reference. The recorded stack is `store_fictional_stage_result` → `check_inference_result_members` → `check_fictional_result_sources`; it is not a schema-application failure. All 144 SQL inputs had applied successfully before runtime reached this function.

Four assertion failures discriminate this unexpected cause rather than accepting it as the intended protection: association and commit fault controls received 42702 instead of PX973/PX974, and the added same-birth extra-run/extra-event cases received the ambiguity message instead of their exact reverse-membership messages. Those four mechanisms are therefore unqualified in this run. In particular, the added coverage does not claim to have reached its intended reverse-ID branch.

Of the 19 error records, one is that direct SQL ambiguity, 17 end in the protected helper's `StageAcceptanceUnavailable` at its `recording_unconfirmed` wrapper, and one is the separate frozen-output fixture error below. The wrapper deliberately uses `from None`; the saved traces do not expose each wrapped database cause. The common ambiguity is a concrete defect on the same recording path, but this audit does **not** assert that all 17 underlying failures are independently proved identical. Successful retry/association, current-use withdrawal, later cleanup/reuse, acceptance acknowledgment loss and persisted int64/minimization cases remain unestablished until a corrected run reaches them.

The clock/owned-output method failed at ordinary assignment to `receipt.output.rationale`. The selected actual Pydantic `U1Relevance` is frozen; its `ValidationError` reports `frozen_instance` at `rationale`. This is an invalid test assumption, not evidence of a mutable-output product defect. The earlier clock assertions had been reached, but later independent-output, persistence and final one-request assertions were not completed, and no `ACCEPTANCE_OWNED_CLOCK` success observation was printed. The correction must retain an explicit ordinary-assignment refusal and exercise a separate copied receipt output against the original owned completion. Bypassing frozen enforcement would not repair this test.

These are defects missed by the prior static source/test reviews. Those reviews and this failed run stay preserved; a source-only successor review cannot retroactively qualify the failed candidates. The two narrow corrections require independent review and a fresh bounded run with the original substantive assertions intact.

## What the saved execution does establish

All nine original composition methods report `ok` under the new composition/run-writer selection. Their terminal evidence again records the actual prepared acknowledgment wait (6.0087 seconds, no provider accept), post-connect startup deadline (6.0814 seconds, transport entered/no request, first-progress outcome and negative health sample), and the actual claim race: winner PID 1225 blocked by holder 1214, loser PID 1226 blocked by winner, with one request. Four exact prepared/before-connect/before-request/settlement acknowledgment-loss records show actual server `COMMIT` and idle `I` before dropping the acknowledgment. Terminal fault controls PX981 and PX982 each retain one request and reconcile after withdrawal. These are the original dispatch contracts; no acceptance-ACK-loss success record was emitted.

The child ran precisely the 17 selected identities. All 37 selected origins, file paths and hashes match the reviewed module map; the complete origin inventory contains 422 modules. All 144 applied SQL identities match the selected order, and all 144 `psql` commands returned zero with the reviewed stop-on-error arguments. The only nonzero Docker commands were three initial `pg_isready` probes before readiness. The original ordinary-role controls and acceptance setup assertions were reached; the new acceptance success paths did not finish, so role setup is not treated as successful result qualification.

I independently rehashed 419 structured input-reference occurrences / 218 unique paths, all 383 observed runtime files and all 14 before / 15 after native-image records, with zero mismatch. The additional native image is the actual selected Pydantic core. Saved startup-module, runtime and input drift lists are empty. Exact host/CA observations remained consistent, with the two OS shared-cache library names explicitly recorded as host trust rather than standalone hashes. This is not provider TLS qualification or proof of CA-directory contents.

There were no recorded forbidden calls or Python audit refusals. The eleven legacy/fold/pipeline/factory guard identities remained installed through cleanup; profiles restored; no new live threads remained; no bytecode cache was created. This is finite thread/call/network evidence, not a universal descriptor census or interception of native libpq networking.

The child was spawned and reaped with exit 1. Both actual container inspections agree on ID `683625ab28f35293bcd2a05014a674cb00a5959c306847509093f9f95f372ddb`, name `libration-source-fence-7d968c3741a54f16a22cdffeb9ea7af4`, ownership label `7d968c3741a54f16a22cdffeb9ea7af4` and the pinned image. `rm -f -v` of that exact owned ID returned zero; the final exact-name listing is empty. No interruption or timeout was recorded, and the parent recorded its finalization signal cutoff. I did not query the live daemon.

The complete acceptance rehearsal remains **FAILED**, with bounded original-dispatch regression evidence and preserved diagnostics for the required corrections. No production qualification, full pipeline/worker flow, priced-spend completeness, late-safety behavior, landing or platform-completion claim follows.
