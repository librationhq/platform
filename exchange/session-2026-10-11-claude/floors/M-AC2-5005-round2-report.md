*Saved verbatim by the orchestrating hand from worker 5005's round-2 SubagentHandback message (M-AC2 round 2: four cures of the matrix's NOT REFUSED cells, the fifth stopped as a fork; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:31 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5005, round 2: four of the five cures are landed on `claude/ac2-matrix-5005`; the fifth (approver authority) is stopped as a fork. Local only; nothing pushed. Clock read from `date` (IST).

## Starting point
At 18:53:47 IST the worktree had 0 dirty paths and HEAD was `f7cb0cf94`, with 0 containers named 5005. I took the red baseline on that HEAD at 18:59: `Ran 4 tests in 59.866s` / `FAILED (failures=18)`. 54-cell tally: REFUSED 16 · NOT-EXPRESSIBLE 22 · NOT REFUSED 16. Races: 28 failed, exactly `at_the_seam × expire`, 14 per channel.

## The cures (each its own commit; red, then green, then a sabotage that turns it red again)

**1. A revoked token refuses at the claim** — a79486270, dispatch.py. `current_epoch` now refuses when a revoked `case` token exists and no live one does, the same rule `verify_hold_epoch` already applies. An approval with no token is not treated as revoked; revoke-and-reissue reads as live.
- **RED:** worker cell "expired/revoked", revoked half: NOT REFUSED (sent: 2 provider calls, 5 dispatch records), both channels.
- **GREEN:** REFUSED ("…has been REVOKED…"). In the same run, `Ran 2 tests in 54.137s`, the race trials' `revoke_token` cases stayed green.
- **SABOTAGE** (the new check made unreachable with `if False`): `Ran 1 test in 41.800s` / `FAILED (failures=16)`; the cell was NOT REFUSED (sent) again.

**2. The fence checks the expiry** — 5d6f3bab4, dispatch.py. The fence's notice condition now includes `(n.expiry IS NULL OR n.expiry > now())`, using the database clock.
- **RED:** 28 of 400 race trials failed.
- **GREEN:** `Ran 1 test in 56.546s` / `OK`, `failed trials: 0`, 400 of 400.
- **SABOTAGE** (condition removed): `Ran 1 test in 37.434s` / `FAILED (failures=1)`, `failed trials: 28`, the same 28 (landing, invalidation) pairs.

**3. The seal is checked before the dispatch transaction** — f967f05a5, send.py. The four seal refusals moved unchanged into one helper, `_signed_seal`. `run_send` now calls it before the dispatch transaction; `_drive_queued` still calls it for the resume and release paths. No message, order or SQL changed.
- **RED:** worker cell "render hash changed": NOT REFUSED (raised: 0 provider calls, 5 dispatch records).
- **GREEN:** REFUSED, 0 calls, 0 records (`Ran 1 test in 22.510s`).
- **SABOTAGE** (the call in `run_send` removed): `Ran 1 test in 19.778s` / `FAILED (failures=14)`; 5 dispatch records again.

**4. The approval binds the recipient set** — d84beb519, in token.py, compose.py and send.py.
- `token.recipient_digest` commits the signed snapshot's `recipient_count` and its `inclusion_traces::text`.
- `rendering_artifact` stores it as `recipient_digest`, and `artifact_hash` covers it (appended last, read with `.get`).
- `run_send` recomputes it from the signed snapshot and refuses a mismatch, or a missing digest, before anything is minted.
- **RED:** "recipient set changed" sent 3 and "identity swapped under a constant count" sent 2; both reached the outsider.
- **GREEN:** both REFUSED, 0 calls, 0 records (`Ran 4 tests in 39.496s`; races 0 failed).
- **SABOTAGE** (the comparison made unreachable): `Ran 1 test in 21.138s` / `FAILED (failures=12)`; both sent again, outsider reached.

**34374d566** regenerates ARCHITECTURE_MAP.md (one new public symbol, 495 → 496).

**5bc99802a** changes only the module docstring. It names three forks: fork 6 and fork 7 (batch item 29), and the approver-authority fork described below. No cell, assertion or construction changed, so there is no CHECKER_CHANGES entry.

## Cure 5 stopped: the approver-authority fork, for the founder
- **What canon says.** Every acting human maps to a tenant registry of named humans. "approvals … resolve to these, by construction." Roles include `approver`, scoped by zone or building (ARCHITECTURE.md §7.1, lines 1903–1907).
- **What is built.** The registry, `spine.operators` (migrations 0092 and 0099), stores handle, display_name, active and oidc_subject. It has no role and no zone scope. Nothing in `packages/` or `db/` models an approval right.
- **Why I stopped.** Who holds `approver` on the fictional campus is not recorded anywhere. Seeding it would be inventing a campus fact.
- **Option A (recommended).** The founder decides which seats hold `approver`. A migration then stores roles. `current_epoch` checks that `approver_ref` is an active seat of the tenant holding that role, and a trigger on approval inserts enforces the same.
- **Option B (second).** Check seat membership only: refuse any `approver_ref` that is not an active seat of this tenant. This would turn the cell green for another campus's seat and for no seat at all. The cost is existing fixtures: by grep only (not run), the suite uses correction actors that are not seats — "ops.kim", "op.reyes", "R.Okafor", "dispatch.rivera", "dean-okonkwo", "fictional-reviewer" — and those would be refused at the wire. That is a checker change under ruling 235.
- **Option C.** Leave it red. Production approvals made through the console already take the approver from the session; the gap is `record_approval` trusting its argument for every other caller.
- Its four cells stay red.

## Final re-run (HEAD 5bc99802a; the map commit after it changes no code)
- **Module:** `Ran 4 tests in 41.866s` / `FAILED (failures=9)`.
- **54-cell tally:** `{'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}`. The 8 still red are:
  - wrong approver authority: schema and worker, 2 channels each (the cure-5 fork);
  - expired/revoked: schema, 2 channels (fork 6);
  - policy/graph epoch changed: schema, 2 channels (fork 6).
- **18-cell tally:** `{'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1}`, 5 cells by reference to the 54. The ride-back worker cell is still NOT BUILT, named and red.
- **Races:** 400 trials (200 per channel), seed 20261011; sms 8.7 s, email 9.7 s; `failed trials: 0`.

## Modules, once each, `SPINE_TEST_WORKER=5005`, at 5bc99802a
| module | result | tests ran in | real |
|---|---|---|---|
| test_ac2_three_lock_matrix | `FAILED (failures=9)` | 41.866s | 42.34 |
| test_notify_dispatch | `OK` | 18.928s | 19.32 |
| test_epoch_hold | `OK` | 56.989s | 57.31 |
| test_policy_floors | `OK` | 18.037s | 18.34 |
| test_console_approve | `OK` | 18.785s | 19.49 |
| test_send_worker | `OK` | 17.801s | 18.10 |
| test_cascade_wire | `OK` | 19.236s | 19.59 |
| test_delivery_receipt_matrix | `OK` | 39.229s | 39.58 |
| test_tenancy_guard | `OK` | 18.631s | 18.79 |
| test_suite_integrity | `OK` | 40.302s | 40.50 |
| test_fictional_register | `OK` | 13.043s | 13.16 |
| test_governed_handoff_races | `OK` | 413.540s | 414.27 |

Test counts: 4, 17, 10, 5, 11, 20, 11, 16, 11, 6, 13 and 57 respectively.

- **Not run:** test_migrations and test_schema_immutability, because no migration was added.
- **Architecture map:** `python3 tools/archmap.py --check` first reported 495 vs 496 public symbols. I regenerated it (34374d566), and it now reports `byte-equal to regeneration`.
- **Person-data scan:** the repository's own guard, `pii.non_fictional_pii`, over every line added in a2eed0dfb..HEAD (1302 added lines in 6 files at 5bc99802a): kinds `[]` for every file.
- **Containers:** 0 named 5005 at the end. Worktree: 0 dirty paths.

## Files (numstat a2eed0dfb..34374d566; sha256 first 16 hex; lines)
- packages/spine/tests/test_ac2_three_lock_matrix.py: +1141 −0 · e464fe900a50ef88 · 1141
- packages/spine/notify/send.py: +84 −44 · bd3d5fbec869e2dc · 1815
- packages/spine/notify/dispatch.py: +40 −2 · ce866884f46e06bd · 1097
- packages/spine/notify/token.py: +19 −0 · f2cfb62dcc6fb7f5 · 508
- packages/spine/notify/compose.py: +16 −3 · 2fd3a74f341d13c4 · 910
- ARCHITECTURE_MAP.md: +4 −2 · a4c9212d485d1763 · 1620

## Residuals, not done, and disclosures
- **Modules I was not allowed to run.** These exercise the changed code and are not on the list, so I did not run them: test_notify_compose, test_console_instruction, test_notice_templates (artifact and `artifact_hash`), test_confession, test_terminal_organ, test_verification, test_living_loop, test_full_loop_rehearsal, test_worker. Run them, or authorize me to, before landing.
- **Compatibility break (cure 4).** An approval sealed before d84beb519 no longer matches its stored `rendering_hash`, so the wire refuses it. Nothing is persisted at T0, but `evals/records/the-47-mind-outputs-2026-08-29.sql` holds approval rows that would refuse if replayed.
- **Unwitnessed part of cure 4.** Including the digest in `artifact_hash` is a second safeguard. A sabotage removing it would survive the matrix; the comparison in `run_send` is the part that actually refuses. Not measured.
- **Residual from cure 3.** The seal refusal sits after the fence, so the outbox item is left `executed` with nothing minted. That is the same state `run_send`'s existing refusals before minting leave (no signed snapshot, the count check, no timezone). Dispatch records are 0 by the definition used throughout.
- **Commit message slip.** Cure 3's message says "RED (HEAD 5d6f3bab4's tree)". The render cell's red was actually measured at f7cb0cf94 and on cure 1's tree; cure 2 touched only the fence's notice condition. I did not amend the commit.
- **Commit trailers.** Round 2 commits carry the harness's current lines (`Co-Authored-By: Claude Opus 5.5`, `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm`). Round 1 commits carry the local session id the brief gave.
- **Process.** No agents spawned; tokens not measured.

## Revert
- Round 2 only: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac2-matrix-5005 revert --no-edit 34374d566 5bc99802a d84beb519 f967f05a5 5d6f3bab4 a79486270`
- Whole branch: add `f7cb0cf94 6c9b72795 72a13764f b22ef4016` to the end of that command.

Branch `claude/ac2-matrix-5005` (local, not pushed):
34374d566981da90e734db2bc545d826496ed6df
