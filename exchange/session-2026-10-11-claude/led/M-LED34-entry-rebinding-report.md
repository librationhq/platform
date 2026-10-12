*Saved verbatim by the orchestrating hand from worker 4966's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:13 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4966. Records round on `claude/led3-shadow-refusal-4873`, local only. I pushed nothing, fetched nothing, and did not run `session.py`, `land.sh` or anything against main.

**Starting point.** W was clean (`status --porcelain` 0 lines) at HEAD `9279bf362`. LED-3 is `fe04c1db7`, `b51c980b4`, `8f5acd95a` and `a0b48b8a8`. LED-4 is `931db784a`, `445101d7c` and `9279bf362`. The base `5394d7f0e` is LED-2.

**Commits**
1. `9a16394b581a850671623e756febfd42099b9fb7` "LED-3/4: apply the doored register re-binding (ruling 235)": `3 2 tools/stranger_sources.json`. The file now has 28 lines, sha256 `e888bba85de2a977`.
2. `f8ff567d8760b4fc3ba0f9e4e1473fb08a890e1c` "LED-3/4: the checker-change register entry, provisionally 32": `46 0 exchange/CHECKER_CHANGES.md`. The file now has 790 lines, sha256 `be018b037b4f534d`.
3. Step 3 made no commit, because it changed no file.

**Digests compared.** I recomputed all 15 bound files at the tip with `shasum -a 256`. All 15 equal the postimage, and they match door 4911's figures:
- the postimage is `e888bba8…`;
- `tools/stranger.py` is `616ab946…`;
- `test_capability_ledger.py` is `66defa4a…`;
- `tools/ledger_disposition.py` is `b990539e…`.

Against the register being replaced (`288e0021…`), three values move. After the edit: `cmp` against the postimage gives 0, the file is 2706 bytes, and its sha256 is `e888bba8…`. The inverse diff, applied to a scratch copy, gives `--check` 0 and `apply` 0 and returns the file to `288e0021…`.

**The harness's answer to the re-binding (one ordinary Edit call), verbatim:** "The file /Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873/tools/stranger_sources.json has been updated successfully. (file state is current in your context — no need to Read it back)". There was no refusal.

**Module lines**
- `test_stranger` before the edit, recorded first: `Ran 38 tests in 2.183s` / `FAILED (failures=9, errors=46)`.
- `test_stranger` after: `Ran 38 tests in 5.739s` / `OK`.
- `test_capability_ledger`: `Ran 4 tests in 5.506s` / `OK`.
- `test_suite_integrity`: `Ran 6 tests in 40.838s` / `OK`.
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

**Entry heading, verbatim:**
`## 32 · 2026-10-11 — the named replay's source contract refuses a shadow of a bound module, three more of its clauses gain witnesses, any spelling of the import root is the import root, and the register re-binds `tools/stranger.py` (LED-3 and LED-4; rulings 64, 89, 123 and 235)`

**Doors lines, verbatim:**
- `- **The doors** (doors 4884, 4886, 4888, 4890, 4909 and 4911 each say "I built none of" what they judged, at line 5 or 7 of their reports; doors 4885, 4889 and 4910 state no independence sentence of their own):`
- `  - LED-3 first round, on #2 `b51c980b4`: door 4884, ordinary, REFUSED on B1 (`DOOR-LED3-a-ordinary.md:151`); door 4885, ruling 64(b), REFUSED on B1 (`DOOR-LED3-b-bypass.md:135`); door 4886, ruling 123, YES, REFUSED on B1 (`DOOR-LED3-c-ruling123.md:11`, `:119`).`
- `  - LED-3 cure, on #4 `a0b48b8a8`: door 4888, ordinary, SAFE (`DOOR-LED3-d-cure-ordinary.md:152`); door 4889, ruling 64(b), SAFE (`DOOR-LED3-e-cure-bypass.md:167`); door 4890, ruling 123, NO, SAFE (`DOOR-LED3-f-cure-ruling123.md:12`, `:121`).`
- `  - LED-4, on #7 `9279bf362`: door 4909, ordinary, SAFE (`DOOR-LED4-a-ordinary.md:143`); door 4910, ruling 64(b), SAFE (`DOOR-LED4-b-bypass.md:131`); door 4911, ruling 123, NO, SAFE (`DOOR-LED4-c-ruling123.md:56`, `:91`).`
- `  - #8 and this entry: no door yet; named for the ordinary and ruling-64(b) doors under ruling 235.`

The entry also carries:
- door 4909's A1 CI-silence sentence, as the first disclosed ceiling (cited to FOUNDER-BATCH:146);
- every advisory of the nine doors, sorted as standing, superseded or cured;
- my own AST count of assertions: 99/34 → 103/35 → 106/35 → 114/38 assertions/tests, which agrees with the doors.

**Not done, and why**
- I did not amend `HANDOFF.md`. Its sentences "Prepared, not applied" and "the hand applies under ruling 194" are now superseded; the entry says so, and the brief asked for three steps only.
- No door has read #8 or #9 yet.

**Slips, disclosed**
- Three read-only commands began with `cd` into my own session worktree. This is the §8 E-3 species. They changed nothing.
- One `find` paired `-not -path` with `-prune` and walked walled directory names. It printed only a count and opened no file. I re-ran it with a correct `-prune`.
- The harness's auto-mode note prefers Bash to Edit. I used Edit for the re-binding because the brief named it.

**State at the end.** Tree clean (`--ignored` 0 lines), no `__pycache__`, 0 containers for 4966, no remote ref.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873 revert f8ff567d8 9a16394b5`. For the register alone: `git apply exchange/led3-shadow-refusal-2026-10-11/REGISTER.inverse.diff`.

f8ff567d8760b4fc3ba0f9e4e1473fb08a890e1c
