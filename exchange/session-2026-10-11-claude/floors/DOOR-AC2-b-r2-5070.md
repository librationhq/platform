*Saved verbatim by the orchestrating hand from worker 5070's round-2 SubagentHandback message (DOOR-AC2-b round 2, the ruling-64(b) door over the AC-2 landing branch claude/ac2-landing-5005 at c07e2577b; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:52 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5070, round 2: the ruling-64(b) bypass door over the AC-2 landing branch `claude/ac2-landing-5005` at `c07e2577b` (base `a2eed0dfb`). Report only. I wrote nothing in either worktree or in H. Times are IST, read from `date`.

**No existing checker is weakened, skipped or bypassed on the landing branch. No blocking finding. Verdict SAFE.** Two points for you, both advisory:
- My round-1 report carried no sha256 table, so item 5 is checked against the blobs at the tip I read, `64f38b349`.
- `dispatch.py` did move since round 1, but only in its docstring (item 5).

## State, measured first
- **Clock:** `Mon Oct 12 05:39:13 IST 2026`.
- **Landing worktree:** HEAD `c07e2577bf64a92c40bf6c466e5e66b776573dab`, branch `claude/ac2-landing-5005`, porcelain `0`.
- **Unit worktree:** HEAD `3f523bd8cf674980773a82b118c16763df63cdec`. It moved from round 1's `64f38b349` by round 4's seven commits. Porcelain `0`.
- **H:** porcelain is the hand's same five entries. Containers named 5070: `0`.
- **Round-1 export:** deleted at round 1's close.
- **Reports:** I read `M-AC2-5005-round4-report.md` whole.
- **Fresh export:** `git -C <landing> archive -o <scratch>/5070/land.tar c07e2577b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` → exit 0. Walled-name count in the listing → `0`. Unpacked to `<scratch>/5070/land`.
- **Commits:** `git log --oneline a2eed0dfb..c07e2577b | wc -l` → `11`. The merge-base is `a2eed0dfb42a…`.

## Item 1: every existing checker the landing branch touches
`git diff --name-status a2eed0dfb..c07e2577b -- packages/spine/tests evals tools scripts .github db` →
```
A	packages/spine/tests/test_ac2_cures.py
M	packages/spine/tests/test_notify_compose.py
```
- **Whole numstat (8 files, 922 added lines):** ARCHITECTURE_MAP.md 4/2, CHECKER_CHANGES.md 21/0, compose.py 16/3, dispatch.py 61/2, send.py 84/44, token.py 19/0, test_ac2_cures.py 714/0, test_notify_compose.py 3/0.
- **No migration:** `db/migrations` holds 128 files at both `a2eed0dfb` and `c07e2577b`, and the db/ diff is empty.
- **The matrix module is absent:** it is not in `ls-tree c07e2577b`.
- **No sealed file was touched**, and `tools/stranger_sources.json` names none of the changed paths (count 0).

AST multisets, same method as round 1:

| module | tests | assert/fail calls | helper calls | markers | base-only → tip-only |
|---|---|---|---|---|---|
| test_notify_compose.py | 21 → 21 | 78 → 78 | 30 → 30 | 0 → 0 | 0 → 0 |
| test_ac2_cures.py (new) | 0 → 8 | 0 → 22 | 0 → 29 | 0 → 0 | 0 → 22 |

- **test_notify_compose's only diff** is the one data entry and its two comment lines.
- **test_ac2_cures:** a text grep for skip words hits only docstring line 23. Nothing was removed, and there is no marker.
- **The byte-for-byte carry, checked:** I compared the source segments of the matrix at unit tip `3f523bd8c` with the cures module.
  - Identical: `test_d`, `test_e`, `test_f`, `test_g`, `test_h`, `test_i`, `test_j`, `_fresh`, `tearDownClass`, and every shared helper and constant. Those include `approved`, `attempt_send`, `records`, `past_trigger`, `invalidate`, `thaw`, `RACE_TRIALS_PER_CHANNEL`, `RATIFIED_RACE_TRIALS_PER_CHANNEL` and `RACE_SMOKE`.
  - Different, as expected:
    - `RELEASE` (`"ac2-cures-graph/v1"`);
    - `_seed`, which drops the second campus, the older release and the foreign seat, none of which the carried tests use (grep for `OTHER_RELEASE|T2|FOREIGN_SEAT|saved_cap` → exit 1);
    - `setUpClass`, which drops the saved cap.
  - Only in the landing module: the class `AC2Cures` and `test_a_the_CONTROL_sends`.

## Item 2: the cherry-picks
For each pair: `git show <c> | git patch-id --stable`, plus the `-x` line in the landing commit's message.

| unit | landing | patch-id (12) | `-x` names |
|---|---|---|---|
| f7cb0cf94 | d51bc042c | d1243b8d8862 EQUAL | f7cb0cf94 |
| a79486270 | 8d336ddd0 | 8f721e93e56f EQUAL | a79486270 |
| 5d6f3bab4 | f04dbb431 | 2c3cf4c5be7b EQUAL | 5d6f3bab4 |
| f967f05a5 | 5d627ba80 | b7be81dbcceb EQUAL | f967f05a5 |
| d84beb519 | 7c5417099 | 9a7db6bb80d5 EQUAL | d84beb519 |
| 81b64c90e | 237271b26 | ab5eed06daae EQUAL | 81b64c90e |
| f85058473 | 3d63f5872 | bf38383d94ad EQUAL | f85058473 |
| f310ebf04 | 929eb2c85 | 6796c3bddfa1 EQUAL | f310ebf04 |

- **Product files identical between the branches:** `git diff --stat 3f523bd8c c07e2577b -- packages/spine/notify packages/spine/tests/test_notify_compose.py | wc -l` → `0`.
- **Not cherry-picks:** three commits are new, `210c36a11` (the cures module), `ff5fbff84` (the map) and `c07e2577b` (entry 32).

## Item 3: my A2 is closed (reproduced on the landing export, `-k test_d_the_WORKER`)
- **Vacuous run:** `AC2_RACE_TRIALS_PER_CHANNEL=0` → `AssertionError: 0 != 400 : the race leg would run 0 trials, not the ratified 400, outside a named smoke run (AC2_RACE_SMOKE=<name>)` / `Ran 1 test in 33.381s` / `FAILED (failures=1)`.
- **Named smoke run at zero:** `AC2_RACE_SMOKE=zero-check AC2_RACE_TRIALS_PER_CHANNEL=0` → `AssertionError: 0 not greater than 0 : smoke run 'zero-check' has zero trials and measures nothing` / `Ran 1 test in 30.821s` / `FAILED (failures=1)`.
- **Default:** the item-6 module run printed `AC-2 — worker races: 400 trials (200 per channel × 2), seed 20261011, sms 13.3 s, email 15.6 s` and `failed trials: 0 — by (channel, landing, invalidation): {}`, then `OK`.
- **Environment:** none of the `AC2_RACE_*` variables is set in the export's .github/, evals/, scripts/, tools/ or Dockerfile (grep exit 1).

## Item 4: entry 32 on the landing branch
- **Append-only:** the register diff `a2eed0dfb..c07e2577b` has 0 removed lines.
- **Heading** (`:727`): `## 32 (provisional; the hand numbers it at landing) · 2026-10-12 — `test_notify_compose`'s content-field list gains `recipient_digest` (AC-2; door 5058's A2; ruling 235; rulings 64 and 89)`.
- **The preamble's five items (`:3`):**
  - What changed: present, before/after verbatim, and the same bytes as round 1.
  - Why: present.
  - Doors: present.
  - Revert: `git revert 237271b26` on this branch "(after its landing, the landed sha)".
  - Digest: the next one after the landing.
  - It also keeps the refusal recorded first.
- **The doors, by words and paths.** I checked each quotation against the files in H's `exchange/session-2026-10-11-claude/floors/`:
  - 5058, `DOOR-AC2-a-r3-5058.md`:
    - `**Verdict: SAFE.**` (:5);
    - the subtest line `TheSignedContent.test_EVERY_content_field_moves_the_hash` → `FAILED (failures=1)`, subtest `field='recipient_digest'` (:29);
    - `**None.**` (:104);
    - last line `SAFE`.
  - 5070, `DOOR-AC2-b-5070.md`:
    - "**Result: nothing was removed or loosened** in any existing checker." (:33);
    - "`Ran 21 tests in 71.461s` / `FAILED (failures=1)`. Only that subtest failed." (:43);
    - last line `SAFE`.
  - All are verbatim.
- **Is `237271b26` the right sha to name before the squash?** It is the right one to name now: it is the only commit carrying this change on the branch, and its patch-id `ab5eed06daae` equals unit `81b64c90e`. But it is provisional by construction:
  - None of the 11 landing commits carries `Landing-Basis` (`grep -c 'Landing-Basis'` over the range's messages → `0`). So the branch is still re-cut or squashed before merge, and `237271b26` will not exist on `main` either way.
  - **What the hand must do at landing:**
    - (a) After the merge, record the landed sha in a later dated line, without editing the entry, as entry 1 did.
    - (b) If the eleven commits are squashed, `git revert <squash>` would revert the whole unit, cures included. The entry's revert must then become the reverse of this one hunk alone. One way: `git show 237271b26 -- packages/spine/tests/test_notify_compose.py | git apply -R`. Another: name the three added lines to remove.
    - (c) If the branch is re-cut by rebase to add the trailer, name the re-cut sha, matched by that patch-id.
  - The heading's number is likewise the hand's.

## Item 5: is the product the same bytes I read in round 1?
My round-1 report did **not** carry sha256 values, so there is no table of mine to compare against. I compared the landing export against the blobs at `64f38b349`, the tip I read in round 1:

| file | round 1 (`64f38b349`) | landing | unit tip `3f523bd8c` |
|---|---|---|---|
| dispatch.py | 6fe9b1dcae5cbc4d | **77ec65787b9257aa** | 77ec65787b9257aa |
| send.py | bd3d5fbec869e2dc | bd3d5fbec869e2dc | bd3d5fbec869e2dc |
| compose.py | 2fd3a74f341d13c4 | 2fd3a74f341d13c4 | 2fd3a74f341d13c4 |
| token.py | f2cfb62dcc6fb7f5 | f2cfb62dcc6fb7f5 | f2cfb62dcc6fb7f5 |
| test_notify_compose.py | 7796c5b1da8fc7fe | 7796c5b1da8fc7fe | 7796c5b1da8fc7fe |

- **send.py, compose.py and token.py are byte-identical to what I read.**
- **dispatch.py moved by one hunk:** `git diff 64f38b349 c07e2577b -- packages/spine/notify/dispatch.py` shows 7 added lines inside `proceed_to_wire`'s docstring, the A4 paragraph (`f310ebf04` → `929eb2c85`).
  - An AST comparison with every docstring stripped → `code identical apart from docstrings: True`.
  - That paragraph's reading of the post-fence window matches mine. It says it is "By reading, not measured".
- **So my round-1 reading of the code hunks stands unchanged.**

## Item 6: modules once each (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5070 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, one per call)
| module | result |
|---|---|
| test_ac2_cures | `Ran 8 tests in 70.018s` / `OK`, races 400, `failed trials: 0` |
| test_notify_compose | `Ran 21 tests in 62.548s` / `OK` |
| test_notify_dispatch | `Ran 17 tests in 31.486s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 44.277s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 27.406s` / `OK` |

- **Architecture map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The map's diff is 495 → 496 symbols and 163 → 164 files (154 → 155 `test*.py`).
- **Person-data guard:** `non_fictional_pii` over the landing's added lines gave `[]` for each of the 8 files: `files 8 added lines 922`. The computed positive control gave `['email', 'phone']`.
- **Close (`Mon Oct 12 05:50:13 IST 2026`):**
  - export and tar deleted (no `land`, `land.tar` or `tip` left in my scratch);
  - containers named 5070: `0`;
  - landing HEAD `c07e2577b…` with porcelain `0`; unit HEAD `3f523bd8c…` with porcelain `0`;
  - H porcelain still 5 lines.

## BLOCKING
**None.**

## Advisory
- **A1. Entry 32's revert sha cannot survive the landing as named.**
  - No landing commit carries `Landing-Basis` (count 0), so the branch is re-cut or squashed and `237271b26` goes away.
  - At landing the hand records the landed sha in a later dated line.
  - If the landing is squashed, the entry's revert must be the reverse of this one hunk (patch-id `ab5eed06daae`), not `git revert` of the squash, which would revert the cures too.
- **A2. One sentence in entry 32 describes the wrong tree.**
  - The entry says "Both doors read the unit branch; the product and checker bytes here are the same bytes", citing an empty diff between the two branches.
  - That diff is against unit tip `3f523bd8c`. Both doors signed `64f38b349`, where `dispatch.py` differed by the 7-line A4 docstring paragraph. The difference is docstring only and the code is AST-equal (item 5).
  - The sentence should name which tree it compares.
- **A3. The floor itself does not land.**
  - The 54 and the 18 stay on the unit branch, red until items 29 and 34 are ruled. The landing carries the cures' witnesses and the 400 races only.
  - That weakens no existing checker, because the matrix was never on `main`. But a landing record must not report AC-2 as met.
- **A4. Whether entry 32's tooth has signal under the testing doctrine is not established.**
  - Door 5058 r3 left the question to this door (`DOOR-AC2-a-r3-5058.md:124`).
  - `test_e` refuses the same sabotage, so under `exchange/TESTING_DOCTRINE.md` §1 (S2) the list entry has separate signal only if `test_e` is not in the named end-to-end set E\*. I cannot establish E\* membership here.
  - From the bypass vantage this is not a blocker: one tooth added, none removed, and without the entry the "EVERY content field" witness would enumerate six of seven fields.
- **A5. A named smoke run can still go green on a small count.**
  - For example `AC2_RACE_SMOKE=x AC2_RACE_TRIALS_PER_CHANNEL=1` gives 2 trials.
  - That is by design: the run is named and prints its count, and no gate file sets either variable.

## Could not verify
- CI runs Python 3.12; I ran Python 3.14.3.
- I did not re-drive the sabotages of the new `test_h`, `test_i`, `test_j` or `test_a` on the landing branch. Their sources are byte-identical to the unit tip, and round 4's bite reds are the maker's. I re-drove e, f and g in round 1, on identical source.
- I did not run test_send_worker, test_console_approve, test_epoch_hold or any other `run_send` consumer this round (not on this round's list), and no full oracle.
- I did not run `evals/check_landing.py`. The Landing-Basis point is from commit messages, not from the checker.
- The post-fence window is still not measured; the A4 docstring paragraph says so too.
- Whether `test_e` belongs to E\* (A4).

SAFE
