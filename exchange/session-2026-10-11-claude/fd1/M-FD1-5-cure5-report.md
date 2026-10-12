M-FD1-5 CURE-5 REPORT. Maker 4864, continued from cure 4. Branch claude/fd1-web-4848, worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848. Built on 8ce9e4ce564bc78196dff45f57f79db1a32790c4. Clock from `date`: 04:59 to 05:11:51 IST, 2026-10-11. Nothing pushed.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** My harness instructions forbid a sub-agent writing report .md files, so this text is the whole report. I read door 4877's report whole and copied its `mycases.py`, `d38defs.py` and `d38.py` into `scratchpad/4864/` as `door4877_*.py`.

## Headline
All three items are committed, one commit each, and each was seen red first on a fresh export of 8ce9e4ce. No product React file was changed.
- **Item 1 (A3).** D38 was `OK` before and is `FAILED (failures=2)` after.
- **Item 2 (A5).** With the header deleted, S-A's first failure again reads "the served page has no standing header". The verdict did not change; S-A is red before and after, so only the message moved.
- **Item 3 (A2).** The new test FD-PF is green on the unsabotaged tree. Each of S-D, G03, X05 and D30 passed the whole suite before (`Tests  407 passed (407)`) and now fails FD-PF alone (`Tests  1 failed | 407 passed (408)`).
- **Re-drive.** All 116 cases were re-run on a fresh export of the head. Nothing red turned green. One case turned red: D38. Python 3.12.14 and 3.9.6 agree with 3.14.3 on every case.
- **Suite.** `Tests  408 passed (408)` three out of three. Build exit 0.

## Commits
1. `f8f1b8870615e53543e16884127683225a98a776` "FD-1 web: the provider census counts .Provider at any depth (ruling 64)". numstat: `4 2 packages/spine/tests/test_member_surface_floor.py`.
2. `ab2e179d904095ea1475eb92ea051c445aba253e` "FD-1 web: a deleted standing header fails by name again (ruling 64)". numstat: `6 1 packages/spine/tests/test_member_surface_floor.py`.
3. `6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864` "FD-1 web: FD-PF, actual main with no served header lets the frame draw its line". numstat: `35 0 web/src/FrontDoor.fallback.test.tsx` (a new file).

- In all three, `%(trailers)` parses to `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. None carries a `Landing-Basis:` line.
- sha256 at HEAD:
  - checker: `b4bec1b1cbb0aa46cb804c5cef2cd57346b36d345e64eaa3eb3a228feaa22728`, 627 lines;
  - new test: `72eb0213f2018852ac5a086d848316ee493d4313f5fb8aeb36a28a94f4cbfc8a`, 35 lines.
- Whole branch against main a2eed0dfb: `+1405/-155, 16 paths`.
- `git status --short` is empty. The branch has no upstream.

## Item 1: the census counts `(?:\.Provider)*`
- **Change.** The regex is now `(?:<|createElement\(\s*)StandingSafetyPresence(?:\.Provider)*\b(?!\.)`. `(?!\.)` still leaves `.Consumer` uncounted. A comment cites door 4877, D38.
- **D38**, door 4877's edit text:
  - before, on the 8ce9e4ce export: `rc=0 | Ran 4 tests in 0.010s | OK`;
  - after: `rc=1 | Ran 4 tests in 0.009s | FAILED (failures=2)`, "{'SafetyLine.tsx': 1, 'main.tsx': 2} != {'SafetyLine.tsx': 1, 'main.tsx': 1}".
  - It also reads `FAILED (failures=2)` at 30fc3379 (re-run by me).
- **"3 != …".** You expected a `3 != …` failure. What the bytes say is `'main.tsx': 2`, so the census dict differs in main.tsx's count.

## Item 2: a deleted header fails by name
- **Change.** `self.assertTrue(found, "the served page has no standing header: before any script runs there is no 911 line at all")` now sits before the comment slice. The slice uses `min(e["at"] for e in found)` with no default.
- **S-A:**
  - before: `rc=1 | Ran 4 tests in 0.002s | FAILED (failures=2)`, "AssertionError: '<!--' unexpectedly found in '<!doctype html>…";
  - after: `rc=1 | Ran 4 tests in 0.002s | FAILED (failures=2)`, "AssertionError: [] is not true : the served page has no standing header: before any script runs there is no 911 line at all".
- **S01 (header id renamed):** the same pair of lines.
- **H01, H02 and H04:** this parser finds no header in these, so their first message also changed to that one.
- **Across all 116 cases:** no return code changed. C3's message changed only in the printed order of its set, which follows hash randomisation.

## Item 3: FD-PF (`web/src/FrontDoor.fallback.test.tsx`)
**What it does.**
- It follows FD-PM's fixture pattern: `staticDocument`, `closedFetch`, `errorLedger` and `observeRoot`, with one actual `import('./main')`.
- It removes `#standing-safety`, imports main, and waits for `#root main`.
- It then requires exactly one standing banner, inside `#root`, whose `.safety-line` passes `lineContract`: the text, role, label, the three hrefs, and shown.
- The header comment names the failure mode it witnesses.

**On the unsabotaged tree** (before any sabotage, the product as it stands):
- FD-PF alone: `Test Files  1 passed (1)` / `Tests  1 passed (1)`.
- Full suite: `Test Files  16 passed (16)` / `Tests  408 passed (408)`.

**The four cases.** Each is a fresh copy of web/ (`web.py`), on the full suite. "Before" is ab2e179d, without FD-PF.

| sabotage | before | after (6d3df41b tree) |
|---|---|---|
| S-D `value={true}` in main.tsx | `Test Files  15 passed (15)` / `Tests  407 passed (407)` | `Test Files  1 failed \| 15 passed (16)` / `Tests  1 failed \| 407 passed (408)` |
| G03 `!== null \|\| true` | same 407 passed | same 1 failed \| 407 passed (408) |
| X05 aliased provider in main.tsx | same 407 passed | same |
| D30 patched `document.getElementById` | same 407 passed | same |

- In every "after" row the only failing test is FD-PF, with "→ exactly one standing banner, the frame's own, inside #root: expected [] to have a length of 1 but got +0".
- **Count.** 408 = the 407 earlier tests plus FD-PF. 16 files = the 15 earlier files plus this one.
- **Extra runs**, full suite at the head:
  - door 4877's D40 (`hidden` on the React fallback line's div): `Tests  24 failed | 384 passed (408)`;
  - D41 (`display:none` on the React `<strong>`): `Tests  6 failed | 402 passed (408)`;
  - FD-PF is among the failures in both.

## Case re-drive
**What was run.**
- 116 cases on a fresh `git archive` of 6d3df41b: the maker's 65; door 4877's 40 (D01–D42; that door has no D23 or D25; D39 comes from its `d38.py`); door 4879's C1, C1b, C2, C2b, K1, K2 and K3; and my C1c, C3, K1b and K1c.
- 0 BADCASE.

**Results.**
- **Red to green, compared with 8ce9e4ce:** `[]`.
- **D cases red at 30fc3379 and green now:** `[]`. The only two red at 30fc3379 were D27 and D38, and both are red now.
- **Turned red:** D38 only. Red count went from 82 to 83 of 116.
- **Python 3.12.14 and 3.9.6:** 116 of 116 identical to 3.14.3.

**Why each green stays green.**
- Lawful controls: N0, H06, H07, X01, X07, X08, D06, D07, D10, D19, D21, D28.
- Held by the suite: G06, G08, G11 and P2 (measured in cure 3), and D09, D15, D16, D17, D18 and D37 (measured by door 4877).
- Held by FD-PF now: X05 and D30 (measured above).
- React-line cases the checker never reads: D40 and D41, red in the suite (above).
- Named ceilings: K2, X02, D34, H08, H09, H11, H18.

## Commands and results (in W, at 6d3df41b)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_member_surface_floor -v`, run through `run_mod.py` with no `cd`: exit 0, `Ran 4 tests in 0.012s` / `OK`.
- The same under `/opt/homebrew/bin/python3.12`: exit 0, `Ran 4 tests in 0.013s` / `OK`.
- `test_suite_integrity`: exit 0, `Ran 6 tests in 38.099s` / `OK`.
- `npm --prefix W/web test`, three runs, each exit 0 with `Test Files  16 passed (16)` / `Tests  408 passed (408)`. Durations 29.91s, 29.84s and 30.38s.
- `npm --prefix W/web run build` (`tsc -b && vite build`): exit 0, `✓ built in 117ms`. Outputs: `dist/index.html 1.84 kB`, `index-Ddrg0xJx.css 16.46 kB`, `index-BjptqEdK.js 354.51 kB`. The new test type-checks.

## What I did not do, or did differently
- **Item 2 cannot show "OK before".** S-A is red both before and after; what changed is its message.
- **I did not re-door FD-PF's design.** It is a new test file, and it needs its own door.

## Open concerns
- **FD-PF covers only the root route at `/`.** Stranded's frame on the failure paths is covered by FD-C and FD-I, through the standalone router.
- **Door 4877's other advisories are not taken:**
  - A6: the ceiling wording (`font-size:0`, `color:transparent`) should be named in the module;
  - A7: the false reds;
  - A8: a `Landing-Basis:` paragraph.
- **The checker changes since 37608dc4 need ruling-64 doors.** That means 8ce9e4ce and the two checker commits here. FD-PF needs an ordinary door.

## Revert
Append-only, on the branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit 6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864 ab2e179d904095ea1475eb92ea051c445aba253e f8f1b8870615e53543e16884127683225a98a776`

Branch sha pushed: none. Local head is 6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864.

Logs are in `scratchpad/4864/`:
- checker cases: `b5-*.log`, `i1-*.log`, `i2-*.log`, `c5-65.log`, `c5-c4.log`, `c5-d.log`, `c5-python3.12.log`, `c5-python3.log`;
- web suite: `pre3-suite.log`, `post3-suite.log`, `c5-extra.log`;
- runs in W: `c5-w-*.log`.

I opened no walled path, and I only read and copied door 4877's scratch, never wrote to it.
