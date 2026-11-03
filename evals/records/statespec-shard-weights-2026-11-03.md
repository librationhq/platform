# The statespec shard weights, measured 2026-11-01 to 2026-11-03

*Written 2026-11-03 for the reseal-ci-314 unit (stream L) by maker 7070, from rows measured by worker(s) 7043, 7053, 7070; each row names its worker below. Every number here was computed by a script from the measurement rows and the CI jobs API, not typed. The json block at the foot is the table that the act re-sealing `evals/statespec_shards.py` in this unit writes as its literal `WEIGHTS_MS`; from that act on, `packages/spine/tests/test_gate_shards.py` holds the two equal.*

## What was measured, and how

- **Tree:** main at `029dfb7f175f6b45dd6539b794fff385b06fb052`, a detached worktree with `npm ci` run in its `web/`.
- **Interpreter and platform:** Homebrew CPython 3.14.3 on macOS (Darwin 25.6.0, arm64), natively, as a non-root user; PostgreSQL in Docker Desktop containers the suite starts itself.
- **Population:** the 161 modules `discover()` returns at that tree, every one measured.
- **Command, one process per module, serially, in name order:** `python3 -m unittest -v packages.spine.tests.<module>` with cwd at the tree, `SPINE_TEST_WORKER` set to the measuring worker's id and `PYTHONDONTWRITEBYTECODE=1`. Wall time is `time.monotonic()` around the process, rounded to whole milliseconds for the table. The replicate readings of the heavy modules (below) used the same command, heaviest first.
- **Window:** 2026-11-01T00:23:49+00:00 to 2026-11-03T05:20:29+00:00 (UTC). Rows taken at different times share one table: the base partition dealt its HEAVY names first and every other module round-robin in name order, so each base shard drew its modules roughly evenly across a name-order pass, a drift in host load falls on all six alike, and the calibration's slope absorbs a uniform ratio. Per-module noise remains; the load columns and the fit's residuals show it.
- **What a row had to satisfy:** its run started with fewer than 12 test processes on the host (at each start: min 0, max 6); no landing-gate window overlapped it (the driver checked the gate marker at least every 30 seconds during a run and again before writing the row, stopped any run that met one, and re-ran that module whole later); and it was a whole run, never a partial one. The rows of the first session were audited against these conditions, row by row and by a script, before the pass resumed in the second session; the whole table was audited again the same way, and every replicate reading likewise, before any weight was used.
- **Host load (1-minute average, sampled before and after each module):** min 3.3, median 19.9, max 96.4. The host is shared with other agents' runs; each module's own samples are in the table.
- **Waits and stops:** 236 waits of 60 s on a landing-gate window, 0 on a running oracle or the test-process ceiling, and 2 runs stopped by a gate window and re-run whole (a stopped run never became a row).
- **The limit of the gate check:** a gate window that opened and closed between two checks, inside one poll interval, would not be seen.

## Heavy rows, replicated before they weigh

- **The rule, as the script that builds this table applies it.** A module is heavy when its first reading weighs at least one-tenth of the per-shard mean at the matrix's width of six, that is 60 × w ≥ Σw. Over the 161 first readings Σw = 11,693,450 ms, so the line is 11,693,450 ÷ 60 = 194,890.8 ms, and 6 modules are heavy; the table below names each one.
- **The test.** Each heavy module got a second reading (R2) by the same command at the same tree; its first reading is R1. It reproduces when |R2 − R1| ≤ 0.25 × R1, and then its weight stays R1 and its row is unchanged. Otherwise a third reading (R3) was taken the same way, and its weight is the median of R1, R2 and R3. The rule is symmetric: a reading above R1 is judged exactly as one below. It was chosen by weight alone and fixed before any new reading was taken; host load is never a criterion, and a red reading never weighs. It was set after an earlier run of the heaviest module, by a different command, came out far from that module's row; the symmetric form is its guard against choosing the answer.
- **Every other row** (155 modules) weighs as first read, byte for byte.

| module | R1 ms (worker, started UTC) | R2 ms (worker, started UTC) | \|R2 − R1\| ÷ R1 | reproduces | R3 ms (worker, started UTC) | weight ms | weighs |
|---|---:|---:|---:|---|---:|---:|---|
| `test_ac10_crash_replay` | 2,669,685 (7043, 2026-10-31T23:39:19+00:00) | 392,326 (7070, 2026-11-03T03:24:38+00:00) | 0.853 | no | 479,038 (7070, 2026-11-03T04:33:43+00:00) | 479,038 | R3 |
| `test_governed_handoff_races` | 841,780 (7053, 2026-11-02T21:29:01+00:00) | 750,081 (7070, 2026-11-03T03:31:10+00:00) | 0.109 | yes | — | 841,780 | R1 |
| `test_governed_handoff` | 708,854 (7043, 2026-11-01T01:00:50+00:00) | 1,437,285 (7070, 2026-11-03T03:43:41+00:00) | 1.028 | no | 1,354,338 (7070, 2026-11-03T04:41:42+00:00) | 1,354,338 | R3 |
| `test_landing_engine` | 268,281 (7053, 2026-11-02T22:36:30+00:00) | 436,515 (7070, 2026-11-03T04:07:38+00:00) | 0.627 | no | 527,841 (7070, 2026-11-03T05:04:16+00:00) | 436,515 | R2 |
| `test_verification` | 256,351 (7053, 2026-11-02T23:41:34+00:00) | 749,414 (7070, 2026-11-03T04:14:56+00:00) | 1.923 | no | 444,805 (7070, 2026-11-03T05:13:04+00:00) | 444,805 | R3 |
| `test_notice_templates` | 244,141 (7053, 2026-11-02T22:51:05+00:00) | 361,113 (7070, 2026-11-03T04:27:25+00:00) | 0.479 | no | 671,048 (7070, 2026-11-03T05:20:30+00:00) | 361,113 | R2 |

Every reading in this table exited 0 with an `OK` verdict, started under the 12-process ceiling and overlapped no landing-gate window. Each weight in the last column is the one the table below carries for that module.

## Per module

| module | ms | tests | verdict | exit | load before | load after | worker | started (UTC) |
|---|---:|---:|---|---:|---:|---:|---:|---|
| `test_ac10_crash_replay` | 479038 | 17 | OK | 0 | 42.1 | 42.6 | 7070 | 2026-11-03T04:33:43+00:00 |
| `test_access_matrix` | 49589 | 6 | OK | 0 | 84.5 | 50.9 | 7043 | 2026-11-01T00:23:49+00:00 |
| `test_adapter_sources` | 297 | 16 | OK | 0 | 50.9 | 50.9 | 7043 | 2026-11-01T00:24:39+00:00 |
| `test_api` | 106767 | 23 | OK | 0 | 50.9 | 35.5 | 7043 | 2026-11-01T00:24:39+00:00 |
| `test_appeal_permanence` | 43287 | 9 | OK | 0 | 35.6 | 26.3 | 7043 | 2026-11-01T00:26:26+00:00 |
| `test_appeals` | 79645 | 42 | OK | 0 | 26.3 | 17.5 | 7043 | 2026-11-01T00:27:10+00:00 |
| `test_archmap` | 12589 | 13 | OK | 0 | 17.5 | 15.3 | 7043 | 2026-11-01T00:28:30+00:00 |
| `test_assignment` | 35477 | 28 | OK | 0 | 15.3 | 17.7 | 7043 | 2026-11-01T00:28:43+00:00 |
| `test_assignment_words` | 32092 | 5 | OK | 0 | 17.7 | 17.7 | 7043 | 2026-11-01T00:29:18+00:00 |
| `test_audience_delta` | 1105 | 14 | OK | 0 | 17.7 | 16.9 | 7043 | 2026-11-01T00:29:51+00:00 |
| `test_beat_watch` | 95954 | 17 | OK | 0 | 16.9 | 17.9 | 7043 | 2026-11-01T00:29:52+00:00 |
| `test_campus_window` | 34042 | 6 | OK | 0 | 17.9 | 16.1 | 7043 | 2026-11-01T00:31:28+00:00 |
| `test_capability_ledger` | 3975 | 3 | OK | 0 | 16.1 | 16.7 | 7043 | 2026-11-01T00:32:03+00:00 |
| `test_cascade` | 150 | 13 | OK | 0 | 16.7 | 16.7 | 7043 | 2026-11-01T00:32:07+00:00 |
| `test_cascade_cancel` | 37802 | 20 | OK | 0 | 16.7 | 14.3 | 7043 | 2026-11-01T00:32:07+00:00 |
| `test_cascade_wire` | 38374 | 11 | OK | 0 | 14.3 | 18.2 | 7043 | 2026-11-01T00:32:45+00:00 |
| `test_channel_suppressions` | 112516 | 13 | OK | 0 | 18.2 | 18.9 | 7043 | 2026-11-01T00:33:24+00:00 |
| `test_check_landing` | 76528 | 85 | OK | 0 | 18.0 | 15.5 | 7043 | 2026-11-01T00:35:17+00:00 |
| `test_check_record` | 436 | 2 | OK | 0 | 15.5 | 15.5 | 7043 | 2026-11-01T00:36:33+00:00 |
| `test_client` | 7037 | 28 | OK | 0 | 15.5 | 15.9 | 7043 | 2026-11-01T00:36:34+00:00 |
| `test_confession` | 46626 | 53 | OK | 0 | 15.9 | 16.3 | 7043 | 2026-11-01T00:36:41+00:00 |
| `test_consent_carveout` | 33918 | 2 | OK | 0 | 16.3 | 19.9 | 7043 | 2026-11-01T00:37:28+00:00 |
| `test_console` | 38111 | 54 | OK | 0 | 19.9 | 15.5 | 7043 | 2026-11-01T00:38:02+00:00 |
| `test_console_approve` | 37782 | 11 | OK | 0 | 15.5 | 11.7 | 7043 | 2026-11-01T00:38:40+00:00 |
| `test_console_design` | 620 | 20 | OK | 0 | 11.7 | 11.7 | 7043 | 2026-11-01T00:39:18+00:00 |
| `test_console_dispatch` | 45674 | 23 | OK | 0 | 11.7 | 10.3 | 7043 | 2026-11-01T00:39:19+00:00 |
| `test_console_escalations` | 43142 | 16 | OK | 0 | 10.3 | 11.8 | 7043 | 2026-11-01T00:40:05+00:00 |
| `test_console_freeze` | 38938 | 15 | OK | 0 | 11.8 | 9.9 | 7043 | 2026-11-01T00:40:49+00:00 |
| `test_console_holds` | 45581 | 25 | OK | 0 | 9.9 | 9.2 | 7043 | 2026-11-01T00:41:28+00:00 |
| `test_console_instruction` | 37204 | 12 | OK | 0 | 9.2 | 9.3 | 7043 | 2026-11-01T00:42:14+00:00 |
| `test_console_ledger` | 40267 | 9 | OK | 0 | 9.3 | 8.6 | 7043 | 2026-11-01T00:42:51+00:00 |
| `test_console_lexicon` | 1131 | 17 | OK | 0 | 8.4 | 8.4 | 7043 | 2026-11-01T00:43:32+00:00 |
| `test_console_notices` | 39339 | 12 | OK | 0 | 8.4 | 7.8 | 7043 | 2026-11-01T00:43:33+00:00 |
| `test_console_panel_sentences` | 381 | 16 | OK | 0 | 7.8 | 7.8 | 7043 | 2026-11-01T00:44:13+00:00 |
| `test_console_posture` | 47009 | 11 | OK | 0 | 7.8 | 7.5 | 7043 | 2026-11-01T00:44:13+00:00 |
| `test_console_quarantine` | 45994 | 25 | OK | 0 | 7.5 | 6.8 | 7043 | 2026-11-01T00:45:01+00:00 |
| `test_console_reject` | 37994 | 14 | OK | 0 | 6.8 | 7.4 | 7043 | 2026-11-01T00:45:47+00:00 |
| `test_console_route_guard` | 1010 | 9 | OK | 0 | 7.4 | 7.4 | 7043 | 2026-11-01T00:46:25+00:00 |
| `test_console_text_boundary` | 38916 | 8 | OK | 0 | 7.4 | 6.7 | 7043 | 2026-11-01T00:46:26+00:00 |
| `test_corpus` | 66812 | 53 | OK | 0 | 6.7 | 9.3 | 7043 | 2026-11-01T00:47:05+00:00 |
| `test_correction` | 36624 | 7 | OK | 0 | 9.3 | 8.1 | 7043 | 2026-11-01T00:48:12+00:00 |
| `test_criteria_declared` | 37532 | 24 | OK | 0 | 8.1 | 7.7 | 7043 | 2026-11-01T00:48:49+00:00 |
| `test_criteria_dedupe` | 197 | 14 | OK | 0 | 7.7 | 7.6 | 7043 | 2026-11-01T00:49:27+00:00 |
| `test_criteria_expand` | 68958 | 27 | OK | 0 | 7.6 | 7.5 | 7043 | 2026-11-01T00:49:27+00:00 |
| `test_criteria_people` | 35647 | 23 | OK | 0 | 7.5 | 7.7 | 7043 | 2026-11-01T00:50:37+00:00 |
| `test_criteria_seal` | 37017 | 34 | OK | 0 | 7.7 | 6.5 | 7043 | 2026-11-01T00:51:13+00:00 |
| `test_crucible_boot` | 105547 | 38 | OK | 0 | 6.5 | 5.4 | 7043 | 2026-11-01T00:51:50+00:00 |
| `test_damper` | 43226 | 58 | OK | 0 | 5.4 | 5.1 | 7043 | 2026-11-01T00:53:36+00:00 |
| `test_deflection_channel` | 36265 | 12 | OK | 0 | 5.1 | 4.9 | 7043 | 2026-11-01T00:54:19+00:00 |
| `test_delivery_receipt_matrix` | 72535 | 16 | OK | 0 | 4.9 | 4.4 | 7043 | 2026-11-01T00:54:56+00:00 |
| `test_disposition_preflight` | 33172 | 6 | OK | 0 | 4.4 | 4.6 | 7043 | 2026-11-01T00:56:08+00:00 |
| `test_door_files` | 195 | 9 | OK | 0 | 4.6 | 4.6 | 7043 | 2026-11-01T00:56:42+00:00 |
| `test_door_verdict` | 35154 | 58 | OK | 0 | 4.6 | 5.7 | 7043 | 2026-11-01T00:56:42+00:00 |
| `test_drain_worker` | 38212 | 14 | OK | 0 | 5.7 | 5.2 | 7043 | 2026-11-01T00:57:17+00:00 |
| `test_epoch_hold` | 76794 | 10 | OK | 0 | 5.2 | 3.4 | 7043 | 2026-11-01T00:57:56+00:00 |
| `test_fictional_register` | 21719 | 13 | OK | 0 | 3.6 | 3.3 | 7043 | 2026-11-01T00:59:13+00:00 |
| `test_freeze` | 30447 | 13 | OK | 0 | 3.3 | 4.0 | 7043 | 2026-11-01T00:59:35+00:00 |
| `test_full_loop_rehearsal` | 37958 | 1 | OK | 0 | 4.0 | 3.5 | 7043 | 2026-11-01T01:00:05+00:00 |
| `test_gate_shards` | 6408 | 15 | OK | 0 | 3.5 | 3.4 | 7043 | 2026-11-01T01:00:44+00:00 |
| `test_governed_handoff` | 1354338 | 91 | OK | 0 | 42.6 | 32.1 | 7070 | 2026-11-03T04:41:42+00:00 |
| `test_governed_handoff_races` | 841780 | 57 | OK | 0 | 7.0 | 8.9 | 7053 | 2026-11-02T21:29:01+00:00 |
| `test_graph_release` | 45099 | 22 | OK | 0 | 8.9 | 11.6 | 7053 | 2026-11-02T21:43:04+00:00 |
| `test_hardener_names_its_catalogs` | 48596 | 3 | OK | 0 | 11.6 | 20.3 | 7053 | 2026-11-02T21:43:49+00:00 |
| `test_health_seam` | 53983 | 31 | OK | 0 | 20.3 | 30.4 | 7053 | 2026-11-02T21:44:38+00:00 |
| `test_human_act_actor` | 57003 | 10 | OK | 0 | 30.4 | 21.1 | 7053 | 2026-11-02T21:45:32+00:00 |
| `test_intake` | 58297 | 17 | OK | 0 | 21.1 | 25.6 | 7053 | 2026-11-02T21:46:30+00:00 |
| `test_intake_interstitial` | 56829 | 4 | OK | 0 | 25.6 | 22.4 | 7053 | 2026-11-02T21:47:28+00:00 |
| `test_journey_1_member_reports` | 69493 | 1 | OK | 0 | 22.4 | 23.5 | 7053 | 2026-11-02T21:48:25+00:00 |
| `test_journey_2_operator_accepts` | 69727 | 1 | OK | 0 | 23.5 | 29.3 | 7053 | 2026-11-02T21:49:35+00:00 |
| `test_journey_3_recipient_guided` | 76255 | 1 | OK | 0 | 29.3 | 28.7 | 7053 | 2026-11-02T21:50:45+00:00 |
| `test_journey_4_maintainer_recovers` | 86671 | 1 | OK | 0 | 28.7 | 30.3 | 7053 | 2026-11-02T21:52:02+00:00 |
| `test_journey_5_verifier_establishes` | 69036 | 1 | OK | 0 | 30.3 | 27.4 | 7053 | 2026-11-02T21:53:29+00:00 |
| `test_landing_control` | 143185 | 46 | OK | 0 | 27.4 | 23.5 | 7053 | 2026-11-02T21:54:39+00:00 |
| `test_landing_engine` | 436515 | 94 | OK | 0 | 23.2 | 85.1 | 7070 | 2026-11-03T04:07:38+00:00 |
| `test_ledger_as_recorded` | 51287 | 4 | OK | 0 | 14.8 | 11.3 | 7053 | 2026-11-02T22:40:59+00:00 |
| `test_lifecycle` | 76105 | 35 | OK | 0 | 11.3 | 14.4 | 7053 | 2026-11-02T22:41:50+00:00 |
| `test_living_candidate` | 61677 | 23 | OK | 0 | 14.4 | 14.7 | 7053 | 2026-11-02T22:43:07+00:00 |
| `test_living_loop` | 82999 | 21 | OK | 0 | 14.7 | 10.5 | 7053 | 2026-11-02T22:44:09+00:00 |
| `test_member_door` | 41841 | 6 | OK | 0 | 10.5 | 9.8 | 7053 | 2026-11-02T22:45:32+00:00 |
| `test_member_surface_floor` | 176 | 4 | OK | 0 | 9.8 | 9.8 | 7053 | 2026-11-02T22:46:14+00:00 |
| `test_memberships` | 31877 | 13 | OK | 0 | 10.0 | 8.3 | 7053 | 2026-11-02T22:46:15+00:00 |
| `test_migration_release` | 67968 | 18 | OK | 0 | 8.3 | 6.3 | 7053 | 2026-11-02T22:46:47+00:00 |
| `test_migrations` | 1417 | 10 | OK | 0 | 6.3 | 6.3 | 7053 | 2026-11-02T22:47:55+00:00 |
| `test_model_routing` | 69197 | 17 | OK | 0 | 6.3 | 6.6 | 7053 | 2026-11-02T22:47:57+00:00 |
| `test_native_refusal_reaches_triage` | 37163 | 1 | OK | 0 | 6.6 | 6.2 | 7053 | 2026-11-02T22:49:06+00:00 |
| `test_notice_page` | 81836 | 23 | OK | 0 | 6.2 | 7.0 | 7053 | 2026-11-02T22:49:43+00:00 |
| `test_notice_templates` | 361113 | 47 | OK | 0 | 96.4 | 42.2 | 7070 | 2026-11-03T04:27:25+00:00 |
| `test_notify_compose` | 90825 | 21 | OK | 0 | 25.2 | 26.8 | 7053 | 2026-11-02T22:55:10+00:00 |
| `test_notify_dispatch` | 40845 | 17 | OK | 0 | 26.8 | 27.3 | 7053 | 2026-11-02T22:56:41+00:00 |
| `test_notify_token` | 42307 | 20 | OK | 0 | 27.3 | 24.3 | 7053 | 2026-11-02T22:57:22+00:00 |
| `test_oidc_expiry` | 2780 | 11 | OK | 0 | 24.3 | 23.6 | 7053 | 2026-11-02T22:58:05+00:00 |
| `test_openai_adapter` | 416 | 27 | OK | 0 | 23.6 | 23.6 | 7053 | 2026-11-02T22:58:08+00:00 |
| `test_overlay_release` | 77563 | 11 | OK | 0 | 23.6 | 27.6 | 7053 | 2026-11-02T22:58:08+00:00 |
| `test_paging` | 36056 | 12 | OK | 0 | 27.6 | 29.8 | 7053 | 2026-11-02T22:59:26+00:00 |
| `test_pii` | 25517 | 18 | OK | 0 | 29.8 | 35.5 | 7053 | 2026-11-02T23:00:02+00:00 |
| `test_pipeline` | 69919 | 82 | OK | 0 | 35.5 | 28.0 | 7053 | 2026-11-02T23:00:28+00:00 |
| `test_policy_floors` | 21028 | 5 | OK | 0 | 28.0 | 23.8 | 7053 | 2026-11-02T23:01:38+00:00 |
| `test_process_export` | 20351 | 1 | OK | 0 | 23.8 | 21.2 | 7053 | 2026-11-02T23:01:59+00:00 |
| `test_prompts` | 36334 | 42 | OK | 0 | 21.2 | 22.4 | 7053 | 2026-11-02T23:02:19+00:00 |
| `test_proof_chain` | 17573 | 1 | OK | 0 | 22.4 | 19.8 | 7053 | 2026-11-02T23:02:56+00:00 |
| `test_proof_export` | 18709 | 2 | OK | 0 | 19.8 | 21.9 | 7053 | 2026-11-02T23:03:14+00:00 |
| `test_proof_merkle` | 22517 | 1 | OK | 0 | 21.9 | 24.5 | 7053 | 2026-11-02T23:03:32+00:00 |
| `test_proof_verify` | 23752 | 19 | OK | 0 | 23.6 | 23.3 | 7053 | 2026-11-02T23:03:55+00:00 |
| `test_provider` | 38006 | 12 | OK | 0 | 23.3 | 22.3 | 7053 | 2026-11-02T23:04:19+00:00 |
| `test_provider_health` | 36274 | 5 | OK | 0 | 22.3 | 23.8 | 7053 | 2026-11-02T23:04:57+00:00 |
| `test_q34_q35` | 17160 | 2 | OK | 0 | 23.8 | 20.2 | 7053 | 2026-11-02T23:05:34+00:00 |
| `test_readability_floor` | 129 | 4 | OK | 0 | 20.2 | 20.2 | 7053 | 2026-11-02T23:05:51+00:00 |
| `test_reason_visible` | 38228 | 22 | OK | 0 | 20.2 | 19.6 | 7053 | 2026-11-02T23:05:51+00:00 |
| `test_reassess` | 18511 | 4 | OK | 0 | 19.6 | 16.2 | 7053 | 2026-11-02T23:06:30+00:00 |
| `test_reassess_identity` | 18478 | 14 | OK | 0 | 16.2 | 17.1 | 7053 | 2026-11-02T23:06:48+00:00 |
| `test_reassess_identity_visible` | 237 | 4 | OK | 0 | 17.1 | 17.1 | 7053 | 2026-11-02T23:07:07+00:00 |
| `test_reassess_rides_order` | 18878 | 6 | OK | 0 | 17.1 | 17.0 | 7053 | 2026-11-02T23:07:07+00:00 |
| `test_replay` | 17656 | 11 | OK | 0 | 17.0 | 16.4 | 7053 | 2026-11-02T23:07:26+00:00 |
| `test_restore_reach` | 33464 | 16 | OK | 0 | 16.4 | 20.7 | 7053 | 2026-11-02T23:07:44+00:00 |
| `test_revoked_during_hold` | 18721 | 7 | OK | 0 | 20.7 | 17.1 | 7053 | 2026-11-02T23:08:18+00:00 |
| `test_rls_probe` | 22562 | 5 | OK | 0 | 17.1 | 20.5 | 7053 | 2026-11-02T23:08:36+00:00 |
| `test_route` | 51590 | 29 | OK | 0 | 20.5 | 19.3 | 7053 | 2026-11-02T23:08:59+00:00 |
| `test_route_properties` | 19699 | 26 | OK | 0 | 19.3 | 21.8 | 7053 | 2026-11-02T23:09:51+00:00 |
| `test_runs_domain_separation` | 196 | 3 | OK | 0 | 21.8 | 21.8 | 7053 | 2026-11-02T23:10:11+00:00 |
| `test_schema_immutability` | 19901 | 6 | OK | 0 | 21.8 | 23.9 | 7053 | 2026-11-02T23:10:11+00:00 |
| `test_section22_seal` | 450 | 12 | OK | 0 | 23.9 | 23.9 | 7053 | 2026-11-02T23:10:31+00:00 |
| `test_send_classes` | 17578 | 1 | OK | 0 | 23.9 | 25.2 | 7053 | 2026-11-02T23:10:31+00:00 |
| `test_send_deferral` | 17539 | 6 | OK | 0 | 25.2 | 21.2 | 7053 | 2026-11-02T23:10:49+00:00 |
| `test_send_policy` | 33605 | 10 | OK | 0 | 21.2 | 23.0 | 7053 | 2026-11-02T23:11:07+00:00 |
| `test_send_worker` | 62628 | 20 | OK | 0 | 23.0 | 31.8 | 7053 | 2026-11-02T23:11:41+00:00 |
| `test_session` | 60377 | 18 | OK | 0 | 31.8 | 34.7 | 7053 | 2026-11-02T23:12:44+00:00 |
| `test_session_oidc` | 133705 | 40 | OK | 0 | 34.7 | 28.3 | 7053 | 2026-11-02T23:13:44+00:00 |
| `test_session_tool` | 159069 | 186 | OK | 0 | 28.3 | 23.0 | 7053 | 2026-11-02T23:15:58+00:00 |
| `test_sms_help` | 67469 | 4 | OK | 0 | 23.0 | 21.3 | 7053 | 2026-11-02T23:18:38+00:00 |
| `test_sms_inbound` | 72115 | 13 | OK | 0 | 20.8 | 21.8 | 7053 | 2026-11-02T23:19:45+00:00 |
| `test_spend` | 52573 | 11 | OK | 0 | 21.8 | 21.1 | 7053 | 2026-11-02T23:20:58+00:00 |
| `test_staging_kept` | 55920 | 6 | OK | 0 | 21.5 | 22.8 | 7053 | 2026-11-02T23:21:51+00:00 |
| `test_stale_clock` | 59310 | 21 | OK | 0 | 22.8 | 30.3 | 7053 | 2026-11-02T23:22:47+00:00 |
| `test_statespec` | 12408 | 34 | OK | 0 | 30.3 | 32.1 | 7053 | 2026-11-02T23:23:47+00:00 |
| `test_stop_during_hold` | 63836 | 7 | OK | 0 | 32.1 | 24.9 | 7053 | 2026-11-02T23:24:00+00:00 |
| `test_store_hold_api` | 58485 | 4 | OK | 0 | 24.9 | 20.4 | 7053 | 2026-11-02T23:25:04+00:00 |
| `test_store_hold_upgrade` | 59745 | 1 | OK | 0 | 20.4 | 23.7 | 7053 | 2026-11-02T23:26:03+00:00 |
| `test_store_terminal_holds` | 52567 | 21 | OK | 0 | 23.7 | 19.1 | 7053 | 2026-11-02T23:27:03+00:00 |
| `test_stranger` | 13068 | 34 | OK | 0 | 19.1 | 18.1 | 7053 | 2026-11-02T23:27:56+00:00 |
| `test_stranger_ceremony` | 184790 | 14 | OK | 0 | 18.1 | 17.5 | 7053 | 2026-11-02T23:28:10+00:00 |
| `test_stranger_namespace` | 371 | 14 | OK | 0 | 17.5 | 17.5 | 7053 | 2026-11-02T23:31:15+00:00 |
| `test_suite_integrity` | 149587 | 6 | OK | 0 | 17.5 | 25.6 | 7053 | 2026-11-02T23:31:15+00:00 |
| `test_taxonomy` | 58500 | 8 | OK | 0 | 25.6 | 27.0 | 7053 | 2026-11-02T23:33:45+00:00 |
| `test_tenancy_guard` | 61601 | 11 | OK | 0 | 27.0 | 33.3 | 7053 | 2026-11-02T23:34:44+00:00 |
| `test_tenant_coherence` | 60890 | 6 | OK | 0 | 33.3 | 24.4 | 7053 | 2026-11-02T23:35:46+00:00 |
| `test_terminal_organ` | 81985 | 28 | OK | 0 | 24.4 | 25.8 | 7053 | 2026-11-02T23:36:47+00:00 |
| `test_third_party_verifier` | 126113 | 26 | OK | 0 | 25.8 | 48.5 | 7053 | 2026-11-02T23:38:10+00:00 |
| `test_tranche_stop_law` | 729 | 42 | OK | 0 | 46.7 | 46.7 | 7053 | 2026-11-02T23:40:16+00:00 |
| `test_triage` | 23699 | 19 | OK | 0 | 46.7 | 45.6 | 7053 | 2026-11-02T23:40:17+00:00 |
| `test_triage_exits` | 21739 | 36 | OK | 0 | 45.6 | 41.6 | 7053 | 2026-11-02T23:40:41+00:00 |
| `test_tsa_charter` | 8021 | 9 | OK | 0 | 41.6 | 39.7 | 7053 | 2026-11-02T23:41:03+00:00 |
| `test_understand` | 23313 | 42 | OK | 0 | 39.7 | 33.7 | 7053 | 2026-11-02T23:41:11+00:00 |
| `test_verification` | 444805 | 47 | OK | 0 | 79.6 | 72.5 | 7070 | 2026-11-03T05:13:04+00:00 |
| `test_walk_front` | 20756 | 4 | OK | 0 | 26.2 | 23.3 | 7053 | 2026-11-02T23:45:51+00:00 |
| `test_walk_join` | 22234 | 1 | OK | 0 | 23.3 | 20.9 | 7053 | 2026-11-02T23:46:12+00:00 |
| `test_walked_reach` | 31011 | 7 | OK | 0 | 20.9 | 21.0 | 7053 | 2026-11-02T23:46:34+00:00 |
| `test_walking_skeleton` | 25810 | 5 | OK | 0 | 21.0 | 21.4 | 7053 | 2026-11-02T23:47:05+00:00 |
| `test_worker_seams` | 120804 | 19 | OK | 0 | 22.0 | 21.6 | 7053 | 2026-11-02T23:47:31+00:00 |
| `test_workorder` | 28509 | 76 | OK | 0 | 21.6 | 33.6 | 7053 | 2026-11-02T23:49:32+00:00 |
| `test_writer_order` | 20045 | 12 | OK | 0 | 33.6 | 29.0 | 7053 | 2026-11-02T23:50:01+00:00 |
| `test_your_number_never_reaches_the_mind` | 19787 | 2 | OK | 0 | 29.0 | 25.6 | 7053 | 2026-11-02T23:50:21+00:00 |

**A prior measurement, shown and not weighed.** An earlier round measured the module(s) below. The row does not weigh in the table: its run started above the 12-process ceiling, and its last minutes overlapped a landing-gate window. Those are procedural grounds; no row is ever dropped for its load.

- `test_ac10_crash_replay`: 3,747,209 ms, 17 tests, OK, exit 0, from 2026-10-31T18:37:59+00:00 to 2026-10-31T19:40:26+00:00, load 150.3 before and 149.1 after, 13 test processes at its start (this table: 479038 ms in the table).

Total: 10621.947 s over 161 modules.

## CI, and the calibration

Each CI shard job runs the whole oracle, so its "Run the oracle" step is the suite slice plus the oracle's other rows. The fit takes that as step_k = a + b × W_k, where W_k is the measured weight (seconds) of base shard k: the base tree's own `partition(discover(), 6)`, which both runs below used (their two head commits have one tree). Least squares over the six shards of each run. Step seconds are `completed_at - started_at` of the step, read with GET from the jobs API. The command that resolves each run:

- run 41209347672 (the push run on main, head `029dfb7f175f6b45dd6539b794fff385b06fb052`): read with `gh api` on the path `repos/{owner}/{repo}/actions/runs/{run_id}/jobs`, where owner and repo are this repository and run_id is the run named here.
- run 40796293969 (pull request #347's run, head `48cb64c5688eb6d60a0de50eeeb10b53f0485646`): read with `gh api` on the path `repos/{owner}/{repo}/actions/runs/{run_id}/jobs`, where owner and repo are this repository and run_id is the run named here.

Base partition sha256 (canonical json): `7eb91a62df5a70d6b192bd4c8bb371c5dd915c1ae03ebc5d0ee199656e702f16`. New partition sha256: `1b4d72c095ee33fbdf98f8bf4760be5536147a47449fa65554100b290348a2ad`.

- run 41209347672 (the push run on main, head `029dfb7f175f6b45dd6539b794fff385b06fb052`): steps [526, 1525, 1280, 968, 998, 903] s (mean 1033.3 s); a = 39.64 s, b = 0.5613, r = 0.9383; residuals [-71.6, 101.7, -56.6, -172.6, 126.3, 72.8] s.
- run 40796293969 (pull request #347's run, head `48cb64c5688eb6d60a0de50eeeb10b53f0485646`): steps [521, 1140, 1076, 1108, 999, 892] s (mean 956.0 s); a = 335.81 s, b = 0.3503, r = 0.8657; residuals [-163.1, -59.4, -69.3, 85.1, 143.9, 62.8] s.

A least-squares line with an intercept passes through the means, so under each fit the floor a + b × (total ÷ 6), the step every shard would take if the weight split perfectly, equals that run's mean step whatever the weights are. The table below therefore decides only how close the new partition comes to a floor that is already fixed.

| shard | base W (s) | new W (s) | fit A: base | fit A: new | fit B: base | fit B: new |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 994.044 | 1770.079 | 597.6 | 1033.2 | 684.1 | 955.9 |
| 2 | 2465.031 | 1769.983 | 1423.3 | 1033.1 | 1199.4 | 955.9 |
| 3 | 2310.658 | 1769.962 | 1336.6 | 1033.1 | 1145.3 | 955.9 |
| 4 | 1961.348 | 1770.038 | 1140.6 | 1033.2 | 1022.9 | 955.9 |
| 5 | 1482.37 | 1771.91 | 871.7 | 1034.2 | 855.1 | 956.6 |
| 6 | 1408.496 | 1769.975 | 830.2 | 1033.1 | 829.2 | 955.9 |

- Fit A is run 41209347672 (the push run on main, head `029dfb7f175f6b45dd6539b794fff385b06fb052`), the slower of the two and **the conservative bound**.
- Fit B is run 40796293969 (pull request #347's run, head `48cb64c5688eb6d60a0de50eeeb10b53f0485646`).
- Under fit A the largest projected step of the new partition is **1034.2 s** against the bound of 1080 s (60% of the oracle's 1,800 s cap); the floor is 1033.3 s, so the partition sits 0.9 s above it. Under fit B the largest is 956.6 s, over a floor of 956.0 s.

## The two partitions

**base partition**, one row per module in run order:

| shard | position | module | ms |
|---:|---:|---|---:|
| 1 | 1 | `test_confession` | 46626 |
| 1 | 2 | `test_access_matrix` | 49589 |
| 1 | 3 | `test_assignment` | 35477 |
| 1 | 4 | `test_cascade` | 150 |
| 1 | 5 | `test_client` | 7037 |
| 1 | 6 | `test_console_freeze` | 38938 |
| 1 | 7 | `test_console_panel_sentences` | 381 |
| 1 | 8 | `test_corpus` | 66812 |
| 1 | 9 | `test_criteria_seal` | 37017 |
| 1 | 10 | `test_door_verdict` | 35154 |
| 1 | 11 | `test_gate_shards` | 6408 |
| 1 | 12 | `test_human_act_actor` | 57003 |
| 1 | 13 | `test_journey_4_maintainer_recovers` | 86671 |
| 1 | 14 | `test_living_candidate` | 61677 |
| 1 | 15 | `test_migrations` | 1417 |
| 1 | 16 | `test_notify_dispatch` | 40845 |
| 1 | 17 | `test_pii` | 25517 |
| 1 | 18 | `test_proof_merkle` | 22517 |
| 1 | 19 | `test_reason_visible` | 38228 |
| 1 | 20 | `test_restore_reach` | 33464 |
| 1 | 21 | `test_schema_immutability` | 19901 |
| 1 | 22 | `test_session` | 60377 |
| 1 | 23 | `test_staging_kept` | 55920 |
| 1 | 24 | `test_store_terminal_holds` | 52567 |
| 1 | 25 | `test_tenancy_guard` | 61601 |
| 1 | 26 | `test_triage_exits` | 21739 |
| 1 | 27 | `test_walked_reach` | 31011 |
| 2 | 1 | `test_workorder` | 28509 |
| 2 | 2 | `test_adapter_sources` | 297 |
| 2 | 3 | `test_assignment_words` | 32092 |
| 2 | 4 | `test_cascade_cancel` | 37802 |
| 2 | 5 | `test_consent_carveout` | 33918 |
| 2 | 6 | `test_console_holds` | 45581 |
| 2 | 7 | `test_console_posture` | 47009 |
| 2 | 8 | `test_correction` | 36624 |
| 2 | 9 | `test_crucible_boot` | 105547 |
| 2 | 10 | `test_drain_worker` | 38212 |
| 2 | 11 | `test_governed_handoff` | 1354338 |
| 2 | 12 | `test_intake` | 58297 |
| 2 | 13 | `test_journey_5_verifier_establishes` | 69036 |
| 2 | 14 | `test_living_loop` | 82999 |
| 2 | 15 | `test_model_routing` | 69197 |
| 2 | 16 | `test_notify_token` | 42307 |
| 2 | 17 | `test_policy_floors` | 21028 |
| 2 | 18 | `test_proof_verify` | 23752 |
| 2 | 19 | `test_reassess` | 18511 |
| 2 | 20 | `test_revoked_during_hold` | 18721 |
| 2 | 21 | `test_section22_seal` | 450 |
| 2 | 22 | `test_session_oidc` | 133705 |
| 2 | 23 | `test_stale_clock` | 59310 |
| 2 | 24 | `test_stranger` | 13068 |
| 2 | 25 | `test_tenant_coherence` | 60890 |
| 2 | 26 | `test_tsa_charter` | 8021 |
| 2 | 27 | `test_walking_skeleton` | 25810 |
| 3 | 1 | `test_pipeline` | 69919 |
| 3 | 2 | `test_api` | 106767 |
| 3 | 3 | `test_audience_delta` | 1105 |
| 3 | 4 | `test_cascade_wire` | 38374 |
| 3 | 5 | `test_console_approve` | 37782 |
| 3 | 6 | `test_console_instruction` | 37204 |
| 3 | 7 | `test_console_quarantine` | 45994 |
| 3 | 8 | `test_criteria_declared` | 37532 |
| 3 | 9 | `test_deflection_channel` | 36265 |
| 3 | 10 | `test_epoch_hold` | 76794 |
| 3 | 11 | `test_governed_handoff_races` | 841780 |
| 3 | 12 | `test_intake_interstitial` | 56829 |
| 3 | 13 | `test_landing_control` | 143185 |
| 3 | 14 | `test_member_door` | 41841 |
| 3 | 15 | `test_native_refusal_reaches_triage` | 37163 |
| 3 | 16 | `test_oidc_expiry` | 2780 |
| 3 | 17 | `test_process_export` | 20351 |
| 3 | 18 | `test_provider` | 38006 |
| 3 | 19 | `test_reassess_identity` | 18478 |
| 3 | 20 | `test_rls_probe` | 22562 |
| 3 | 21 | `test_send_classes` | 17578 |
| 3 | 22 | `test_session_tool` | 159069 |
| 3 | 23 | `test_statespec` | 12408 |
| 3 | 24 | `test_stranger_ceremony` | 184790 |
| 3 | 25 | `test_terminal_organ` | 81985 |
| 3 | 26 | `test_understand` | 23313 |
| 3 | 27 | `test_worker_seams` | 120804 |
| 4 | 1 | `test_console` | 38111 |
| 4 | 2 | `test_appeal_permanence` | 43287 |
| 4 | 3 | `test_beat_watch` | 95954 |
| 4 | 4 | `test_channel_suppressions` | 112516 |
| 4 | 5 | `test_console_design` | 620 |
| 4 | 6 | `test_console_ledger` | 40267 |
| 4 | 7 | `test_console_reject` | 37994 |
| 4 | 8 | `test_criteria_dedupe` | 197 |
| 4 | 9 | `test_delivery_receipt_matrix` | 72535 |
| 4 | 10 | `test_fictional_register` | 21719 |
| 4 | 11 | `test_graph_release` | 45099 |
| 4 | 12 | `test_journey_1_member_reports` | 69493 |
| 4 | 13 | `test_landing_engine` | 436515 |
| 4 | 14 | `test_member_surface_floor` | 176 |
| 4 | 15 | `test_notice_page` | 81836 |
| 4 | 16 | `test_openai_adapter` | 416 |
| 4 | 17 | `test_prompts` | 36334 |
| 4 | 18 | `test_provider_health` | 36274 |
| 4 | 19 | `test_reassess_identity_visible` | 237 |
| 4 | 20 | `test_route` | 51590 |
| 4 | 21 | `test_send_deferral` | 17539 |
| 4 | 22 | `test_sms_help` | 67469 |
| 4 | 23 | `test_stop_during_hold` | 63836 |
| 4 | 24 | `test_stranger_namespace` | 371 |
| 4 | 25 | `test_third_party_verifier` | 126113 |
| 4 | 26 | `test_verification` | 444805 |
| 4 | 27 | `test_writer_order` | 20045 |
| 5 | 1 | `test_damper` | 43226 |
| 5 | 2 | `test_appeals` | 79645 |
| 5 | 3 | `test_campus_window` | 34042 |
| 5 | 4 | `test_check_landing` | 76528 |
| 5 | 5 | `test_console_dispatch` | 45674 |
| 5 | 6 | `test_console_lexicon` | 1131 |
| 5 | 7 | `test_console_route_guard` | 1010 |
| 5 | 8 | `test_criteria_expand` | 68958 |
| 5 | 9 | `test_disposition_preflight` | 33172 |
| 5 | 10 | `test_freeze` | 30447 |
| 5 | 11 | `test_hardener_names_its_catalogs` | 48596 |
| 5 | 12 | `test_journey_2_operator_accepts` | 69727 |
| 5 | 13 | `test_ledger_as_recorded` | 51287 |
| 5 | 14 | `test_memberships` | 31877 |
| 5 | 15 | `test_notice_templates` | 361113 |
| 5 | 16 | `test_overlay_release` | 77563 |
| 5 | 17 | `test_proof_chain` | 17573 |
| 5 | 18 | `test_q34_q35` | 17160 |
| 5 | 19 | `test_reassess_rides_order` | 18878 |
| 5 | 20 | `test_route_properties` | 19699 |
| 5 | 21 | `test_send_policy` | 33605 |
| 5 | 22 | `test_sms_inbound` | 72115 |
| 5 | 23 | `test_store_hold_api` | 58485 |
| 5 | 24 | `test_suite_integrity` | 149587 |
| 5 | 25 | `test_tranche_stop_law` | 729 |
| 5 | 26 | `test_walk_front` | 20756 |
| 5 | 27 | `test_your_number_never_reaches_the_mind` | 19787 |
| 6 | 1 | `test_ac10_crash_replay` | 479038 |
| 6 | 2 | `test_archmap` | 12589 |
| 6 | 3 | `test_capability_ledger` | 3975 |
| 6 | 4 | `test_check_record` | 436 |
| 6 | 5 | `test_console_escalations` | 43142 |
| 6 | 6 | `test_console_notices` | 39339 |
| 6 | 7 | `test_console_text_boundary` | 38916 |
| 6 | 8 | `test_criteria_people` | 35647 |
| 6 | 9 | `test_door_files` | 195 |
| 6 | 10 | `test_full_loop_rehearsal` | 37958 |
| 6 | 11 | `test_health_seam` | 53983 |
| 6 | 12 | `test_journey_3_recipient_guided` | 76255 |
| 6 | 13 | `test_lifecycle` | 76105 |
| 6 | 14 | `test_migration_release` | 67968 |
| 6 | 15 | `test_notify_compose` | 90825 |
| 6 | 16 | `test_paging` | 36056 |
| 6 | 17 | `test_proof_export` | 18709 |
| 6 | 18 | `test_readability_floor` | 129 |
| 6 | 19 | `test_replay` | 17656 |
| 6 | 20 | `test_runs_domain_separation` | 196 |
| 6 | 21 | `test_send_worker` | 62628 |
| 6 | 22 | `test_spend` | 52573 |
| 6 | 23 | `test_store_hold_upgrade` | 59745 |
| 6 | 24 | `test_taxonomy` | 58500 |
| 6 | 25 | `test_triage` | 23699 |
| 6 | 26 | `test_walk_join` | 22234 |

**new partition**, one row per module in run order:

| shard | position | module | ms |
|---:|---:|---|---:|
| 1 | 1 | `test_governed_handoff` | 1354338 |
| 1 | 2 | `test_console_quarantine` | 45994 |
| 1 | 3 | `test_console_escalations` | 43142 |
| 1 | 4 | `test_console_freeze` | 38938 |
| 1 | 5 | `test_reason_visible` | 38228 |
| 1 | 6 | `test_cascade_cancel` | 37802 |
| 1 | 7 | `test_prompts` | 36334 |
| 1 | 8 | `test_assignment` | 35477 |
| 1 | 9 | `test_walked_reach` | 31011 |
| 1 | 10 | `test_pii` | 25517 |
| 1 | 11 | `test_triage_exits` | 21739 |
| 1 | 12 | `test_your_number_never_reaches_the_mind` | 19787 |
| 1 | 13 | `test_reassess_identity` | 18478 |
| 1 | 14 | `test_send_deferral` | 17539 |
| 1 | 15 | `test_oidc_expiry` | 2780 |
| 1 | 16 | `test_migrations` | 1417 |
| 1 | 17 | `test_console_design` | 620 |
| 1 | 18 | `test_openai_adapter` | 416 |
| 1 | 19 | `test_criteria_dedupe` | 197 |
| 1 | 20 | `test_runs_domain_separation` | 196 |
| 1 | 21 | `test_readability_floor` | 129 |
| 2 | 1 | `test_governed_handoff_races` | 841780 |
| 2 | 2 | `test_appeals` | 79645 |
| 2 | 3 | `test_lifecycle` | 76105 |
| 2 | 4 | `test_journey_1_member_reports` | 69493 |
| 2 | 5 | `test_sms_help` | 67469 |
| 2 | 6 | `test_tenancy_guard` | 61601 |
| 2 | 7 | `test_taxonomy` | 58500 |
| 2 | 8 | `test_staging_kept` | 55920 |
| 2 | 9 | `test_ledger_as_recorded` | 51287 |
| 2 | 10 | `test_console_dispatch` | 45674 |
| 2 | 11 | `test_notify_token` | 42307 |
| 2 | 12 | `test_console_text_boundary` | 38916 |
| 2 | 13 | `test_console_reject` | 37994 |
| 2 | 14 | `test_native_refusal_reaches_triage` | 37163 |
| 2 | 15 | `test_paging` | 36056 |
| 2 | 16 | `test_send_policy` | 33605 |
| 2 | 17 | `test_freeze` | 30447 |
| 2 | 18 | `test_understand` | 23313 |
| 2 | 19 | `test_policy_floors` | 21028 |
| 2 | 20 | `test_schema_immutability` | 19901 |
| 2 | 21 | `test_proof_export` | 18709 |
| 2 | 22 | `test_stranger` | 13068 |
| 2 | 23 | `test_tsa_charter` | 8021 |
| 2 | 24 | `test_console_route_guard` | 1010 |
| 2 | 25 | `test_section22_seal` | 450 |
| 2 | 26 | `test_stranger_namespace` | 371 |
| 2 | 27 | `test_cascade` | 150 |
| 3 | 1 | `test_ac10_crash_replay` | 479038 |
| 3 | 2 | `test_landing_control` | 143185 |
| 3 | 3 | `test_channel_suppressions` | 112516 |
| 3 | 4 | `test_notify_compose` | 90825 |
| 3 | 5 | `test_notice_page` | 81836 |
| 3 | 6 | `test_journey_3_recipient_guided` | 76255 |
| 3 | 7 | `test_journey_2_operator_accepts` | 69727 |
| 3 | 8 | `test_migration_release` | 67968 |
| 3 | 9 | `test_living_candidate` | 61677 |
| 3 | 10 | `test_stale_clock` | 59310 |
| 3 | 11 | `test_intake_interstitial` | 56829 |
| 3 | 12 | `test_store_terminal_holds` | 52567 |
| 3 | 13 | `test_confession` | 46626 |
| 3 | 14 | `test_graph_release` | 45099 |
| 3 | 15 | `test_console_notices` | 39339 |
| 3 | 16 | `test_console` | 38111 |
| 3 | 17 | `test_criteria_declared` | 37532 |
| 3 | 18 | `test_correction` | 36624 |
| 3 | 19 | `test_consent_carveout` | 33918 |
| 3 | 20 | `test_assignment_words` | 32092 |
| 3 | 21 | `test_walking_skeleton` | 25810 |
| 3 | 22 | `test_fictional_register` | 21719 |
| 3 | 23 | `test_route_properties` | 19699 |
| 3 | 24 | `test_reassess` | 18511 |
| 3 | 25 | `test_q34_q35` | 17160 |
| 3 | 26 | `test_capability_ledger` | 3975 |
| 3 | 27 | `test_audience_delta` | 1105 |
| 3 | 28 | `test_check_record` | 436 |
| 3 | 29 | `test_adapter_sources` | 297 |
| 3 | 30 | `test_member_surface_floor` | 176 |
| 4 | 1 | `test_verification` | 444805 |
| 4 | 2 | `test_suite_integrity` | 149587 |
| 4 | 3 | `test_third_party_verifier` | 126113 |
| 4 | 4 | `test_beat_watch` | 95954 |
| 4 | 5 | `test_living_loop` | 82999 |
| 4 | 6 | `test_epoch_hold` | 76794 |
| 4 | 7 | `test_sms_inbound` | 72115 |
| 4 | 8 | `test_journey_5_verifier_establishes` | 69036 |
| 4 | 9 | `test_stop_during_hold` | 63836 |
| 4 | 10 | `test_session` | 60377 |
| 4 | 11 | `test_intake` | 58297 |
| 4 | 12 | `test_route` | 51590 |
| 4 | 13 | `test_console_posture` | 47009 |
| 4 | 14 | `test_appeal_permanence` | 43287 |
| 4 | 15 | `test_notify_dispatch` | 40845 |
| 4 | 16 | `test_drain_worker` | 38212 |
| 4 | 17 | `test_console_approve` | 37782 |
| 4 | 18 | `test_deflection_channel` | 36265 |
| 4 | 19 | `test_campus_window` | 34042 |
| 4 | 20 | `test_disposition_preflight` | 33172 |
| 4 | 21 | `test_triage` | 23699 |
| 4 | 22 | `test_walk_join` | 22234 |
| 4 | 23 | `test_process_export` | 20351 |
| 4 | 24 | `test_replay` | 17656 |
| 4 | 25 | `test_proof_chain` | 17573 |
| 4 | 26 | `test_gate_shards` | 6408 |
| 5 | 1 | `test_landing_engine` | 436515 |
| 5 | 2 | `test_session_tool` | 159069 |
| 5 | 3 | `test_worker_seams` | 120804 |
| 5 | 4 | `test_crucible_boot` | 105547 |
| 5 | 5 | `test_terminal_organ` | 81985 |
| 5 | 6 | `test_check_landing` | 76528 |
| 5 | 7 | `test_pipeline` | 69919 |
| 5 | 8 | `test_criteria_expand` | 68958 |
| 5 | 9 | `test_send_worker` | 62628 |
| 5 | 10 | `test_store_hold_upgrade` | 59745 |
| 5 | 11 | `test_human_act_actor` | 57003 |
| 5 | 12 | `test_spend` | 52573 |
| 5 | 13 | `test_hardener_names_its_catalogs` | 48596 |
| 5 | 14 | `test_damper` | 43226 |
| 5 | 15 | `test_console_ledger` | 40267 |
| 5 | 16 | `test_provider` | 38006 |
| 5 | 17 | `test_console_instruction` | 37204 |
| 5 | 18 | `test_provider_health` | 36274 |
| 5 | 19 | `test_door_verdict` | 35154 |
| 5 | 20 | `test_memberships` | 31877 |
| 5 | 21 | `test_proof_verify` | 23752 |
| 5 | 22 | `test_proof_merkle` | 22517 |
| 5 | 23 | `test_writer_order` | 20045 |
| 5 | 24 | `test_revoked_during_hold` | 18721 |
| 5 | 25 | `test_archmap` | 12589 |
| 5 | 26 | `test_statespec` | 12408 |
| 6 | 1 | `test_notice_templates` | 361113 |
| 6 | 2 | `test_stranger_ceremony` | 184790 |
| 6 | 3 | `test_session_oidc` | 133705 |
| 6 | 4 | `test_api` | 106767 |
| 6 | 5 | `test_journey_4_maintainer_recovers` | 86671 |
| 6 | 6 | `test_overlay_release` | 77563 |
| 6 | 7 | `test_delivery_receipt_matrix` | 72535 |
| 6 | 8 | `test_model_routing` | 69197 |
| 6 | 9 | `test_corpus` | 66812 |
| 6 | 10 | `test_tenant_coherence` | 60890 |
| 6 | 11 | `test_store_hold_api` | 58485 |
| 6 | 12 | `test_health_seam` | 53983 |
| 6 | 13 | `test_access_matrix` | 49589 |
| 6 | 14 | `test_console_holds` | 45581 |
| 6 | 15 | `test_member_door` | 41841 |
| 6 | 16 | `test_cascade_wire` | 38374 |
| 6 | 17 | `test_full_loop_rehearsal` | 37958 |
| 6 | 18 | `test_criteria_seal` | 37017 |
| 6 | 19 | `test_criteria_people` | 35647 |
| 6 | 20 | `test_restore_reach` | 33464 |
| 6 | 21 | `test_workorder` | 28509 |
| 6 | 22 | `test_rls_probe` | 22562 |
| 6 | 23 | `test_walk_front` | 20756 |
| 6 | 24 | `test_reassess_rides_order` | 18878 |
| 6 | 25 | `test_send_classes` | 17578 |
| 6 | 26 | `test_client` | 7037 |
| 6 | 27 | `test_console_lexicon` | 1131 |
| 6 | 28 | `test_tranche_stop_law` | 729 |
| 6 | 29 | `test_console_panel_sentences` | 381 |
| 6 | 30 | `test_reassess_identity_visible` | 237 |
| 6 | 31 | `test_door_files` | 195 |

## Its limits

- **macOS, not Linux.** CI runs on GitHub's ubuntu-latest (linux/amd64, 4 vCPUs); these weights were taken on macOS arm64. The calibration's b absorbs a uniform ratio and a absorbs the per-job overhead; a module whose cost ratio differs between the platforms shows up only in the residuals.
- **3.14, not CI's 3.12.** The base CI runs used Python 3.12; the weights are 3.14's. After this unit lands CI runs 3.14 too, and the next CI run is the first direct reading.
- **A shared host, over several sessions.** Other agents' runs loaded the machine throughout (the samples above), and the rows were taken at different times. Load inflates every module, not equally.
- **CI's own spread.** On two runs over one tree, shard 2's step took 1525 s (fit A's run) and 1140 s (fit B's run). A projection is a fit, not a promise; the CI run on the landing pull request is the reading of record.
- **One pass for the light rows.** Each module outside the heavy set was measured once (the re-runs above aside), so its noise stands as it was read; only the heavy modules were replicated (above), because they set the largest shard.

## The weights, machine-readable

```json
{
 "weights_ms": {
  "test_ac10_crash_replay": 479038,
  "test_access_matrix": 49589,
  "test_adapter_sources": 297,
  "test_api": 106767,
  "test_appeal_permanence": 43287,
  "test_appeals": 79645,
  "test_archmap": 12589,
  "test_assignment": 35477,
  "test_assignment_words": 32092,
  "test_audience_delta": 1105,
  "test_beat_watch": 95954,
  "test_campus_window": 34042,
  "test_capability_ledger": 3975,
  "test_cascade": 150,
  "test_cascade_cancel": 37802,
  "test_cascade_wire": 38374,
  "test_channel_suppressions": 112516,
  "test_check_landing": 76528,
  "test_check_record": 436,
  "test_client": 7037,
  "test_confession": 46626,
  "test_consent_carveout": 33918,
  "test_console": 38111,
  "test_console_approve": 37782,
  "test_console_design": 620,
  "test_console_dispatch": 45674,
  "test_console_escalations": 43142,
  "test_console_freeze": 38938,
  "test_console_holds": 45581,
  "test_console_instruction": 37204,
  "test_console_ledger": 40267,
  "test_console_lexicon": 1131,
  "test_console_notices": 39339,
  "test_console_panel_sentences": 381,
  "test_console_posture": 47009,
  "test_console_quarantine": 45994,
  "test_console_reject": 37994,
  "test_console_route_guard": 1010,
  "test_console_text_boundary": 38916,
  "test_corpus": 66812,
  "test_correction": 36624,
  "test_criteria_declared": 37532,
  "test_criteria_dedupe": 197,
  "test_criteria_expand": 68958,
  "test_criteria_people": 35647,
  "test_criteria_seal": 37017,
  "test_crucible_boot": 105547,
  "test_damper": 43226,
  "test_deflection_channel": 36265,
  "test_delivery_receipt_matrix": 72535,
  "test_disposition_preflight": 33172,
  "test_door_files": 195,
  "test_door_verdict": 35154,
  "test_drain_worker": 38212,
  "test_epoch_hold": 76794,
  "test_fictional_register": 21719,
  "test_freeze": 30447,
  "test_full_loop_rehearsal": 37958,
  "test_gate_shards": 6408,
  "test_governed_handoff": 1354338,
  "test_governed_handoff_races": 841780,
  "test_graph_release": 45099,
  "test_hardener_names_its_catalogs": 48596,
  "test_health_seam": 53983,
  "test_human_act_actor": 57003,
  "test_intake": 58297,
  "test_intake_interstitial": 56829,
  "test_journey_1_member_reports": 69493,
  "test_journey_2_operator_accepts": 69727,
  "test_journey_3_recipient_guided": 76255,
  "test_journey_4_maintainer_recovers": 86671,
  "test_journey_5_verifier_establishes": 69036,
  "test_landing_control": 143185,
  "test_landing_engine": 436515,
  "test_ledger_as_recorded": 51287,
  "test_lifecycle": 76105,
  "test_living_candidate": 61677,
  "test_living_loop": 82999,
  "test_member_door": 41841,
  "test_member_surface_floor": 176,
  "test_memberships": 31877,
  "test_migration_release": 67968,
  "test_migrations": 1417,
  "test_model_routing": 69197,
  "test_native_refusal_reaches_triage": 37163,
  "test_notice_page": 81836,
  "test_notice_templates": 361113,
  "test_notify_compose": 90825,
  "test_notify_dispatch": 40845,
  "test_notify_token": 42307,
  "test_oidc_expiry": 2780,
  "test_openai_adapter": 416,
  "test_overlay_release": 77563,
  "test_paging": 36056,
  "test_pii": 25517,
  "test_pipeline": 69919,
  "test_policy_floors": 21028,
  "test_process_export": 20351,
  "test_prompts": 36334,
  "test_proof_chain": 17573,
  "test_proof_export": 18709,
  "test_proof_merkle": 22517,
  "test_proof_verify": 23752,
  "test_provider": 38006,
  "test_provider_health": 36274,
  "test_q34_q35": 17160,
  "test_readability_floor": 129,
  "test_reason_visible": 38228,
  "test_reassess": 18511,
  "test_reassess_identity": 18478,
  "test_reassess_identity_visible": 237,
  "test_reassess_rides_order": 18878,
  "test_replay": 17656,
  "test_restore_reach": 33464,
  "test_revoked_during_hold": 18721,
  "test_rls_probe": 22562,
  "test_route": 51590,
  "test_route_properties": 19699,
  "test_runs_domain_separation": 196,
  "test_schema_immutability": 19901,
  "test_section22_seal": 450,
  "test_send_classes": 17578,
  "test_send_deferral": 17539,
  "test_send_policy": 33605,
  "test_send_worker": 62628,
  "test_session": 60377,
  "test_session_oidc": 133705,
  "test_session_tool": 159069,
  "test_sms_help": 67469,
  "test_sms_inbound": 72115,
  "test_spend": 52573,
  "test_staging_kept": 55920,
  "test_stale_clock": 59310,
  "test_statespec": 12408,
  "test_stop_during_hold": 63836,
  "test_store_hold_api": 58485,
  "test_store_hold_upgrade": 59745,
  "test_store_terminal_holds": 52567,
  "test_stranger": 13068,
  "test_stranger_ceremony": 184790,
  "test_stranger_namespace": 371,
  "test_suite_integrity": 149587,
  "test_taxonomy": 58500,
  "test_tenancy_guard": 61601,
  "test_tenant_coherence": 60890,
  "test_terminal_organ": 81985,
  "test_third_party_verifier": 126113,
  "test_tranche_stop_law": 729,
  "test_triage": 23699,
  "test_triage_exits": 21739,
  "test_tsa_charter": 8021,
  "test_understand": 23313,
  "test_verification": 444805,
  "test_walk_front": 20756,
  "test_walk_join": 22234,
  "test_walked_reach": 31011,
  "test_walking_skeleton": 25810,
  "test_worker_seams": 120804,
  "test_workorder": 28509,
  "test_writer_order": 20045,
  "test_your_number_never_reaches_the_mind": 19787
 }
}
```
