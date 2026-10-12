# DOOR-FD1-e: third-vantage bypass door, ruling 64(b), over checker change 5e11b6a6 (worker 4858)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** The brief asked me to try `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-e-bypass.md`. I did not attempt it, for three reasons: my harness instructions forbid a sub-agent writing report `.md` files; I have no Write tool; and writing the file through the shell would route around that instruction. This text is the whole report, for the hand to save word for word.

**Subject.** Commit `5e11b6a654c1d45b96aa64de56d61bc178cb2c59` on `claude/fd1-web-4848`.
- It touches one path, `packages/spine/tests/test_member_surface_floor.py`, +169/−11. Evidence: `git diff --name-only 5e11b6a65~1 5e11b6a65`.
- The module has not changed since then:
  - `git diff --quiet 5e11b6a65 30fc3379e -- <module>` gave exit 0.
  - The same check of the worktree against HEAD (`30fc3379e…`) gave exit 0.
- sha256 `150cf6038325f442…` matches in W and in my scratch export. Main's module is `6b5fbd62dc8c13b4…`.

**Charge.** Ruling 64(b), `exchange/RULINGS_2026-09-24.md`:106 at `a2eed0dfb`: "enumerate every check before and after; does any weaken or gain a bypass?"

**What I read.**
- The maker's account at `…/fd1/M-FD1-report.md`:258–317. That is the cure-2 hand-back; the checker change is its "Cure 1".
- The door that required the change, `…/fd1/DOOR-FD1-b-bypass.md`:136–142 (A1 and its caution: "Simply accepting `<SafetyFrame` in place of `<SafetyLine` would be a weakening").
- In W: `web/index.html`, `web/src/SafetyLine.tsx`, `main.tsx`, `router.tsx`, `FrontDoor.production-mount.test.tsx` and `FrontDoor.fixture.tsx`.

**What I ran.**
- (i) The module once in W: `PYTHONDONTWRITEBYTECODE=1 python3 <W>/packages/spine/tests/test_member_surface_floor.py -v` gave "Ran 4 tests in 0.009s" / "OK", exit=0.
- (ii) 48 cases, each in a fresh scratch copy taken by `git archive` of the module, `web/index.html` and `web/src`. They ran under Python 3.14.3 (`python3`), 3.12.14 (`/opt/homebrew/bin/python3.12`) and 3.9.6 (`/usr/bin/python3`). Every text replacement had to match exactly once, or the case was reported as BADCASE; there were 0 BADCASE.
- (iii) A copy of parse5 8.0.1 (the WHATWG parser jsdom uses), placed in scratch, printed the spec tree of each HTML case.
- Scratch folder: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4858/`. It holds `drive.py`, `cases.py`, `runall.py`, `p5/view.mjs`, `cases.log`, `py312.log` and `py39.log`.
- Afterwards, `git -C W status --short` was empty, and so was the same with `--ignored` over the touched paths. Clock (`date`): 2026-10-11 03:39 IST.

## 1. BEFORE: every check at main `a2eed0dfb`

Main's module makes 14 assertion statements (`grep -cE 'self\.assert|^\s+assert '` gives 14) across 4 tests. It reads two files only: `web/src/router.tsx` and `web/src/SafetyLine.tsx`. It never reads `index.html`, CSS, `main.tsx` or any other `.tsx`.

**How comments are stripped.** `_strip_comments` (:71–78) works in three regex steps, in this order:
1. `\{\s*/\*.*?\*/\s*\}` (JSX comments);
2. `/\*.*?\*/`;
3. `//[^\n]*`.

It does not know about strings: a `//` inside a string is eaten too.

**What "unguarded at depth 0" means mechanically.** This is `_renders_unconditionally(region, tag)` (:81–127):
- Find the first match of `<[A-Za-z>/]` in the region.
- From there, scan character by character: `{` adds 1 to the depth and `}` subtracts 1.
- Return True at the first `<` that sits at depth 0 and starts `tag`.
- It has no awareness of strings or template literals.

The region is one of two things:
- The root route's `component` value. `_root_component` (:165–174) finds `createRootRoute(`, takes its bracket group, finds `\bcomponent\s*:` and reads to the next top-level comma (`_value`, :143–162).
- Stranded's body. That is the bracket group of the first `{` after the group of `function Stranded`'s parameters (:279–281).

**The 14 statements:**
- T1 `test_the_safety_line_component_exists_and_carries_911`:
  - SafetyLine.tsx exists (:180);
  - "911" is in its comment-stripped text (:188);
  - "555-0199" is in it (:191).
- T2 `test_the_ROOT_ROUTE_itself_renders_the_standing_line`:
  - `createRootRoute` is present (:170);
  - the root has a `component` (:173);
  - `"<SafetyLine"` is in the root component value (:204);
  - `_renders_unconditionally(comp, "<SafetyLine")` (:213).
- T3 `test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line`:
  - `createRoute(` exists (:227);
  - the count of `getParentRoute: () => X` equals the route count (:230);
  - the set of parents is `{"rootRoute"}` (:233).
- T4 `test_the_router_covers_the_UNMATCHED_and_CRASHED_paths`:
  - for each of `notFoundComponent`, `errorComponent`, `defaultNotFoundComponent` and `defaultErrorComponent` (as subTests): the hook is present (:252) and its value names `Stranded` (:255);
  - `"<SafetyLine"` is in Stranded's body (:282);
  - it is unconditional there (:296).

## 2. AFTER: every check at `5e11b6a6`, with its status

The new module makes 29 assertion statements: 14 old statements (10 unchanged, 4 with the token changed) plus 15 new ones in `_assert_the_always_line`. That helper is called first in T2 (:355) and in T4 (:438), so each new check runs twice.
- `_strip_comments` (:89–96), `_renders_unconditionally` (:99–145), `_group`, `_value` and `_root_component` (:226–235) are unchanged: the diff removes no line of them.
- The new `_body` (:183–189) is old :279–281, moved into a function unchanged.
- HTML comments are dropped by `html.parser`, because `_Served` (:196–223) overrides no `handle_comment`.

| id | Before (main) | After (5e11b6a6) | Status |
|---|---|---|---|
| T1a–c | SafetyLine.tsx exists; 911; 555-0199 (:180, :188, :191) | same (:328, :336, :339) | unchanged |
| T2a–b | createRootRoute; root `component` (:170, :173) | same (:231, :234) | unchanged |
| T2c | `<SafetyLine` in root component (:204) | `<SafetyFrame` in root component (:357) | replaced. Weaker taken alone; compensated by N1–N14 (see the judgment) |
| T2d | `<SafetyLine` at depth 0 in root (:213) | `<SafetyFrame` at depth 0 in root (:367) | replaced, as T2c |
| T3a–c | routes exist; every route has a parent; all parents are rootRoute (:227, :230, :233) | same (:381, :384, :387) | unchanged |
| T4a–b | 4 hooks present and naming Stranded (:252, :255) | same (:406, :409) | unchanged |
| T4c | `<SafetyLine` in Stranded's body (:282) | `<SafetyFrame` in Stranded's body (:440) | replaced, as T2c |
| T4d | at depth 0 there (:296) | `<SafetyFrame` at depth 0 (:454) | replaced, as T2c |
| N1 | none | exactly 1 element with id=standing-safety in `web/index.html` (:248) | new |
| N2 | none | its open-element ancestors are exactly `html, body` (:252) | new; open to a parser differential (H12) |
| N3 | none | no `hidden`, `inert`, `aria-hidden=="true"`, or inline `display:none`/`visibility:hidden` (spaces removed, lowercased) on the header, body or html (:260) | new; a list of named spellings (H11, H13–H16, H21) |
| N4 | none | no `<script>` before the header unless it is `type=="module"` or has a `defer` attribute (:266) | new; inline `defer` is admitted (H19) |
| N5 | none | anchors under the header include `tel:911`, `tel:555-0199` and `/emergency-help` (:274) | new; does not check that they are visible (H10) |
| N6 | none | the header's text has 911 and 555-0199 (:277, :278) | new; counts hidden or inert text (H10, H17) |
| N7 | none | `StandingSafetyPresence = createContext(false)` (:281) | new |
| N8 | none | the SafetyFrame body has `const present = useContext(StandingSafetyPresence)` (:286) | new; the regex is not anchored at its end (G02) |
| N9–N10 | none | `{!present && (` is present, and its group is exactly `{!present && (…)}` (:290, :295) | new |
| N11 | none | with that guard removed, `<SafetyLine` sits at depth 0 in the frame (:297) | new; inherits the string-literal hole (G08) |
| N12 | none | the count of JSX `<StandingSafetyPresence.Provider`, per `.tsx` basename, skipping names containing `.test.`, equals `{SafetyLine.tsx:1, main.tsx:1}` (:303–314) | new; JSX-only, keyed by basename, exempts by name (G01, G04, G05, G07, G10) |
| N13–N14 | none | main.tsx's provider value is a bare identifier X, and `const X = document.getElementById('standing-safety') !== null` (:318, :320) | new; prefix-only, and blind to a shadowing parameter (G03, G09) |

## 3. Driven cases (verbatim result lines, Python 3.14.3; 3.12.14 is identical case by case)

The counts come from `grep` of the logs:
- 3.14.3 and 3.12.14: 48 cases, 32 green, 16 red, with identical rc per case (`diff` exit 0).
- 3.9.6: 34 green, 14 red. H02 and H03 flip to green.

**Baselines**
- N0 new checker on the FD1 bytes: `rc=0 | Ran 4 tests in 0.009s | OK`
- B1 old checker on main's bytes: `rc=0 | Ran 4 tests in 0.001s | OK`
- B2 old checker on the FD1 bytes: `rc=1 | Ran 4 tests in 0.004s | FAILED (failures=2)`, with "'<SafetyLine' not found in '() => <SafetyFrame><Outlet /></SafetyFrame>'". This confirms the maker's red-before.

**Positive controls (the new checker must bite)**

All were red. These cover the maker's S-A and S-G and variants of S-B and S-C; I did not re-drive S-D, S-E or S-F as written.
- S01 header id renamed: `FAILED (failures=2)` "0 != 1 : the served page has no standing header"
- S02 root `() => <Outlet />`: `FAILED (failures=1)` "'<SafetyFrame' not found in '() => <Outlet />'"
- S03 Stranded's frame behind `{false && …}`: `FAILED (failures=1)` "`Stranded` renders the standing line only behind a `{...}`"
- S04 frame without `<SafetyLine`: `FAILED (failures=2)` "past its one guard the frame renders the line only behind another `{...}`"
- S05 guard `{!present && false && (`: `FAILED (failures=2)` "the frame's line is not behind `{!present && (`"
- H22 header in `<noscript>`: `FAILED (failures=2)` "['html', 'body', 'noscript'] != ['html', 'body']"
- H23 `hidden` on the header: `FAILED (failures=2)` "<header> hides the standing header"
- H24 header in `<template>`: `FAILED (failures=2)` "['html', 'body', 'template'] != ['html', 'body']"

**HTML-reading attacks (21).** Each line gives the checker's result, then the parse5 (spec) tree, then the verdict.
- H01 header wrapped in `<!-- … -->`: `rc=1 FAILED (failures=2)` "0 != 1". parse5: 0 elements. Correct.
- H02 `<!-- x -- > <header…>…</header> -->`: rc=1 on 3.14.3 and 3.12.14, **rc=0 on 3.9.6**. parse5: 0 elements, so the browser has no header and `main.tsx` passes false, so the frame draws. Harmless either way.
- H03 `<!-- --!> <div id="standing-safety"></div> <!-- -- > <header…>…</header> -->`: rc=1 on 3.14.3 and 3.12.14 ("'tel:911' not found in set()"), **rc=0 on 3.9.6**. parse5: one element, the empty `<div id="standing-safety">` under html>body. In a browser that means present=true and no line at all. See A3.
- H04 header wrapped in `<![CDATA[ … ]]>`: rc=1, "0 != 1". parse5: 0 elements. Consistent.
- H05 decoy `<div id="standing-safety" hidden>` before the header: rc=1, "2 != 1". parse5: 2 elements. Correct.
- H06 uppercase `<BODY>`, `<HEADER ID=…>`, `<A HREF=…>`: `rc=0 OK`. parse5: header under html>body. Correct green (html.parser lowercases names).
- H07 attributes split across lines: `rc=0 OK`. parse5: header under html>body. Correct green.
- H08 `<base href="https://elsewhere.example.edu/">` in head: `rc=0 OK`. Blind: before hydration, the native `/emergency-help` resolves off-origin.
- H09 `<meta http-equiv="refresh" content="0; url=https://elsewhere.example.edu/">`: `rc=0 OK`. Blind: the page leaves at once.
- H10 all three header links `<a hidden …>`: `rc=0 OK`. parse5: hiddenLinks=tel:911,tel:555-0199,/emergency-help. Blind: the numbers are not shown.
- H11 `<style>#standing-safety{display:none}</style>` in head: `rc=0 OK`. Blind: a source scan cannot see the cascade.
- H12 `<div hidden/>` before the header: `rc=0 OK`. parse5: parent=html>body>div[hidden]. **This is a parser differential**: `html.parser` closes a self-closing non-void element, but the spec ignores the `/`.
- H13 `style="display:none" style="color:inherit"`: `rc=0 OK`. parse5 keeps the first: `"style":"display:none"`. **Differential**: `dict(attrs)` keeps the last (:209).
- H14 `popover` on the header: `rc=0 OK`. Hidden by the UA stylesheet rule `[popover]:not(:popover-open)` (spec; jsdom's own stylesheet carries the rule at `default-stylesheet.css`:55).
- H15 `style="display:<TAB>none"`: `rc=0 OK`. `.replace(" ", "")` removes no tab; CSS accepts one.
- H16 `style="display:/**/none"`: `rc=0 OK`. CSS ignores the comment.
- H17 `<template>` around the header's `.safety-line`: `rc=0 OK`. parse5: line inside `<template>`, inert. N5 and N6 still pass, because `_Served` walks the template.
- H18 classic `<script>` after the header setting `display='none'`: `rc=0 OK`. Blind by design: N4 looks only before the header.
- H19 inline `<script defer>document.write('<div hidden>')</script>` before the header: `rc=0 OK`. `defer` is ignored on inline classic scripts (spec), so it runs during parsing; the checker exempts any `defer` (:269). I did not simulate the runtime `document.write`.
- H20 `</body>` before the header: rc=1, "['html'] != ['html', 'body']". parse5 puts the header back in body. A false red, in the safe direction.
- H21 `aria-hidden="TRUE"`: `rc=0 OK`. Visually unaffected. Whether browsers treat "TRUE" as true is not established.

**Guard-wiring attacks (11, all `rc=0 | Ran 4 tests | OK`).**

Each of these leaves the frame drawing no line, by the code's own semantics. None removes the served header, which N1–N6 still require.
- G01: router root `<StandingSafetyPresence value={true}><SafetyFrame>…`. React 19.2.8 (`web/node_modules/react/package.json`) renders a Context as its own provider; N12's regex looks only for `.Provider`.
- G02: `const present = useContext(StandingSafetyPresence) || true`. N8 is a prefix match.
- G03: main.tsx `… !== null || true`. N14 is a prefix match.
- G04: a new `Claim.tsx` with `const Claim = StandingSafetyPresence.Provider; <Claim value={true}>`, used around the root frame.
- G05: the same provider in a production file named `Presence.test.helper.tsx`. N12 skips any name containing `.test.` (:305), and vitest's `include: ['src/**/*.test.tsx']` (`vitest.config.ts`:23) does not collect that file either.
- G06: router imports `SafetyFrame` from a passthrough `NoFrame.tsx`. Nothing checks where the import comes from. This was already true before; see O03.
- G07: `web/src/console/SafetyLine.tsx` holds a `value={true}` provider. N12 keys by basename, `claims[f.name] = n` (:310) overwrites instead of adding, and the result still equals `{SafetyLine.tsx:1, main.tsx:1}`.
- G08: `const _tag = '<SafetyLine'` in the frame, with the real `<SafetyLine` deleted. N11's depth scan starts at the string. Same as O04 (inherited helper).
- G09: main.tsx `function mount(standingSafetyPresent = true) {…}`; the default parameter shadows the checked `const`.
- G10: `createElement(StandingSafetyPresence.Provider, {value:true}, children)` in `claim.ts`. N12 reads only `.tsx` files and only JSX.
- G11: root `component: () => { const _ = '<SafetyFrame'; return <Outlet /> }`. The same string-literal hole in T2d, inherited. The header still carries the line.

**Old-design analogs under the OLD checker (main's bytes)**
- O01: `hidden` on SafetyLine's div: `rc=0 OK`.
- O02: `<header hidden>` around the root's `<SafetyLine />`: `rc=0 OK`.
- O03: router imports `SafetyLine` from a `NoLine.tsx` that returns null: `rc=0 OK`.
- O04: root `() => { const _ = '<SafetyLine'; return <Outlet /> }`: `rc=0 OK`.
- O05 (control): `{false && <SafetyLine />}` in the root: `rc=1 FAILED (failures=1)`.

**What the e2e witness covers (read, not run).** FD-PM (`web/src/FrontDoor.production-mount.test.tsx`) loads the real `index.html` through `?raw` into jsdom's DOMParser (`FrontDoor.fixture.tsx`:8, :107–116). CI runs it in the `web-tests` job (`ai-code-gates.yml`:120, `npx vitest run` at :134), and `scripts/land.sh`:535 runs it too.
- By reading, it should refuse:
  - H12: `parentElement` must be `document.body`, :27;
  - H13: parse5 keeps the first `style`, and :18 tests computed `display === 'none'`;
  - H17: `lineContract` needs `.safety-line` in the tree, fixture :101;
  - H03: `initial` would be the empty div, so `lineContract` fails.
- By reading, it probably refuses H11: the head `<style>` is copied in at fixture :111 and the cascade feeds `getComputedStyle`.
- Whether it refuses H14, H15 or H16 depends on jsdom's selector and CSS parsing; not established.
- It cannot see H08, H09, H18 or H19: DOMParser and innerHTML run no script and no refresh. H10 is probably not caught: `lineContract` reads `textContent` and hrefs, not visibility. H21 uses the same `=== 'true'` test as N3.

## 4. Discovery and the gate
- The filename is unchanged and matches `GLOB = "test*.py"` (`evals/statespec_shards.py`:140).
- The branch's whole diff against main (`git diff --name-only a2eed0dfb 30fc3379e`) touches no other path under `packages/spine/tests/`, so `tests/__init__.py` is unchanged and there is still no subpackage.
- There are 4 `def test_` methods, with names identical to main's (listed from both files). `_assert_the_always_line` starts with an underscore and is not collected. All three interpreters gave "Ran 4 tests".
- `grep -nE 'skip|try:|except|\bif\b|expectedFailure|SkipTest'` finds no skip, no try and no except. The two `if`s inside the test class (:305, :309) narrow the provider census before its `assertEqual`; they wrap no assertion. The other `if`s are in helpers (:134–:217) and comprehensions.
- Imports are `pathlib`, `re`, `unittest` and `html.parser` only. The module reads files and needs no database.

## 5. Sealed set and append-only files
- `SEALED` (`tools/session.py`:108–121, 12 paths) contains none of the commit's one path or the branch's 15 paths. `web/.gitignore` is not the sealed root `.gitignore`.
- None of `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `session/HANDOFF_LOG.md`, `fix_plan.md`, the dockets or the rulings is touched.

## Judgment on the charge
- **No old check is removed or weakened without compensation.** 10 of the 14 old statements are unchanged. The 4 replaced statements (T2c, T2d, T4c, T4d) now name `<SafetyFrame`, which taken alone would be the weakening DOOR-FD1-b warned of. The revision does what that caution asked: it makes the served header the "always" line (N1–N6), and it ties the frame's only guard to whether that header is present (N7–N14).
- **What the old checks protected is protected at least as well.** In production, every matched route and every root crash shows the header, which sits outside `#root` (N2; FD-PM :27–28).
- **Every hole in the new checks either existed before or touches only the fallback:**
  - The hiding holes (H10–H19) have old-design analogs that the old checker also passed (O01, O02). The old checker had no visibility check at all, and never read `index.html` or CSS. The new one at least refuses a plain `hidden`, `inert` or inline `display:none` (H23).
  - The wiring holes (G01–G11) silence only the fallback frame; the header still carries the line.
- The module gained no skip, no try/except and no conditional around an assertion, and it stays discovered with 4 tests.

## BLOCKING

**None.**

## Advisory

- **A1. N3's hiding check is a list of named spellings, against the module's own doctrine ("You cannot enumerate your way to a proof", :110). Ten driven ways of hiding the header or its numbers pass it (H10–H19).**
  - Two of them exploit differences between `html.parser` and a browser's parser: H12, a self-closing `<div hidden/>`, and H13, a duplicate attribute where the browser keeps the first and `dict(attrs)` keeps the last.
  - Cheap cures, if the orchestrator wants them: handle a non-void `<x/>` as a start tag (override `handle_startendtag`); refuse duplicate attribute names (`len(attrs) != len(dict(attrs))`); add `popover`; strip all CSS whitespace and comments before matching; and state in the module's "WHAT THIS CANNOT DO" that it cannot see the cascade, scripts, `<base>`/refresh, or hidden descendants. FD-PM is the primary verdict on these (section 3).
  - This is not a weakening: the old checker passed the plain equivalents (O01, O02).
- **A2. The claim of leg (3), "nothing else may claim one is" (module header :73–74; commit body "the only providers being the frame's own and main.tsx's"), can be satisfied falsely by a change elsewhere, in ten driven ways (G01–G10).**
  - React 19's `<Context value>` provider (G01).
  - Regexes not anchored at the end (G02, G03).
  - An aliased provider (G04).
  - The `.test.` name exemption (G05).
  - The basename-keyed census that overwrites instead of adding (G07, :310).
  - A shadowing default parameter (G09).
  - `createElement` in a `.ts` file (G10).
  - Inherited from before: the import is never checked (G06/O03), and a string literal satisfies the depth scan (G08, G11/O04).
  - None of these removes the served header, so production keeps its line. Each only silences the fallback.
  - Suggested tightenings: anchor N8 and N14 at end of statement; count `<StandingSafetyPresence\b` (bare or `.Provider`) and any mention of `StandingSafetyPresence` outside SafetyLine.tsx and main.tsx, across `.ts`, `.tsx`, `.js` and `.jsx`, keyed by full path; drop the `.test.` exemption, or tie it to vitest's `include`.
- **A3. N1 and N2 depend on the interpreter.** H03 is red under 3.14.3 and 3.12.14 but **green under 3.9.6** (`/usr/bin/python3`). For H03, parse5 shows the browser holds only the empty decoy `div#standing-safety`: present=true, and no line anywhere.
  - CI asks for "3.12", and `land.sh` runs the `python3` on PATH (3.14.3 here). Both refuse H03 today; I did not observe the CI runner's exact patch.
  - FD-PM would refuse H03 by reading.
  - A comment-free precondition (refuse any `<!--` before the header) would make N1 independent of the interpreter.
- **A4. N4 checks only "before"**, by design. It also exempts an inline `<script defer>`, which the spec runs during parsing (H19). Classic scripts after the header (H18) and inline module scripts are never examined, and FD-PM cannot see any script in `index.html`.
- **A5. Stale text carried over unchanged.** The module's lines :122–123 ("its being ungated (Q-15)") and :452 ("`npm test` is wired into no gate (Q-15)") are false today: the `web-tests` job runs `npx vitest run` (`ai-code-gates.yml`:134) and `land.sh`:535 runs `npm --prefix web test`. Both lines predate this commit; a later edit could correct them with a pointer back.
- **A6. Wording.** The commit body's "So the line is either the served header, which no React render can remove, or the frame's own line" is true of the bytes at `30fc3379` by reading. As a property this checker enforces, it holds only within A1 and A2.

## Could not verify

- Whether the G cases compile. Not compiled. As written, G08, G09, G11 (and O04) leave a local unused, which `tsc -b` (`web/package.json`:8, with `noUnusedLocals` at `tsconfig.json`:9) would likely refuse; one more use of the local removes that.
- Whether the web e2e suite (FD-PM, FD-I, a11y) refuses each G or H case. vitest was not run, as the brief limits me to this one Python module. Section 3's coverage notes come from reading.
- How a real browser treats H14 (popover), H15/H16 (CSS whitespace and comments) and H21 (`aria-hidden="TRUE"`). I relied on the specs and the parse5 tree; no browser was run.
- The exact Python 3.12 patch on the CI runner (A3).
- The module's collection inside an actual shard run. I did not run `evals/statespec_shards.py`; discovery is judged from its glob and the filename.
- SR-1's other conditions for this landing (a green oracle, the checker-change register entry, two more doors). They are outside this door's charge.

SAFE
