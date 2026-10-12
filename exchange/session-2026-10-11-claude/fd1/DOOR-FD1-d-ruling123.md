# DOOR-FD1-d — the second door under ruling 123 over the member-surface checker change 5e11b6a6 (worker 4857)

*Disclosure by the hand: the door returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

---

# DOOR-FD1-d: second door under ruling 123 over checker commit 5e11b6a6 (worker 4857)

**Report file: NOT SAVED.** I did not write `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-d-ruling123.md`. My harness tells sub-agents not to write report .md files, and my door walls say I write nothing in any worktree. I did not work around that through the shell. The root should save this text verbatim.

**Subject.** Commit `5e11b6a654c1d45b96aa64de56d61bc178cb2c59` on `claude/fd1-web-4848`, worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`, head `30fc3379ee2c4c7e8193274cc1f46a253396e099`. It changes one file, `packages/spine/tests/test_member_surface_floor.py`.
- `git log a2eed0dfb..HEAD -- <checker>` lists only 5e11b6a65.
- The HEAD file's sha256 equals the commit's blob: `150cf603…1e97`.

**Charge** (ruling 123, `exchange/RULINGS_2026-09-30.md`:17 on main): "does this bind unreviewed bytes or weaken the instrument?"

**Clock:** ended 03:38 IST, Sun Oct 11 2026 (from `date`).

**Footprint:**
- One permitted run of the checker in W, with `PYTHONDONTWRITEBYTECODE=1`. Afterwards `git -C W status --porcelain` printed 0 lines and HEAD was unchanged.
- Every experiment ran in `<scratchpad>/4857/`, on `git archive` exports of main's `web/` (a2eed0dfb) and W's `web/` (HEAD). Driver: `4857/tools/drive.py`. Each case ran in a fresh copy, with each edit asserted to hit exactly once.
- The launching worktree's status is unchanged from session start.
- **Two slips, disclosed.** I ran one read-only grep over C's door directory with a `cd /` in the chain, which is §8 E-3's class; it had no effect and wrote nothing. That grep also errored on pattern complexity, so I re-ran it in Python.
- No walled path was opened.

## C. THE ANSWER

**NO: this binds no unreviewed bytes and weakens nothing.**

What "weakens nothing" covers, measured:
- Every check in the old file survives: either byte-identical, or replaced by a chain that turns red on all 8 old sabotages I translated (O1–O8) and on all 7 of the brief's named sabotages (N1–N7).
- The revision adds exactly one acceptance path: the React line may now sit behind one guard, `{!present && (`.
- I found 7 spellings that get past the checks on that guard (P8–P11, P13–P15). They silence only the React fallback. The served header, which the checker requires and which a person sees, still stands. For one of these to remove the line from a person's view, a second, independent fault must first take the header out of the served page, and neither instrument sees such a fault.
- Every probe that does hide the line from a person (8 of them: P1–P7, P12) is a hiding class the old checker already accepted on main (OA1–OA6, all green).
- The old checker also had a one-step decoy (OA8, green) that removed the line from every matched route. In the new design the header blunts that.

Advisory A1 and A2 say where the revision's own text claims more than its regexes enforce.

**One sha256 per changed file:**
- `packages/spine/tests/test_member_surface_floor.py` before (main a2eed0dfb, blob 3ac52d9a): `6b5fbd62dc8c13b4f993e21b265fd135cf6fff8c3b3702247c0692727c8e3f28`
- the same file after (5e11b6a6 = HEAD, blob 43b2fffb): `150cf6038325f4422dd96ecb28509a24d0a1137fc4a208baec331e697e2a1e97`

The bound files at HEAD (none is changed by this commit):
- `web/index.html`: `945636a10c8c7889d7dae1734f5142a3c51edf0a97b224e31864583be180e4fc`
- `web/src/main.tsx`: `8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14`
- `web/src/SafetyLine.tsx`: `fa4a06348e36c03268b0faa41f9b407727ab2b137ab953c43afeff6b43ce8318`
- `web/src/router.tsx`: `4cc86c86a575f34448858d6d321fbd34d7ae48e0516bae7f3a99641116a97441`

All four are byte-identical at f2c1efb4, the head both session doors judged (first 16 hex of each compared).

**Revert path:**
- Restore main's blob with `git show a2eed0dfb:packages/spine/tests/test_member_surface_floor.py` (blob 3ac52d9a).
- On the FD1 bytes main's checker fails: case BASE-old-on-head gave "Ran 4 tests | FAILED (failures=2)", on the root test ("'<SafetyLine' not found in '() => <SafetyFrame><Outlet /></SafetyFrame>'") and the Stranded test.
- So the revert must cover the whole branch. Unmerged, the branch simply is not merged. Merged, one append-only `git revert` of the whole landing restores main's `web/` and main's checker together.
- The maker's line at `M-FD1-report.md`:381 reverts only the last three commits; the five earlier ones would remain.

## A. Unreviewed bytes: who reviewed each bound byte

Abbreviations: C = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/`; T = `/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform`.

**Provenance, measured.**
- `main.tsx`, `SafetyLine.tsx` and `router.tsx` at HEAD have the same blob ids as T `17aecbdb` (77970fb9 / 165b5eaf / 255fa4f7). No branch commit after d4d2a3e88 touches them.
- `index.html` differs from T only in lines 18–37 (a224c9e10, maker 4848).
- T's four sha256s equal the r2 frozen manifest's entries (`T/exchange/fd1-web-product-verification-r2-2026-10-02/SOURCE-MANIFEST.json` files[7], [8], [9], [12]):

| File | Bytes | sha256 (first 8 hex) |
|---|---:|---|
| `index.html` | 866 | 6c87f476 |
| `main.tsx` | 647 | 8f20baed |
| `router.tsx` | 2696 | 4cc86c86 |
| `SafetyLine.tsx` | 5697 | fa4a0634 |

- r1 to r2: I diffed the r1 and r2 `SOURCE-DIFF.patch`. The only changes are `tel:5550199` to `tel:555-0199`, once in `index.html` and once in `SafetyLine.tsx`, plus the two blob-id lines. `main.tsx` and `router.tsx` are identical in the r1 and r2 manifests.

| Bound bytes, and what the checker binds there | Origin | Reviewer of record and verdict (file:line) |
|---|---|---|
| `index.html` L1–17 and L38–40. Header L9–17: one `#standing-safety`, a direct child of body (html L2, body L8); no script in L1–8; links tel:911, tel:555-0199 and /emergency-help; the texts 911 and 555-0199 | T 17aecbdb (Codex maker B); r1, then the r2 href fix | **Codex product door**, over r1: C`doors/CODEX-FD1-PRODUCT-AND-CAPTURE-INDEPENDENT-VERDICT-2026-10-02.md`:3 "**READY FOR BOUNDED PRODUCT RUN.** No concrete product or capture defect blocks the four frozen selections."; :5 "I independently reviewed all six complete product files … I authored neither candidate."; :11 "`web/index.html:9–17` places the telephone/help anchors and draft status outside React's root." **r2 delta**, root: C`briefs/CODEX-FD1-TWO-HREF-R2-CAPTURE-AND-VERIFICATION-2026-10-02.md`:16 "Root independently verified both product corrections by inverse literal replacement against prior hashes". **r2 delta**, D: C`investigations/CODEX-FD1-R2-PRODUCT-RUNTIME-HANDBACK-2026-10-02.md`:29 "inverse replacement proved that B changed exactly one telephone href in each of `index.html` and `SafetyLine.tsx`; every other byte matched the previous frozen source." **FD1C door** (a read, not a product acceptance; :5 "READY FOR THE SOURCE-ACCESS QUESTION"): :11 "I independently read all six candidate frontend modules at 17aecbdb…", :15 (index row, 866 / 6c87f476…), :26 "index.html9–19 supplies the standing guidance". **DOOR-FD1-a** (4851): :24 tree equality with T; :36 "The standing header (lines 9-17) sits outside `#root`, with `tel:911` and `tel:555-0199`."; :151 "**None.**"; :181 SAFE. **DOOR-FD1-b** (4852): :15 base check; :83–84 S12/S13 bite on the header; :132 "**None.**"; :182 SAFE |
| `index.html` L18–37 (served `<main>` help). The checker binds only that no second `id="standing-safety"` sits there | a224c9e10 (maker 4848) | **DOOR-FD1-a**: :37 "`#root` (lines 18-37) holds a `<main>` (lines 23-36) before the module script at line 38"; P1 at :41–47; SAFE :181. **DOOR-FD1-b**: S1–S5 at :72–76; SAFE :182 |
| `main.tsx` L8 (the const) and L12 (the provider and its value name) | T 17aecbdb; r1 = r2 | **Product door** :11 "`main.tsx:8–15` propagates that presence". **FD1C** :16, :26. **DOOR-FD1-a** :50 (main.tsx:10 createRoot). **DOOR-FD1-b** :146 "In production `main.tsx`:8, 12 passes `present = true`" |
| `SafetyLine.tsx` L7 (default false), L9–22 (frame: L10 present, L12 provider, L13 guard, L15 SafetyLine), plus test 1's 911 and 555-0199 | T 17aecbdb; r1 plus one href | **Product door** :11 "`SafetyLine.tsx:9–21` supplies a banner for standalone rendering"; :12–13. **r2 delta** as in row 1. **FD1C** :18. **DOOR-FD1-b** :52 (`SafetyLine.tsx`:9–22) and :142 (`SafetyLine.tsx`:13) |
| `router.tsx` L37 (root component), L20–34 (Stranded body), L38–39 and L69–70 (hooks), L42–64 (routes and parents) | T 17aecbdb; r1 = r2 | **Product door** :12 "`router.tsx:20–40` marks Stranded rendering". **FD1C** :17, :26. **DOOR-FD1-b** :52 (`router.tsx`:20–32, 37) |
| The census: every non-`.test.` `.tsx` under `web/src` (16 files) must carry no `<StandingSafetyPresence.Provider` beyond the two allowed | 10 console files unchanged since main; `EmergencyHelp.tsx` from T; `ReportPage.tsx` from T + a224c9e1 + f2c1efb4; `FrontDoor.fixture.tsx` from T + **30fc3379** | Everything except 30fc3379 is covered by the rows above, by DOOR-FD1-a and -b, or by main's own landings. **30fc3379** (5 lines: a comment and `await router.load()`) came after both doors and has no door. The checker binds nothing to those lines: case F1, the fixture put back to its doored f2c1efb4 bytes, gives "Ran 4 tests | OK", the same as HEAD, and the added lines carry no provider token |

**Every bound byte has a reviewer of record. No YES on A.** The scope caveats are Advisory A4.

## B. The instrument, before and after

**Old file at a2eed0dfb.** It has 4 tests with 12 assertion sites in all (assert-method calls counted with Python's `ast`):

| Old test (old lines) | What it requires | In the new file | Status |
|---|---|---|---|
| `test_the_safety_line_component_exists_and_carries_911` (178–191) | `SafetyLine.tsx` exists; "911" and "555-0199" appear in its comment-stripped text | method source **IDENTICAL** (ast compare) | equal. Bites: O8 red, "'555-0199' not found" |
| `test_the_ROOT_ROUTE_itself_renders_the_standing_line` (193–218) | `<SafetyLine` in the root component; at brace depth 0 | `_assert_the_always_line()` (239–324, 15 assertion calls), then `<SafetyFrame` in the root component, at depth 0 (341–372) | **replaced**: the token moves to the frame, plus the always-line chain. Bites: O1 `{false && <SafetyFrame>}` red; O2 bare `<Outlet />` red; O3 the frame only in a JSX comment, red; N4 the frame without `<SafetyLine>`, red; BASE-new-on-main red |
| `test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line` (220–237) | child routes exist; each declares a parent; every parent is `rootRoute` | **IDENTICAL** | equal. Bites: O6 red |
| `test_the_router_covers_the_UNMATCHED_and_CRASHED_paths` (239–302) | each of 4 hooks is present and its value names `Stranded`; `<SafetyLine` in Stranded's own body, at depth 0 | hooks part unchanged; then `_assert_the_always_line()`, `<SafetyFrame` in Stranded's body, at depth 0 (393–460) | **replaced**, same shape. `_body` is old lines 279–281 lifted verbatim. Bites: O4 frame behind `{what && }` red; O5 frame removed red; O7 hollow `notFoundComponent` red |

The helpers `_strip_comments`, `_renders_unconditionally`, `_group`, `_value` and `_root_component` are IDENTICAL. The test count is unchanged at 4.

**New acceptance path, exactly one:** the frame may render the line behind one guard, `{!present && (`, where the old required it unguarded. Everything else added is a refusal: header present, unique, a direct body child, not hidden inline, no blocking script before it, its links and texts; frame guard shape; default false; provider census; main.tsx wiring.

**The required runs:**
- **W** (in place): "Ran 4 tests in 0.017s" / "OK", exit 0.
- **Main's `web/` with the new checker**: "Ran 4 tests | FAILED (failures=2)". Both failures read "0 != 1 : the served page has no standing header (or two)". It is red, as required.
- Calibration: the old checker on main gives "Ran 4 tests | OK"; the new checker on W's export gives "Ran 4 tests | OK".

**The brief's named sabotages, each in its own copy of head, with the new checker. All 7 are red:**

| Case | Result line | First message |
|---|---|---|
| N1 header `style="display:none"` | exit=1, FAILED (failures=2) | "<header> hides the standing header" |
| N2 `<script src="/boot.js">` in head | exit=1, FAILED (failures=2) | "Lists differ: [{'tag': 'script', …}] != []" |
| N3 header inside `<template>` | exit=1, FAILED (failures=2) | "['html', 'body', 'template'] != ['html', 'body']" |
| N4 frame keeps its guard, `<SafetyLine nativeHelp />` removed | exit=1, FAILED (failures=2) | "past its one guard the frame renders the line only behind another `{...}`" |
| N5 main.tsx `value={true}` | exit=1, FAILED (failures=2) | the getElementById regex did not match |
| N6 `createContext(true)` | exit=1, FAILED (failures=2) | the `createContext\(\s*false\s*\)` regex did not match |
| N7 `<StandingSafetyPresence.Provider value={true}>` in `ReportPage.tsx` | exit=1, FAILED (failures=2) | "{'ReportPage.tsx': 1, 'SafetyLine.tsx': 1, 'main.tsx': 1} != {…}" |

On N4, the brief asked whether the React fallback is still required: it is. N4 is refused, and a frame without `<SafetyLine` past its one guard fails both tests that call the helper.

**Probes beyond the brief: can a page pass with the line absent from what a person sees? All 15 are green with the new checker** ("Ran 4 tests | OK", exit 0). The browser effect is reasoned from the HTML and CSS standards, not measured in a browser.

| Probe | Effect in a browser | Old checker, same class, on main |
|---|---|---|
| P1 `style="display:<TAB>none"` | header hidden (the check strips spaces only) | OA1 `style={{ opacity: 0 }}` on the root header: OK |
| P2 `style="display:/**/none"` | header hidden | OA1: OK |
| P3 `style="opacity:0"` | header invisible | OA1: OK |
| P4 `<style>#standing-safety{display:none}</style>` in head | header hidden | OA2 `<style>.safety-line{display:none}</style>`: OK |
| P5 `hidden` on the header's child div | numbers hidden, empty header shown | OA3 `hidden` on SafetyLine's div: OK |
| P6 `<div hidden/>` before the header, `</div>` after | the stdlib parser closes the div, but a browser ignores the self-closing slash on a non-void element, so the header sits inside a hidden div | OA4 `<header hidden>` around the root line: OK |
| P7 inline `<script defer>document.write('<div hidden>')</script>` before the header | `defer` does nothing on an inline classic script, so it runs before the header is parsed and hides it | OA6 the same script before `#root`: OK |
| P12 `header?.remove()` in StandingHelpEnhancement's effect | header removed after main.tsx has read it as present | OA5 `setTimeout(() => …('.safety-line')?.remove())`: OK |
| P8 main.tsx `… !== null \|\| true` | fallback silenced; header still shown | no analog: the old admitted no guard (OA7 `{false && <SafetyLine />}` red) |
| P9 frame `useContext(StandingSafetyPresence) \|\| true` | fallback silenced; header still shown | same as P8 |
| P10 React 19 `<StandingSafetyPresence value={true}>` around the root frame | fallback silenced; header still shown | same as P8 |
| P11 `const Present = StandingSafetyPresence.Provider` used in the root | fallback silenced; header still shown | same as P8 |
| P13 import renamed: `StandingSafetyPresence as Presence`, then `<Presence.Provider>` in ReportPage | fallback silenced; header still shown | same as P8 |
| P14 the provider in a product file named `Quiet.test.shim.tsx` (the census skips any name containing `.test.`) | fallback silenced; header still shown | same as P8 |
| P15 the string `"StandingSafetyPresence = createContext(false)"` as a decoy, with the real default true | standalone renders silenced; production presence still comes from main.tsx | the old decoy class is OA8 (below) |

The 15 split into **8 that reach a person in one step** (P1–P7, P12) and **7 that silence only the fallback** (P8–P11, P13–P15):
- Each of the 8 has an old-checker analog that is green on main.
- The 7 have no old analog, but each leaves the header standing in the served page.
- How I know the header is in every served page: `app.py` (HEAD) answers every SPA path with `FileResponse(dist / "index.html")` from `mount_console`. `web/` has one HTML entry (`git ls-tree`: only `web/index.html`), and `vite.config.ts` names no other input. With the header in the DOM, `present` (main.tsx:8) is true in any case.

The old checker also had a one-step decoy: **OA8**, the string `"createRootRoute({ component: () => <SafetyLine />, })"` before the real root, with the real root's line deleted, gives "Ran 4 tests | OK". Matched routes then showed no line. `_root_component` is unchanged, so the same decoy would pass the new checker against the root frame (by reading, not run). In the new design the header still stands in that case.

The new checker also refuses things the old could not see: N1 (the old analog OA4 is green), N2 and N3 (the old never read `index.html`). DOOR-FD1-a :55–57 measured that a root-level React throw now leaves the header, where main's `#root` was emptied.

## BLOCKING

**None.**

## Advisory

- **A1. The proof that the frame's guard is honest is spelling-bound, and the revision's own text claims more than its regexes enforce.**
  - Measured: P8, P9, P10, P11, P13, P14 and P15 are all green.
  - The module header's new section (lines 73–74) says "nothing else may claim one is". P10, P11, P13 and P14 each claim it and stay green.
  - The main.tsx message (lines 323–324) says main.tsx cannot tell the frame "a line is present without asking the page". P8 does exactly that.
  - The commit body's (3) ("the only providers being the frame's own and main.tsx's, and main.tsx's value being `document.getElementById('standing-safety') !== null`") states the intent, not what is enforced.
  - The effect is limited to the fallback while the header stands, so this is not a weakening against the old file. But it is the very list-of-spellings form that the old docstring of `_renders_unconditionally` refuses ("You cannot enumerate your way to a proof").
  - Hardening for a maker to consider (I did none of it):
    - anchor the three regexes to the end of the statement (`re.M`, `\s*$`), and require exactly one declaration of the value's name;
    - strip string literals before matching;
    - census every reference to `StandingSafetyPresence` in any spelling (`.Provider`, a bare `<StandingSafetyPresence `, aliases, import renames, `createElement`) across non-test `.ts`, `.tsx`, `.js` and `.jsx`, keyed on vitest's own `include` pattern rather than the `.test.` substring.
  - Or narrow the two sentences to what is checked.
- **A2. Check (1)'s "no hidden … on it or an ancestor, no blocking script before it" holds for the stdlib parser's tree with its exact spellings, not for a browser's.**
  - P1–P7 pass. P6 (a self-closing non-void tag) and P7 (`defer` on an inline classic script, accepted at checker lines 265–270) are parser-divergence holes in a check that names exactly those properties.
  - Every one of these classes was already accepted by the old checker (OA1–OA4, OA6), so this is a gap in the new claim, not a regression.
  - Possible cure: refuse self-closing non-void tags, any `<style>` element, and any inline `style` on the header and its ancestors outright; check descendants for `hidden`; refuse every classic `<script>` before the header whatever its attributes.
- **A3. Stylesheet CSS and runtime removal stay out of reach, as before.**
  - P4 and P12 here; OA2 and OA5 on main.
  - The maker disclosed that the cascade is out of reach (`M-FD1-report.md`:375).
  - FD-PM's `getComputedStyle` checks are the jsdom-level cover. I did not run them.
- **A4. The scope of the reviews of record is narrower than a landing signature.**
  - The Codex product door disclaims served-document evidence and landing readiness (product door :41).
  - DOOR-FD1-a verified the FD1 paths by byte equality only: "I verified byte equality with 17aecbdb only, not FD1's review record" (:176).
  - So the content review of `main.tsx`, `SafetyLine.tsx` and `router.tsx` rests on three things: the Codex product door over r1, the r2 literal verification by root and D, and DOOR-FD1-b's line reads. The register entry should cite all of them by path:line, as in section A.
  - The product door file names no reviewer. T's `PRODUCT-CHECKPOINT.md`:3 attributes the source and result review to "D and root".
- **A5. Two branch commits after the doors have no door yet:** 0133874f9 (`FrontDoor.test.tsx`, +8/−3) and 30fc3379 (`FrontDoor.fixture.tsx`, +5).
  - The checker binds nothing in them (F1 is green on the doored fixture; the test file is outside the census).
  - The branch still needs them doored before landing. That is outside this charge.
- **A6. This door answers only ruling 123's second-door charge.**
  - Ruling 64's ordinary door and its third door ("enumerate every check before and after; does any weaken or gain a bypass?") over 5e11b6a6, plus ruling 123's register entry, refusal record, revert path and digest, are the hand's to arrange.
  - The maker flags this as its open concern at `M-FD1-report.md`:373.
  - The P8–P15 class is squarely the bypass door's question, and I hand it to that door.

## Could not verify

- **Browser behaviour of P1–P7 and P12:** reasoned from the HTML and CSS standards (the self-closing slash ignored on a non-void element, `defer` ignored on an inline classic script, `display`/`opacity` semantics), not measured in a browser.
- **The person-facing effect of P8–P15:** reasoned from main.tsx:8 and from `app.py` serving the one `dist/index.html`. I rendered nothing. The brief allowed only the Python module, so I ran no vitest and no build.
- **Whether the vite build keeps the header byte for byte:** DOOR-FD1-b (its A6) measured that `dist/index.html` keeps it; I did not build.
- **Who the Codex product door was:** its file names no worker. The attribution to "D and root" is from T's checkpoint (A4).
- **The other oracle modules that read these bytes** (readability floor, console lexicon, J-2, fictional register, person-data guard): not run, as the brief allowed only this module.
- **The checker under CI's Python 3.12:** my runs used the local `python3`, not CI's.

SAFE
