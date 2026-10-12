*Saved verbatim by the orchestrating hand from worker 5005's round-4 SubagentHandback message (M-AC2 round 4 on doors 5058 r2 and 5070, with the landing branch claude/ac2-landing-5005; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:37 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5005, round 4: all six items were committed before the 02:30 cut, on both branches. Only this report was left; nothing was rebuilt after the resume. Local only: no push, no fetch, no pull request. Times are IST, read from `date`.

## State after the resume (05:35:37 IST, 2026-10-12)
- **Unit branch** `claude/ac2-matrix-5005`: HEAD `3f523bd8cf674980773a82b118c16763df63cdec`, 0 dirty paths. That is the round-4 note commit, so no commit died mid-flight.
- **Landing branch** `claude/ac2-landing-5005`: HEAD `c07e2577bf64a92c40bf6c466e5e66b776573dab`, 0 dirty paths. Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/ac2-landing-5005`.
- **Containers named 5005:** 0, so there was nothing of mine to remove.
- **Last run before the cut:** the unit-branch matrix run (started 02:27:12) had already returned its result (below).
- **After the resume:** two read-only checks only — `archmap --check` on the unit branch (byte-equal) and the person-data guard over round 4's lines (clean).

## Items, with commits
**1. Standalone witnesses for cures 3 and 4** (door 5058's A3) — unit `dc856820a`.
- `test_h`: the render is changed past the 0106 trigger. The send must be refused before the dispatch transaction (0 calls, 0 records) on both channels.
- `test_i`: the signed snapshot is rewritten (one person added, one swapped). The send must be refused at the recipient digest, the outsider never reached, 0 records.
- **RED, each under its own cure's sabotage** (uncommitted, restored):
  - cure 3 (the pre-mint seal call removed): `Ran 2 tests in 34.872s` / `FAILED (failures=2)`, test_h only;
  - cure 4 (the digest comparison disabled): `Ran 2 tests in 41.638s` / `FAILED (failures=4)`, test_i only.
- **GREEN:** `Ran 2 tests in 41.983s` / `OK`.

**2. The revoked check's case-only rule** (door 5058's A1) — unit `afddf138a`.
- `test_j`: an approval that never had a case token, beside a revoked `addition_policy` token, is never-tokenized, not revoked; the epoch is returned.
- The fixture `approved()` gained `case_token=True`; the default is unchanged.
- **RED** (`kind = 'case'` dropped from the revoked check at dispatch.py:377): `Ran 3 tests in 34.156s` / `FAILED (errors=1)`, test_j only.
- **GREEN:** `Ran 3 tests in 32.141s` / `OK`.

**3. The race leg asserts its own count** (door 5070's A2) — unit `184d0e84c`, plus `5d5ae4c80`, which re-wraps one docstring line that 184d0e84c ran together.
- `test_d` now asserts `len(plan) == 2 * RACE_TRIALS_PER_CHANNEL`. It must be the ratified 400 unless `AC2_RACE_SMOKE` names the run a smoke run, and a smoke run must still run at least one trial.
- **The hole, before the change:** `AC2_RACE_TRIALS_PER_CHANNEL=0` gave `Ran 1 test in 31.097s` / `OK` on 0 trials.
- **After the change:**
  - the same run gives `FAILED (failures=1)`, "0 != 400 : the race leg would run 0 trials, not the ratified 400, outside a named smoke run";
  - a smoke run named `zero-check` at 0 trials also gives `FAILED (failures=1)`;
  - a named smoke run at 14 per channel gives `OK` (28 trials);
  - the default gives `Ran 1 test in 79.351s` / `OK`, 400 trials, 0 failed.

**4. Words** — two changes.
- **Unit `f310ebf04`, dispatch.py** (door 5070's A4): an appended, dated paragraph in `proceed_to_wire`'s docstring.
  - It says the blast-radius cap and the newer-assessment and graph-release checks are not re-read after the fence's UPDATE either. After the dispatch transaction commits, only `_move`'s per-row state check and its freeze checks act. This is by reading, not measured, and the paragraph says so.
  - It also re-points the earlier paragraph's module path to the test's name, `test_d_the_WORKER_RACES_between_claim_and_wire`, so the docstring stays true on both branches.
- **Unit `5ff67f8d4`, module docstring** (door 5058's A2): an appended, dated correction naming the exact gap.
  - An `executed` item has no road back to the outbox: 0097's unique index `outbox_one_dispatch_per_notice` applies to every state, and `_arm_approved` arms nothing new. Nothing pages it.
  - A named human can still end the notice from the console's withdraw route (`console_api.py:1617`, `console_withdraw_notice`), but nothing prompts them to.

**5. The landing branch** `claude/ac2-landing-5005`, cut off `a2eed0dfb` with no fetch.
- **Cherry-picked with `-x`** (unit commit → landing commit):

| unit | landing | what |
|---|---|---|
| f7cb0cf94 | d51bc042c | dispatch.py docstring |
| a79486270 | 8d336ddd0 | cure 1 |
| 5d6f3bab4 | f04dbb431 | cure 2 |
| f967f05a5 | 5d627ba80 | cure 3 |
| d84beb519 | 7c5417099 | cure 4 |
| 81b64c90e | 237271b26 | the test_notify_compose list entry |
| f85058473 | 3d63f5872 | dispatch.py docstring (A1) |
| f310ebf04 | 929eb2c85 | dispatch.py docstring (A4) |

- **210c36a11:** new module `test_ac2_cures.py` (714 lines).
  - Carried byte for byte from the matrix module: `test_d` through `test_j` and their helpers.
  - Added: a worker-path control (`test_a`), so no refusal in the module is vacuous.
  - The commit message names each method's source commit; a move between modules cannot be a cherry-pick.
- **ff5fbff84:** map regenerated (one new public symbol, 495 → 496; one new test file, 163 → 164).
- **c07e2577b:** register entry 32, appended. Its revert is re-pointed to `237271b26`, and the doors are named with their words and report paths (5058 ordinary SAFE; 5070 ruling-64(b) bypass SAFE). The hand numbers it.
- **Matrix absent:** `git ls-files packages/spine/tests/test_ac2_three_lock_matrix.py` on the landing branch prints 0 lines.
- **Product files identical:** `git diff --stat claude/ac2-matrix-5005 claude/ac2-landing-5005 -- packages/spine/notify packages/spine/tests/test_notify_compose.py` prints 0 lines.
- **Landing numstat against a2eed0dfb** (922 added lines, 8 files):
  - ARCHITECTURE_MAP.md 4/2
  - exchange/CHECKER_CHANGES.md 21/0
  - compose.py 16/3
  - dispatch.py 61/2
  - send.py 84/44
  - token.py 19/0
  - test_ac2_cures.py 714/0
  - test_notify_compose.py 3/0
- **Landing module runs**, once each, `SPINE_TEST_WORKER=5005` — all green:

| module | result | tests | time |
|---|---|---|---|
| test_ac2_cures | `OK` | 8 | 93.634s (races 400, 0 failed) |
| test_notify_compose | `OK` | 21 | 67.981s |
| test_notify_dispatch | `OK` | 17 | 38.252s |
| test_send_worker | `OK` | 20 | 39.922s |
| test_console_approve | `OK` | 11 | 33.017s |
| test_epoch_hold | `OK` | 10 | 102.645s |
| test_suite_integrity | `OK` | 6 | 56.422s |
| test_tenancy_guard | `OK` | 11 | 42.245s |
| test_fictional_register | `OK` | 13 | 16.951s |
| test_capability_ledger | `OK` | 3 | 1.081s |

- **Map check:** `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` → byte-equal, exit 0.
- **Person-data guard:** kinds `[]` for all 8 files.
- **Bite check on the landing branch:** with all four cures sabotaged together (uncommitted, restored by checkout), `Ran 8 tests in 98.982s` / `FAILED (failures=10)`:
  - red: test_d (28 trials, `at_the_seam × expire`), test_e ×2, test_g, test_h ×2, test_i ×4;
  - green, as each cure's own sabotage predicts: test_a, test_f, test_j.

**6. The round-4 note** — unit `3f523bd8c`.
- An unnumbered, dated note under entry 32 on the unit branch: the doors' verdicts quoted with their paths, every red of round 4, the landing-branch map (including what was not carried), and both revert orders.
- The module docstring records that the matrix stays on the unit branch until batch items 29 and 34 are ruled.

## Final unit-branch run (before the cut, at HEAD 3f523bd8c)
- `test_ac2_three_lock_matrix`: `Ran 10 tests in 154.985s` / `FAILED (failures=9)`, real 155.73.
- **The nine failures:**
  - the eight fork subtests of `test_b`: wrong approver authority (schema and worker, both channels); expired/revoked, schema, both channels; policy/graph, schema, both channels;
  - the NOT BUILT ride-back subtest of `test_c`.
- Tests d, e, f, g, h, i and j all pass.
- **Tallies:** 54-cell `{'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}`; 18-cell `{'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1}`; races 400, `failed trials: 0`.
- After the resume: unit `archmap --check` is byte-equal; the person-data guard over round 4's 165 added lines (3 files) gives `[]`.

## Files at the tips (sha256 first 16 hex; lines)
- **Unit:**
  - test_ac2_three_lock_matrix.py `82ec275c8a1205e3` (1396)
  - dispatch.py `77ec65787b9257aa` (1118)
  - exchange/CHECKER_CHANGES.md `de7bbb34aac8945d` (764)
  - Round-4 numstat (64f38b349..HEAD): CHECKER_CHANGES 23/0, dispatch.py 7/0, matrix module 135/9.
- **Landing:**
  - test_ac2_cures.py `ad540eaad0eb42c3` (714)
  - dispatch.py `77ec65787b9257aa` (1118)
  - send.py `bd3d5fbec869e2dc` (1815)
  - compose.py `2fd3a74f341d13c4` (910)
  - token.py `f2cfb62dcc6fb7f5` (508)
  - test_notify_compose.py `7796c5b1da8fc7fe` (988)
  - exchange/CHECKER_CHANGES.md `daf1caafcc3f32ef` (746)
  - ARCHITECTURE_MAP.md `0bd53831ef5c66d4` (1620)

## Not done, and disclosures
- **Not run:** test_governed_handoff_races, test_cascade_wire, test_delivery_receipt_matrix and test_notice_templates were not in this round's list, so I did not run them on either branch. Neither door has signed the landing branch yet.
- **Cherry-pick trailers:** each cherry-picked commit keeps its original trailers (three trailer shapes across rounds) followed by git's `(cherry picked from commit …)` line. No commit carries `Landing-Basis`; the landing still has to be cut with that trailer, as door 5058 noted.
- **A stale sentence I noticed (by reading, not acted on):** send.py's header, crash schedule (ii), says "the operator re-runs via a fresh outbox row". 0097's index forbids a second item for the same notice.
- **Commits that are not cherry-picks:** test_ac2_cures.py, the landing map and the landing entry 32 are new commits; each names its sources in its message.
- **Rules kept:** no `cd` in any chain this round; no `path` variables; no agents spawned; tokens not measured.

## Revert lines (newest first)
- **Landing:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac2-landing-5005 revert --no-edit c07e2577b ff5fbff84 210c36a11 929eb2c85 3d63f5872 237271b26 7c5417099 5d627ba80 f04dbb431 8d336ddd0 d51bc042c`
- **Unit, round 4 only:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac2-matrix-5005 revert --no-edit 3f523bd8c 5d5ae4c80 5ff67f8d4 f310ebf04 184d0e84c afddf138a dc856820a`
- **Unit, whole branch:** add `64f38b349 4f0cdcd82 68cb7f669 f85058473 2a4774978 81b64c90e dbddf6fc1 34374d566 5bc99802a d84beb519 f967f05a5 5d6f3bab4 a79486270 f7cb0cf94 6c9b72795 72a13764f b22ef4016` to the end of the round-4 command.

Landing branch tip: c07e2577bf64a92c40bf6c466e5e66b776573dab
Unit branch tip (not pushed):
3f523bd8cf674980773a82b118c16763df63cdec
