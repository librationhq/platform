*Saved verbatim by the orchestrating hand from worker 5005's round-3 SubagentHandback message (M-AC2 round 3 on door 5058's advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5005, round 3 (door 5058's advisories). Five of the six build items are done, one commit each; item 5 is not built (it cannot be expressed lawfully; options below). Branch `claude/ac2-matrix-5005`, local only, no push, no fetch. Times are IST, read from `date`.

## State
- **At 00:45:00 on 2026-10-12, before any edit:** HEAD `34374d566981da90e734db2bc545d826496ed6df`, 0 dirty paths, 0 containers named 5005. I read the door report whole.
- **At 01:10:06:** HEAD `64f38b349f3947a15c7d44f5daf38d98b7f34d66`, 7 new commits, 0 dirty paths, 0 containers.

## Items

**1. The recipient digest inside the seal (A2).**
- **dbddf6fc1** adds `test_e_the_DIGEST_rides_INSIDE_the_seal` to the AC-2 module. It rewrites the signed snapshot (one person swapped for the outsider) and the artifact's `recipient_digest` together, each past its INSERT-only trigger as the owner, on both channels.
  - **RED** (the digest field removed from `artifact_hash`; sabotage not committed): `Ran 1 test in 20.104s` / `FAILED (failures=2)`. The outsider was reached on both channels (`'+15550103' unexpectedly found…`, `'ac2-m2-out@example.edu' unexpectedly found…`).
  - **GREEN:** `Ran 1 test in 22.340s` / `OK`. The send stops at "does not match its sealed rendering_hash" with 0 calls and 0 records.
  - **Ceiling, stated in the docstring:** `artifact_hash` takes no key, so the same owner-level bypass could recompute `rendering_hash` too. The witness proves the seal binds the digest. It does not prove the code can stop an owner who rewrites all three.
- **81b64c90e** adds `"recipient_digest": "0" * 64,` plus a two-line comment to `test_EVERY_content_field_moves_the_hash`'s list in `test_notify_compose.py`. This changes an existing checker, so it has register entry 32 (below).
  - **RED** (same sabotage): `Ran 1 test in 21.463s` / `FAILED (failures=1)`, subtest `field='recipient_digest'`.
  - **GREEN:** `Ran 1 test in 21.131s` / `OK`.

**2. Cure 1's two promises, tested directly on `current_epoch` (A3).** Commit 2a4774978 adds two tests to the AC-2 module:
- `test_f`: revoke the case token and issue a new one; the epoch pins only the new token.
- `test_g`: a revoked case token next to a live `addition_policy` token still refuses ("REVOKED").

Each was shown red by its own sabotage of cure 1:
- **(a)** change the check to `if any_revoked:` (ignores live tokens): `Ran 2 tests in 22.368s` / `FAILED (errors=1)`. test_f errors (EpochStale "…REVOKED…"); test_g stays green.
- **(b)** drop `kind = 'case'` from the live-token check: `Ran 2 tests in 22.446s` / `FAILED (failures=1)`. test_g fails ("EpochStale not raised"); test_f stays green.
- **GREEN:** `Ran 2 tests in 22.167s` / `OK`.

**3. `proceed_to_wire`'s docstring (A1)** — commit f85058473. I appended a dated correction that points back to the earlier paragraph; nothing above it was rewritten.
- The race leg as the trials define it (claim to the fence's UPDATE) is measured and met since 5d6f3bab4.
- The window after the UPDATE and before `adapter.send` is still not to be reported as met, because no trial lands there. By reading (not measured), only the dispatch transaction's state check and `_move`'s per-row freeze checks act in that window. Nothing re-reads the tokens or the expiry.
- Docstring only; `archmap --check` is byte-equal.

**4. One definition of "clean" (A4)** — commit 68cb7f669. The module docstring now defines it once: zero provider calls and zero dispatch records, in every cell and every trial.
- **Why the races assert one thing more:** their subject is the fence. The invalidation lands before it, so an outbox item left `executed` means the lock failed.
- **Why the 54's content cells differ:** render hash, recipient set and identity swap leave the authorization unchanged, so the fence authorizes by design. The seal or the digest check refuses after the fence and before anything is minted, leaving the item `executed`.
- **What `executed` means for the notice,** by reading the worker:
  - It is never retried: `_pending_items` takes only `pending` items, and `_arm_approved` arms only a notice with no outbox item at all.
  - The notice stays `approved`, is sent to nobody, and nothing dead-letters or pages it. It is a refused strand, visible only in the rows.
- Each worker cell's detail now prints its outbox state. Measured: render hash, recipient set and identity swap `executed`; approval absent, expired/revoked, policy/graph and the second campus's item `pending`.
- No verdict changed: `Ran 1 test in 32.834s` / `FAILED (failures=8)`, the same eight.

**5. Expected-failure markers on the eight fork cells (A5): not built.** The marker cannot be expressed lawfully.
- **Why not:**
  - `unittest` marks an expected failure per test method, never per subtest.
  - `test_suite_integrity`'s `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` refuses the marker on any collected test: "If a skip is ever genuinely right, that is a founder decision — a recorded amendment, not a decorator."
  - So every form needs the founder's recorded amendment, and I did not build one.
- **What stays as is:** the eight fork cells and the NOT BUILT ride-back cell remain plain failing subtests, each printed in its table. The module is red at landing.
- **Option A (recommended if the forks will not be ruled soon):** the founder records an amendment admitting markers for named fork cells.
  - Then the eight cells move into three fixed test methods, each marked expected-failure with its fork and batch item in the docstring: approver authority (4 cells, batch item 34); fork 6 expired/revoked, schema (2 cells, item 29); fork 6 policy/graph, schema (2 cells, item 29).
  - The integrity guard gets an allowlist of exactly those three test ids. That is a checker change and gets a register entry.
  - When a fork is cured, its method passes unexpectedly and fails the run; removing the marker is then a checker change, red first.
- **Option B (not recommended):** assert that exactly those eight cells are NOT REFUSED, which turns the module green with no decorator. It defeats the guard's stated purpose ("actively failing and being counted as health") and would need the same word from the founder.
- **Option C (recommended first if a ruling is near):** hold this module's landing until items 29 and 34 are ruled.
- In every option the NOT BUILT cell stays a plain failure. It is a build gap, not a fork.

**6. Stale line references (A7)** — commit 4f0cdcd82.
- `send.py:153` is now `:154` (`_ACCEPT_STATE`) and `:598` is now `:619` (`run_send`'s channel list), in both places the module names them. My round-1 report also cited the old numbers; these are the corrections.
- Per the rule, the two `path` variables and the subtest keyword are renamed `src`, `route` and `road`.
- No logic changed. The controls pass and the 18's tally is unchanged (`Ran 2 tests in 25.909s` / `FAILED (failures=1)`, the NOT BUILT cell).

**7. Register entry and round-3 note** — commit 64f38b349.
- `exchange/CHECKER_CHANGES.md` gains entry **32**, appended at the end. The number is provisional; the hand numbers it at landing.
  - It covers the `test_notify_compose` list change: before and after quoted verbatim, the refusal recorded first, doors owed (one ordinary, one bypass; not run), revert `git revert 81b64c90e`.
  - It cites rulings 235, 64 and 89.
- The module docstring records round 3 and appends the approver fork's batch item 34.

## Modules, once each, `SPINE_TEST_WORKER=5005`, at HEAD 64f38b349
| module | result | tests | time | real |
|---|---|---|---|---|
| test_ac2_three_lock_matrix | `FAILED (failures=9)` | 7 | 52.909s | 53.37 |
| test_notify_compose | `OK` | 21 | 42.606s | 42.99 |
| test_notify_dispatch | `OK` | 17 | 20.546s | 20.90 |
| test_epoch_hold | `OK` | 10 | 67.865s | 68.24 |
| test_policy_floors | `OK` | 5 | 23.742s | 24.09 |
| test_console_approve | `OK` | 11 | 24.368s | 25.02 |
| test_send_worker | `OK` | 20 | 26.171s | 26.62 |
| test_cascade_wire | `OK` | 11 | 36.131s | 36.58 |
| test_delivery_receipt_matrix | `OK` | 16 | 113.680s | 114.18 |
| test_notice_templates | `OK` | 47 | 184.591s | 185.04 |
| test_tenancy_guard | `OK` | 11 | 27.288s | 27.50 |
| test_suite_integrity | `OK` | 6 | 44.672s | 45.03 |
| test_fictional_register | `OK` | 13 | 15.000s | 15.14 |

- **Matrix tallies:**
  - 54: `{'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}`. The eight are the approver fork (4 cells) and fork 6's schema cells (4).
  - 18: `{'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1}`, 5 by reference to the 54.
  - Races: 400 trials (200 per channel), seed 20261011, `failed trials: 0`.
  - The 9 failures are the 8 fork subtests plus the NOT BUILT subtest. The three new tests (e, f, g) pass.
- **Architecture map:** `python3 tools/archmap.py --check` → `byte-equal to regeneration`, exit 0. No public symbol changed this round.
- **Person-data scan:** `pii.non_fictional_pii` found nothing (`[]`) in every file, both over the whole unit (1466 added lines, 8 files, a2eed0dfb..HEAD) and over round 3 alone (176 lines, 4 files, 34374d566..HEAD).
- **Containers:** 0 named 5005.
- The red, green and sabotage runs above were `-k` selections. They are evidence runs, not the once-each module runs in the table.

## Files
Round 3 numstat (34374d566..HEAD):
- test_ac2_three_lock_matrix.py: +143 −14
- exchange/CHECKER_CHANGES.md: +16 −0
- dispatch.py: +14 −0
- test_notify_compose.py: +3 −0

Whole unit (a2eed0dfb..HEAD), sha256 first 16 hex and line count:
| file | added / removed | sha256 (16) | lines |
|---|---|---|---|
| test_ac2_three_lock_matrix.py | +1270 −0 | 3ace72a3bdd0a8f4 | 1270 |
| test_notify_compose.py | +3 −0 | 7796c5b1da8fc7fe | 988 |
| dispatch.py | +54 −2 | 6fe9b1dcae5cbc4d | 1111 |
| send.py | +84 −44 | bd3d5fbec869e2dc | 1815 |
| compose.py | +16 −3 | 2fd3a74f341d13c4 | 910 |
| token.py | +19 −0 | f2cfb62dcc6fb7f5 | 508 |
| exchange/CHECKER_CHANGES.md | +16 −0 | 6e82bc38b6d5f90a | 741 |
| ARCHITECTURE_MAP.md | +4 −2 | a4c9212d485d1763 | 1620 |

## Not done, and disclosures
- **Item 5:** not built (above).
- **The window after the fence:** still not measured.
- **Doors:** the register entry's two doors are not run.
- **Landing (A6, A8, A9):** not mine to act on. No commit carries `Landing-Basis`, so the landing must be re-cut as the door says.
- **Trailers:** round-3 commits carry `Claude-Session: libration-phase-1-784211` and then `Co-Authored-By: Claude Opus 5.5`, one session line each. Rounds 1 and 2 keep their earlier session trailers.
- **Rules kept:** no `cd` in any chain this round; `path` is no longer a variable name anywhere in the module. No agents spawned; tokens not measured.

## Revert (newest first)
- **Round 3:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac2-matrix-5005 revert --no-edit 64f38b349 4f0cdcd82 68cb7f669 f85058473 2a4774978 81b64c90e dbddf6fc1`
- **Whole branch:** continue the same command with `34374d566 5bc99802a d84beb519 f967f05a5 5d6f3bab4 a79486270 f7cb0cf94 6c9b72795 72a13764f b22ef4016`.

Branch `claude/ac2-matrix-5005` (local, not pushed):
64f38b349f3947a15c7d44f5daf38d98b7f34d66
