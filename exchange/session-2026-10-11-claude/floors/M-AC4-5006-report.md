*Saved verbatim by the orchestrating hand from worker 5006's SubagentHandback message (M-AC4, the emergency-overlay and confirmed-handoff matrix; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:24 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5006 — AC-4: the emergency overlay and the confirmed handoff. Worktree /Users/deepankerseth/Work/.libration-platform-worktrees/ac4-matrix-5006, branch claude/ac4-matrix-5006, local only, not pushed (the brief said never push). Times below come from `date` (IST).

## Resume (coordinator's message, 18:47 IST)
I measured the worktree at 18:49:28.
- `git status --porcelain` showed one dirty path: ` M packages/spine/tests/test_ac4_overlay_handoff_matrix.py`.
- HEAD was `76d545c9a`.
- `git log --oneline a2eed0dfb..HEAD` showed `76d545c9a` (map) and `9db2c0808` (module).
- No 5006 container existed.

**Already finished before the stop:**
- the module (commit 9db2c0808);
- the regenerated map (76d545c9a);
- sabotages S1, S3 and S5, each run and then reverted;
- a full module run on 9db2c0808, which ended 17:27:02: "Ran 12 tests in 375.901s / OK".

**Half-done at the stop:** a finished refactor and comment pass, not yet committed:
- the silent-desk apparatus became one context manager;
- three `ponytail:` comments were added;
- the merge docstring stopped naming a third condition it never asserted;
- FX-2 now picks the governed fact by its `variant`.

I reviewed that diff, committed it as 32fdd1a1e, then ran the whole module list once, in order.

## What I built (no product code changed)
`packages/spine/tests/test_ac4_overlay_handoff_matrix.py` holds six classes.

**`AC4PublishedLists`** (no database):
- The published eight phases equal `statespec/model.py`'s eight non-terminal bases, by name and in the enum's own order (asserted).
- The terminal exits that (d) attempts are derived from the statespec (a walk of reachable tuples with a live overlay, asking each action with the overlay released) and must equal the typed table.
- Merge hold transfer is a named NOT-APPLICABLE. A token scan of every product module outside `statespec/` must find no `"merge"` and no `"card.merged"`, and the model must refuse `merge` under a live overlay. The day a merge producer lands, the scan turns RED.

**Four outcome classes**, one database each (I grouped by outcome rather than by phase, because the beat is campus-wide and one 60-second cadence then serves all eight phases):

| Class | Outcome |
|---|---|
| `AC4AckOnFirstContact` | first desk accepts |
| `AC4AckAfterRetry` | desk store busy (the C-W19 write lock), reconcile, then the same desk retried and accepts |
| `AC4EscalatedToTheNextRung` | first desk refuses; at entry + 60 s the second desk accepts |
| `AC4UnconfirmedPastTheClock` | both desks refuse; no human confirmation |

Every phase is reached by product transitions. No card row is written directly. Per phase:
- `received`: the report itself.
- `understanding`: `enter_understanding`.
- `triage_review`: a beat with an ambiguous stub model.
- `triaged`: the same, then the ratify route.
- `routing_exception`: a confident stub that names the annex.
- `active`: a confident stub.
- `resolved_pending_proof`: the living loop's walk to the gate, then the terminal organ (which holds the card at `guard` on `seal_proof`).
- `reopened_for_correction`: the same, then the reopen route.

The order differs from the brief's: the tripwire fires only at intake (`intake/intake.py:113`), so the overlay is `engaged` from birth. The base phase is moved first, and the deflection is rendered after.

Each of the 32 traces checks five things:
- **(a)** exactly one `redirect.deflection_sealed`, with its chain row recomputed;
- **(b)** the card's tuple, audiences and notices unchanged; every event sealed before the render unchanged; every event sealed since is `redirect.*` or `page.*`;
- **(c)** merge is N/A by the scan above;
- **(d)** each terminal exit the model allows is attempted through its producer (`not-campus` for `early_not_campus`, or the terminal organ's recorded hold for `seal_proof`) and otherwise through `commit_action`. Each is refused with the overlay among its holds. In outcomes 1–3 the overlay is released after the confirmation;
- **(e)** the page row plus a sealed `page.sent`, asserted exactly where the product's `_PAGE_OWED` rule owes one.

**Outside the matrix:**
- FX-2: governed fact inside the clock and naming the valid, sealed standing artifact, asserted together on 8 cards.
- Duplicate receipt: a second confirmation gets 409 and only one seal is in the chain; the desk replay is idempotent; a different second receipt is refused with `eh_attempt_immutable`.
- Premature terminalization: the `:716` shape on a real member card, plus the store's own CHECK.
- Manual-path exhaustion: `ladder_exhausted`, paged, still held.
- Safety-desk failure: see the product gap below.

**The 32-row table** (from R_matrix.log), counting cells:
- (a) 32 PASS
- (b) 32 PASS
- (c) 32 N/A (no merge producer)
- (d) 28 PASS and 4 N/A — `reopened_for_correction` reopened from `resolved_pending_proof` has no terminal exit in the model, so it is named, not passed
- (e) 32 PASS. Outcome 1 is "not owed"; outcomes 2, 3 and 4 are "paged, sealed".
- 0 FAIL, 0 MISSING.

## Files (diff a2eed0dfb..HEAD, numstat)
- `1251 0 packages/spine/tests/test_ac4_overlay_handoff_matrix.py` — sha256/16 `37a17635ba485981`, 1251 lines.
- `2 1 ARCHITECTURE_MAP.md` — sha256/16 `07811ddf4931f06a`, 1619 lines; regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.

## Red first, and the sabotages
No product code was written, so there was nothing for a witness to be red against first. Signal was shown by sabotaging the code each witness covers. Each sabotage was reverted with `git checkout --` and the tree was clean afterwards.

**S1** — removed `s.overlay not in OVERLAY_LIVE` from `terminals_unblocked`.
- Result: "Ran 4 tests in 27.988s / FAILED (errors=7)". Seven times: `psycopg.errors.CheckViolation: new row for relation "cards" violates check constraint "overlay_blocks_terminals"`.
- That is (d) red on 6 phases plus test_d red. The store CHECK still blocks the terminal, but the witness requires the statespec's own refusal.
- `test_overlay_release` and `test_statespec` would also catch S1.

**S3** — removed the overdue clause from `_PAGE_OWED`.
- Result: "Ran 3 tests in 158.915s / FAILED (failures=8)". Eight times: `AssertionError: 0 != 1 : []` — outcome 4's (e) on every phase.
- Whether any existing module catches S3 was not measured.
- My first S3 attempt contained a SQL syntax error that I introduced myself (an extra parenthesis). I reran it correctly.

**S5** — widened the confirmation compare-and-set to accept `handoff_confirmed`.
- Result: "Ran 4 tests in 25.389s / FAILED (failures=1)" with `AssertionError: 200 != 409`.
- `test_overlay_release.py:136` also catches it.

I ran no sabotage for (a), (b) or FX-2's pairing, so whether those checks carry signal of their own is not established.

## Runs, one module per call (`SPINE_TEST_WORKER=5006`)
| Module / command | Result | Wall (time -p) |
|---|---|---|
| test_ac4_overlay_handoff_matrix | "Ran 12 tests in 423.827s / OK" | real 424.62 (7.1 min, under 12) |
| test_governed_handoff | "Ran 91 tests in 728.335s / OK" | real 729.00 |
| test_overlay_release | "Ran 11 tests in 38.168s / OK" | real 38.93 |
| test_console_holds | "Ran 25 tests in 22.404s / OK" | real 23.12 |
| test_governed_handoff_races | "Ran 57 tests in 414.227s / OK" | real 414.83 |
| test_journey_1_member_reports | "Ran 1 test in 21.731s / OK" | real 22.55 |
| test_stale_clock | "Ran 21 tests in 19.529s / OK" | real 19.82 |
| test_suite_integrity | "Ran 6 tests in 41.085s / OK" | real 41.27 |
| test_fictional_register | "Ran 13 tests in 12.108s / OK" | real 12.21 |
| `python3 tools/archmap.py --check` | "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" | exit 0 |

- test_stale_clock left `spine-intake-test-pg-5006` running (it never calls `stop_db`). I removed it with `docker rm -f -v spine-intake-test-pg-5006`.
- Docker count of 5006 containers at the end: **0** (printed at 19:21:22).
- At 6 shards, the new module lands in shard 6, not in test_governed_handoff's shard. That shard's total wall time was not measured.

## Findings
**F1 — PRODUCT GAP on the safety-desk failure leg.** Reported and not asserted; I invented no behaviour.
- The first unanswered entry works: the episode goes `manual_required/backend_unavailable` with recovery owed, and the on-call human is paged at once (asserted).
- The second unanswered entry is recorded nowhere. `triage/handoff.py:1306` writes the same `actual_result_kind='unavailable'`, and `db/migrations/0127_governed_emergency_handoff.sql:1083` (`IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW`) drops it.
- Reproduction (test_c, its printed line): `AC4_DESK_FAILURE after the second unanswered entry: {"episode": ["queued", null, false], "attempts": [[0, "prepared", "unavailable", "claimed", 2]], ..."manual": {}}`. The episode reads `queued` while the desk is down.
- There is also no cascade past the one on-call contact: `handoff.py:1394` sets `"cascade": "none_configured"` after the 30-minute ack clock. That arm is cited only; its witness is `acceptance_C_W15c` and it was not run.

**F2 — the standing artifact blocks `resolved`.** The artifact's proof `emergency_handoff.artifact_ratified` is sealed with no card. The terminal organ exports the whole campus chain, and `proof/verify.py:546` refuses any event not covered by a checkpoint; the chain organ only anchors cards (`worker.py:1227`). So on any campus that has ratified an artifact, every pending card holds at `coverage` and none can reach `resolved`.
- Reproduced in my first run: `'layer': 'coverage', 'detail': 'event seq 1 (card None) is covered by no verified checkpoint …'`.
- The module now ratifies after the build so the overlay's own `guard` hold is the one measured. This changes no product code. I graded it P1 (it blocks a terminal on every artifact campus); that grade is for the orchestrator.

**F3 — the overlay engages only at intake.** No producer exists for `overlay_engage` on an existing card, nor for `overlay_reengage`. So a live overlay on a reopened card is reachable only with prior = `resolved_pending_proof`.

**F4 — a human may confirm with no desk receipt.** This is ruling ④'s design: test_d here, and the existing C-W2/C-W23(e), both do it. Every confirmation I drove carries exactly one sealed `redirect.handoff_confirmed`. I did not read this as the brief's P0 ("confirms without its receipt"), but it is the orchestrator's to judge.

**F5 — no P0.** No terminal committed under a live overlay anywhere.

**Claims in the investigation (floors-INV-4961-AC1-4.md §AC-4), checked against the code:**
- Correct: journey `:630–682`, console_holds `:716` and `:95`, overlay_release `:136`, governed_handoff `:3410`.
- Wrong: races `:139–140` is a duplicated JSON key in the entry refused as `conflict`, not a duplicate receipt. Receipt idempotency is races `:89` and `:153`.
- Wrong: console_holds `:794` is about audiences and notices, not the overlay.

## What I did not do, and why
- **CHECKER_CHANGES entry:** none written, because no existing checker or test changed.
- **The 30-minute stale-page arm of the desk failure:** not run, because no clock is overridden in this module.
- **Commit attribution:** the commits carry the brief's trailers (`Claude-Session: local_a946506c-…`, `Co-Authored-By: Claude Fable 5.1`), not the harness default line (`Co-Authored-By: Claude Opus 5.5` plus its session URL). I followed the brief; you may want to change this.
- **Grouping:** one database per outcome rather than per phase, for the reason given above.

## Revert
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac4-matrix-5006 revert --no-edit 32fdd1a1e 76d545c9a 9db2c0808`

Logs are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5006/`:
- R_matrix.log
- R_gh.log
- R_or.log
- R_ch.log
- R_ghr.log
- R_j1.log
- R_sc.log
- R_si.log
- R_fr.log
- sab1.log
- sab3.log
- sab5.log
- run1.log (the coverage hold)

32fdd1a1e8446e439b6ca9caad031608760d8043
