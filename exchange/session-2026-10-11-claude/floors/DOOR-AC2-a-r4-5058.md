*Saved verbatim by the orchestrating hand from worker 5058's round-3 SubagentHandback message (DOOR-AC2-a round 3, the ordinary door over AC-2 round 4 and the landing branch claude/ac2-landing-5005 at c07e2577b; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:20 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5058, round 3: the ordinary door over AC-2 round 4. I read the unit branch `claude/ac2-matrix-5005` at `3f523bd8c` and the landing branch `claude/ac2-landing-5005` at `c07e2577b`. Worker 5058, report only: I wrote nothing in either worktree or in H. Times are IST, read from `date`.

**Verdict: SAFE.** The carry onto the landing branch is exact. Each cure's own witness goes red when that cure is sabotaged, alone or all four together. The landing branch is green on all 14 modules you named, and the map check and the person-data guard are clean.

**State, measured twice**
- **Start (05:39:16):**
  - unit worktree: HEAD `3f523bd8cf674980773a82b118c16763df63cdec`, porcelain 0;
  - landing worktree: HEAD `c07e2577bf64a92c40bf6c466e5e66b776573dab`, porcelain 0;
  - `/private/tmp/claude-501/5058/` empty, 0 containers named 5058.
- **Close (06:13:30):** both HEADs unchanged, both porcelain 0, the export, its tar and my pristine copies deleted, 0 containers named 5058.

**1. The carry is exact**
- **Patch-ids.** `git show <sha> | git patch-id --stable` gives the same id for each unit commit and its landing commit, all eight pairs:

| unit | landing | patch-id |
|---|---|---|
| f7cb0cf94 | d51bc042c | d1243b8d8862… |
| a79486270 | 8d336ddd0 | 8f721e93e56f… |
| 5d6f3bab4 | f04dbb431 | 2c3cf4c5be7b… |
| f967f05a5 | 5d627ba80 | b7be81dbcceb… |
| d84beb519 | 7c5417099 | 9a7db6bb80d5… |
| 81b64c90e | 237271b26 | ab5eed06daae… |
| f85058473 | 3d63f5872 | bf38383d94ad… |
| f310ebf04 | 929eb2c85 | 6796c3bddfa1… |

- **Product bytes.** `git diff --stat claude/ac2-matrix-5005 claude/ac2-landing-5005 -- packages/spine/notify packages/spine/tests/test_notify_compose.py` → 0 lines.
- **Branch shape.** The merge-base is `a2eed0dfb`; there are 0 merges and 11 commits.
- **Numstat** against `a2eed0dfb` is 8 files, +922/−51:
  - ARCHITECTURE_MAP.md 4/2
  - exchange/CHECKER_CHANGES.md 21/0
  - compose.py 16/3
  - dispatch.py 61/2
  - send.py 84/44
  - token.py 19/0
  - test_ac2_cures.py 714/0
  - test_notify_compose.py 3/0
- **Walls and bound file.** The walled-path grep → 0; `tools/stranger_sources.json` diff → 0 bytes.
- **Methods carried byte for byte.** I parsed both modules with `ast` and compared source segments, with the class names mapped to each other.
  - `test_d` through `test_j` are byte-equal to the matrix module's methods at 3f523bd8c, and so are 29 helpers and constants.
  - Exactly three segments differ, and each only drops a fixture that the 54- and 18-cell matrices used and nothing here needs:
    - the `RELEASE` value (`ac2-cures-graph/v1`);
    - `_seed` (no second campus, no older release);
    - `setUpClass` (no `saved_cap`, no `_cells`).
  - The dropped names (`T2`, `FOREIGN_SEAT`, `OTHER_RELEASE`, `saved_cap`, `_cells`, `_restore_cap`) appear nowhere in the new module (grep: 0 hits).
  - New in the module: `test_a_the_CONTROL_sends`, the worker half of the matrix's control.
- **Matrix absent.** `git ls-files` and `git ls-tree` at c07e2577b for `test_ac2_three_lock_matrix.py` → 0 lines. The export does not contain the file.

**2. My round-2 A1, A2 and A3, as built**
I drove these on the landing export. The landing branch is a fair stand-in for the unit branch here: the test methods and the `approved()` fixture are byte-equal between the two branches, and the product files are identical. Each run was the full `test_ac2_cures` module. After every sabotage I restored the file, and `cmp` against the worktree gave exit 0 each time.
- **`test_j` (round-2 A1).** With `kind = 'case'` dropped from the revoked check (dispatch.py:377) → `Ran 8 tests in 42.081s` / `FAILED (errors=1)`. Only `test_j` fails, with EpochStale "…has been REVOKED…".
- **`test_h`** (pre-mint seal call removed): see item 3, cure 3.
- **`test_i`** (digest comparison disabled): see item 3, cure 4.
- **The `executed` paragraph now cites the exact gap.** It is appended, dated, and points back with "correcting the citation above"; the only round-4 deletions in the module are a docstring re-wrap and fixture code. Both of its citations check out:
  - 0097's index really is unpartitioned on state: `CREATE UNIQUE INDEX outbox_one_dispatch_per_notice ON spine.outbox (tenant_id, (payload_ref->>'notice_id')) WHERE side_effect_type = 'notice.dispatch'`;
  - `console_api.py:1617` is `def console_withdraw_notice(` (its decorator is on :1616), and its docstring holds the quoted words.

**3. The bite on the landing branch**
- **All four cures sabotaged together** → `Ran 8 tests in 94.135s` / `FAILED (failures=10)`:
  - `test_d` (`failed trials: 28 — {('email','at_the_seam','expire'): 14, ('sms','at_the_seam','expire'): 14}`);
  - `test_e` on both channels; `test_g`; `test_h` on both channels; `test_i` ×4 (sms and email, one added and one swapped);
  - `test_a`, `test_f` and `test_j` stay green.
  - This is exactly the maker's figure.
- **Each cure alone:**
  - cure 1 (`if False:`) → `FAILED (failures=1)`, `test_g` only;
  - cure 2 (fence expiry line removed) → `FAILED (failures=1)`, `test_d` only, the same 28 trials;
  - cure 3 (pre-mint `_signed_seal` call removed) → `FAILED (failures=4)`: `test_h` ×2 and `test_e` ×2, every one `5 != 0` dispatch records (see A2);
  - cure 4 (`if False:` on the digest comparison) → `FAILED (failures=4)`, `test_i` ×4 only.

**4. The landing branch is green** (`SPINE_TEST_WORKER=5058`, one per call; all OK)
- `test_ac2_cures`: 8 tests in 46.6s; races `400 trials`, `failed trials: 0`
- `test_notify_compose`: 21 in 50.0s
- `test_notify_dispatch`: 17 in 25.7s
- `test_send_worker`: 20 in 27.3s
- `test_console_approve`: 11 in 27.8s
- `test_epoch_hold`: 10 in 90.2s
- `test_suite_integrity`: 6 in 55.4s
- `test_tenancy_guard`: 11 in 32.9s
- `test_fictional_register`: 13 in 13.4s
- `test_capability_ledger`: 3 in 0.7s
- The four the maker did not run:
  - `test_governed_handoff_races`: 57 in 568.1s
  - `test_cascade_wire`: 11 in 27.1s
  - `test_delivery_receipt_matrix`: 16 in 55.9s
  - `test_notice_templates`: 47 in 151.5s
- Twelve of these ran from the export. `test_fictional_register` and `test_capability_ledger` both call `git ls-files`, so they need a git index; I ran them in the landing worktree itself. It is at the same tip, and its porcelain was 0 before and after.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data guard** (`pii.non_fictional_pii`) over the 922 added lines: kinds `[]` for all 8 files. A positive control returned `['email','phone']`, so the guard does detect.

**5. The crash-schedule sentence in send.py is false on main already**
- The sentence ("(ii) … the operator re-runs via a fresh outbox row") stands at `send.py:54–57` on `a2eed0dfb`.
- 0097's index (`5a837b0e1`, 2026-08-13) is also on main.
- The unit's send.py diff never touches the header: its hunks start at :125.
- So this is a separate note for main, not something this unit made false.
- What the unit does change is how many roads lead into that state (see A1).

## BLOCKING
**None.**

## Advisory
- **A1. The false crash-schedule (ii) sentence now governs three roads, not one.**
  - The sentence was already false on main (item 5).
  - Cures 3 and 4 add two more refusals that come after the fence. Each leaves the outbox item `executed` and the notice `approved`, which is the exact state that (ii) describes.
  - So the false recovery sentence now covers three ways into that state instead of one.
  - By my reading, the true recovery is that a named human ends the notice through `console_withdraw_notice` and a fresh notice is drafted.
  - The fix is a dated correction to send.py's header, either in this landing or separately. That is your call.
- **A2. `test_e` is not a pure cure-4 witness.**
  - Under cure 3's sabotage alone, `test_e` fails on both channels with `5 != 0` records, beside `test_h`. Its zero-records assertion depends on the pre-mint seal call.
  - This is not a defect. But the maker's per-cure reds came from runs of `test_h` and `test_i` only, so they do not show it.
  - Recorded so that no one reads `test_e` as guarding cure 4 alone.
- **A3. The new module's commit message under-describes the fixture trims.**
  - 210c36a11 names "a smaller _seed" but not the renamed `RELEASE` value or the trimmed `setUpClass`.
  - Both only drop fixtures that the cures module never uses (item 1). Harmless; noted for exactness.
- **A4. The landing still has to be cut with `Landing-Basis`.**
  - No landing commit carries it. The cherry-picks keep their original three trailer shapes plus git's `(cherry picked from commit …)` line.
  - The maker discloses this.
- **A5. Register entry 32 quotes my round-2 report correctly.**
  - "**Verdict: SAFE.**", the `field='recipient_digest'` red, "**None.**", and "earns its place beside `test_e`" all match my text.
  - The file it cites, `exchange/session-2026-10-11-claude/floors/DOOR-AC2-a-r3-5058.md`, exists in H's session record. The hand's "r3" suffix names my second report.

## Could not verify
- CI's Python 3.12: I ran Python 3.14.3 locally.
- I drove the round-2 A1/A3 witnesses on the landing export, not on the unit branch. The basis for treating them as the same is the measured byte-equality of the tests and of the product files.
- No full oracle and no gate were run.
- The window after the fence's UPDATE is still unmeasured, by the maker or by me.
- Door 5070's subject (ruling 64(b), entry 32's bypass vantage): not judged by me.
- I did not read founder batch item 45 or its addendum.

SAFE
