*Saved by the orchestrator from door 4704's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4704 — bypass door on the re-binding of the named replay's source contract (`99b3b45b494cf9ff7d1b628635d987a07feb424c`, branch `claude/gh-stranger-binding-root`)

Door 4704 is Claude Opus 5.5, run at its defined effort. The definition pins extra-high; the founder asked for high. I built none of what I judge, spawned no agents and pushed nothing. I wrote nothing outside `S/4704/`, where S is the session scratchpad. The harness refuses a sub-agent's report file, so this text is the whole report. My scripts and logs stay in `S/4704/`: `digests.py`, `check.py`, `sabotage.py`, `parent_sources.json`, `commit_sources.json`, `blob_delta.diff`, `test_stranger_wt.log`, `test_stranger_parent_contract.log`, `volumes_{before,after}.txt`.

## Basis

**What the brief states, checked against the bytes.**
- `git cat-file -p 99b3b45b` gives tree `157adc12…` and parent `0425c9f9…`. Both match the brief.
- `git diff --numstat 0425c9f9 99b3b45b` prints `1	1	tools/stranger_sources.json`. The one hunk moves the living-loop digest from `04402b91…578ecf` to `2ad86c75…41c8d6`.
- I compared the two contracts field by field. Both from `git show <sha>:tools/stranger_sources.json` into `S/4704/`.
  - Top-level keys are equal.
  - `reviewed_base` is equal (`ac26388c…`).
  - `required_ids` is equal (6 ids).
  - The 14 names under `files` are equal, in the same order.
  - Exactly one digest changed: `test_living_loop.py`.
- Ruling 123 is at `C/exchange/RULINGS_2026-09-30.md:15–19`. The brief's quotation is a verbatim prefix of the offered text; the record goes on: "You authorize the action the harness guard refused. Applies tonight and to every later bound file." Ruling 142 is at `:141–146`.

**Claim 1 — CONFIRMED.**
- I ran `python3 -B S/4704/digests.py <wt> <contract>`. It computes the sha256 of each file named in a contract and compares it with the bound digest.
- Against the commit's contract, all 14 files match: `files 14 differ 0`, exit 0.
- Against the parent's contract, 13 match and one differs: `DIFFER 2ad86c75…41c8d6 packages/spine/tests/test_living_loop.py bound=04402b91…578ecf`, then `files 14 differ 1`, exit 1.
- The 14 files are byte-identical at the parent and at the commit, because the commit's numstat names only the JSON.

**Claim 2 — CONFIRMED.**
- `git log --full-history 3003d9b1..99b3b45b -- packages/spine/tests/test_living_loop.py` prints only `419912b4…`, whose parent is `56bd1484`. The range holds 99 commits and 0 merges.
- `git show --numstat 419912b4` touches that one file only, `1 1`. Its single hunk is at `@@ -1284,7 +1284,7 @@`.
- The file's blob id, from `git rev-parse <c>:<path>`:
  - `a50ce6a3` at `3003d9b1`;
  - `4d208c1f` at `419912b4`, `276fde73`, `0425c9f9` and `99b3b45b`.
- The sha256 of the file at each commit, from `git show … | shasum -a 256`:
  - `04402b91…` at `3003d9b1` and at `56bd1484`;
  - `2ad86c75…` at `419912b4`, `276fde73`, `0425c9f9` and `99b3b45b`.
  - No result is the empty-input hash, so no `git show` in that pipe failed silently.
- **Byte proof.** The new blob is the old bound blob with exactly the 21 bytes `"emergency_handoff", ` inserted at byte 69706. Lengths are 160940 → 160961, and removing the insertion gives the old bytes exactly (`True`).
- By AST, that byte sits on line 1287, inside `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (lines 711–1316).

**Claim 3 — CONFIRMED** from the reports' bytes and the history. I did not re-run the doors' runs.
- Last lines of the four reports:
  - 4678 `REPORT.md` → `REFUSED`; 4678 `recheck/REPORT.md` → `SAFE`;
  - 4679 `REPORT.md` → `REFUSED`; 4679 `recheck/REPORT.md` → `SAFE`.
- The first reports name the tip `419912b4d656…`. The rechecks name `276fde735d2e…`.
- 4679's first report (`:21–53`) is "Part 1 — the checker change E-1". Two sabotages, σ(a) and σ(b), are both RED, and it concludes "no walk-around". Its recheck (`:142–146`) repeats both sabotages at `276fde73`, again RED, with the tip `OK`.
- 4678's first report §7 (`:228–231`) judges the element. Its recheck (`:153–156`) confirms `git diff --quiet 419912b4 HEAD -- … test_living_loop.py` → exit 0.
- Both signed SHAs are ancestors of the parent: `merge-base --is-ancestor` → 0 for `419912b4`, `276fde73` and `3003d9b1`.
- `git diff --numstat 276fde73 0425c9f9` → `332 0 packages/spine/tests/test_governed_handoff_races.py`. That file is not bound.
- **So the bytes being bound (blob `4d208c1f`) are exactly the bytes both doors signed, and no commit touched them afterwards.**

**Claim 4 — CONFIRMED that nothing else in the contract moves** (the field comparison above). The phrase "`reviewed_base` has no reader" holds only in the narrow sense that no code reads the key by name; see A1.

**Claim 5 — CONFIRMED.** `S/4704/check.py` imports the tree's own `tools.stranger` (it asserts the module path is my worktree) and calls `check_source()`.
- With the commit's contract: `PASSED: check_source returned the contract; files bound = 14`, exit 0.
- With the parent's contract copied in: `REFUSED: Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`, exit 3. Restored by `git checkout -- tools/stranger_sources.json`; `status --porcelain` was empty.

**The instrument still refuses: one-hunk sabotages.** Each was applied in my scratch worktree, checked with `check.py`, then restored by `git checkout -- <path>`, with the tree re-checked clean. All six were refused.
1. One byte of `test_living_loop.py`, `"emergency_handoff"` → `"emergency_Handoff"` (numstat `1 1`): `Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`.
2. One hex digit of the new digest, `2ad8…` → `3ad8…` (`1 1`): `Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`.
3. One name removed from `files`, the living-loop line (`0 1`): `Refused: source contract coverage changed`.
4. One id removed from `required_ids`, journey 3 (`0 1`): `Refused: source contract has another selection`.
5. My own probe: the OLD digest put back (`1 1`): `Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`. The previously bound bytes no longer pass.
6. My own probe: an extra name, `README.md`, added to `files` (`1 0`): `Refused: source contract coverage changed`.

**`test_stranger` at the commit.**
- I read the module and `db_util.py` first. The module is "stdlib synthetic fixtures, no platform runtime" (`test_stranger.py:1`). It never calls `start_db`; it touches `db_util.py` only as parsed source (`:451`). Its only children are `sys.executable -c …` under `supervise`, which kills them by process group on timeout (`tools/stranger.py:252–273`). It starts no container.
- **A slip, disclosed.** My first launch ran from the Bash default directory, the orchestrator's worktree at `ac26388c`, which has no such module. It printed `ModuleNotFoundError: No module named 'packages.spine.tests.test_stranger'` and `Ran 1 test … FAILED (errors=1)`. It executed nothing, and that tree's `git status --porcelain` stayed empty. That run is void.
- **The valid run** was the exact command with its working directory set to my worktree by a launcher, not a shell `cd`: `SPINE_TEST_WORKER=4704 python3 -B -c "import subprocess, sys; sys.exit(subprocess.call([sys.executable, '-B', '-m', 'unittest', '-v', 'packages.spine.tests.test_stranger'], cwd='<S>/4704/wt'))"` → rc=0. It ends `Ran 34 tests in 4.534s` / `OK`, all 34 `... ok` (`S/4704/test_stranger_wt.log`).
- **Corroboration of the RED.** The same command with the parent's contract copied in (then restored and re-checked clean) → rc=1: `Ran 34 tests in 1.369s` / `FAILED (errors=44)`. All 44 errors carry `Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`. That matches the brief's "44 errors" for the shard. I did not run the oracle.

**Every reader of the contract** (excluding `exchange/` and the walled paths).
- `git grep -n stranger_sources` finds two:
  - `tools/stranger.py:133` — `check_source` reads the contract and enforces its three checks (`:134–149`).
  - `packages/spine/tests/test_stranger.py:389` — copies the contract and its bound files into a temporary clone, alters journey 1, and asserts `check_source(clone)` refuses (`:385–395`).
- `git grep -n reviewed_base` finds only the value itself, at `tools/stranger_sources.json:2`.
- Readers through `check_source`, which that grep cannot see:
  - `tools/stranger.py:165` binds the contract as `source`, `:181` re-checks it after the replay, and `:233–237` checks the verifier digest against it.
  - `tools/stranger_ceremony.py:88–95` reports `contract['files']` as `bindings`.
  - `test_stranger.py:344, 387, 428, 474`.
  - `stranger_capture.py:274, 288, 437–442` carry the whole contract into the provenance record and its `source_id`.
- No other pin exists. A tree-wide `git grep` for `04402b919bd6`, `2ad86c75ef65` and the contract file's own sha256 prefixes (old `4c27bd33c6fe8c9d`, new `c11193524e013f9d`) finds only `tools/stranger_sources.json:22`.

## The question, answered
NO

- **It binds no unreviewed bytes.** The digest now bound is the sha256 of blob `4d208c1f`. That blob first appeared in `419912b4` and is identical at `276fde73`, the tip ordinary door 4678 and bypass door 4679 both signed SAFE after judging this element, and at the parent. No commit since touched the file.
- The bound bytes are the previously bound bytes plus exactly the one 21-byte element. It sits inside a test method that the named replay neither selects (`capture.REQUIRED`) nor borrows: the journeys borrow only named helpers such as `_sign_in`, `_beat` and `setUpClass`, and a grep of the journeys, the ledger test, `stranger_capture.py` and `stranger.py` for `test_ONE_INCIDENT` found nothing. So the replay executes the same living-loop code it did under the old binding.
- **It weakens nothing in the instrument.** `tools/stranger.py` is unchanged, and its own bound digest `e5bb2bbf…` matches.
  - All three checks stand, and every sabotage above is refused.
  - The old bytes are no longer accepted.
  - `required_ids`, coverage, the other 13 digests and `reviewed_base` are unchanged.
  - The contract's changed `source_id` means evidence captured under the old contract cannot pass `audit_exports` against the new one (`stranger_capture.py:437–442`).
  - Nothing new makes a later change pass more easily: no regeneration tool, and nothing else in the tree pins or reads either digest.

## BLOCKING
**None.**

## Advisory
- **A1. "`reviewed_base` … has no reader in the tree" (the commit message) is true only of reads by key.**
  - The whole contract, `reviewed_base` included, is emitted into every replay's `provenance` event and hashed into `source_id` (`stranger_capture.py:274`, `:288`). It is also compared whole at `stranger.py:181` and `stranger_capture.py:437`.
  - After this re-binding the retained provenance names `reviewed_base: ac26388c…` beside a binding whose bytes were judged at `419912b4`/`276fde73`.
  - This admits nothing, but the label now under-describes the provenance. Whether to say so in the register entry, or to leave it, is the hand's call; I commission nothing.
- **A2. The brief's absence-search misses a reader.** `git grep stranger_sources` does not find `tools/stranger_ceremony.py:88–95`, which reads the contract through `check_source(ROOT)`. That reader is not weakened here; it reports the new bindings. The point is the §8 lesson that a symbol grep cannot see an indirect read.
- **A3. The contract's only guard is review, and this commit does not change that.**
  - `git grep -i stranger` over `tools/session.py`, `evals/check_pins.py`, `evals/check_landing.py` and `.github` returns nothing (exit 1). No seal, pin or gate names `tools/stranger_sources.json`.
  - The instrument cannot tell a reviewed re-binding from an unreviewed one. Ruling 123's two-door process is the whole defence, standing for every later bound file.
- **A4. Three framing imprecisions in the brief, none affecting the answer.**
  - "The contract was bound at `3003d9b1`": the living-loop line was bound there, but the contract changed again at `77475881` (the `stranger_capture.py` digest, `1 1`).
  - The brief calls both `276fde73` and `0425c9f9` "the integrated tip". They differ by one unbound file (`332 0 test_governed_handoff_races.py`).
  - Of `3003d9b1`'s trailer, only the Landing-Basis line matters: "non-builder combination review and real replay pending". Whether the original 13 bindings and the unchanged bytes of this file were door-reviewed rests on that earlier binding, which is outside this question.
- **A5. The commit has no `Landing-Basis` trailer**, only `Co-Authored-By: Claude Fable 5.1`. Its message says it is not landed by this commit. Whatever carries it to `main` must declare the basis; I did not run `evals/check_landing.py`.

## Could not verify
- The full oracle's RED on `276fde73` and its green after this commit. Running the oracle is outside my walls. I corroborated only the module-level count: 44 errors at the parent's contract, 0 at the commit's.
- The doors' runs themselves. I read their reports and checked the history they cite; I re-ran none of their sabotages.
- That the bytes bound at `3003d9b1` (`04402b91…`) and the other 13 bindings were door-reviewed when first bound (see A4).
- Ruling 123's other conditions: the refusal recorded first, the register entry, the digest line. They are the hand's and outside my question. The revert path I established by reasoning plus the parent-contract check (a revert restores the parent's JSON, which is refused); I did not run `git revert`.
- No command was refused by the harness.

## Closure
- **Container:** `docker ps -a --filter name=^/spine-intake-test-pg-4704$` printed nothing, before and after. No `spine-intake-test-pg-4704` ever existed; nothing I ran starts one.
- **Volumes by id:** 7 before and 7 after, with one id swapped: `5871a6f3…` gone and `f8e3bc1c…` new. `docker ps -a --filter volume=f8e3bc1c…` → `spine-intake-test-pg-85`, which is another agent's container. Neither id is mine, and I touched neither.
- **Processes:** `pgrep -fl 'scratchpad/4704'` → nothing (exit 1).
- **Scratch worktree:** at `99b3b45b` and clean (`status --porcelain --ignored` empty). Then `worktree remove --force` → exit 0; `worktree list` shows 0 entries for `scratchpad/4704`.
- **Untouched trees:** W2 is at `0425c9f9` with 0 porcelain lines. The binding's worktree is at `99b3b45b` with 0 lines. The orchestrator's worktree, where my void launch ran, has 0 lines.

SAFE
