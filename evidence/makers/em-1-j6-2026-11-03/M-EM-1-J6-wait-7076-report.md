*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 4 times; the original's sha256 is `59cf4106e9e016f8`, as this directory's README records.*

*Saved verbatim from the report of maker 7076 on EM-1-J6; nothing below this line is added or removed.*

# 7076 — FINAL: EM-1+J6's eight real-time witnesses wait together

Maker 7076 (Opus 5.5, stream L, accountable root 6319). Branch `claude/em1-j6-prep-7023` in `<HOME>/Work/libration-worktrees/prep-7023`, built on `78f7dd27355ef71a6930180f6fc58a168906f57f`, head **`83cbf9c7b916e92daedb0944a4563f634ed50259`**, not pushed. W = `<HOME>/Work/libration-campaign/codex-reviews-2026-10-16`.

**In one paragraph.** The eight waiting witnesses of `NeverRenderedWebCardIsOwnedAndEnds` (W-J6-3, W-J6-8, W-J6-12 to W-J6-17) now run their bodies together, each in its own thread on its own instance and its own isolated campus, taking turns on one lock that is handed over only inside a wait; the wait is the shared `gh.cutc_until`, unchanged. All 65 assertions and all 15 waits (conditions, bounds, messages) are unchanged, the 33 tests keep their names, and each test raises its own body's failure. On CI's interpreter, at the head, the module ran green in 489.4 s wall (`Ran 33 tests in 487.339s`), against investigator 7072's 1241.8 s for the PR head, on a host whose 1-minute load read 30–39; the three named sabotages each turn the module red at the scenario that names them. **One deviation: two commits instead of one** (§0).

## 0. Read first: one deviation from the brief, and why

**The branch carries two commits, not the one the brief asks for.** Commit 1, `3148d5ddaa9b5e39d08a18a5d9c36664684aab7b`, is the whole change. The brief's ruling-241 lead (item 5), run over it, reported `FAILING HITS: 1`: a 25-character stretch of one comment line I wrote (`test_overlay_release.py:1201` at commit 1, the heading of the failure-mode list) also stands in a rulings file. I learned that only after committing, because the lead reads a commit. The history law forbids amending or resetting, so I re-worded that one comment line in commit 2, `83cbf9c7b916e92daedb0944a4563f634ed50259`, which changes 1 line (`git diff --numstat 3148d5dda 83cbf9c7b`: `1	1`) and leaves the module's syntax tree identical (`ast.dump` of both files compared equal: `AST equal: True`). Before committing it I pre-checked the re-word with a copy of the lead that diffs the working tree (`FAILING HITS: 0`); over the branch head the lead itself then printed `FAILING HITS: 0`.
- What this leaves for root: the cumulative diff `78f7dd273..83cbf9c7b` is clean under the lead, but **commit 1's own tree still holds the flagged comment** in the branch history. A squash landing does not carry it; pushing the branch as it stands does carry commit 1's blob. Root decides.
- The slip behind it: I did not pre-screen my comment prose before the first commit. The cure for next time is the pre-check copy (`scratchpad/7076/r241_precheck.py`, built from the brief's tool with two lines changed: T2 diffs the working tree and T1 also reads a draft message file), run before `git commit`.

## 1. Pins

- Brief: `W/7076/BRIEF.md`, sha256 `75a1438ef9890c39807362e2478e1e62e06c0a2acf0c6b428237aa21116a9efe`, equal to the pin (`shasum -a 256`).
- Clock: started `2026-11-03T03:25:57.318851+00:00` (`W/7076/STARTED`, written by the brief's first command; the file did not exist before).
- Tip built on: `78f7dd27355ef71a6930180f6fc58a168906f57f` (`git -C …/prep-7023 rev-parse HEAD` printed it before any edit; `git status --short` printed nothing).
- Worktree `<HOME>/Work/libration-worktrees/prep-7023`, branch `claude/em1-j6-prep-7023`, head **`83cbf9c7b916e92daedb0944a4563f634ed50259`**. **Not pushed** (the brief: root pushes after its scan).
- Admitted source: `W/7072/FINAL.md`, sha256 `c8ce501225522191920e0ea53547b88d8eb0d82f7ab108893ce188e2182dcf4b`, equal to `ADMITTED-SOURCES.json`. Its top line still says DRAFT IN PROGRESS; I used only §4, §6.1, §6.2 and §8, as the brief and the dispatch note direct.
- Interpreter: `W/7072/venv312` reused read-only (Python 3.12.14, psycopg 3.3.4, fastapi 0.141.1, printed by `venv312/bin/python -I -c …`), with `PYTHONDONTWRITEBYTECODE=1`. Worker id 7076: container `spine-intake-test-pg-7076`, port 12577 (`db_util.py`: 5501 + worker).

## 2. Files changed

| path | at 78f7dd273 | at 3148d5dda (commit 1) | at 83cbf9c7b (head) |
|---|---|---|---|
| `packages/spine/tests/test_overlay_release.py` | 2241 lines, 130,316 bytes, sha256 `34079a4e7f0a717b` | 2382 lines, 136,928 bytes, sha256 `5f2d308d328c1d92` | 2382 lines, 136,929 bytes, sha256 `89f60525bc0e141c` |

- Cumulative: `git diff --stat 78f7dd273 HEAD` printed ` packages/spine/tests/test_overlay_release.py | 171 ++++++++++++++++++++++++---` and ` 1 file changed, 156 insertions(+), 15 deletions(-)`.
- `git diff --quiet 78f7dd273 HEAD -- packages/spine/tests/test_governed_handoff.py packages/spine/escalation.py evals .github tools` exited **0**.
- Every removed line is one of the 15 wait calls: `git diff | grep -c '^-[^-]'` printed 15, and the same lines filtered for `gh.cutc_until(self, ` left 0; 15 added lines carry `self._until(`.
- An AST comparison of every module-level function and class member at the two trees (`W/7076` inline script, §9 row 12) printed `old defs/members 76 changed 9 gone 0 added 9`: the 9 changed are the eight waiting tests and `NeverRenderedWebCardIsOwnedAndEnds.setUpClass` (one added line); the 9 added are `_TOGETHER`, `_turn`, `_waits`, `_outcomes`, `_ran_together`, `_until` (class) and `_campus`, `_enter`, `_run_together` (module). Every helper the eight call (`_web`, `_age`, `_claim`, `_claimed_episode`, `_clock_tasks`, `_staged`, `_attempt`, `_overlay_of`) is AST-identical.
- No member-facing words were written.

## 3. The shape, and why

**Threads taking turns, the eight test methods kept by name.** The first of the eight that unittest runs (in this class that is `test_W_J6_12…`, by the loader's alphabetical order) starts all eight bodies, each in its own thread on its own fresh instance of the class (`cls(name)`). One lock is the turn: a body holds it whenever it acts and hands it over only inside a wait. Each wait is `self._until(sql, args, bound, what)`, which releases the turn, calls the shared `gh.cutc_until(self, sql, args, bound, what)` unchanged, then takes the turn back and restores its own campus. Each runner-called test then raises its own body's stored failure (or returns), so the FAIL line carries that test's own name. Each body still opens with its own unchanged `gh.handoff_isolated_store_fixture(self)` on its own instance, so each scenario keeps its own isolated campus, as before.

Why this shape over the others I weighed:
- **One test with `subTest` per scenario** (the brief's acceptable fallback): it removes eight test names from the module (33 → 26 collected) and from every record that cites them, and changes the manifest's world for no gain. Rejected.
- **Generators and one polling thread**: the poller cannot watch a wait while it is executing another body's turn, so a busy turn would eat a wait's bound, and the wait would no longer be `gh.cutc_until` itself. With threads, each wait polls in its own thread with the shared helper, so no bound is touched by another body's work; only the moment a body acts again after its condition holds can slip by another body's turn.
- **The wave in `setUpClass`**: it would spend about 185 s even when no waiting test is selected, and a driver error would error the whole class. Rejected for the lazy start in the first waiting test.

The campus lives in two process globals, `db_util.TENANT` (patched by the fixture) and `SPINE_TENANT_ID` in `os.environ` (patched by `handoff_fixture`, read by the app per request, `app.py`/`console_api.py` `os.environ["SPINE_TENANT_ID"]`). Each turn saves and restores both; every body's first turn starts from the base, so every patch a fixture starts saves the base as its original, and the patches restore the base in whatever order their cleanups run.

**The ways it could fail, enumerated before the code, and what holds each** (also written in the module's comment block):
1. A test reports green though its body never ran or never ended. Every outcome starts as a `RuntimeError`; only a body that returns **having passed at least one of its waits** clears it (each of the eight has one to three). Bitten by sabotages (d) and (e), §6.
2. A failure reported under another test's name, or hidden behind an earlier one. One outcome per test name, each raised by its own test. Shown by sabotages (a), (b), (c), §6.
3. A body acting on another body's campus. The two globals are restored per turn. A bleed would make a body's own reads miss its card; the green runs (§5) exercise every turn change.
4. A bound loosened or a wait shortened. The wait is `gh.cutc_until` itself with the same four arguments (§4).
5. Two bodies acting at once on the shared app. The turn lock; only `gh.cutc_until` runs outside it, on the body's own connection with arguments already evaluated.
6. The last body's campus leaking into the tests after the eight. The base is restored after all eight threads are joined.

**The ceiling, marked `ponytail:` in the code**: a FIXTURE window (an attempt or a render "still under two minutes old" when the beat runs) now also absorbs the other bodies' turns that happen while the body waits for its turn back. Turns last seconds; the windows are about a minute (55–60 s of slack by each test's own construction: 60 s for W-J6-8, W-J6-12, W-J6-13 and W-J6-15, 55 s for W-J6-16 and W-J6-17). A turn near a minute would make a FIXTURE line fail red, never pass falsely. Upgrade path: one process per body.

The eight remain eight tests in the count; the seven that report a stored outcome take under 1 ms each in `--durations` (hidden by unittest's own threshold, "durations < 0.001s were hidden").

**Suite invariants** (`test_suite_integrity.py`, read whole): every `test_*` def is still a method of the top-level class and collected (same 33 names); none is defined twice; none is nested, async, or inside a function (the new code defines no `test_*` name; the thread body is `body`); none is skipped or expected to fail; the class still builds its own database in `setUpClass`. `test_suite_integrity` ran green (§5).

**The tenancy guard** was not run: the change adds or edits no SQL text (the 15 changed lines change only the callee before an unchanged argument list), and the guard skips every path under `/tests/` (`test_tenancy_guard.py:566, :618, :698`). The brief lets me run two modules only.

## 4. Every assertion, wait condition and bound, old line → new line (item 2)

**Counts, by command, at both trees.** `python3 -I -B W/7076/scripts/map.py <file at 78f7dd273> <file at 83cbf9c7b> W/7076/map.tsv` (the two inputs written by `git show <rev>:packages/spine/tests/test_overlay_release.py`) printed:

```
old: assertions 65 waits 15
new: assertions 65 waits 15
rows 96 differences 0
```

*Assertion* = a call `self.assert*(…)` or `self.fail(…)` lexically inside one of the eight test methods. *Wait* = a call `gh.cutc_until(self, …)` (old) or `self._until(…)` (new) inside them. The script pairs them in source order and compares (i) each assertion's source text, which must be identical; (ii) each wait's source text, where the only allowed difference is the callee `gh.cutc_until(self, ` → `self._until(`, and its four arguments (condition, args tuple, bound, message) by AST; (iii) each test's docstring; (iv) each whole body by AST, after dropping the new two-line guard and rewriting `self._until(X)` back to `gh.cutc_until(self, X)`. Assertions inside helpers the bodies call are not counted; those helpers are AST-identical at both trees (§2). Its self-check: three mutated copies of the new file (a bound 160 → 170, one wait message changed, one assertion deleted) printed `differences 3`, `differences 3` and `differences 2` (rows 95).

Result: **65 assertions identical, 15 waits differing only in the callee with AST-equal arguments, 8 docstrings identical, 8 bodies AST-equal under the rewrite.** The counts match (65 = 65, 15 = 15), so no strength argument is needed.

Per test (old = new): W-J6-3 24 assertions, 1 wait; W-J6-8 5, 2; W-J6-12 4, 2; W-J6-13 5, 2; W-J6-14 7, 1; W-J6-15 7, 2; W-J6-16 6, 2; W-J6-17 7, 3 (sum 65 and 15).

The table, generated from `map.tsv` and the head file by `python3 -I -B W/7076/scripts/table.py <old> <new> W/7076/map.tsv` (also saved as `W/7076/map-table.md`); the "what" column names the call at the new line, and for a wait its condition (first 67 characters), bound and message:

| # | test | kind | old line | new line | what (new) | result |
|---|---|---|---|---|---|---|
| 1 | W-J6-3 | assert | 1471 | 1598 | `self.assertEqual` | identical |
| 2 | W-J6-3 | assert | 1475 | 1602 | `self.assertEqual` | identical |
| 3 | W-J6-3 | assert | 1479 | 1606 | `self.assertEqual` | identical |
| 4 | W-J6-3 | assert | 1480 | 1607 | `self.assertEqual` | identical |
| 5 | W-J6-3 | wait | 1482 | 1609 | condition `"SELECT clock_timestamp() > max(created_at) + interval '2 minutes' ...`; bound 150 s; message 'the third attempt two minutes old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 6 | W-J6-3 | assert | 1486 | 1613 | `self.assertEqual` | identical |
| 7 | W-J6-3 | assert | 1488 | 1615 | `self.assertEqual` | identical |
| 8 | W-J6-3 | assert | 1492 | 1619 | `self.assertEqual` | identical |
| 9 | W-J6-3 | assert | 1501 | 1628 | `self.assertEqual` | identical |
| 10 | W-J6-3 | assert | 1503 | 1630 | `self.assertIs` | identical |
| 11 | W-J6-3 | assert | 1508 | 1635 | `self.assertEqual` | identical |
| 12 | W-J6-3 | assert | 1509 | 1636 | `self.assertEqual` | identical |
| 13 | W-J6-3 | assert | 1517 | 1644 | `self.assertEqual` | identical |
| 14 | W-J6-3 | assert | 1519 | 1646 | `self.assertEqual` | identical |
| 15 | W-J6-3 | assert | 1520 | 1647 | `self.assertEqual` | identical |
| 16 | W-J6-3 | assert | 1522 | 1649 | `self.assertEqual` | identical |
| 17 | W-J6-3 | assert | 1524 | 1651 | `self.assertEqual` | identical |
| 18 | W-J6-3 | assert | 1526 | 1653 | `self.assertEqual` | identical |
| 19 | W-J6-3 | assert | 1527 | 1654 | `self.assertEqual` | identical |
| 20 | W-J6-3 | assert | 1528 | 1655 | `self.assertEqual` | identical |
| 21 | W-J6-3 | assert | 1539 | 1666 | `self.assertEqual` | identical |
| 22 | W-J6-3 | assert | 1547 | 1674 | `self.assertEqual` | identical |
| 23 | W-J6-3 | assert | 1548 | 1675 | `self.assertEqual` | identical |
| 24 | W-J6-3 | assert | 1550 | 1677 | `self.assertEqual` | identical |
| 25 | W-J6-3 | assert | 1551 | 1678 | `self.assertEqual` | identical |
| 26 | W-J6-3 | docstring | 1440 | 1565 |  | identical |
| 27 | W-J6-3 | whole body (AST, guard dropped, callee rewritten back) | 1440 | 1565 |  | AST-equal |
| 28 | W-J6-8 | assert | 1777 | 1906 | `self.assertEqual` | identical |
| 29 | W-J6-8 | wait | 1784 | 1913 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 30 | W-J6-8 | assert | 1786 | 1915 | `self.assertEqual` | identical |
| 31 | W-J6-8 | wait | 1787 | 1916 | condition `claimed.format('2 minutes')`; bound 90 s; message 'the claim two minutes old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 32 | W-J6-8 | assert | 1789 | 1918 | `self.assertTrue` | identical |
| 33 | W-J6-8 | assert | 1795 | 1924 | `self.assertEqual` | identical |
| 34 | W-J6-8 | assert | 1796 | 1925 | `self.assertEqual` | identical |
| 35 | W-J6-8 | docstring | 1752 | 1879 |  | identical |
| 36 | W-J6-8 | whole body (AST, guard dropped, callee rewritten back) | 1752 | 1879 |  | AST-equal |
| 37 | W-J6-12 | wait | 1968 | 2099 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 38 | W-J6-12 | assert | 1971 | 2102 | `self.assertEqual` | identical |
| 39 | W-J6-12 | wait | 1972 | 2103 | condition `claimed.format('2 minutes')`; bound 90 s; message 'the claim two minutes old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 40 | W-J6-12 | assert | 1974 | 2105 | `self.assertTrue` | identical |
| 41 | W-J6-12 | assert | 1980 | 2111 | `self.assertEqual` | identical |
| 42 | W-J6-12 | assert | 1981 | 2112 | `self.assertEqual` | identical |
| 43 | W-J6-12 | docstring | 1938 | 2067 |  | identical |
| 44 | W-J6-12 | whole body (AST, guard dropped, callee rewritten back) | 1938 | 2067 |  | AST-equal |
| 45 | W-J6-13 | assert | 2004 | 2137 | `self.assertEqual` | identical |
| 46 | W-J6-13 | wait | 2005 | 2138 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 47 | W-J6-13 | assert | 2007 | 2140 | `self.assertEqual` | identical |
| 48 | W-J6-13 | wait | 2012 | 2145 | condition `attempts.format('>')`; bound 90 s; message 'the first attempt two minutes old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 49 | W-J6-13 | assert | 2014 | 2147 | `self.assertTrue` | identical |
| 50 | W-J6-13 | assert | 2017 | 2150 | `self.assertEqual` | identical |
| 51 | W-J6-13 | assert | 2018 | 2151 | `self.assertEqual` | identical |
| 52 | W-J6-13 | docstring | 1984 | 2115 |  | identical |
| 53 | W-J6-13 | whole body (AST, guard dropped, callee rewritten back) | 1984 | 2115 |  | AST-equal |
| 54 | W-J6-14 | wait | 2042 | 2177 | condition `claimed.format('125 seconds')`; bound 160 s; message 'the claim two minutes and five seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 55 | W-J6-14 | assert | 2044 | 2179 | `self.assertEqual` | identical |
| 56 | W-J6-14 | assert | 2046 | 2181 | `self.assertEqual` | identical |
| 57 | W-J6-14 | assert | 2047 | 2182 | `self.assertEqual` | identical |
| 58 | W-J6-14 | assert | 2057 | 2192 | `self.assertEqual` | identical |
| 59 | W-J6-14 | assert | 2059 | 2194 | `self.assertEqual` | identical |
| 60 | W-J6-14 | assert | 2061 | 2196 | `self.assertEqual` | identical |
| 61 | W-J6-14 | assert | 2062 | 2197 | `self.assertEqual` | identical |
| 62 | W-J6-14 | docstring | 2020 | 2153 |  | identical |
| 63 | W-J6-14 | whole body (AST, guard dropped, callee rewritten back) | 2020 | 2153 |  | AST-equal |
| 64 | W-J6-15 | assert | 2097 | 2234 | `self.assertEqual` | identical |
| 65 | W-J6-15 | wait | 2098 | 2235 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 66 | W-J6-15 | assert | 2102 | 2239 | `self.assertEqual` | identical |
| 67 | W-J6-15 | assert | 2103 | 2240 | `self.assertEqual` | identical |
| 68 | W-J6-15 | wait | 2108 | 2245 | condition `attempts`; bound 90 s; message 'the first attempt two minutes old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 69 | W-J6-15 | assert | 2109 | 2246 | `self.assertTrue` | identical |
| 70 | W-J6-15 | assert | 2112 | 2249 | `self.assertEqual` | identical |
| 71 | W-J6-15 | assert | 2113 | 2250 | `self.assertEqual` | identical |
| 72 | W-J6-15 | assert | 2114 | 2251 | `self.assertEqual` | identical |
| 73 | W-J6-15 | docstring | 2065 | 2200 |  | identical |
| 74 | W-J6-15 | whole body (AST, guard dropped, callee rewritten back) | 2065 | 2200 |  | AST-equal |
| 75 | W-J6-16 | wait | 2149 | 2288 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 76 | W-J6-16 | assert | 2155 | 2294 | `self.assertEqual` | identical |
| 77 | W-J6-16 | assert | 2159 | 2298 | `self.assertEqual` | identical |
| 78 | W-J6-16 | assert | 2160 | 2299 | `self.assertEqual` | identical |
| 79 | W-J6-16 | wait | 2166 | 2305 | condition `claims`; bound 90 s; message 'the first claim two minutes and five seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 80 | W-J6-16 | assert | 2168 | 2307 | `self.assertTrue` | identical |
| 81 | W-J6-16 | assert | 2171 | 2310 | `self.assertEqual` | identical |
| 82 | W-J6-16 | assert | 2172 | 2311 | `self.assertEqual` | identical |
| 83 | W-J6-16 | docstring | 2119 | 2256 |  | identical |
| 84 | W-J6-16 | whole body (AST, guard dropped, callee rewritten back) | 2119 | 2256 |  | AST-equal |
| 85 | W-J6-17 | assert | 2208 | 2349 | `self.assertEqual` | identical |
| 86 | W-J6-17 | wait | 2209 | 2350 | condition `claimed.format('60 seconds')`; bound 90 s; message 'the claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 87 | W-J6-17 | assert | 2215 | 2356 | `self.assertEqual` | identical |
| 88 | W-J6-17 | assert | 2219 | 2360 | `self.assertEqual` | identical |
| 89 | W-J6-17 | wait | 2224 | 2365 | condition `reclaimed.format('60 seconds')`; bound 90 s; message 'the re-claim sixty seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 90 | W-J6-17 | assert | 2226 | 2367 | `self.assertEqual` | identical |
| 91 | W-J6-17 | wait | 2227 | 2368 | condition `reclaimed.format('125 seconds')`; bound 90 s; message 'the re-claim two minutes and five seconds old' | callee only (`gh.cutc_until(self, ` → `self._until(`); condition, args, bound, message AST-equal |
| 92 | W-J6-17 | assert | 2229 | 2370 | `self.assertTrue` | identical |
| 93 | W-J6-17 | assert | 2235 | 2376 | `self.assertEqual` | identical |
| 94 | W-J6-17 | assert | 2236 | 2377 | `self.assertEqual` | identical |
| 95 | W-J6-17 | docstring | 2174 | 2313 |  | identical |
| 96 | W-J6-17 | whole body (AST, guard dropped, callee rewritten back) | 2174 | 2313 |  | AST-equal |

| test | assertions (old = new) | waits (old = new) |
|---|---|---|
| W-J6-3 | 24 | 1 |
| W-J6-8 | 5 | 2 |
| W-J6-12 | 4 | 2 |
| W-J6-13 | 5 | 2 |
| W-J6-14 | 7 | 1 |
| W-J6-15 | 7 | 2 |
| W-J6-16 | 6 | 2 |
| W-J6-17 | 7 | 3 |

## 5. Runs on CI's interpreter, worker 7076 (item 3)

Every module ran alone through `W/7076/scripts/drive.py` (7072's driver with my worker id and container name: 4 lines differ), which before each module checks `STREAMS/GATE-ACTIVE` and the oracle count, runs `venv312/bin/python -m unittest --durations 0 packages.spine.tests.<module>` with the tree as working directory, kills the run if the gate marker appears, removes `spine-intake-test-pg-7076` afterwards and writes one row to `W/7076/runs/timings.tsv` (wall seconds by `time.monotonic()`, exit, the `Ran` line, the verdict). *Wall s* is the whole `python -m unittest` process.

| run (label) | bytes (sha256 of the module) | module | wall s | `Ran` line | verdict |
|---|---|---|---|---|---|
| smoke (`head`) | `6c93ff62…`, before the four `_waits` lines | test_suite_integrity (run by hand, not the driver) | 114.8 | Ran 6 tests in 114.280s | OK |
| smoke (`head`) | `6c93ff62…` | test_overlay_release | 447.6 | Ran 33 tests in 443.863s | OK |
| commit 1 (`final`) | `5f2d308d…` = commit 1's blob | test_suite_integrity | 118.4 | Ran 6 tests in 116.088s | OK |
| commit 1 (`final`) | `5f2d308d…` | test_overlay_release | 584.0 | Ran 33 tests in 581.341s | OK |
| head (`at-head`) | `89f60525…` = the head's blob | test_suite_integrity | 114.3 | Ran 6 tests in 113.035s | OK |
| head (`at-head`) | `89f60525…` | test_overlay_release | **489.4** | **Ran 33 tests in 487.339s** | **OK** |

**Side by side with 7072** (`python3 -I -B W/7072/scripts/durs.py <run output> 30`, 7072's own script):

| | 7072, PR head 7cc178018 | 7076, commit 1 | 7076, head |
|---|---|---|---|
| module wall s | 1241.8 | 584.0 | **489.4** |
| `Ran` | 33 tests in 1238.413s | 33 tests in 581.341s | 33 tests in 487.339s |
| the eight waiting tests, test s | 1042.303 (sum of eight) | 186.045 (all in `test_W_J6_12`'s slot; the other seven under 1 ms each, hidden by unittest) | 186.429 (all in `test_W_J6_12`'s slot; the other seven under 1 ms) |
| the other 25 tests, test s | 19.535 | 79.155 | 38.266 |
| outside tests (class fixtures, imports) | 176.575 | 316.141 | 262.644 |
| host 1-minute load during the run | 4.8–27.7 (7072 §6) | not read during this run; 20.3 at 03:44Z (smoke run), 33.5 at 04:06Z (just after) | 39.1 at 04:41Z; 30.2 at 04:45Z |

The waiting cost fell from the sum (1042.3 s, about 7 s over 7072's planned 1035 s) to one chain: 186.0 s (commit 1) and 186.4 s (head) against W-J6-17's planned 185 s. The rest of the module is byte-identical and took longer here on a much busier host (§11).

## 6. Sabotage: the witnesses still bite (item 4)

Each sabotage is a JSON file `{path, old, new}` under `W/7076/sabotage/`, applied by `python3 -I -B W/7076/sabotage/apply.py <spec> <tree>` (it asserts the old text occurs exactly once and that the file changed) to its own scratch tree, a `git archive` of commit 1 under the session scratchpad (`…/scratchpad/7076/sab-<x>`), never the branch. `diff -r -q` of each tree's `packages/` against the worktree named only the sabotaged file. No sabotage text went into a process argument; the oracle's script name appears in none of them.

| | sabotage (spec file, sha256) | run | wall s | verdict | the failure that names the scenario |
|---|---|---|---|---|---|
| (a) | σf2, `HANDOFF_MINUTES_PER_CONTACT = 2` → `0` in `escalation.py` (`a-sigma-f2-cadence-zero.json`, `df193b88e99ad201`) | whole module | 570.3 | **FAILED (failures=6)**, Ran 33 | **`test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE`** (W-J6-3, the test that names σf2) fails at `:1607`, its F1 leg `self.assertEqual(self._clock_tasks(card), [])`: `Lists differ: ['handoff_unconfirmed'] != []`, the leg its docstring predicts for σf2. Also red, each at its own "no task" leg: W-J6-8 `:1925`, W-J6-13 `:2151`, W-J6-15 `:2250`, W-J6-16 `:2311`, W-J6-17 `:2377`. W-J6-12 and W-J6-14 expect a task and stay green, as a zero cadence predicts. |
| (b) | J6-12's σC: in the clock's attempt read (the `LATERAL … LIMIT %s) f) a` block), drop the `literal = 'redirect.contact_attempted'` and `variant = 'human_recorded'` filters, so any staged event after the claim restarts the clock (`b-sigma-C-render-restarts-clock.json`, `440a7d324a6d625e`) | whole module | 787.5 | **FAILED (failures=2)**, Ran 33 | **`test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock`** fails at `:2112`, its leg: `Lists differ: ['card_waiting_owner_assigned'] != ['card_waiting_owner_assigned', 'handoff_unconfirmed']` (the late render muted the owner's clock). Also red: W-J6-3 at `:1628`, its `cadence_from` check (the seal's moment is no longer the third attempt's). |
| (c) | J6-17's σR2: in the same block, drop `AND s.created_at >= k.at` (the first of its two occurrences; the `NOT EXISTS` copy is untouched), so a previous owner's attempts count toward the new owner's rung (`c-sigma-R2-old-attempts-spend-rung.json`, `66f5f8b244dddcbe`) | whole module | 487.7 | **FAILED (failures=1)**, Ran 33 | **`test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung`** alone fails, at `:2377`, its leg: `Lists differ: ['handoff_unconfirmed'] != []` |
| (d) | my own dispatch: `_ran_together` returns True on a body's instance, so every body returns at once (`d-own-body-skipped.json`, `b31591384bbcc0e1`) | the class `NeverRenderedWebCardIsOwnedAndEnds` | 60.1 | **FAILED (errors=8)**, Ran 17 | each of the eight errors under its own name: `RuntimeError: <its name>: its body returned without passing a single wait` |
| (d)+(e) | (d) plus the wait-count guard removed (`e-own-wait-count-guard-removed.json`, `7e2e75af080002aa`) | the class | 66.2 | **OK**, Ran 17 | none: all eight pass with no body run. So the wait-count check alone catches (d): without it, eight bodies that never ran report green. |

Line numbers are the head's (commit 1's numbering for these lines is the same; the re-worded comment line kept its place). In each red run the traceback runs from the runner's test through `_ran_together`'s re-raise into the body's own frame (`body` at `:1250`, then the test method's asserting line), so the FAIL header and the asserting line both name the scenario. (a) to (c) ran the whole module, as the brief asks; (d) and (e) are mine, beyond the brief, and ran the one class to save time.

## 7. The ruling-241 lead (item 5)

`W/STREAMS/tools/r241_lead.py` copied to `W/7076/r241_lead.py` with `M` set to `78f7dd27355ef71a6930180f6fc58a168906f57f` (`diff` shows that one line; sha256 `3eebe418af9d78c4`). Run from `W/7076` (its pickle lands there):

- over commit 1 (`python3 -I -B r241_lead.py <worktree> 3148d5dda…`): `FAILING HITS: 1`, at `RUN FAIL text=T2 at packages/spine/tests/test_overlay_release.py:1201 len 25` (positions only, as printed; §0).
- over the head (`python3 -I -B r241_lead.py <worktree> 83cbf9c7b…`): **`FAILING HITS: 0`**. Its other lines: `T1 lines 37 T2 added non-empty lines 145`, `rulings files 18 founder files 14`, T1 `window>=24 runs 2` (both `run PASS … class=session URL`, the trailer line of each message), T2 `quoted spans>=12 39` (7 skipped as having no letter or digit, at `:1287`–`:1293`: the gaps between the `_TOGETHER` tuple's quoted names), T2 `window>=24 runs 0`.

## 8. Sentences of `tools/landing/manifests/em-1-j6.toml` my commits make false or stale (item 6; not edited)

Read at the head (the manifest is unchanged by my commits). Line numbers are the file's own.

| line(s) | what it says (paraphrased) | why it is no longer true |
|---|---|---|
| :18–:21 | the final maker is landing-prep maker 7063, whose commit "adds this manifest's placement as it now stands" and whose report is the final maker | two later commits (mine) now sit on the branch after 7063's `78f7dd273`; whoever the hand names as final maker for the tip that lands, 7063's report no longer describes the branch's last change |
| :22–:23 | the earlier prep commits each changed only this manifest (7023's, the hand's, 7062's two) | still true of the commits it names, but the branch now also carries two prep-stage commits that change a test module and not the manifest; the header's account of the branch is incomplete |
| :253 | `final_maker = { path = ".../M-EM-1-J6-prep-r3-7063-report.md", sha256 = "at-dry" }` | stale for the same reason as :18 |
| :238–:251 | D measured by maker 7023 on 2026-10-31 as 402,876 / 402,840 bytes; D taken as 432,876; D + A = 603,479, so `split_bytes = 650_000` (:252) | the code diff is larger now: `git diff 78f7dd273 HEAD | wc -c` printed 19366 (a unified diff with context, not the engine's `carry.diff_bytes` measure). The dated measurement stays true as history, but "D is taken as 432,876" no longer equals the diff plus 30,000. Whether D + A still sits under 650,000 is **not established** (a naive sum, 603,479 + 19,366 = 622,845, would; the engine's own measure decides) |
| :527, :611, :725 | three door advisories (A3) disposed "left with the hand: the hosted test run measures the shard's time before any merge" | not false, but now dated: the shard's time was measured on CI (two timeouts) and this branch carries a test-side cure; the R1 may want to say so |

Not affected, as far as I read: the title, `branch`, `tip = "self"`, `base`, the rulings list, the basis, the records globs and lane, `what_it_is` (:289–:293; its sentence at :292 that the overlay release witness module gains end-to-end witnesses of both acts stays true), `checker_moves` (it lists moves of witnesses that exist on main; the eight I restructured are new in this unit), the merge rows and the revert line. I found no test count, module size or wall time in the manifest (`grep -n` for `33`, `bytes`, `seconds`, `shard`, `overlay_release` and the like).

## 9. Commands and their result lines (verbatim; long paths shortened to W/…, scratchpad/7076/… and <worktree>)

| # | command | result line(s) |
|---|---|---|
| 1 | `shasum -a 256 W/7076/BRIEF.md` | `75a1438ef9890c39807362e2478e1e62e06c0a2acf0c6b428237aa21116a9efe  …/7076/BRIEF.md` |
| 2 | the brief's first command (writes `W/7076/STARTED`), then `cat` | `2026-11-03T03:25:57.318851+00:00` |
| 3 | `git -C <worktree> rev-parse HEAD`; `status --short`; `branch --show-current` | `78f7dd27355ef71a6930180f6fc58a168906f57f`; (nothing); `claude/em1-j6-prep-7023` |
| 4 | `shasum -a 256 W/7072/FINAL.md` | `c8ce501225522191920e0ea53547b88d8eb0d82f7ab108893ce188e2182dcf4b  …` |
| 5 | `python3 -I scratchpad/7076/guard.py <worktree>/packages/spine/tests/test_overlay_release.py` (inserts the eight two-line guards, reroutes the 15 waits; asserts 8 and 15) | `guards 8 waits 15` |
| 6 | pre-run checks: `ls STREAMS/GATE-ACTIVE`; the brief's oracle count; the unittest ceiling count; `docker info --format '{{.ServerVersion}}'`; `docker image inspect pgvector/pgvector:pg18 --format '{{.Architecture}}'` | `No such file or directory`; `0`; `4`; `29.9.2`; `arm64` |
| 7 | `SPINE_TEST_WORKER=7076 PYTHONDONTWRITEBYTECODE=1 W/7072/venv312/bin/python -m unittest packages.spine.tests.test_suite_integrity` (smoke bytes) | `exit=0`, `wall 114.8`, `Ran 6 tests in 114.280s`, `OK` |
| 8 | `nohup python3 -I -B scripts/drive.py jobs-head.tsv runs &` (smoke overlay) | `head	test_overlay_release	2026-11-03T03:40:18+00:00	2026-11-03T03:47:45+00:00	447.6	0	done	33	443.863	OK` |
| 9 | `nohup python3 -I -B scripts/drive.py jobs-final.tsv runs &` (commit-1 bytes) | `final	test_suite_integrity	2026-11-03T03:48:48+00:00	2026-11-03T03:50:47+00:00	118.4	0	done	6	116.088	OK` and `final	test_overlay_release	2026-11-03T03:50:47+00:00	2026-11-03T04:00:31+00:00	584.0	0	done	33	581.341	OK` |
| 10 | `python3 -I -B W/7072/scripts/durs.py runs/final--test_overlay_release.txt 30` | `tests_listed=26 ran=33 ran_seconds=581.341`; `sum_test_seconds=265.200 slow(>=30.0s)_count=1 slow_sum=186.045 rest_sum=79.155`; `outside_tests_seconds(ran - sum)=316.141` |
| 11 | `git commit -q -F scratchpad/7076/commit-msg.txt`; `git rev-parse HEAD`; `git diff --quiet 78f7dd273 HEAD -- …test_governed_handoff.py …escalation.py evals .github tools; echo $?`; `git rev-parse HEAD:<file>`; `git hash-object <file>` | `3148d5ddaa9b5e39d08a18a5d9c36664684aab7b`; `diff-quiet exit=0`; `494e9bb33061c2e6a205258772952ada77287d34` twice |
| 12 | inline AST comparison of every module function and class member, old vs head | `old defs/members 76 changed 9 gone 0 added 9` |
| 13 | `python3 -I -B scripts/map.py <old> <new> map.tsv`, and on three mutated copies | `old: assertions 65 waits 15`; `new: assertions 65 waits 15`; `rows 96 differences 0`; mutations: `rows 96 differences 3`, `rows 96 differences 3`, `rows 95 differences 2` |
| 14 | `git archive HEAD -- . ':(exclude)sheets' …` at `78f7dd273`, piped to `tar -t` and an `awk` count that prints no names; then the same pathspec on commit 1, extracted into five scratch trees | `2301 entries; 0 walled` |
| 15 | `python3 -I -B sabotage/apply.py <spec> scratchpad/7076/sab-<x>` ×6 | `applied a-sigma-f2-cadence-zero.json to packages/spine/escalation.py` (and the same form for b, c, d, d in sab-de, e) |
| 16 | `python3 -I -B r241_lead.py <worktree> 3148d5dda…` | `FAILING HITS: 1` (`RUN FAIL text=T2 at packages/spine/tests/test_overlay_release.py:1201 len 25`) |
| 17 | `python3 -I -B scratchpad/7076/r241_precheck.py <worktree> HEAD scratchpad/7076/commit-msg-2.txt` (after the re-word, before commit 2); inline `ast.dump` comparison of HEAD's file and the edited file; `git diff --numstat` | `FAILING HITS: 0`; `AST equal: True`; `1	1	packages/spine/tests/test_overlay_release.py` |
| 18 | `git commit -q -F scratchpad/7076/commit-msg-2.txt`; `git rev-parse HEAD`; `git diff --stat 78f7dd273 HEAD`; the `--quiet` check again | `83cbf9c7b916e92daedb0944a4563f634ed50259`; ` 1 file changed, 156 insertions(+), 15 deletions(-)`; `diff-quiet exit=0` |
| 19 | `python3 -I -B r241_lead.py <worktree> 83cbf9c7b…` | `FAILING HITS: 0` |
| 20 | `nohup python3 -I -B scripts/drive.py jobs-sab.tsv runs &` | `sab-a	test_overlay_release	…04:01:40…	…04:11:11…	570.3	1	done	33	566.314	FAILED (failures=6)`; `sab-b	…	787.5	1	done	33	783.613	FAILED (failures=2)`; `sab-c	…	487.7	1	done	33	483.857	FAILED (failures=1)`; `sab-d	test_overlay_release.NeverRenderedWebCardIsOwnedAndEnds	…	60.1	1	done	17	57.373	FAILED (errors=8)`; `sab-de	…	66.2	0	done	17	63.628	OK` |
| 21 | `nohup python3 -I -B scripts/drive.py jobs-at-head.tsv runs &` | `at-head	test_suite_integrity	2026-11-03T04:34:54+00:00	2026-11-03T04:36:49+00:00	114.3	0	done	6	113.035	OK` and `at-head	test_overlay_release	2026-11-03T04:36:49+00:00	2026-11-03T04:44:58+00:00	489.4	0	done	33	487.339	OK`; `durs.py`: `tests_listed=25 ran=33 ran_seconds=487.339`, `sum_test_seconds=224.695 slow(>=30.0s)_count=1 slow_sum=186.429 rest_sum=38.266`, `outside_tests_seconds(ran - sum)=262.644` |
| 22 | `git -C <worktree> status --short`, `docker ps -a --filter name=spine-intake-test-pg-7076` at the end | `0` lines of status; `docker ps -a` printed no container; `rev-parse HEAD` printed `83cbf9c7b916e92daedb0944a4563f634ed50259` |

## 10. What the brief asked that I did not do, and why

- **One commit**: the branch carries two (§0). The second is a one-line comment re-word that the ruling-241 lead required; the history law forbade amending the first.
- **The tenancy guard** was not run (§3): no SQL text is added or edited, the guard skips `tests/`, and the brief allows two modules.
- **CI itself** was not run: only CI measures whether shard 5 now fits its 1800 s cap (§11).
- Nothing was pushed, as the brief orders.

## 11. Not established

- **Whether CI's statespec shard 5 now fits its cap.** Locally the eight waits now cost one chain (186.4 s at the head, in `test_W_J6_12`'s slot) instead of 1042.3 s, about 856 s less; 7072 §7 projected the PR's shard-5 statespec row at roughly 1589–1927 s on CI. Subtracting a local figure from a CI projection is arithmetic across two hosts, not a measurement; only a CI run decides.
- **Why the rest of the module took longer in my runs than in 7072's.** The other 25 tests and every class fixture are byte-identical; their seconds were 19.535 s (tests) and 176.575 s (outside tests) in 7072's run, and 79.155 s and 316.141 s (commit 1) and 38.266 s and 262.644 s (head) in mine, while the host's 1-minute load read 20–74 during my runs against 5–28 during 7072's. I did not run both trees under equal load, so the split of that difference is not measured.
- **Behaviour on Linux 3.12.15** (CI's): all runs here are macOS arm64, Python 3.12.14. The threads, the turn lock and the environment swap use only the standard library; no platform-specific call is involved, but that is a reading, not a run.
- **The FIXTURE windows under a CI load I have not seen.** The turns measured here are seconds; the windows are about a minute (§3's ceiling).

## 12. Slips and disclosures

- **The two-commit deviation and its cause** (§0): I did not screen my comment prose before the first commit.
- **Redundant waiters.** While waiting for runs I started several background `until grep …` loops on the same condition (each reads `timings.tsv` and sleeps); they changed nothing and each ended when its row appeared. No test or container was duplicated: every test run went through one driver at a time on worker 7076.
- **Background runs** used `nohup … &`, the test rule's own form for long runs; no other command used `&`. Three drivers ran one after another (smoke; final; sabotage), then the head re-run; never two at once.
- **The smoke run's bytes were not the committed bytes**: `runs/head--*` ran on the tree before the four `_waits` lines (sha256 `6c93ff62…`); I then added them, re-ran both modules on the exact bytes of commit 1 (`runs/final--*`, sha256 `5f2d308d…`, equal to the committed blob: `git rev-parse HEAD:…` and `git hash-object …` both printed `494e9bb33061c2e6a205258772952ada77287d34`), and re-ran them again at the head (`runs/at-head--*`).
- **Scratch trees** were `git archive` extracts of commit 1 with the walled paths excluded by pathspec. The pathspec was checked first on `git archive` of `78f7dd273` (its listing, piped to a count that prints no names, gave `2301 entries; 0 walled`); commit 1 differs from it in one test file only. The trees lie under the session scratchpad `…/scratchpad/7076/sab-*`. I listed, opened or searched no walled path. Every `git grep` I ran was scoped to named directories under `packages/`, outside every walled path, and carried at least the `sheets` exclusion; every other search read named files.
- **The ruling-241 lead's pickle** (`W/7076/fails.pkl`) held the one failing span after the commit-1 run; I read it only in a script that printed masked words and a character offset (§0). The head run then rewrote the pickle with an empty list (a script printed `pickle entries 0`).
- **My scripts are claims**; their cross-checks: `map.py` bit on three mutations (a bound changed, a message changed, an assertion removed: `differences 3`, `3`, `2`); `apply.py` asserts its old text occurs exactly once and that the file changed; the driver is 7072's, changed in 4 lines only (`diff … | grep -c '^>'` printed 4): the worker id, the container name, and two header-comment lines.
- **This report, screened.** I ran a file-mode copy of the lead over this FINAL.md (`scratchpad/7076/r241_scan_file.py`: its T1 is empty and its T2 is this file's lines). Its first pass flagged one stretch of my prose in §6's (d)+(e) row, which I re-worded. Its last pass printed `FAILING HITS: 9`, none of them prose: three are markdown table separator rows (lines 79, 193, 219), three are paths cut at a slash (233, 259, 269), one is the command `shasum` with its options (15), and two are backtick pairs that span unrelated words (309, 315). I read each one masked, by position, never printing a span.
- No GATE-ACTIVE wait occurred (`W/7076/runs/waits.tsv` is empty); the oracle count was 0 at each check; my container `spine-intake-test-pg-7076` was removed after each module by the driver.

## 13. Revert

Both commits are unpushed. To undo them in history (append-only), from the worktree:

```
git -C <HOME>/Work/libration-worktrees/prep-7023 revert --no-edit 83cbf9c7b916e92daedb0944a4563f634ed50259 3148d5ddaa9b5e39d08a18a5d9c36664684aab7b
```

After it, `git diff --quiet 78f7dd273 HEAD -- packages/spine/tests/test_overlay_release.py` exits 0. Root may instead simply not push the two commits; that is root's call, not mine.

## 14. Artefacts

`W/7076/`: `FINAL.md` (this report); `STARTED`; `runs/` (each run's whole output, `timings.tsv`, the empty `waits.tsv`); `sabotage/` (five spec files and `apply.py`); `scripts/drive.py`, `scripts/map.py`, `scripts/table.py`; `map.tsv`, `map-table.md`; `r241_lead.py`, `r241-lead-out.txt` (commit 1), `r241-lead-out-head.txt` (head), `fails.pkl` (empty after the head run); `ran-file-sha.txt`, `final-file-sha.txt`; the jobs files and the drivers' (empty) stdout files. Session scratchpad `…/scratchpad/7076/`: `guard.py`, `r241_precheck.py`, the two commit messages, the five sabotage trees, and copies of the module at the base and the head (not durable).

Every evidence item of the brief is produced; the one departure is the second commit (§0), a one-line comment re-word that the ruling-241 lead required.

STATUS: COMPLETE
