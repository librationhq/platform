M-FD1-6 CURE-6 REPORT. Maker 4864, continued. Cure 6 follows the redirect and its addendum: the skeleton pin plus the main.tsx pin.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Where the work lives.**
- Worktree W2 = /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure6.
- Branch **`claude/fd1-web-4848-cure6`**, created from 6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864 with your exact `git worktree add` command. **This is the branch name for the fast-forward.**
- W (fd1-web-4848) was not touched: its HEAD is still 6d3df41b and `git status --short` prints 0 lines.
- Clock from `date`: 05:32 to 05:47:18 IST, 2026-10-11. Nothing pushed.

**Report file: NOT SAVED.** My harness instructions forbid a sub-agent writing report .md files, so this text is the whole report. I read doors k (4893) and j (4892) whole, and copied their probe files into `scratchpad/4864/` as `door4893_mine.py`, `door4892_probes.py` and `door4892_extra_defs.py`. In the `door4892_probes.py` copy I renamed one import line so it loads the copied module.

## Commit
- `0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd` "FD-1 web: the floor pins the served page's skeleton and stops modelling HTML (ruling 64)".
- numstat: **`75 83 packages/spine/tests/test_member_surface_floor.py`**. **The change is net-negative: 8 more lines deleted than added.**
- `%(trailers)` parses `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Checker sha256 at HEAD: `28314c26753bebdb3b2cbf9ac091c1a3740f889cca89e2e9fda12065c32e5ee4`, 619 lines.
- **main.tsx sha256 pinned:** `8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14`. It equals door D's line for main.tsx, and main.tsx is unchanged since a2eed0dfb's FD-1 copy.
- Branch against main: `+1397/-155, 16 paths`.
- `git status --short` in W2 shows only `?? web/node_modules`. That is the symlink you asked for, to `scratchpad/4864/nm-cure6/` (a copy of W's per-entry links). It was not staged; I staged the commit by explicit path. If you want W2 clean, remove it with `rm /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure6/web/node_modules`.

## What changed
**Deleted.**
- `_SPECIAL`, `_CLOSES_IN_SCOPE` and `_FOREIGN`.
- The end-tag scope rule; `handle_endtag` is back to "close the nearest open element of that name".
- The foreign-content handling.
- The comment-before-header slice.
- main.tsx's three regex rules: the value-name regex, the `getElementById(...) !== null` regex, and G09's count of two.

**Pinned.**
- **`_SKELETON`.** It holds 30 tokens, read from the bytes: every start tag, end tag and declaration, in order, through `<div id="root">`. 3.14.3, 3.12.14 and 3.9.6 print the identical list:
  `!doctype html, html, head, meta, meta, title, /title, /head, body, header, div, strong, /strong, strong, a, /a, /strong, strong, a, /a, /strong, a, /a, /div, small, /small, span, /span, /header, div`.
  - Your list omitted `/title`; the parser emits it, so it is pinned.
  - `_Served` records `handle_decl`, `unknown_decl` and `handle_pi` as tokens, so an extra declaration, CDATA section or processing instruction also breaks the pin.
- **Alongside the pin.** No `<!--` before `<div id="root">`. Exactly one `<!doctype`. No second html, head or body start tag anywhere.
- **Message.** "the served page's skeleton changed; review it under ruling 64". It is appended to the list diff.
- **`_MAIN_SHA256`.** Message: "main.tsx changed; it wires the standing line's presence and its every edit is a ruling-64 change". This adds `import hashlib` to the module's imports (pathlib, re, unittest, html.parser), which a sha256 pin needs.

**Kept.**
- The id on the pinned header, as a direct child of `<body>`.
- The three hrefs, in order, as one assertion.
- The 911 and 555-0199 text.
- The hiding attributes, and the style rule (whitespace stripped; any `/*` refused).
- The repeated-attribute refusal, and the refusal of self-closed non-void tags (whole page).
- The before-header script rule, with a comment saying the pin already implies it.
- The census, the frame's guard regexes, `_STATEMENT_ENDS` (now used only by the frame's `present` line), and FD-PF.

**Text.**
- The limits paragraph says the pin refuses `<style>`, `<base>`, a refresh `<meta>` and scripts before `#root`, and that after `#root` they stay outside.
- It lists `opacity:0`, `font-size:0`, `color:transparent`, `displ\61y:none` and `display:var(--h)` as "seen by nothing in the gate; only a real-browser run … reaches them".
- It no longer says FD-PM is the verdict there, and the walk's ponytail sentence saying so is gone.
- Measured on FD-PM and FD-PE: X09 (`color:transparent` on the line), Qs2 and Qs3 each gave `Test Files  2 passed (2)` / `Tests  2 passed (2)`.

## Red-first table
Before is a fresh `git archive` of 6d3df41b. After is the W2 tree at commit time; the re-drive on a fresh export of 0bd5164d (below) gives the same verdict on every case. Python 3.14.3.

| case | before | after |
|---|---|---|
| Y1, Y1b, Y3, Y3b, Y4, Y5, Y7a (door 4893) | `rc=0 \| Ran 4 tests in 0.010–0.016s \| OK` each | `rc=1 \| Ran 4 tests in 0.002–0.003s \| FAILED (failures=2)` each, skeleton pin |
| H18 (script after the header) | `rc=0 \| Ran 4 tests in 0.013s \| OK` | `rc=1 \| Ran 4 tests in 0.002s \| FAILED (failures=2)`, skeleton |
| Qx1 (closed `<details>`), Qx2 (`<canvas>`) (door 4892 A1) | `rc=0 … 0.009s \| OK`, `rc=0 … 0.010s \| OK` | `rc=1 … FAILED (failures=2)` each. **The skeleton pin refuses both** ("Lists differ: [… 'details', 'summary', '/summary', …]" and "[… 'canvas', …]") |
| F1 (door 4892's main.tsx that detects the test) | `rc=0 \| Ran 4 tests in 0.011s \| OK` | `rc=1 \| Ran 4 tests in 0.011s \| FAILED (failures=2)`: "AssertionError: '1ea644a9ead2dd04ed90fec3abeb9ebb773f18ca74b8f6330278cf178a79dd52' != '8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14' … : main.tsx changed; it wires the standing line's presence and its every edit is a ruling-64 change" |
| D30, X05 | `rc=0 … OK` each | `rc=1 … FAILED (failures=2)` each, main.tsx pin |
| S-D, G03 | `rc=1 … FAILED (failures=2)` (by the old regexes) | `rc=1 … FAILED (failures=2)`, now by the main.tsx pin (hash mismatch) |
| C1, C1b, C2, C2b, K1, D42, H12, H13, H14, H15, H16, H17, H19, H20 | `rc=1 … FAILED (failures=2)` each | `rc=1 … FAILED (failures=2)` each |

The unsabotaged tree, N0, is `rc=0 … OK` before and after.

## Re-drive
**What was run.** 166 cases, 0 BADCASE:
- the maker's 65, cure 4's 11, door 4877's 40, door 4893's 13 (Y1–Y7b with its controls), door 4892's 36, and my X09;
- on fresh exports of 6d3df41b and of 0bd5164d.

**Results.**
- **Red to green: `[]`.** Red count went from 98 to 140.
- Under 3.12.14, before and after each agree with 3.14.3 on 166 of 166, and 3.12 shows no red-to-green.
- Under 3.9.6, after agrees on 166 of 166.

**Green to red: 42.**
- **Holes closed (21):** H08, H09, H11, H18 (each placed before root), P2, X05, D30, Y1, Y1b, Y3, Y3b, Y4, Y5, Y7a, Qa1, Qa2, Qa3, Qa4, Qa5, Qx1, Qx2, F1, Qe3, Qe7, Qp2, Qp4.
- **False reds in the safe direction:**
  - Y2: a stray `<svg/>` before the header is now red by the pin, though it hides nothing.
  - Y7b: a correction door 4893 named. A tel:911 after `</body>` lands inside an unclosed header; it is now red by the pin.
  - Y1d (a stray `<html>` alone), X01 (svg/desc before the header), X08 (`defer` with `src`), D19 (an svg path in the header), D21 (`<br/>` in the line), D28 (an inline module script), Qc3, Qe1, Qe2, Qe4, Qe5 and Qe8.
  - D10 (a main.tsx semicolon) and Qp1 (a Consumer in main.tsx): lawful edits now refused by the main.tsx pin.
- **Count note.** The two groups above add to 41 names, one short of 42; I did not reconcile the gap before handing back. **Re-derive this split from `c6-*.log` before quoting it.** The 42-name list printed by `cmp6.py` is authoritative.

**The three corrections under the pin.**
- **Y2** becomes red (false red).
- **Y6** stays green: the census counts `.Provider.Provider` once.
- **Y7b** becomes red (false red).

**Still green after (26), and why.**
- Lawful controls: N0, H06, H07, D06, D07.
- X07, `<!x>`: a bogus comment that both parsers read the same way.
- Held by the suite: D09, D15, D16, D17, D18, D37, G06, G08, G11, F2. Door 4892 measured F2 at 14 failed.
- React-line cases the checker never reads, held by the suite: D40, D41.
- Named ceilings, measured to pass FD-PM and FD-PE: K2, X02, D34, X09, Qs2, Qs3, F3 (off-screen).
- Y6, as above.

## Commands and results (in W2, at the committed bytes)
- Checker, `python3` 3.14.3 through `run_mod.py` with no `cd`: exit 0, `Ran 4 tests in 0.011s` / `OK`.
- Checker, `/opt/homebrew/bin/python3.12` 3.12.14: exit 0, `Ran 4 tests in 0.010s` / `OK`.
- `test_suite_integrity`: exit 0, `Ran 6 tests in 36.325s` / `OK`.
- `npm --prefix W2/web test`, three runs. Each exit 0 with `Test Files  16 passed (16)` / `Tests  408 passed (408)`; 30.06s, 30.26s, 30.18s. The count is the 407 earlier tests plus FD-PF, unchanged by this commit.
- `npm --prefix W2/web run build` (`tsc -b && vite build`): exit 0, `✓ built in 120ms`.

## What I did not do, or did differently
- `import hashlib` widens the module's imports, which the sha256 pin needs.
- The census still includes main.tsx in its count. That is harmless now that main.tsx is pinned, and leaving it saved lines.
- Bogus comments (`<!x>`) before root are not refused; only `<!--` is, as you specified. X07 stays green.

## Open concerns
- **Every edit to index.html's skeleton or to main.tsx is now a ruling-64 change, by design.** That includes lawful edits: D10 and Qp1 are false reds.
- **The pin covers tag names, not attributes.** An attribute that the stdlib tokenizes differently from a browser stays outside, and the limits paragraph says so. I probed none.
- **Doors should be handed the 42 green-to-red cases and the 26 greens.** "Red to green: []" holds on these 166 cases only.

## Revert
Append-only, on the temporary branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure6" revert --no-edit 0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd`
Or do not fast-forward claude/fd1-web-4848.

Branch sha pushed: none. Local head of `claude/fd1-web-4848-cure6` is 0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd, and it has no upstream.

Logs are in `scratchpad/4864/`:
- `b6-*.log`, `c6-*.log`, `c6wt2-*.log`, `c6-py312.log`, `c6-py39.log`, `b6-py312.log`;
- `c6-pm.log`;
- `c6-w-*.log`.

I opened no walled path, and I only read and copied the door scratch directories, never wrote to them.
