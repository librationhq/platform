# DOOR FD1-c: the ordinary door over the FD-1 web branch's second cure (worker 4856)

Subject: branch `claude/fd1-web-4848`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848` (W). Head `30fc3379ee2c4c7e8193274cc1f46a253396e099`; base of the delta `f2c1efb431debadfdef78d843d85325b091e85de`; main `a2eed0dfb42a3416b5ef437168285d245d555c81` (it is also the merge-base). I built none of it. Clock from `date`: first reading 03:32:05 IST, last 03:45:25 IST, 2026-10-11 (my earlier steps ran before the first reading). In W I ran only the web suite, the build and the one checker module. Every sabotage and probe ran in a fresh scratch extraction under `scratchpad/4856/`. W at the end: `git status --short` printed nothing and HEAD is still `30fc3379…`. One write into W's ignored files is disclosed under Could not verify.

I read `exchange/THE_HANDOFF.md` §8 and its curated index before I wrote any command chain. I read the maker's three reports and both earlier door reports whole.

## Mandate, item by item

**1. The delta.** `git -C W diff --numstat f2c1efb4 30fc3379`:
```
169	11	packages/spine/tests/test_member_surface_floor.py
5	0	web/src/FrontDoor.fixture.tsx
8	3	web/src/FrontDoor.test.tsx
```
- `rev-list f2c1efb4..30fc3379` lists exactly 5e11b6a6, 0133874f and 30fc3379, one path each: `169 11` checker, `8 3` FrontDoor.test.tsx, `5 0` FrontDoor.fixture.tsx.
- No sealed path. I checked against main's `tools/session.py` `SEALED` list (twelve paths) plus 1_Vision.md and CAMPAIGN_CONTRACT.md. The root `.gitignore` is not touched; `web/.gitignore` is not sealed.
- Branch against main: `git diff --numstat main 30fc3379`, summed with awk, gives **`+1190/-155, 15 paths`**. The one path outside `web/` is `packages/spine/tests/test_member_surface_floor.py`.

**2. The checker revision (5e11b6a6), read whole.** Answers to (a), (b) and (c):
- **(a) Yes, as specified.**
  - The page is `_Served` (stdlib `HTMLParser`) over `web/index.html`, and there must be exactly one `id="standing-safety"` element (:249).
  - Its ancestors must be exactly `["html", "body"]` (:253). That excludes `#root`, `<noscript>` and `<template>`.
  - hidden, inert, `aria-hidden="true"`, `display:none` and `visibility:hidden` are refused **on the header and its ancestors only** (:257).
  - No `<script>` before the header unless it is `type="module"` or carries `defer` (:267-269).
  - Anchors inside the header must include `tel:911`, `tel:555-0199` and `/emergency-help`, and the header's text must include 911 and 555-0199.
- **(b) Yes.** Each calling test requires `<SafetyFrame` in the root route's `component` (router.tsx:37) and in `Stranded`'s body (router.tsx:22), and `_renders_unconditionally` requires it at brace depth 0.
- **(c) Yes, as specified.**
  - The context default must match `createContext(false)` (:282).
  - `present` must match `const present = useContext(StandingSafetyPresence)` (:288).
  - The guard must be `{!present && (`. Its group must full-match `{!present && (…)}`, and `<SafetyLine` must sit at depth 0 once that one guard is unwrapped.
  - The Provider census over non-test `.tsx` files must equal `{"SafetyLine.tsx": 1, "main.tsx": 1}` (:303-307).
  - main.tsx's Provider value must be a named const defined as `document.getElementById('standing-safety') !== null` (:321).
  - The prefix-regex and spelling limits are in A2 and A3.

Runs (`PYTHONDONTWRITEBYTECODE=1`, unittest module `packages.spine.tests.test_member_surface_floor`, cwd set by `os.chdir`, Python 3.14.3):
- On W: exit 0, `Ran 4 tests in 0.010s` / `OK`. The four test names are identical to main's (diff exit 0), so the count is unchanged.
- On a scratch export of **main's** tree with head's checker: exit 1, `Ran 4 tests in 0.002s` / `FAILED (failures=2)`. Both failures read `AssertionError: 0 != 1 : the served page has no standing header (or two): before any script runs there is no 911 line at all` (root-route test and router-paths test). Main has no static header, so main fails the revision: it is not a loosening that main's bytes pass.
- Control: **main's** checker on head's tree gives exit 1, `FAILED (failures=2)`, `'<SafetyLine' not found in '() => <SafetyFrame><Outlet /></SafetyFrame>'` and the same for Stranded. So the checker and the branch travel together.

Sabotages, each in a fresh extraction of head (driver `scratchpad/4856/tools/sab_checker.py`; logs `scratchpad/4856/sab/*.log`):

| Sabotage | Checker result |
|---|---|
| BASE (unchanged) | exit 0, `Ran 4 tests in 0.007s` / `OK` |
| S-A static header removed from index.html | `FAILED (failures=2)`: `0 != 1 : the served page has no standing header …` |
| S-B frame removed from Stranded (`<>…</>`) | `FAILED (failures=1)`: `'<SafetyFrame' not found in '{ return ( <> …` |
| S-C guard `{false && (` | `FAILED (failures=2)`: "unexpectedly None : the frame's line is not behind {!present && (, the one guard this floor admits" |
| S-D main.tsx `value={true}` | `FAILED (failures=2)`: `Regex didn't match: '\bconst\s+true\s*=\s*document\.getElementById…'` |
| S-E `createContext(true)` | `FAILED (failures=2)`: `Regex didn't match: 'StandingSafetyPresence\s*=\s*createContext\(\s*false\s*\)'` |
| S-F header moved inside `#root` | `FAILED (failures=2)`: `Lists differ: ['html', 'body', 'div'] != ['html', 'body']` |
| S-G header wrapped in `<noscript>` | `FAILED (failures=2)`: `Lists differ: ['html', 'body', 'noscript'] != ['html', 'body']` |
| S-H (door) a second `id="standing-safety"` element in the served main | `FAILED (failures=2)`: `2 != 1 : the served page has no standing header (or two) …` |
| S-I (door) `<script src="/vendor-boot.js"></script>` in `<head>`, no defer | `FAILED (failures=2)`: `Lists differ: [{'tag': 'script', 'attrs': {'src': '/vend[2186 chars] []}] != []` |

Door probes beyond the named nine. I ran these to answer "does it require (a) and (c)". Checker on a fresh extraction, plus the full web suite where noted (logs `scratchpad/4856/probe/`, `scratchpad/4856/sabweb/`):

| Probe | Checker | Web suite |
|---|---|---|
| P1 `const present = useContext(StandingSafetyPresence) \|\| true` | exit 0, `OK` | exit 1, `Tests  14 failed \| 393 passed (407)` (FD-C ownership ×3, FD-C standalone error, both deflection tests, FD-I, a11y legs (i), (ii) and (iv), ConsoleShell §6) |
| P2 main.tsx `createRoot(document.body)` | exit 0, `OK` | exit 1, `Tests  2 failed \| 405 passed (407)` (FD-PE, FD-PM) |
| P3 `hidden` on the header's inner `<div class="safety-line">` (index.html:10) | exit 0, `OK` | **exit 0, `Test Files  15 passed (15)` / `Tests  407 passed (407)`** |
| P4 `<script defer>…</script>` (inline) in `<head>` | exit 0, `OK` | not run |
| Main analogue of P3: `hidden` on main's `<div className="safety-line">` (main `web/src/SafetyLine.tsx`:10), main's tree and main's checker | exit 0, `OK` | **exit 1, `Tests  17 failed \| 354 passed (371)`** (a11y legs (ii) and (iv), ConsoleShell §6) |

**3. The focus-race cure (0133874f).**
- **Diff.** Exactly three sites change from `expect.soft(document.activeElement).toBe(…)` to `await waitFor(() => expect(document.activeElement).toBe(…), { timeout: 2000 })`:
  - FrontDoor.test.tsx:51 (`status`, first completion);
  - :62 (`status`, second completion);
  - :191 (`heading`, the deflection loop, both variants).
  - Comment lines are added. No other line changes (`8 3`).
- **Counts.** They are unchanged: `toHaveBeenCalledTimes(1)` at :52, `(2)` at :63, the reports POST `toBe(1)` at :194, and the seal `toBe(queued ? 0 : 1)` at :195. They are still **`expect.soft`**, as they were at f2c1efb4, not hard. A soft failure still fails the test: F2 below went red on the soft count. The **waits** are hard (see A1).
- **Judgement: the cure is in the observation, not a mask.**
  - ReportPage.tsx:123-127 moves focus in a passive `useEffect` after the commit that renders "Received.". Deflection's heading focus (:256-261) and its seal (:262-272) are two passive effects of one commit, focus first, so they run in one flush.
  - The old instant read could therefore run before the effect. The maker's 72/72 measurement (calls=0 at first visibility, calls=1 after the drain) is consistent with that code; I did not re-run it.
  - What the wait gives up is only "focus is synchronous with the text's first paint", which the product never promised.
  - The awaited condition is the product's own act. Its absence is red (F1, F3), and the exact counts still follow the wait (F2).
  - At :56 focus is moved to the textbox before the second submission, so the second wait cannot be satisfied by the first focus.
- **Product sabotages**, fresh scratch extraction of head's `web/`, file `src/FrontDoor.test.tsx` (driver `scratchpad/4856/tools/sab_web.py`):
  - BASE: exit 0, `Tests  31 passed (31)`.
  - **F1** (`statusRef.current?.focus()` removed): exit 1, `Tests  1 failed | 30 passed (31)`. Red: "FD-C returned true … focus once" at 2037ms. The message shown is `AssertionError: every selected deliberate submission was exercised: expected [ { disposition: 'admitted', …(4) } ] to deeply equal []`. That is the fixture's `finish()` hiding the waitFor timeout, as the maker disclosed. The test is red.
  - **F2** (focus called twice): exit 1, `Tests  1 failed | 30 passed (31)`, `expected "focus" to be called 1 times, but got 2 times` and `expected "focus" to be called 2 times, but got 4 times`.
  - **F3** (`headingRef.current.focus()` removed): exit 1, `Tests  2 failed | 29 passed (31)`. Both deflection variants red: `expected <body><div>…(2)</div></body> to be <h1 tabindex="-1"></h1>`.
- **Repeat runs on W.**
  - `npm --prefix W/web test -- src/FrontDoor.test.tsx`: 10 of 10 exit 0, each `Tests  31 passed (31)`.
  - `npm --prefix W/web test`: 3 of 3 exit 0, each `Test Files  15 passed (15)` / `Tests  407 passed (407)`. Durations 29.93s, 29.98s and 30.05s.

**4. The fixture cure (30fc3379).**
- The added lines are the four comment lines and one `await …load()` line that a11y's cure 11306b25 added.
- `diff` of the two added-line sets differs only in the identifier: `await r.load()` in a11y and `await router.load()` here. a11y's `at()` aliases `const r = router`.
- Zero removed lines. No assertion changed.
- The suite is green (item 3's three runs are on this tree).

**5. Disclosure scan.**
- Method: main's `packages/spine/pii.py` copied to scratch, and its `non_fictional_pii` run line by line over the **182** added lines of the three commits (169 + 8 + 5, new-file line numbers). Extra regexes: absolute account paths, URLs and hostnames, IPv4, credential shapes, and any email.
- Positive controls fire: a non-fictional phone shape gives `['phone']` and a non-registered email gives `['email']`.
- **Result: zero hits in the added lines.**
- Commit messages: the only hit is the `Co-Authored-By:` attribution trailer (the tool's no-reply address; not printed here) (5e11b6a6 msg:43, 0133874f msg:27, 30fc3379 msg:15; CLASS email, the campaign's standard trailer). No paths and no hosts.
- The commits' author identity is the one 948 commits on main already carry. I do not print its value.

**6. The facts the landing message may claim** (each re-derived above):
- Commits:
  - 5e11b6a654c1d45b96aa64de56d61bc178cb2c59 `169 11 packages/spine/tests/test_member_surface_floor.py`
  - 0133874f9412b0c54534083cda4abcae0ed51104 `8 3 web/src/FrontDoor.test.tsx`
  - 30fc3379ee2c4c7e8193274cc1f46a253396e099 `5 0 web/src/FrontDoor.fixture.tsx`
- Branch vs main: `+1190/-155, 15 paths`.
- Checker at 30fc3379: `Ran 4 tests in 0.010s` / `OK`. On main's tree: `FAILED (failures=2)`.
- Suite at 30fc3379: `Test Files  15 passed (15)` / `Tests  407 passed (407)`, 3 of 3. File: `Tests  31 passed (31)`, 10 of 10.
- Build at 30fc3379: exit 0, `✓ built in 106ms` (`dist/index.html 1.84 kB`, `index-Ddrg0xJx.css 16.46 kB`, `index-BjptqEdK.js 354.51 kB`).
- Sabotages: the tables in items 2 and 3. S-A to S-I and F1 to F3 are all red. P1 and P2 are refused by the suite only. P3 is refused by nothing (B1).

## BLOCKING

**B1. With this branch landed, nothing in the gate refuses hiding the production 911 line, and main's gate refuses the same sabotage today.**
- **What production shows.** In production `main.tsx`:8 and :12 pass `present = true`, so React draws no line. The only standing line a member sees is the static header's `<div class="safety-line">` at `web/index.html`:10-14, which holds both numbers and all three links.
- **The checker.** Its visibility walk covers the header and its ancestors only (`test_member_surface_floor.py`:257). Nothing below the header is examined.
- **The web suite.** FD-PM checks hidden, aria-hidden, display and visibility on the header element alone (`FrontDoor.production-mount.test.tsx`:18). `lineContract` (`FrontDoor.fixture.tsx`:99-106) checks the line's text, role, label and hrefs, but not whether it is visible. W-SH's `closest('[hidden],[aria-hidden="true"]')` (`FrontDoor.honest.test.tsx`:27) is aimed at the served `<main>`, not the header.
- **Measured on head: one attribute, every gate green.** P3, `hidden` on that div, gives checker `OK` and suite `Tests  407 passed (407)`.
- **Measured on main: the same sabotage is refused.** On main the production line is React's `<SafetyLine />`, and `hidden` on its div (main `web/src/SafetyLine.tsx`:10) turns main's suite red: `Tests  17 failed | 354 passed (371)`.
- **In a real browser (from reading, not measured).** `.safety-line` (`web/src/tokens.css`:55-61) sets no `display`, so the UA rule `[hidden]{display:none}` applies. The member would see only "DRAFT, not locked" and an empty status span.
- **Who caused it.** These three commits did not cause the hole: the revised checker only adds checks to main's, and main's checker also passes its own analogue. The hole is in what the branch as a whole lands. The production line moved into `index.html`, and neither this ruling-64 revision, which names that header "the unguarded 'always' line", nor any web test checks that the line inside it is visible.
- **Why it blocks.** It is a weakened gate on a life-safety property, measured on both sides. The two earlier doors judged f2c1efb4, which could not land (bypass door A1). This cure set is what makes the branch landable, so the regression reaches main through it.
- **The cure (for the orchestrator to dispatch, not me).** Extend the walk at :257 to every element on the path from the header to each required anchor, and to the anchors themselves. Or give FD-PM the same visibility assertion on `.safety-line` and its anchors. Either way, add a P3 witness seen red first. The checker route is a ruling-64 change and needs its own doors.

## Advisory

- **A1. The brief's "every count … unchanged and hard" holds for "unchanged", not for "hard".**
  - The four count assertions (FrontDoor.test.tsx:52, :63, :194, :195) are `expect.soft`, as at f2c1efb4. They fail the test (F2 is red on a soft count) but do not stop it.
  - The three new waits are hard.
  - The maker's report says "the waits are hard", which is accurate. The landing message should not say the counts are hard.
- **A2. Two prefix-regex gaps in the checker are held only by the web suite.**
  - P1: `|| true` after `useContext(StandingSafetyPresence)` passes :288 (checker `OK`). The suite refuses it, 14 red.
  - P2: `createRoot(document.body)` clears the static header, and no checker line binds the mount target (checker `OK`). The suite refuses it, 2 red (FD-PE, FD-PM).
  - From reading, not measured: the same prefix shape at :321 admits a suffix after `!== null`. The suite is gated (CI `web-tests` and `land.sh`), so these are not bypasses of the gate. Anchoring both regexes with `\s*$` or `;` is a one-line tightening.
- **A3. Two spellings the checker cannot see.**
  - P4 (measured, checker `OK`): an inline `<script defer>` before the header passes :269. `defer` does nothing on an inline classic script, so it blocks parsing. Low consequence.
  - From reading, not measured: React 19 (`web/node_modules/react` 19.2.8) accepts `<StandingSafetyPresence value={…}>` as a provider. The census regex `<StandingSafetyPresence\.Provider\b` at :307 does not see that spelling, and it reads only `.tsx` files. A new provider that claims presence would escape the census. In standalone renders the suite would likely refuse it, as with P1, but I did not measure that.
- **A4. F1's red is hidden behind the fixture's `finish()`.** Confirmed: the waitFor timeout is replaced by `every selected deliberate submission was exercised …`. The test is red at 2037ms. The pattern pre-exists for any hard failure in a test that queues two posts. A reader triaging a CI red would be misled about the cause.
- **A5. The deflection test is a disclosed widening.** Its site (:191) is beyond bypass door A5's named test. It has the same root and the same cure, and F3 shows it bites (2 red).
- **A6. The checker lands only with this branch.** Head's checker is red on main's tree, and main's checker is red on head's tree (item 2). The landing must be one landing; it cannot be split.
- **A7. No `Landing-Basis:` paragraph in any of the three commits.** Ordinary door A9 still applies to the landing commit.
- **A8. The fixture cure matches a11y's line for line.** The only difference is the `router` vs `r` identifier. It finishes ordinary door A3 and bypass door A4 for `FrontDoor.fixture.tsx`. The other stale-router files ordinary door A3 listed are not in this delta.

## Could not verify

- **The maker's root-cause instrumentation.** I did not re-run the 72-execution measurement or the forced-losing-order runs (a 3 ms busy microtask). My judgement in item 3 rests on reading ReportPage.tsx and on F1 to F3. My 10 file runs and 3 suite runs on W were green, but an idle machine did not reproduce the race for the maker either (0 of 20), so those runs cannot show the race is gone.
- **Real-browser effect of P3.** It is inferred from HTML's `hidden` semantics and from `tokens.css`:55-61. It was not observed in a browser.
- **Whether any other oracle row refuses P3.** The full oracle is forbidden to me. By `git grep`, the only other Python reader of `index.html` is `test_health_seam.py`, which writes its own fixture page (:112), not the real header.
- **`test_suite_integrity`.** Not run (the brief allows only the checker). By reading, the four test names are unchanged and there is no skip or expected failure. The new helpers (`_assert_the_always_line`, `_body`, `_Served`) are not `test_` names.
- **Other environments.** I did not run CI or Python 3.12; I ran 3.14.3 locally.
- **Disclosure: a write into W's ignored files.** My scratch run of **main's** web tree used a symlink to W's `web/node_modules`. Main's `vitest.config.ts` has no `cacheDir`; the branch adds `cacheDir: '.cache/vitest'`. So that run wrote `web/node_modules/.vite/vitest/da39a3ee5e6b4b0d3255bfef95601890afd80709/results.json` (892 bytes, 03:38) into W's ignored `node_modules`, and touched the empty `web/node_modules/.vite-temp/`. `git status` is unchanged. Removing them is the orchestrator's call.
- **Disclosure: a value printed to my own transcript.** I printed the three commits' author identity line once in my own tool output. It is a real address, the one main's history already carries. It is not in this report.

REFUSED
