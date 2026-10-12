*Saved verbatim by the orchestrating hand from worker 4980's SubagentHandback message (DOOR-J4-b, the ruling-64(b) third vantage; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: the door reports HEAD moved under it at 15:17:41 IST (`e84861794`, the maker's three wording corrections to the entry) — the hand's one-worktree-one-hand rule was broken by the hand itself, which resumed the maker for corrections while this door was reading; the door's measurements are over `e15804792` and it names what it read of `e84861794`. (Header repaired at 15:34 IST: the first write of this line lost three backticked shas to shell substitution; the agent's text below was untouched.)*

**DOOR 4980 · ruling 64(b) · J4 at `e15804792` over `a2eed0dfb`**

- **Worktree:** `status --porcelain --ignored` showed 0 lines before and after.
- **HEAD moved while I was reading.** Commit `e84861794`, "Correct entry 32's three wordings…", landed at 15:17:41 IST. It changes only `exchange/CHECKER_CHANGES.md` (+4 −4). So "nobody is editing it" did not hold.
- **What I tested:** every run below used a `git archive` export of `e15804792` with the walled paths excluded (0 of them present).
- **Containers for 4980:** 0. I removed the one `test_stale_clock` leaked.
- **Scratch:** deleted. **Python:** 3.14.3.

## 64(b)
**Definition:** a check is a call whose name begins `assert` or `fail` inside any `def test*`, counted as an `ast.unparse` multiset. Calls outside test functions are helpers, counted separately.

Counts, main → tip (helpers in brackets):
- `test_route_override`: absent → 52 (47 distinct) [0]
- `test_route`: 101 → 101 [0 → 0]
- `test_triage_exits`: 106 → 106 [1 → 1]
- `test_workorder`: 316 → 316 [1 → 1]
- `test_stale_clock`: 74 → 74 [1 → 1]
- `test_journey_2_operator_accepts`: 95 → 95 [1 → 1]
- `test_living_loop`: 283 → 283 [18 → 18]. The new module imports its helpers, including `_beat` and `_skeptic`.
- `db_util`: 0 → 0

**Totals:** 975 → 1,027. No existing check was removed or changed. `git diff --numstat a2eed0dfb e15804792 -- packages/spine/tests evals tools scripts .github` prints one line: `348 0 …test_route_override.py`. No checker reads the register.

**The two product queries, driven.** I ran main's SQL and the tip's SQL side by side on the same rows of a scratch campus.
- **Re-routed card:** main's sweep reads `null`, which drops the card to the 240-minute row. The tip reads `2026-08-12 14:05:00+00:00`, the graph's own deadline.
- **Hand-placed card** (exception, then placement 200 `manual`): both read `null`, so the card falls to the 240-minute row. The named stale-clock test for this case is green.
- **Placed card's work-order packet:** the tip shows `('space-loop-hall',)`. Main's reader finds `reached` null and shows `()`.

Neither query hides a case a test used to catch. There is one latent case (A1).

**Bypass.**
- **Session:** the only caller is `console_api.py:1261`, behind `Depends(require_operator)` like all 51 console routes. No cookie gets 401; a forged cookie gets 401; no seal was added.
- **Ghost desk:** a placement to `seat-loop-nowhere` gets 200. Re-routing that same card to a ghost desk gets 409.
  - This is a gap that already exists, not a bypass of the new check. Main's `override()` placed with no seat check (the diff's removed lines show it).
  - The placement branch can't move an `active` card. It runs only when the card reads `routing_exception` under `FOR NO KEY UPDATE`, and `commit_action(expect_base=…)` checks that again.
- **Notice owner:** `owner_ref` is not one of 0106's sealed content columns and is not in the signed artifact. Changing it gets around no signature.
- **Confession:** I removed `NOT harm_correction` and the module failed with `Lists differ: [(False, 'seat-loop-annex-desk'), (True, 'seat-loop-annex-desk')] != [(False, 'seat-loop-annex-desk'), (True, 'dean-rivera')]`, `FAILED (failures=1)`. After restoring, sha256/16 is `df746f7e9ec645ad`, equal to the tip.

**Modules run whole** (worker 4980, PYTHONPATH, `-B -P`), all exit 0:
- route_override `Ran 3` OK · route 29 OK · stale_clock 21 OK · suite_integrity 6 OK
- archmap: "byte-equal to regeneration"

## The entry
- **True:** the heading's 52, the 348 lines, the `A` status, three tests in three classes, 154 → 155, and commits #1–#3.
- **The two changed expected values:** both appear in their diffs as quoted. The #3 quote is written in `ast.unparse` form (`['detail']`, one line); in the source it is lines 260–261, which `e84861794` adds.
- **Citations:** every r/d citation I checked matches its line. So do `ARCHITECTURE.md:288–289`, `test_stale_clock:74`, and the rulings file at :5–7, :45 and :47.
- **Ceilings:** all true.
- **Revert:** "Reverting #2 alone restores B1" is wrong. A `git merge-tree` revert of #2 on top of the tip exits 1, with conflicts in `console_api.py`, `apply.py` and the test module. `e84861794` already corrects this. Reverting the whole unit is clean and leaves only the entry.
- **Doors line.** Replace its last sentence (also at `e84861794`:747) with:
  "Bypass door (rulings 64(b), 89): door 4980 (Opus 5.5) on `e15804792`: SAFE, "**None.**" blocking — `assert*`/`fail*` calls inside `def test*`, by `ast.unparse` multiset, over the seven test modules the unit adds or exercises: main 975 → tip 1,027 (+52, the new module; 0 removed or changed; helpers 22 → 22)."

## BLOCKING
**None.**

## Advisory
- **A1. The deadline query would read an outdated routing on a card that came back to triage.**
  - **The case:** a card the graph routed returns to triage and is then placed by hand. The sweep would use the first routing's deadline instead of the 240-minute row, which can be later or earlier.
  - **Driven:** I inserted a placement-shaped seal above a graph seal. Main reads `null`; the tip reads `14:05`.
  - **Not reachable today:** `late_not_campus` and `merge` have no production caller (`console/holds.py:43–44`), so no routed card can reach `reopen_verdict_error`. The new comment "whose seals carry no deadline at all" and the entry's escalation bullet are true only while that holds.
  - **Fix for when a caller lands:** `AND (s.payload ? 'ack_deadline' OR s.payload->>'overrides' = 'routing_exception')`.
- **A2.** The test module's docstring (line 37) says "Two classes"; there are three.
- **A3.** The brief named the round-4 report wrongly; the file is `M-J4-round4-entry-report.md`. Also, I slipped once: an early read-only listing used `cd`.

## Could not verify
- A1's path end to end: I established that it is unreachable by reading the code, not by running it.
- The entry at `e84861794` as a whole: I read only its diff and lines 747 and 754.
- CI's Python 3.12.

SAFE
