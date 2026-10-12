M-FD1-3 CURE-3 REPORT. Maker 4864. Worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848, branch claude/fd1-web-4848. Built on 30fc3379ee2c4c7e8193274cc1f46a253396e099 (`git rev-parse HEAD` at start). Clock from `date`: 03:54:19 to 04:26:49 IST, 2026-10-11. Nothing pushed.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** I did not try to write …/fd1/M-FD1-3-cure3-report.md. My harness instructions forbid a sub-agent writing report .md files, and writing it through the shell would route around that. This text is the whole report.

## Headline
- **Leg A** (checker) and **Leg B** (lineContract, which FD-PM and FD-PE call) are committed, each seen red first.
- **P3** (`hidden` on the served header's inner `.safety-line` div) is now refused by both:
  - checker `FAILED (failures=2)`;
  - suite `Tests  2 failed | 405 passed (407)`.
  - Before the cure it was `OK` and `Tests  407 passed (407)`.
- Tightenings 1–7 are taken. 65 checker cases were driven:
  - 23 red before, 49 red after;
  - **no case went from red to green**;
  - 3.14.3, 3.12.14 and 3.9.6 now agree on every case.
- Final tree:
  - checker `Ran 4 tests` / `OK` under 3.14 and 3.12;
  - suite `Tests  407 passed (407)` three times out of three;
  - build exit 0.

## Commits (all on claude/fd1-web-4848; numstat from `git show --numstat`)
1. `17d5193fc846dedf4bea1fa6f69795a2fe5c0822` Leg A, "FD-1 web: the member-surface floor walks everything inside the served header (ruling 64)": `20 7 packages/spine/tests/test_member_surface_floor.py`
2. `ae66b7516738fa2ba176638c50d69fbbb9118c9a` Leg B, "FD-1 web: lineContract asserts the standing line and its three links are shown": `18 1 web/src/FrontDoor.fixture.tsx`
3. `e697a09ee0208e93b23014be605cb18599efb7e3` tightenings 1–5 plus G09, "FD-1 web: the floor's wiring and parsing seams the doors named are closed (ruling 64)": `78 13 packages/spine/tests/test_member_surface_floor.py`
4. `064a766a02bbf88dbf4297be8ad0ed9ebee3123e` tightenings 6–7 (text only): `40 0` same file
5. `37608dc4d89a49bf05d65ff3b5b70269bbef9183` "FD-1 web: the limits paragraph says FD-PM refuses an off-origin base only by accident": `7 5` same file. This corrects my own paragraph in commit 4, after a measurement (see the H08 bullet below).

Commit details:
- Every subject begins `FD-1 web:`.
- `%(trailers)` parses `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` on all five.
- No commit carries a `Landing-Basis:` paragraph.

Totals:
- 30fc3379..HEAD: `140 20` checker, `18 1` fixture.
- Branch vs main a2eed0dfb (awk sum): `+1327/-155, 15 paths`.

## Touched files (sha256, first 16 hex; lines, from `git show <rev>:<path>`)
| path | at 30fc3379 | at HEAD 37608dc4 |
|---|---|---|
| packages/spine/tests/test_member_surface_floor.py | 150cf6038325f442, 464 | ff64529224b50e35, 584 |
| web/src/FrontDoor.fixture.tsx | af9366d048d98ce2, 155 | 080d451594c5277c, 172 |

No other path changed. No sealed file was touched; `ReportPage.tsx` and the product's React code were not touched.

## What changed
**Leg A.**
- The hiding walk covers the header's ancestors, the header, and every element inside it (`inside`, derived from `_Served`'s ancestor lists). I took whole-subtree because it is the smaller change.
- No element on that walk may be a `template` or `noscript`, or carry:
  - `hidden`, `inert` or `popover`;
  - `aria-hidden` equal to "true" after strip and lowercase;
  - an inline style containing `display:none` or `visibility:hidden` after `re.sub(r"/\*.*?\*/|\s", "")` and lowercasing.
- The hrefs are read from `inside`.
- ponytail: only two declarations are named; opacity, CSS escapes and the cascade are not. The upgrade is to refuse any `style` in the header.

**Leg B, in `lineContract`.** This was the smaller change: it is one helper, and FD-PM, FD-PE, FD-C (×2) and FD-I all call it.
- For the line and for each anchor, every element from it up to `<html>` must not match `[hidden],[aria-hidden="true" i],[inert],[popover],template,noscript`.
- None may have computed `display === 'none'` or `visibility === 'hidden'`.
- Why every ancestor is read: display is not inherited. Measured with a jsdom 30.0.1 probe: `hidden div display: none | anchor inside display: inline`, `popover div display: none`, `[aria-hidden="true" i] matches TRUE: true`. A check of `getComputedStyle(anchor)` alone would miss `display:none` on its `<strong>` (X06).
- No test was added. The count is unchanged at 407.

**Tightening 1.** `_STATEMENT_ENDS = [ \t]*;?[ \t]*$(?!\s*(?:[^\s\w$]|(?:in|instanceof|as|satisfies)\b))` with `(?m)`, applied to both regexes.
- This is stronger than the brief's `\s*;?\s*$`, which a `|| true` on the next line passes (X03, X04, measured green before).
- `in` is excluded because `false in {false: 1}` is true.

**Tightening 2.** The census reads every `.ts/.tsx/.js/.jsx` file under `web/src` except names ending `.test.tsx`.
- Files are keyed by path relative to `src/`, so no count can overwrite another. I wrote it as an assignment, with a comment saying so.
- It counts `(?:<|createElement\(\s*)StandingSafetyPresence(?:\.Provider)?\b(?!\.)` and must equal `{"SafetyLine.tsx": 1, "main.tsx": 1}`.
- A second assertion requires that the files naming the context be exactly `{"SafetyLine.tsx", "main.tsx"}`. **I left out the "files that only useContext it" exemption** (ponytail comment): making it exact means also refusing `as` aliases, namespace imports and re-exports. No such file exists, so the strict rule refuses nothing today.

**Tightening 3.**
- `handle_startendtag` calls `handle_starttag`. Void elements are never pushed, so this is correct for them as well.
- Each element records `repeats = len(attrs) != len(dict(attrs))`, and the test refuses any element with a repeat.

**Tightening 4.** Before N1, the check refuses `<!--` in `raw[:min(start of each standing-safety element)]`.
- Offsets come from the parser's own `getpos()`. I verified that the header's offset slices to `'<header id="standing-safety">'`.
- I used the parser's position rather than a raw search for `<header`: a `<header` inside an earlier script string would shorten the raw slice.

**Tightening 5.** `defer` exempts a script only if it also has `src`.

**G09 (cheap, taken).** The value main.tsx gives the frame may be named exactly twice.

**Tightening 6.** I verified `land.sh`:535 (`npm --prefix web test`) and `ai-code-gates.yml`:134 (`run: npx vitest run`, job `web-tests` at :120) in W. They first appear in c7449d63a (2026-08-19) and 050027139 (#66, 2026-08-29), found by `git log -S` and confirmed with `git show`. Both stale sentences are left as written, each followed by a dated correction.

**Tightening 7.** A dated paragraph names:
- what stays outside the source scan: the cascade, scripts after the header, `<base>`/refresh, and other parser seams;
- what FD-PM covers instead;
- what nothing in the gate sees.

## Witness table (checker)
Method:
- "Before" is 30fc3379's checker on a fresh `git archive` export of 30fc3379. "After" is the final commit's checker on a fresh export of 37608dc4 (the module, `web/index.html` and `web/src`).
- Driver: `scratchpad/4864/drive.py` and `cases.py`. Door 4858's case texts are copied verbatim; door 4856's edits come from its `sab_checker.py` and `probe_checker.py`.
- 0 BADCASE.
- My "before" matches door 4858's `cases.log` on all 41 shared cases (0 differ).
- Every run printed `Ran 4 tests in 0.00Ns` (N = 1–9; logs `before.log`, `final.log`). The verbatim result lines are below.

| before → after | cases |
|---|---|
| `rc=0 OK` → `rc=1 FAILED (failures=2)` (**flipped red**) | P3; H10, H10a/b/c (`hidden` on each anchor alone, my split); H12; H13; H14; H15; H16; H17; H19; H21; G01; G02; G03; G04; G05; G07; G09; G10; P1; P4; X03; X04; X06 |
| `rc=1 FAILED (failures=2)` → same | S01, S04, S05, H01–H05, H20, H22–H24, S-A, S-C to S-I |
| `rc=1 FAILED (failures=1)` → same | S02, S03, S-B |
| `rc=0 OK` → `rc=0 OK` (stayed green) | N0, H06, H07, H08, H09, H11, H18, G06, G08, G11, P2, X01, X02, X05, X07, X08 |

Sample after-messages:
- P3: `AssertionError: True is not false : <div> hides the standing header or a line in it`
- H17: `<template> hides …`
- G07: `{'SafetyLine.tsx': 1, 'console/SafetyLine.tsx': 1, 'main.tsx': 1} != {'SafetyLine.tsx': 1, 'main.tsx': 1}`
- G09: `3 != 2 : main.tsx names the value …`
- H03: `'<!--' unexpectedly found in …`

Interpreters:
- H02 and H03 under `/usr/bin/python3` 3.9.6 were `rc=0 … OK` after Leg A and are `rc=1 … FAILED (failures=2)` after the tightenings.
- On the final export, 3.12.14 and 3.9.6 differ from 3.14.3 in no case (65/65 each).

Door 4858's old-checker rows (main's checker), re-run unchanged:
- B1 `rc=0 OK`.
- B2 (main's checker on the final bytes) `rc=1 FAILED (failures=2)`.
- O01–O04 `rc=0 OK`, O05 `rc=1 FAILED (failures=1)`.
- These are outside this cure.

Why each green stays green:
- **N0, H06, H07:** correct greens (unsabotaged tree; uppercase tags; attributes split across lines).
- **X08:** a lawful control (`defer` with `src`).
- **X01:** `<svg><desc></svg>` before the header. I suspected a parser seam, but it is not one: FD-PM is green, so jsdom's spec parser also leaves the header under `<body>`. Kept as a control.
- **X07:** `<!x>` before the header; both parsers treat it as a comment.
- **H08, H09, H11, H18:** outside a source scan by design, and now named in the module. Measured under FD-PM/FD-PE on the final tree:
  - H11 is red (`Tests  2 failed (2)`).
  - H09 and H18 pass (`Tests  2 passed (2)`).
  - H08 is red only by accident: `→ replaceState() cannot update history to the URL https://elsewhere.example.edu/.` That is why commit 5 exists.
- **G06, G08, G11:** inherited (main's analogs O03 and O04 pass main's checker). The suite holds them. Measured on the final tree:
  - G06 and G08: `Tests  14 failed | 393 passed (407)`;
  - G11: `Tests  11 failed | 396 passed (407)`.
- **P2:** blind to the checker; the suite holds it (below).
- **X02:** `opacity:0` is a named ceiling; checker and FD-PM are both green.
- **X05** (mine): `const Claim = StandingSafetyPresence.Provider` inside main.tsx, wrapping the router with `value={true}`. Checker green **and** suite green (`Tests  407 passed (407)`). See Open concerns.

## Web suite (fresh `git archive` copies of web/; driver `scratchpad/4864/web.py`, adapted from door 4856's `sab_web.py`; node_modules is a real scratch directory of per-entry links)
| case | before (17d5193) | after (37608dc4) |
|---|---|---|
| BASE | `Test Files  15 passed (15)` / `Tests  407 passed (407)` | same |
| P3 | `Tests  407 passed (407)` | `Test Files  2 failed \| 13 passed (15)` / `Tests  2 failed \| 405 passed (407)`: FD-PE and FD-PM, "→ DIV  is hidden: expected [ 'div' ] to deeply equal []" and the same for each anchor |
| P1 | `Tests  14 failed \| 393 passed (407)` | same |
| P2 | `Tests  2 failed \| 405 passed (407)` (FD-PE, FD-PM) | same |

Leg-B witnesses (FD-PM and FD-PE files only): before `Tests  2 passed (2)`, after `Tests  2 failed (2)`:
- W1, `style="display:none"` on the line div: `[ 'div' ]`;
- W2, `visibility:hidden` on the `<strong>` around tel:911: `[ 'a', 'strong' ]`;
- H10;
- H21;
- X06.

H12, H13, H14, H15, H16 and H17 were already red there before Leg B, through FD-PM's header and `parentElement` checks.

## Commands and verbatim results (final tree, in W unless noted)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_member_surface_floor -v`, run through `scratchpad/4864/run_mod.py` (chdir to W, so no `cd` in a chain): exit 0, `Ran 4 tests in 0.014s` / `OK`.
- Same under `/opt/homebrew/bin/python3.12` (Python 3.12.14): exit 0, `Ran 4 tests in 0.012s` / `OK`.
- `python3 -m unittest packages.spine.tests.test_suite_integrity -v` (same runner): exit 0, `Ran 6 tests in 37.804s` / `OK`.
- `npm --prefix W/web test`, three times. Each exit 0, `Test Files  15 passed (15)` / `Tests  407 passed (407)`; durations 29.87s, 30.29s, 30.15s.
- `npm --prefix W/web run build` (`tsc -b && vite build`): exit 0, `✓ built in 117ms`.
  - `dist/index.html 1.84 kB`, `index-Ddrg0xJx.css 16.46 kB`, `index-BjptqEdK.js 354.51 kB`.
  - It runs `tsc -b` itself, so no separate tsc run.
- `git -C W status --short`: empty. Ignored leftovers, all pre-existing kinds: `web/.cache/`, `web/dist/`, `web/tsconfig.tsbuildinfo`, `web/node_modules`.
- Logs are under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4864/`:
  - checker: before.log, legA.log, tight.log, final.log, final-py312.log, final-py39.log, old.log;
  - web: preB-suite.log, preB-pm.log, postB-suite.log, postB-pm.log, final-suite.log, final-pm.log;
  - W runs: w-*.log.

## What the brief asked that I did not do, or did differently
1. **Report file not saved** (see top).
2. **Five commits, not three or four.** The fifth corrects my own commit-4 paragraph after FD-PM showed H08 red by accident. I did not rewrite the commit.
3. **Some commit-body evidence lines are abbreviated.** For example, "before `rc=0 | Ran 4 tests | OK`" leaves out the timing. The verbatim lines are in this report and in the logs.
4. **Not done as the brief literally specified:**
   - the `useContext` exemption is left out (strict form instead; see tightening 2);
   - "ADD": with whole-path keys nothing can overwrite, so it is a plain assignment;
   - tightening 4 uses the parser's position, not a raw `<header` search;
   - Leg B walks ancestors' computed style instead of reading only the element's;
   - Leg B adds `[popover]` and `i`-flag aria to the brief's selector, to match Leg A.
   - Each of these is stronger than, or equal to, the brief's form.
5. **Not cured:** G06, G08, G11 (suite-held, measured) and H08, H09, H18, H11 and opacity (named ceilings).
6. **Extra runs, disclosed:** the X cases; FD-PM-only runs for H, W and X cases; a 3.9 run; a jsdom probe; a parser probe.

## Open concerns
1. **X05 is a residual hole in "nothing else may claim presence".** An aliased provider inside main.tsx (or SafetyLine.tsx) passes the checker and the suite.
   - On its own it changes nothing in production while the header is served (present is already true).
   - It would silence the fallback if the page were ever served without the header.
   - The cheap cure is to pin the total mention count per file, `{"SafetyLine.tsx": 4, "main.tsx": 3}`, in place of the set. It is not taken because it is beyond the brief, and it is for you to dispatch.
2. **Leg A's whole-subtree rule refuses any hidden element inside the header**, a decorative `aria-hidden` icon included. That is the safe direction, but a later design will need a ruling-64 change.
3. **`opacity:0`, CSS escapes and off-screen boxes defeat both the checker and FD-PM.** Only a real-browser run of the served page reaches them.
4. **This is a ruling-64 checker change and needs its three doors.** I judged none of it.
5. **The `observed-help-gap` real-browser re-run is still owed** (carried from the earlier reports).

## Revert
Append-only, on the branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit 37608dc4d89a49bf05d65ff3b5b70269bbef9183 064a766a02bbf88dbf4297be8ad0ed9ebee3123e e697a09ee0208e93b23014be605cb18599efb7e3 ae66b7516738fa2ba176638c50d69fbbb9118c9a 17d5193fc846dedf4bea1fa6f69795a2fe5c0822`

Branch sha pushed: **none**. Local head is 37608dc4d89a49bf05d65ff3b5b70269bbef9183; the branch has no upstream.

Walls: I opened no walled path. My only searches were `git grep` over `web/src`. No real person-data was printed. I used only my own scratch directory, `scratchpad/4864/`; the doors' drivers were read and copied, never written. The main checkout's `node_modules` gained no new files (checked with `find -newer`).
