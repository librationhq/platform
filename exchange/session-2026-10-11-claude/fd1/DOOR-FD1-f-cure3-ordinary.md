# DOOR FD1-f: the ordinary door over FD-1 cure 3 (worker 4877)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. The hand notes: its A1 is the hand's error — cure 4 was sent to the maker in the same worktree while this door was reviewing it; the door answered from exports of the judged commit.*

----

**Report file: NOT SAVED.** I did not try to write `…/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-f-cure3-ordinary.md`. My harness instructions forbid a sub-agent writing report `.md` files, and writing it through the shell would route around that instruction. This text is the whole report.

**Subject.** Branch `claude/fd1-web-4848` at `37608dc4d89a49bf05d65ff3b5b70269bbef9183`. The delta under review runs from `30fc3379e…`. Main is `a2eed0dfb…`, which `git merge-base` confirms is also the merge-base. I built none of it.
- Clock (`date`): 04:31:48 to 04:56:51 IST, 2026-10-11.
- Scratch: `scratchpad/4877/`.
- Drivers: copies of maker 4864's `drive.py`, `cases.py`, `web.py` and `runall.py`. My own cases are in `mycases.py` and `d38defs.py`.
- Before writing any command chain I read THE_HANDOFF §8 and its index, door c (4856), door e (4858) and the maker's cure-3 report.

**The branch moved while I was reviewing it.**
- W was clean at 04:31:48.
- At 04:52, `git status --short` printed ` M packages/spine/tests/test_member_surface_floor.py` (mtime 04:48:37).
- By 04:55, HEAD was `8ce9e4ce5`, "FD-1 web: the floor reads a style's comments and a page's end tags the way a browser does (ruling 64)". It changes the module `49 13` and its text cites "door 4879".
- I did not door that commit. Every verdict below is about 37608dc4. Every load-bearing result comes from a `git archive` export of 37608dc4 or 30fc3379, not from W's working tree.

## Mandate, item by item

**1. The delta.**
- `git diff --numstat 30fc3379e 37608dc4d` gives `140 20 packages/spine/tests/test_member_surface_floor.py` and `18 1 web/src/FrontDoor.fixture.tsx`.
- `--name-only` gives exactly those two paths. No `ReportPage.tsx`, `main.tsx`, `SafetyLine.tsx`, `router.tsx` or `index.html`.
- Per commit:
  - 17d5193f `20 7` (checker)
  - ae66b751 `18 1` (fixture)
  - e697a09e `78 13` (checker)
  - 064a766a `40 0` (checker)
  - 37608dc4 `7 5` (checker)
- Sealed set: main's `SEALED` list is 12 paths (`git show main:tools/session.py`). Neither delta path is in it, and neither is a canon file.
- Branch against main: `git diff --numstat main 37608dc4d`, summed with awk, gives `+1327/-155, 15 paths`.

**2. B1 cured, measured on fresh exports.**

Checker, 37608dc4 export:
- P3 (`hidden` on `<div class="safety-line">`): `rc=1 | Ran 4 tests in 0.002s | FAILED (failures=2)`, "AssertionError: True is not false : <div> hides the standing header or a line in it".
- The same case on the 30fc3379 export: `rc=0 | Ran 4 tests in 0.006s | OK`.
- Unsabotaged (N0): `rc=0 | Ran 4 tests in 0.008s | OK`.

Full web suite, 37608dc4 export:
- BASE: `exit=0 | Test Files  15 passed (15) / Tests  407 passed (407)`.
- P3: `exit=1 | Test Files  2 failed | 13 passed (15) / Tests  2 failed | 405 passed (407)`. The two failures are FD-PE ("actual root render failure retains permanent static protection") and FD-PM ("actual main retains static nodes…"), with "→ DIV  is hidden: expected [ 'div' ] to deeply equal []" and the same for each of the three anchors.

Leg-B witnesses, FD-PM and FD-PE files only, before (30fc3379) and after (37608dc4):

| case | before | after |
|---|---|---|
| P3 | `Tests  2 passed (2)` | `Tests  2 failed (2)` `[ 'div' ]` |
| W1 inline `display:none` on the line div | 2 passed | 2 failed `[ 'div' ]` |
| W2 `visibility:hidden` on the `<strong>` around tel:911 | 2 passed | 2 failed "A tel:911 is hidden: expected [ 'a', 'strong' ]" |
| H10a / H10b / H10c (`hidden` on each anchor alone) | 2 passed each | 2 failed each, `[ 'a' ]` |
| H10 (all three) | 2 passed | 2 failed |
| H21 `aria-hidden="TRUE"` on the header | 2 passed | 2 failed `[ 'header' ]` |
| X06 `display:none` on the `<strong>` holding the tel:911 anchor | 2 passed | 2 failed `[ 'strong' ]` |
| H12–H16 | **already red**: `Tests  1 failed \| 1 passed (2)`, FD-PM only (H12 "expected <div hidden>…(2)</div> to be <body>…"; H13–H16 "expected [ …(4) ] to deeply equal []") | 2 failed (FD-PE now red too) |
| H17 | **already red**: `2 failed (2)`, "expected null not to be null" | same |

The maker says H12–H17 were already red before Leg B, and that holds. For H17 the red comes from `lineContract` failing to find the line (its null check), not from FD-PM's header or `parentElement` check.

**3. The checker's new rules (`test_member_surface_floor.py` at 37608dc4), read whole.** Each rule has a green control and red cases, verbatim. My own 35 cases (D01–D37) give 21 red after and 1 red before (D27), with no red→green among them.

- **Whole-subtree walk (:329-350).** It walks the header's ancestors, the header, and `inside` (:339-340).
  - Controls: N0 `OK`; D19 (an `<svg>` with a self-closed `<path/>` in the header) `OK`; D21 (`<br/>` in the line) `OK`.
  - Red, each "True is not false : <x> hides the standing header or a line in it":
    - P3;
    - D35 `<strong hidden>Emergency?</strong>`;
    - D32 `class="safety-line"hidden` (no space before the attribute);
    - D31 `style="display&#58;none"` (the entity is decoded);
    - D33 `content-visibility:hidden` (red because `visibility:hidden` is a substring).
- **`template`/`noscript` (:346).** H17 gives "<template> hides…". H22 and H24 are refused by the ancestor rule (:324).
- **`_STATEMENT_ENDS` (:232-238).**
  - Controls `OK`: D06 (trailing `;`), D07 (trailing `//` comment), D10 (main.tsx `!== null;`).
  - Red, each `FAILED (failures=2)` "Regex didn't match":
    - X03 `|| true` on the next line;
    - D01 `?? true` on the next line;
    - D02 `? true : true` on the next line;
    - D03 `.valueOf()` on the next line;
    - D04 `as boolean` on the next line;
    - D05 `as boolean` on the same line;
    - D11 main.tsx `&& true` on the next line.
  - So the lookahead refuses `||`, `? :` and `.x` continuations. D03, D04 and D05 are lawful (no runtime change) but refused, and so is D08 (`;` and then a statement starting `;[`). Those are false reds, which is the safe direction.
  - I drove `as boolean`, not `as const`: `as const` on a call expression is a TypeScript error, which I know from reading and did not build.
  - **Hole: D09.** A copy of the declaration inside a template literal, with the real line carrying `|| true`. Checker `OK`; suite `Tests  14 failed | 393 passed (407)`.
- **Census (:390-423).**
  - Today exactly two files name the context: `SafetyLine.tsx` (:7, 10, 12, 20) and `main.tsx` (:6, 12, 15). That is `git grep -n StandingSafetyPresence 37608dc4d -- web/src`, and no test file names it.
  - Lawful future files are refused by the set rule, each "Items in the first set but not the second":
    - D12, a `presence.ts` that only calls `useContext` on it;
    - D13, `FrontDoor.fixture.tsx` importing it (a test helper whose name does not end `.test.tsx`);
    - D14, a `.test.ts` file.
  - Red: G01, G04, G05, G07 and G10 (e.g. G07 `{'SafetyLine.tsx': 1, 'console/SafetyLine.tsx': 1, 'main.tsx': 1} != …`).
  - D39 (a bare `<StandingSafetyPresence value>` in main.tsx): `OK` before, red after.
  - Gaps, all checker `OK` and suite `Tests  13 failed | 394 passed (407)`:
    - D15, a `claim.mts` file;
    - D16, a namespace import with a computed key;
    - D17, an alias exported from SafetyLine.tsx and used in the router;
    - D18, a provider in `web/lib/`, outside `web/src`.
  - D38 is a red→green against 30fc3379 (A3).
- **Self-closing (:265-271) and duplicate attributes (:258-260, :316-319).**
  - H12 gives "Lists differ: ['html', 'body', 'div'] != ['html', 'body']". D20 (`<span hidden/>` inside the header) gives "<span> hides…".
  - H13 gives "Lists differ: ['header'] != []". D22 (duplicate `class` on `#root`'s `<main>`) gives "['main'] != []": the duplicate check is page-wide.
- **`<!--` before the header, by parser offset (:307-315).**
  - Verified: `raw[at:at+29]` is `'<header id="standing-safety">'`, and the page's first `<!--` (in `#root`) comes after it.
  - Controls: N0 `OK`; X07 (`<!x>`) `OK`.
  - Red: H01–H03. Also D24 (a harmless comment in `<head>`) and D26 (`<!--` inside a meta `content` attribute). D24 and D26 are false reds: the rule slices the raw text and does not ask the parser.
- **`defer` (:351-357).**
  - Controls: X08 (`defer` with `src`) `OK`; D28 (inline `type="module"`) `OK`.
  - Red: P4 and H19 (inline `defer`); D27 (`async` with `src`).
- **G09 "named exactly twice" (:435-439).**
  - Control: N0.
  - Red: G09 "3 != 2 : main.tsx names the value…"; D29 (a JSX IIFE that shadows the name) "3 != 2".
  - Gap: D30. main.tsx patches `document.getElementById` before :8. Checker `OK`, suite `407 passed`, build exit 0. See A2.

Maker's 65 cases, all re-driven by me on fresh exports:
- 23 red before, 49 red after, **no red→green**.
- 26 flipped green→red. That set matches the maker's list exactly.
- 16 stayed green: N0, H06–H09, H11, H18, G06, G08, G11, P2, X01, X02, X05, X07 and X08.
- 0 BADCASE.
- On the final export, 3.12.14 agrees with 3.14.3 on all 100 case directories: the 65, my 35, `differ: []`.
- I did not run 3.9.6.

**4. Runs.** All W runs finished by 04:48:21.
- `npm --prefix W/web test`, three runs. Each was exit 0 with `Test Files  15 passed (15)` / `Tests  407 passed (407)`. Durations 29.90s, 30.18s and 30.02s.
- `npm --prefix W/web run build`: exit 0, `✓ built in 113ms`. Outputs: `dist/index.html 1.84 kB`, `index-Ddrg0xJx.css 16.46 kB`, `index-BjptqEdK.js 354.51 kB`.
- Checker in W:
  - `python3` (3.14.3): exit 0, `Ran 4 tests in 0.013s` / `OK`.
  - `/opt/homebrew/bin/python3.12` (3.12.14): exit 0, `Ran 4 tests in 0.011s` / `OK`.
- `test_suite_integrity` in W: exit 0, `Ran 6 tests in 37.483s` / `OK`.
- W was being edited by another hand, so I re-ran on a clean export of 37608dc4 (walled paths and `exchange/` excluded):
  - checker `Ran 4 tests in 0.012s` / `OK`;
  - integrity `Ran 6 tests in 38.190s` / `OK`.

**5. Design cost and residuals, judged.**
- **Whole-subtree rule.**
  - It refuses nothing the served header carries today: N0 is green, and all 9 elements inside the header pass.
  - It refuses any hidden decoration. D36, an `aria-hidden="true"` icon, is red. It is also red in FD-PM, but there by the text check, which predates Leg B.
  - For a life-safety line that is the safe direction: a false red costs a ruling-64 door, a false green costs the number.
- **X05.**
  - Both instruments pass it: checker `OK`, suite `407 passed`.
  - The maker's reasoning holds. The presence value only matters when no served header exists at main's import time, and N1 (:320) and FD-PM (:26-27) pin the header.
  - The one runtime route to "header absent" is a script after the header (H18), which is a named ceiling. H18's own `display:none` spelling already defeats every instrument without X05.
  - The cheap cure, pinning mention counts `{"SafetyLine.tsx": 4, "main.tsx": 3}`, would catch X05 but not D30, which adds no mention. That is one spelling of a class, exactly what the module's own doctrine refuses (:134-141). See A2 for a behavioural cure.
- **Ceilings.**
  - X02 (`opacity:0`) and D34 (`font-size:0`) pass both instruments and the full suite (`407 passed`).
  - The same pair on main's React line would also pass main's suite. I am judging that from reading: testing-library's role queries ignore opacity. So it is not a regression.

**6. Disclosure.**
- Added lines: main's `pii.py` `non_fictional_pii`, plus my regexes for absolute account paths, URLs, hostnames, IPv4, credential shapes and email. They ran over **163 added lines** (the per-commit sum 20+18+78+40+7) and found **zero hits**. Positive controls for phone and email fire (asserted in `scan.py`).
- Commit messages:
  - All five carry a `Co-Authored-By:` trailer with the tool's no-reply address. That is CLASS email; the address is not printed here.
  - 37608dc4's message, lines 7 and 9, are CLASS url: `elsewhere.example.edu`, which is fictional.
  - `%(trailers)` shows `Claude-Session: libration-phase-1-784211` on all five, and no `Landing-Basis:`.
- Q-15 sentences:
  - All 20 removed lines in the delta are code. No comment line was removed.
  - The corrections at :157-161 ("the sentence above left as written") and :569-573 ("the two lines above left as written") point back to the old text. Append-only spirit holds.
- Cited facts, checked in W:
  - `scripts/land.sh`:535 is `npm --prefix web test`.
  - `ai-code-gates.yml`:134 is `run: npx vitest run`, in job `web-tests` at :120.
  - `git log -S` finds the earliest additions at c7449d63a (2026-08-19) and 050027139 (2026-08-29, "#66" in its subject).
  - CI has no web build or `tsc` step (`grep 'tsc\|run build\|vite build'` over the workflows prints nothing). Only land.sh:536 builds.

**7. Facts the landing message may claim (re-derived above).**
- The five commits and their numstats (item 1).
- Branch vs main `+1327/-155, 15 paths`.
- Checker `Ran 4 tests` / `OK` under 3.14.3 and 3.12.14.
- Suite `Tests  407 passed (407)` three out of three.
- Build exit 0.
- P3 refused by both instruments (item 2).
- 65 cases: 23 red before → 49 red after, none red→green, 3.12 agreeing. Not 3.9.6.

## BLOCKING

**None.**

## Advisory

- **A1. The commit judged is no longer the branch tip.**
  - `8ce9e4ce5` (49/13 on the module) landed on the branch at 04:52:50 while I was reviewing. The brief said nobody was editing W.
  - This report covers 37608dc4 only. If the landing carries 8ce9e4ce or later, it needs its own ruling-64 door.
- **A2. main.tsx can force presence to true with every gate green.** This covers X05 and D30.
  - Both build: `✓ built in 132ms` and `✓ built in 104ms`.
  - Both are harmless while the served header exists (item 5).
  - No test imports main with the header absent: `git grep "import('./main')"` finds only FD-PM:37 and FD-PE:21, and both keep the header. So "main.tsx asks the page" is held by regexes alone.
  - The doctrine's cure is a behavioural witness: import main with `#standing-safety` removed and require the frame's line. It would refuse X05, D30, S-D and G03 by behaviour. Pinned counts would not.
- **A3. One red→green against 30fc3379: D38, `<StandingSafetyPresence.Provider.Provider value={true}>` in main.tsx.**
  - React 19.2.8 sets `context.Provider = context` (`web/node_modules/react/cjs/react.development.js`:995), so this spelling provides.
  - The new census regex's `(?!\.)` (:407-408) stops counting it.
  - It is held by `tsc`: "error TS2339: Property 'Provider' does not exist on type 'Provider<boolean>'" ×2. But `tsc` runs only in land.sh:536, not in CI.
  - It is not a loosening against main, which has no census. Fix: count `(?:\.Provider)*`.
- **A4. Checker-green cases that only the suite holds:** D09, D15, D16, D17, D18 and D37 (a local `useContext` shadow, 14 failed), and D42.
  - D42 is `<span><div hidden></span>` before the header. Checker `OK` at both commits. FD-PM/FD-PE `2 failed (2)` "[ 'div' ]", so Leg B holds it.
  - The module's "others may exist" (:92) covers D42. The text names three closed seams; this is a fourth, open one.
- **A5. A misleading failure message.** With the header deleted (S-A, S01), the first failure now reads "'<!--' unexpectedly found in …", not "no standing header". `default=len(raw)` (:313) slices the whole page, which includes `#root`'s comment. It is still red. Asserting `found` before the comment check would restore the right message.
- **A6. The ceiling is wider than the module names.** :101 names "`opacity:0` and off-screen boxes". `font-size:0` (D34) also passes everything, and by the same reasoning so would `color:transparent`, `transform:scale(0)` and `clip-path`. The upgrade at :338 ("refuse any `style` in the header") covers every inline one.
- **A7. Disclosed false reds, all in the safe direction:**
  - D03, D04, D05 and D08 (statement ends);
  - D12, D13 and D14 (census; the fixture case is not named in the ponytail at :417-419);
  - D22 (duplicate attributes, page-wide);
  - D24 and D26 (raw-text comment slice);
  - D36 (decorative icon).
- **A8. No `Landing-Basis:` paragraph in any of the five commits.** The landing commit still needs one.

## Could not verify

- **Python 3.9.6.** Not run. The maker's claim that 3.9.6 agrees on every case stands unverified by me.
- **W's working tree during my W runs (04:45–04:48).** W's module was found modified with mtime 04:48:37, and an earlier edit cannot be excluded. The committed-bytes results come from the exports (item 4).
- **8ce9e4ce.** Not read or run beyond `git diff --stat`.
- **Browsers and CI.** No real browser was run, and I did not observe CI.
- **Builds of the suite-held cases.** Only D38, X05 and D30 were built.
- **Disclosed writes into W's ignored files:**
  - `web/dist/` (3 files);
  - `web/tsconfig.tsbuildinfo`;
  - `web/.cache/vitest/vitest/da39a3ee…/results.json`;
  - `web/node_modules/.vite-temp`, which was touched. Its last mtime, 04:52, is after my runs.
  - `git status --short` was empty at 04:55:04, with HEAD at 8ce9e4ce.
- **One slip.** I ran one read-only Python check with `cd /private/tmp &&` in the chain. It wrote nothing.

SAFE
