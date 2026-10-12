# DOOR-FD1-b — the third-vantage bypass door under ruling 64(b) over the FD-1 web branch f2c1efb4 (worker 4852)

*Disclosure by the hand: the door returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

---

# DOOR FD-1 (b): bypass vantage, ruling 64(b), worker 4852

**What I checked.** Branch `claude/fd1-web-4848`, head `f2c1efb431debadfdef78d843d85325b091e85de`. It sits five commits above main `a2eed0dfb42a3416b5ef437168285d245d555c81`. I confirmed 5 commits (`git rev-list --count`), 14 paths, all under `web/` (`git diff --name-only … | grep -v '^web/'` printed nothing), and `+1011/−144`. The subject worktree is clean: `git status --short` prints nothing and HEAD is the same sha. Clock: 2026-10-11 02:55 IST (`date`).

**The charge** (ruling 64(b), `exchange/RULINGS_2026-09-24.md` on main, read at lines 100–112): *"enumerate every check before and after; does any weaken or gain a bypass?"*

**Method.** I wrote nothing in any worktree. I exported main's and head's `web/` with `git archive` into my scratch directory `…/scratchpad/4852/`. Each export got its own `node_modules` folder of per-entry links to `/Users/deepankerseth/Work/Libration AI Platform/web/node_modules` (vitest 4.1.10, jsdom 30.0.1, @tanstack/react-router 1.170.18; lockfile blob `51c3e4eb…` is the same at main and in that checkout). Every probe and sabotage ran in a further copy. Node v26.0.0 locally; CI uses node 22. I did not run the oracle, `land.sh`, `tools/session.py`, any Python check, or anything on the network.

**Base check.** All 13 paths of commit d4d2a3e8 have the same blob as T `17aecbdb`. T's base is `f05c1bc6`. `git diff --stat f05c1bc6b a2eed0dfb -- web/` is empty, so copying those bytes onto this main reverts no web change.

## 1. Before: the checks at main `a2eed0df`

- **Vitest config** (`web/vitest.config.ts`): `environment: 'jsdom'`, `globals: true`, `include: ['src/**/*.test.tsx']`, `test.css.include: [/console-(shell|tokens)\.css/]`. No exclude, no setupFiles, no retry, no allowOnly.
- **Scripts** (`web/package.json`): `test` = `vitest run --reporter=verbose`; `build` = `tsc -b && vite build`. `tsconfig.json` includes `src`, so test files are type-checked too, with `noUnusedLocals`.
- **Who runs them.** `scripts/land.sh`:532–536 runs `npm --prefix web ci`, then `test`, then `run build`, then the oracle. CI's `web-tests` job (`ai-code-gates.yml`:120–135) runs `npm ci` and `npx vitest run` and no build. `success-condition` needs `[gates, web-tests]`.
- **The suite at main:** `npm --prefix …/main/web test` gave rc=0, `Test Files 11 passed (11)`, `Tests 371 passed (371)`. By file: a11y 29, CaseRoom 68, ConsoleShell 65, Dispatch 26, Escalations 27, Holds 31, LateDisposition 20, Ledger 43, Quarantine 30, Storm 13, reason 19. The console files sum to 342, and 342 + 29 = 371.
- **The 29 a11y tests at main:**
  - AC-7: ANNOUNCES the async result…; moves FOCUS to the status region….
  - axe: finds no violation on /, on /console, on /emergency-help; reaches a GRANDCHILD route; scans EVERY route the router declares; scans the console DEGRADED state.
  - FAILURE paths: **the stranded page carries the line IN ITS OWN SUBTREE**.
  - CANNOT do: proves jsdom cannot measure layout; records the SCREEN-READER half as a HUMAN duty.
  - leg (i): reaches a MATCHED route; renders inside the BANNER landmark.
  - leg (ii): is a real LINK, reachable by keyboard.
  - leg (iv): 15 tests (allows a report to finish while posture pending; keeps a focused emergency control…; keeps immediate guidance after array / invalid JSON / missing field / network rejection / non-OK with false / null / number zero / string false; keeps keyboard focus when posture resolves false / true; opens emergency help during the pending read…; reads posture before typing…; reduces only an explicit false…).
- **Build at main:** rc=0, `✓ built in 121ms`.
- **Oracle checks that read these bytes** (found by `git grep`, with the walled paths excluded):
  - `packages/spine/tests/test_member_surface_floor.py`, which reads `web/src/router.tsx` and `SafetyLine.tsx`.
  - Four scanners that read every non-`.test.` `.tsx` under `web/src`: `test_readability_floor.py`:499–500, `test_console_lexicon.py`:1226–1229, `test_journey_2_operator_accepts.py`:709–711, and `test_fictional_register.py`, which reads all tracked files.

## 2. After: the same checks at head `f2c1efb4`

- **Suite:** rc=0, `Test Files 15 passed (15)`, `Tests 407 passed (407)` in one full run. Splitting by test name: 370 names are at both tips, 1 is only at main, 37 are only at head (36 in the four new files plus FD-I). No test at either tip is skipped (`↓`); every line is `✓`. `git grep` for `.skip|.only|.todo|.fails|skipIf|runIf|xit|vi.mock(|retry` finds nothing in test code at either tip.
- **Build:** rc=0, `✓ built in 88ms`.
- **Vitest config, +3 lines (from T):** `envDir: false`, `cacheDir: '.cache/vitest'` (ignored by `web/.gitignore` +1), and top-level `css: { postcss: { plugins: [] } }`.
  - `include` and `test.css` are byte-identical to main, and nothing is excluded.
  - The build reads `vite.config.ts`, which this branch does not change.
  - The Ledger cascade witness that needs `test.css` still passes: Ledger 43/43.
- **`a11y.test.tsx` at commit 1 (+18/−18):** one test is replaced and none is skipped or filtered. "the stranded page carries the line IN ITS OWN SUBTREE" becomes "FD-I: not-found and standalone root-error each retain one standing banner" (head `a11y.test.tsx`:357–376).
  - **The old test:** the 404's `<main>` `textContent` must contain `911` and `555-0199`.
  - **The new test:**
    - the 404 heading text is exact;
    - exactly one standing banner (`expect.soft`);
    - `lineContract`, which checks the exact sentence, `role=note`, `aria-label`, and the hrefs `tel:911`, `tel:555-0199`, `/emergency-help` (`FrontDoor.fixture.tsx`:99–106);
    - then it unmounts and renders `router.options.defaultErrorComponent` alone: one banner, a hard `lineContract`, an exact heading;
    - `closedFetch` refuses any request it was not told to expect.
  - **The old test cannot be kept as it was.** I put main's test back into head in a scratch copy: rc=1, `expected 'That page does not existThe page you …' to contain '911'`. The line has moved from Stranded's own `<main>` into `SafetyFrame`'s header (`router.tsx`:20–32, 37; `SafetyLine.tsx`:9–22).
  - **What the old test protected is still protected, and more directly.** The rendered-alone case, which main's comment said jsdom could not reach, is now tested by itself, and FD-PE drives a real root render failure through `main.tsx`. The equivalent sabotage (S6, below) is refused by FD-I and FD-C.
  - Status: **replaced; not weakened.** Soft assertions do fail the test: under S7 the red came from the `expect.soft` at `a11y.test.tsx`:366.
- **Cure commit 11306b25 (+5/−0):** four comment lines and `await r.load()` at `a11y.test.tsx`:56. Filtering the commit's ± lines for `expect|assert|toBe|toContain|toHave` matches nothing (grep rc=1), so **no assertion changed.**
  - **What it changes, measured.** I added logging to `at()` in scratch copies.
    - At main, 7 of 25 a11y mounts started with the previous test's route matched.
    - At head, 0 of 25.
    - After the wait, the matched route was the requested one in 25 of 25 at both tips, with the expected h1 wherever the page has one.
  - So the 28 unchanged tests assert on the same final DOM as before. The only thing removed is the stale first render, which is what made FD-I see three `/api/console/*` reads. With the line removed (S9) FD-I goes red with `'1: GET /api/console/queue', …`, which reproduces the maker's red.
  - **Could it hide a production regression?** No.
    - No route has a `loader`, `beforeLoad` or `pendingComponent` (`git grep` on `router.tsx`, `ConsoleShell.tsx`, `ReportPage.tsx`, `main.tsx`). So `load()` runs no product code early. Component effects such as the posture GET still run after render, which is what the "immediate guidance" tests observe.
    - Production mounts one fresh router once. The probe of a fresh router shows `pre.matches=[]`, so a stale first commit cannot happen at mount.
    - The production first mount is still witnessed without `load()`: FD-PM imports the real `main.tsx` and watches the standing header with a MutationObserver from before the mount.
- **The 28 other a11y tests and the 10 console files:** byte-identical apart from the shared helper, same names, all green. Status: **unchanged.**
  - They still have teeth. S11 (the frame never renders its header) is refused by main's unchanged legs (i), (ii) and (iv), 13 red in all.

## 3. New checks

| Sabotage, each in its own scratch copy of head | What went red |
|---|---|
| S1: static help removed from `index.html` | W-SH |
| S2: static help wrapped in `<noscript>` | W-SH |
| S3: static help moved outside `#root` | FD-PM, at the added line 40: `expected …(2) to have a length of 1 but got 2` |
| S4: `tel:911` link removed from the help | W-SH |
| S5: help `<main hidden>` | W-SH |
| S6: Stranded's `SafetyFrame` removed | FD-I, FD-C standalone default error |
| S7: frame always renders its header | FD-I, FD-C ownership 404, FD-PM, FD-PE |
| S8: old done words restored | W-RW done |
| S9: `await r.load()` removed | FD-I |
| S10: "Not received." restored | W-RW failed |
| S11: frame never renders its header | 13 tests, including main's unchanged legs (i), (ii) and (iv) |
| S12: help anchor removed from the static header | FD-PM, FD-PE (plus the flaky FD-C, see A5) |
| S13: static header wrapped in `<section>` | FD-PM, FD-PE |

- **Do the new checks bind what they claim?** Yes.
  - W-SH parses the on-disk `index.html` (`?raw`) with `DOMParser`, a document with scripting off, and S1/S2/S4/S5 each turn it red.
  - The added FD-PM line turns red when the help would sit beside the app's own main (S3).
  - W-RW done and W-RW failed bind the receipt words (S8, S10).
- **Can they pass with the help absent?** W-SH cannot (S1). FD-PM's one-main line alone would pass with the help absent, and W-SH is what covers that case.
- **Built artefact.** Head's built `dist/index.html` keeps `#standing-safety`, the static `<main>` and its `tel:911`, `tel:555-0199` and `tel:555-0100` links (measured, A6).

## 4. Build commit 7863acb6

- `--numstat`: `1 1 web/src/FrontDoor.test.tsx`.
- Word diff: `import { act,[-fireEvent,-] render, screen, waitFor, within }`. That one token is the whole change.
- `fireEvent` appears 0 times in that file at head.
- At its parent `a224c9e1` the build exits 1 with only `src/FrontDoor.test.tsx(2,15): error TS6133: 'fireEvent' is declared but its value is never read.` No `@ts-`, `nocheck`, `eslint-disable` or `any` was added anywhere in the diff (grep rc=1).

## 5. The sibling mount helpers

- **`FrontDoor.fixture.tsx`:125–130**, measured: 32 mounts. 5 started with another route's matches, and in all 32 the requested route was matched after the wait. Route-specific tests check the h1, so a stale render would fail them, not pass them.
- **`ConsoleShell.test.tsx`:64–70**, measured: 39 mounts, all `/console` after `/console` or after a fresh router, so 0 stale renders of a different route.
- **`LateDisposition.test.tsx`:81, 107 and `Ledger.test.tsx`:381, 412**: not measured; reasoned from the code. They mount only `/console` paths, the files are byte-identical to main, and the previous tree is removed by RTL's automatic cleanup.
- **I found no test passing for the wrong reason.**

## 6. Sealed and append-only

- `SEALED` in `tools/session.py`:108–121 has 12 entries and none is under `web/`. The root `.gitignore` is sealed; `web/.gitignore` is a different path.
- No append-only record (handoff log, dockets, rulings) is among the 14 paths.

## Table of every check

| Check | Before (main) | After (head) | Status |
|---|---|---|---|
| vitest include/exclude, test.css | `src/**/*.test.tsx`, no exclude | identical, plus envDir/cacheDir/postcss | unchanged; nothing filtered |
| 10 console test files (342 tests) | green | green, bytes unchanged | unchanged |
| 28 a11y tests (named above) | green | green; helper adds `load()`, no assertion changed | unchanged (same final DOM, measured) |
| a11y "stranded … OWN SUBTREE" | green | removed; red if restored on head | **replaced** by FD-I; its purpose re-asserted directly; not weakened |
| a11y FD-I | absent | green; bites S6, S7, S9, S11 | new |
| FrontDoor.test.tsx (31) | absent | green; one test flaky (A5) | new |
| FrontDoor.honest.test.tsx (3) | absent | green; bites S1, S2, S4, S5, S8, S10 | new |
| FD-PM (1) and its added line | absent | green; bites S3, S7, S12, S13 | new |
| FD-PE (1) | absent | green; bites S7, S12, S13 | new |
| `tsc -b && vite build` | rc 0 | rc 0 | unchanged; 7863acb6 is one import token |
| CI `web-tests` (`npx vitest run`) | 11 files | 15 files | same runner, wider set |
| oracle `test_member_surface_floor.py` (2 tests) | presumed green (not re-run) | **red by deduction** | refuses the subject; not weakened (A1) |
| oracle scanners (readability, lexicon, J-2, fictional register) | presumed green | not run | could not verify (A7) |

## BLOCKING

**None.**

## Advisory

- **A1. Not landable as it stands: the oracle will refuse it. This is not a bypass, and this verdict does not cover the cure.**
  - `<SafetyLine` occurs 0 times in head's `web/src/router.tsx` and 2 times in main's.
  - `test_member_surface_floor.py`:204–205 requires `"<SafetyLine"` in the root route's `component` expression, and :282–283 requires it in `Stranded`'s body. Both search inside that file's text with the comments stripped, and the file has no skip.
  - So `test_the_ROOT_ROUTE_itself_renders_the_standing_line` and `test_the_router_covers_the_UNMATCHED_and_CRASHED_paths` must fail. I worked this out from the bytes; I did not run them.
  - `evals/statespec_shards.py`:140 sweeps `test*.py`, so `land.sh`'s oracle and CI's shard jobs will be red.
  - The fix is a change to that checker, which falls under ruling 64 and needs its own three doors.
  - **Caution for whoever revises it.** That check's doctrine is that "always" has no guard in front of it. Head puts the React line behind `{!present && (` at `SafetyLine.tsx`:13 and relies on the static header in `index.html`. A faithful revision has to count that static header as the "always" line. Simply accepting `<SafetyFrame` in place of `<SafetyLine` would be a weakening.
  - FD1 branch T `17aecbdb` does not change this Python file either.
- **A2. The checker-change register should name the replaced test.** Main's "stranded page carries the line IN ITS OWN SUBTREE" is removed; restored on head it fails (measured). FD-I replaces it, and FD-C and FD-PE back it up. Ruling 64(c)'s register should list it as removed and replaced, citing S6, S7 and S11 as the evidence that the replacement bites.
- **A3. Which test witnesses the production safety line has moved.**
  - In production `main.tsx`:8, 12 passes `present = true`, so React renders no line, and the static header is the line people see.
  - Main's a11y legs (i) and (ii) now exercise the React fallback frame.
  - The production header is witnessed only by FD-PM and FD-PE. Both are single-test files and mostly use `expect.soft`, which does fail the test (measured). S12 and S13 show they bite.
  - FD-PM runs axe only before the mount (line 34). Nothing axe-scans the combined production DOM after the mount.
- **A4. The cure fixed one mount site of six.** The fixture's `at()` keeps the same stale first render that 11306b25 removed from a11y (5 of 32 mounts, measured). None of those mounts led to a wrong-route assertion; this is about consistency, not a defect.
- **A5. One new gated test is flaky.**
  - "FD-C returned true raises live result guidance and repeats completion focus once" went red 2 times in 18 runs that included `FrontDoor.test.tsx`. The failures are at `FrontDoor.test.tsx`:48–49: `activeElement` was `<body>`, and `focus` was called 0 times.
  - Neither red came from a sabotage that reaches this test. One was a clean-head rerun (rerun 4 of 4). The other was S12, which changes only `index.html`, and that file never loads `index.html` (grep count 0).
  - It runs in both CI `web-tests` and `land.sh`. A later "fix" by retry, skip or loosening would be a weakening and needs its own doors.
- **A6. W-SH reads the source, not what is served.** It reads `web/index.html`, while the server serves `web/dist/index.html` (`packages/spine/api/app.py`:1649). Head's build keeps the help (measured), but no test binds the built file.
- **A7. A test-support file is read as product source by four scanners.**
  - `FrontDoor.fixture.tsx` has no `.test.` in its name, so the scanners that exclude only `.test.`/`.spec.` names read it: readability floor, lexicon `SOURCES`, the J-2 screen scan, and the fictional register.
  - I re-ran J-2's regex alone in scratch. Its `dispatch` segment now matches in `FrontDoor.fixture.tsx` as well as `console/Dispatch.tsx`.
  - That adds no practical escape: at main the same segment was already satisfied by the comment at `Dispatch.tsx`:15.
  - The effect on the readability and lexicon scanners is not verified.
- **A8. Two intermediate commits are red** (bisect hazard only).
  - `a224c9e1` fails `tsc -b` (measured). `d4d2a3e8` fails it too, by deduction, because `FrontDoor.test.tsx` does not change between them.
  - FD-I was red in file order until 11306b25. That is the maker's measurement; I reproduced it with S9.

## Could not verify

- **The Python oracle checks.** None of them is named in the brief, and running the oracle was forbidden.
  - `test_member_surface_floor.py`: its result is worked out from the bytes only (A1).
  - Not run at all: the readability floor, the console lexicon scanner, the J-2 screen scan, and the fictional-register and person-data guards over the new files (fictional UUID-shaped strings and `555-01xx` numbers), plus any other statespec test.
- **Main's own oracle result at `a2eed0df`:** not re-run, only presumed green.
- **CI on node 22:** every run here used node v26.0.0.
- **The `LateDisposition` and `Ledger` helpers:** not instrumented; reasoned from the code only.
- **Real-browser behaviour,** including assistive technology and a served deep link: outside jsdom.
- **The report file was not saved.** The brief asked me to try writing it to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-b-bypass.md`. I did not: the harness forbids this sub-agent from writing report `.md` files, I hold no Write tool, and I did not go round that through the shell. The orchestrator should save this text verbatim.

## Verdict

SAFE answers ruling 64(b)'s charge for head `f2c1efb4` and its fourteen paths only: no check is weakened, skipped or bypassed by this branch. One main test is replaced, and its purpose is still tested (A2). SAFE does not mean the branch can land. By the bytes, the oracle refuses this head (A1), and any change to `test_member_surface_floor.py` makes a new subject that needs its own doors.

Scratch evidence is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4852/`: `main-test.log`, `head-test.log`, `*-probe*.log`, `sab-S1…S13.log`, `head-rerun-1…4.log`, `oldtest.log`, `c2-build.log`.

SAFE
