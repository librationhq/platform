*Saved verbatim by the orchestrating hand from worker 5058's SubagentHandback message (DOOR-AC2-a round 2, the ordinary door over AC-2's round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:44 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5058: ordinary door over AC-2 round 2 (`f7cb0cf94..34374d566`; whole unit `a2eed0dfb..34374d566`). Worker 5058, report only. I wrote nothing in W or H. Times are IST, read from `date`.

**Your premise does not match my record.** You said the session limit stopped me at item 5. My scratch logs show item 5 finished: all 20 module runs are logged, the last one (test_fictional_register) ended at 21:07:13, and my probes ran until 21:11:38. My last measurement was at 21:14:41. All that was left was this report. I have no view of the harness side of the cut, so I cannot say what you saw at 21:05.

**State, measured three times**
- **Start (20:10:17):** W HEAD `34374d566981da90e734db2bc545d826496ed6df`, branch `claude/ac2-matrix-5005`, porcelain empty. 16 containers belonging to other workers, none named 5058.
- **End (21:14:41):** W HEAD the same, porcelain 0 lines, 0 containers named 5058. All exports under `/private/tmp/claude-501/5058/` deleted, as the brief says. H's porcelain is the same 5 entries as at session start.
- **Resume (00:40:14, 2026-10-12):** W HEAD `34374d566`, porcelain 0, export dir empty (I deleted it at 21:14:41), 0 containers named 5058, 45 scratch logs intact. I did not rebuild the export because no run is left that needs it.

**Item 1: commits and file table**
- `git log --oneline f7cb0cf94..34374d566 | wc -l` → 6 (a79486270, 5d6f3bab4, f967f05a5, d84beb519, 5bc99802a, 34374d566).
- `git diff --numstat a2eed0dfb..34374d566` → exactly six files, matching the report's table:

| file | added | removed |
|---|---|---|
| ARCHITECTURE_MAP.md | 4 | 2 |
| compose.py | 16 | 3 |
| dispatch.py | 40 | 2 |
| send.py | 84 | 44 |
| token.py | 19 | 0 |
| test_ac2_three_lock_matrix.py | 1141 | 0 |

- The sha256 prefixes and line counts all match the report's table (e464fe900a50ef88/1141, bd3d5fbec869e2dc/1815, ce866884f46e06bd/1097, f2cfb62dcc6fb7f5/508, 2fd3a74f341d13c4/910, a4c9212d485d1763/1620).
- Walled-path grep over the name list → 0. `git diff a2eed0dfb..34374d566 -- tools/stranger_sources.json | wc -c` → 0.
- No sealed file was touched, and nothing under db/, evals/, tools/ or .github/ changed (diff --stat is empty).
- Sums: +1304/−51 at 34374d566, and +1302/−50 at 5bc99802a. The brief's "+1,302" is the 5bc99802a figure (see A8).

**Item 2: each cure read, then sabotaged**
Method: `git archive` of each tree with the walled pathspecs excluded, unpacked under `/private/tmp/claude-501/5058/`. Each sabotage was one exact-match replacement by my own helper. After each run I restored the file and `cmp` gave exit 0 every time; at the end all six files were cmp-equal to W, then I deleted the exports.

- **Cure 1** (dispatch.py:375–389). The new rule is "a revoked case token exists and no live case token does", the same rule as `verify_hold_epoch` (:603–617). I probed it on the pristine tree:
  - with no token at all, the notice sends;
  - with the token revoked and a new one issued, it sends;
  - with the case token revoked and an addition_policy token live, it is REFUSED ("…has been REVOKED…").
  - Sabotage (`if False:`) on the final tree → `Ran 1 test` / `FAILED (failures=10)`: the 8 standing reds plus the revoked worker cell on both channels (sent: 2 calls, 5 records).
  - The same sabotage on cure 1's own tree (a79486270) → `FAILED (failures=16)`, the maker's figure.
- **Cure 2** (dispatch.py:888). The fence now checks `(n.expiry IS NULL OR n.expiry > now())`. The fence runs on an autocommit connection, by contract (:199–211), so `now()` is the time of the fence statement itself.
  - Sabotage (the line removed) → test_d `FAILED (failures=1)`, `failed trials: 28 — {('email','at_the_seam','expire'): 14, ('sms','at_the_seam','expire'): 14}`. The first failing trials show 2 calls, 5 records and the fence executing the item.
- **Cure 3** (send.py: the `_signed_seal` helper, called at :613 before the dispatch transaction and still called in `_drive_queued`). All 42 removed lines reappear verbatim in the added lines.
  - Sabotage (the call at :613 removed) → final tree `FAILED (failures=10)`: render-hash worker cell on both channels (raised: 0 calls, 5 records).
  - On its own tree (f967f05a5) → `FAILED (failures=14)`, the maker's figure.
- **Cure 4** (token.py:465 `recipient_digest`; compose.py:326 stores it and :371 adds it to `artifact_hash`; send.py:557–594 compares it before anything is minted). A missing digest is refused by the code (`!= None`).
  - Sabotage (`if False:`) → `FAILED (failures=12)`. "Recipient set changed" sent 3 calls / 7 records; the swap sent 2 calls / 5 records; the outsider was reached in all four cells.
- **The unwitnessed half (digest removed from `artifact_hash`).** No test caught it:
  - AC-2 module: `FAILED (failures=9)`, the same named set as the baseline;
  - test_notify_compose: 21 OK;
  - test_send_worker: 20 OK;
  - test_notice_templates: 47 OK;
  - test_console_instruction: 12 OK.
  - My probe shows the coverage does matter. I rewrote the snapshot and the artifact's digest together, each past its INSERT-only trigger. With the coverage removed, the send went through on both channels and reached the outsider. With pristine code, both channels were REFUSED ("stored artifact does not match its sealed rendering_hash"). See A2.

**Item 3: tallies from my own run of the module on W** (`Ran 4 tests in 208.850s`, `FAILED (failures=9)`)
- **54 cells:** `{'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}`. The 8 are exactly:
  - wrong approver authority, schema and worker, both channels (the approver fork; schema sent 2 calls / 3 records, worker sent 2 calls / 5 records);
  - expired/revoked, schema, both channels (fork 6);
  - policy/graph epoch changed, schema, both channels (fork 6).
- **18 cells:** `{'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1}`, 5 of them by reference to the 54.
- **Races:** `400 trials … seed 20261011`, `failed trials: 0`.
- **The 9 failures:** the 8 subtests of test_b above plus 1 subtest of test_c (reporter ride-back, worker, NOT BUILT). Nothing else failed.

**Item 4: the compatibility break from cure 4**
- `git grep the-47-mind-outputs 34374d566 -- evals/ packages/ scripts/ tools/ db/ .github/ web/ …` → exit 1, no hits. Only prose records name the file.
- No code reads any `evals/records/*.sql`; the only `*.sql` globs are over db/migrations.
- db/ holds only migrations plus `apply_harness.py`. Its approval inserts are schema witnesses that never reach `artifact_hash` or `run_send`.
- No production code outside compose.py and send.py recomputes `artifact_hash`, and there is no verifier copy.
- Every artifact comes from `rendering_artifact`, called only from `record_approval`; confessions go through it too.
- Grade: fail-closed and latent. A pre-cure approval refuses at the wire and never sends wrongly. P3.

**Item 5: the nine plus eleven modules, once each on W, all OK**
Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5058 PYTHONPATH=W python3 -P -m unittest …`, one per shell call.
- notify_compose 21 tests / 40.2s
- console_instruction 12 / 24.8s
- notice_templates 47 / 133.2s
- confession 53 / 28.7s
- terminal_organ 28 / 28.1s
- verification 47 / 266.5s
- living_loop 20 / 114.0s
- full_loop_rehearsal 1 / 54.5s
- "test_worker" does not exist. I ran the two nearest names: drain_worker 14 / 62.9s and worker_seams 19 / 154.3s
- notify_dispatch 17 / 43.7s
- epoch_hold 10 / 118.9s
- policy_floors 5 / 38.6s
- console_approve 11 / 41.1s
- send_worker 20 / 40.6s
- cascade_wire 11 / 39.1s
- delivery_receipt_matrix 16 / 145.2s
- tenancy_guard 11 / 25.6s
- suite_integrity 6 / 42.1s
- fictional_register 13 / 13.5s

Also:
- `python3 -P W/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- Person-data: `pii.non_fictional_pii` over all 1304 added lines gave kinds `[]` for each of the six files. A positive control (computed strings, never printed) returned `['email','phone']`, so the guard does detect.
- `docker ps -a … | grep -c 5058` → 0.

**Item 6: trailers and the commit-message slip**
- Round 1's four commits carry `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`, written above `Co-Authored-By`.
- Round 2's six carry `Co-Authored-By: Claude Opus 5.5` and then `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm`.
- No commit carries `Landing-Basis` (see A6 and A9).
- Cure 3's message says "RED (HEAD 5d6f3bab4's tree)". I measured that tree: test_b `FAILED (failures=14)`, render-hash worker cell NOT REFUSED (0 calls, 5 records). So the sentence is true of that tree; the maker's slip is only that they did not measure it there. It is disclosed and not amended, which is correct under append-only.

## BLOCKING
**None.**

## Advisory
- **A1. A stale docstring now contradicts the code.**
  - `proceed_to_wire`'s docstring (dispatch.py:775–784, written in f7cb0cf94) still says "The leg is NOT met: an expiry that passes … is refused by `current_epoch` only, not by the fence".
  - That is false since 5d6f3bab4: the fence checks the expiry at :888.
  - The window after the fence is still unmeasured, so "not to be reported as met" may stand, but the reason it gives is wrong. The fix is an appended correction.
- **A2. The digest's inclusion in `artifact_hash` does the work but has no witness.**
  - Removing it survives five modules (item 2).
  - My probe shows it stops a send to an outsider when the snapshot and the artifact are rewritten together.
  - `test_EVERY_content_field_moves_the_hash` (test_notify_compose.py:840–849) uses a hardcoded field list that lacks `recipient_digest`.
  - By construction (not driven): the same bypass could also recompute `rendering_hash`, since `artifact_hash` has no key.
- **A3. Two of cure 1's properties have no witness at `current_epoch`.**
  - Revoke-and-reissue reading as live, and the case-only partition, behave as stated in my probe.
  - No test covers either: the only policy-token witness is `verify_hold_epoch`'s (test_epoch_hold.py `test_revoking_the_CASE_token_refuses_even_with_a_LIVE_policy_token`), and no test anywhere covers rotation.
  - Latent: production never calls `issue_token` and writes no `revoked_at`.
- **A4. The module uses two definitions of "clean".**
  - Measured: the render, recipient and swap worker cells are REFUSED but leave the outbox item `executed`.
  - The module's own race leg counts `executed` as a failure (test file :1117, "the fence executed the item"). The 54-cell verdict does not, so the maker's "by the definition used throughout" is not exact.
  - No production code reads `'executed'`. The item is never retried and the notice stays `approved`.
  - The maker disclosed this for cure 3. Whether `executed` counts as a dispatch record is the hand's call.
- **A5. The module is red by design, so landing it as is turns the oracle red.**
  - It has no skip and no expectedFailure.
  - `evals/statespec_shards.py:140` (`GLOB = "test*.py"`) sweeps it into the gate.
  - Landing needs the forks ruled (item 34 and batch item 29) or a ratified marker for cells that stay red.
- **A6. The branch cannot land in its current commits.**
  - `check_trailers` reads every commit in the range (check_landing.py:685–705, 921–931).
  - None of the 10 commits declares `Landing-Basis`, so all 10 would be refused; the landing must be re-cut.
  - I read the code; I did not run check_landing.
- **A7. Stale line references.** The test module's docstring and the maker's report cite `send.py:153` and `:598`. Round 2's own edits moved them to :154 and :619.
- **A8. Count discrepancy in the brief.** The brief's "+1,302" is the 5bc99802a figure; the unit at 34374d566 is +1304/−51. The report's own table matches the numstat exactly.
- **A9. The session trailer names a session, not an agent.**
  - Round 2's session URL is the same URL that appears in this door's own harness attribution.
  - So the trailers cannot show maker ≠ checker; that rests on the worker ids, 5005 and 5058.
  - Both trailer shapes pass the session-trailer check by key.
- **A10. A slip of my own.** I ran one chain containing a `cd`: a read-only grep over W's tests directory. Nothing was written. I am disclosing it.

## Could not verify
- CI runs Python 3.12; I ran Python 3.14.3 locally.
- I ran only the named modules. Other `run_send` consumers did not run: test_governed_handoff, the journeys, test_walked_reach, test_process_export, test_cascade_cancel, test_lifecycle, test_paging. The maker reports test_governed_handoff_races OK; I did not run it. No full oracle was run.
- The ratified six send classes are SEALED — PENDING, so I cannot say whether the 18 matches the ratified 18.
- The window after the fence and before `adapter.send` was not probed, by me or the maker.
- The three-way rewrite (snapshot, artifact digest and `rendering_hash` together) was not driven. A2's ceiling is reasoned, not measured.
- My wall times were 3 to 6 times the maker's, with 16 other workers' containers running, so the maker's timings are not reproduced.
- I cannot establish the maker's run order. The commit timestamps are only plausible for the runs claimed.
- I cannot see the harness's account of the 21:05 termination your message describes (see the top of this report).

SAFE
