# M-FD1 — the FD-1 web half onto main (worker 4848)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 234,778 tokens, 70 tool uses, 954 s.*

---

M-FD1 REPORT. Maker worker 4848, branch claude/fd1-web-4848, worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848. Clock: started Sun Oct 11 02:09:43 IST 2026, ended 02:24:37 IST (from `date`).

**Report file: NOT SAVED.** I did not try to write /Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/M-FD1-report.md. The harness tells sub-agents not to write report .md files and to return the report as text. This message is the whole report, for the root to save verbatim.

## Headline (two things are still red)
- Steps 1–3 are built and committed, and each witness was seen red before its change.
- **The full suite on the final tree is 1 failed | 406 passed.** The one failure is FD1's own FD-I test. It also fails at commit 1, before any change of mine.
- **`npm --prefix web run build` fails at `tsc`** on an unused import in FD1's reviewed `web/src/FrontDoor.test.tsx`. I fixed neither; both need a cure that you dispatch (see Open concerns).
- Nothing was pushed, as the brief said.

## Tip and commits
- Tip built on: a2eed0dfb42a3416b5ef437168285d245d555c81. `git -C "/Users/deepankerseth/Work/Libration AI Platform" rev-parse main` printed exactly that.
- Commit 1: d4d2a3e888071ab035db917085c224785b9a6fe0, "FD-1 web: the reviewed front-door safety line and help, byte for byte from the FD1 branch (13 paths)".
- Commit 2: a224c9e10b45614c7089fcedfe2dd69cd9dcab61, "FD-1 web: help is served before any script, and the receipt says only what is true".
- Both bodies end with the unbroken paragraph `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. `git log -1 --format='%(trailers)'` parses both lines on each commit.
- After commit 1, `git diff --numstat a2eed0dfb HEAD -- web` printed `+903/-143 13 paths`, as the brief required.
- Commit 2 alone (`git diff --numstat HEAD~1 HEAD`):
  - 20 1 web/index.html
  - 72 0 web/src/FrontDoor.honest.test.tsx
  - 2 0 web/src/FrontDoor.production-mount.test.tsx
  - 14 7 web/src/ReportPage.tsx
- `git diff --numstat a2eed0dfb HEAD` (whole branch), totalling `+1004/-144 14 paths` by awk:
  - 1 0 web/.gitignore
  - 29 1 web/index.html
  - 1 1 web/src/EmergencyHelp.tsx
  - 150 0 web/src/FrontDoor.fixture.tsx
  - 72 0 web/src/FrontDoor.honest.test.tsx
  - 53 0 web/src/FrontDoor.production-error.test.tsx
  - 191 0 web/src/FrontDoor.production-mount.test.tsx
  - 210 0 web/src/FrontDoor.test.tsx
  - 124 60 web/src/ReportPage.tsx
  - 129 9 web/src/SafetyLine.tsx
  - 18 18 web/src/a11y.test.tsx
  - 7 1 web/src/main.tsx
  - 16 54 web/src/router.tsx
  - 3 0 web/vitest.config.ts

## Files touched at HEAD: sha256 (first 16 hex) and line count, from `git show HEAD:<path> | shasum -a 256` and `wc -l`
- 91e8ab0617747a2d 4 web/.gitignore
- 945636a10c8c7889 40 web/index.html
- c24a35f61ae20927 23 web/src/EmergencyHelp.tsx
- 69971f95a8e42090 150 web/src/FrontDoor.fixture.tsx
- 12202a58f455e637 72 web/src/FrontDoor.honest.test.tsx
- f46b99a4aadcfbf9 53 web/src/FrontDoor.production-error.test.tsx
- a5f11df88e50db8e 191 web/src/FrontDoor.production-mount.test.tsx
- e0c5be8a4403842b 210 web/src/FrontDoor.test.tsx
- bb7e31a7d2532fa0 303 web/src/ReportPage.tsx
- fa4a06348e36c032 137 web/src/SafetyLine.tsx
- 045b864261d0af60 575 web/src/a11y.test.tsx
- 8f20baeda094060f 17 web/src/main.tsx
- 4cc86c86a575f344 79 web/src/router.tsx
- 1db2d49dbbc50cbd 36 web/vitest.config.ts

## Commands and their verbatim result lines
1. `git worktree add … -b claude/fd1-web-4848 a2eed0dfb…` printed "HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)".
2. `git diff --stat f05c1bc6 a2eed0dfb -- web` printed nothing (exit 0).
3. Step 1 copy. Each of the 13 paths was written with `git -C "$T" cat-file blob 17aecbdb…:<path>`. For each, `git hash-object` equalled the source blob id: 13 lines "ok <path> <blob>", no MISMATCH.
4. **The web tree is byte-identical to FD1's.** `git rev-parse 17aecbdb…:web` and `git rev-parse HEAD:web` both print 8391024da409486a968dec7ee2b22249700304c2.
5. Linking node_modules as the brief said: `ln -s …/web/node_modules …/fd1-web-4848/web/node_modules` exited 0, but `git status --porcelain` then printed `?? web/node_modules`.
   - The `node_modules/` rule matches directories only, and a symlink is not one.
   - As the brief said, I removed the link (`rm` exit 0, status clean again).
   - Instead I made `web/node_modules` a real directory holding one symlink per entry of main's installed modules: 111 links, leaving out `.vite` and `.vite-temp` so no cache is written into main's tree. `git status` stayed clean.
   - Lock files are identical (`cmp` exit 0).
   - Installed versions match the lock for vitest 4.1.10, jsdom 30.0.1, vite 8.2.0, react 19.2.8, @tanstack/react-router 1.170.18, axe-core 4.12.1.
   - Node v26.0.0, npm 11.12.1. No install, no network.
6. Step 1, `npm --prefix web test` (exit 1): " Test Files  1 failed | 13 passed (14)" / "      Tests  1 failed | 403 passed (404)".
   - FD1's 34 selected tests: 33 passed (31 FrontDoor.test, 1 FD-PM, 1 FD-PE). FD-I failed. Verbatim:
     "FAIL  src/a11y.test.tsx > the FAILURE paths — never rendered by any test until now > FD-I: not-found and standalone root-error each retain one standing banner
     AssertionError: unexpected requests remain visible even if caught by product: expected [ '1: GET /api/console/queue', …(2) ] to deeply equal []"
     Received: "1: GET /api/console/queue", "2: GET /api/console/send-posture", "3: GET /api/console/session/whoami". The failure is raised from src/FrontDoor.fixture.tsx:88 via dispose at src/a11y.test.tsx:369.
7. Diagnostic run, beyond the brief's count: `npm --prefix web test -- src/a11y.test.tsx` (exit 1) printed "      Tests  1 failed | 28 passed (29)". Same FD-I failure.
8. W-SH red, step 1 tree: `npm --prefix web test -- src/FrontDoor.honest.test.tsx` (exit 1) printed "→ a main landmark before any script: expected null not to be null" / "      Tests  1 failed (1)".
9. W-SH green, after the index.html change, run together with FD-PM and FD-PE (exit 0): "      Tests  3 passed (3)".
10. Sabotage for the added FD-PM assertion (static main moved outside #root) (exit 1): "AssertionError: expected <main><h1></h1> …(3)</main> …(1) to have a length of 1 but got 2" / "      Tests  1 failed | 1 passed (2)". Restored; sha256 945636a10c8c7889… again.
11. Sabotage for W-SH (help wrapped in `<noscript>`) (exit 1): "→ expected <noscript><main>…(4)</main></noscript> to be null" / "      Tests  1 failed | 2 passed (3)". Restored; sha256 945636a10c8c7889… again.
12. W-RW red, the old sentences present (exit 1): "      Tests  2 failed | 1 passed (3)".
    - done: "→ expected 'Received. Your report is on the recor…' not to match /named person|owns what happens next/i", plus the three toContain misses.
    - failed: "→ expected 'Not received. The send failed and thi…' not to match /not received/i", plus "→ expected [] to deeply equal [ 'tel:555-0100', 'tel:911' ]" and the toContain misses.
13. W-RW green (exit 0): "      Tests  3 passed (3)".
14. Step 4, `npm --prefix web test` (exit 1): " Test Files  1 failed | 14 passed (15)" / "      Tests  1 failed | 406 passed (407)". The only failure is FD-I, same message as in item 6. All 36 FrontDoor tests pass (3 honest, 1 FD-PE, 1 FD-PM, 31 FrontDoor.test).
15. Step 4, `npm --prefix web run build` (exit 1): "src/FrontDoor.test.tsx(2,15): error TS6133: 'fireEvent' is declared but its value is never read."
    - That is the whole tsc output, so my files type-check.
    - `vite build` never ran, because `tsc -b && vite build` stops at tsc.
16. Diagnostic, beyond the brief's count: `node web/node_modules/vite/bin/vite.js build web` (exit 0) printed "✓ built in 202ms".
    - dist/index.html holds 1 `<main>` and the hrefs tel:911, tel:555-0199 (header and main), and tel:555-0100.
    - It also holds "This page works without scripts." and "DRAFT — not seated".
    - dist stays ignored.
17. Final `git status --porcelain` is empty. The ignored leftovers are web/node_modules (the link dir), web/.cache, web/dist and web/tsconfig.tsbuildinfo. The launching checkout's status is unchanged from session start.

## The new sentences, exactly as rendered
**Served page** (web/index.html, inside `<div id="root">`, a `<main>` with an `<h1>`):
- "If someone may be in danger"
- "Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers."
- "This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo)."
- "DRAFT — not seated"
- 911, 555-0199 and 555-0100 are `tel:` links.

**Failed receipt:**
- "We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now. DRAFT — not seated"
- Both numbers are `tel:` links.

**Done receipt:**
- "Received. Your report is on the record under reference {first 8 of card id}. Keep this reference. Use it if you ask about this report. DRAFT — not seated"

**How it works.** React's first `root.render` clears the container, so the app replaces the served help rather than showing it alongside. The standing header outside #root keeps both numbers always.

## Ruling 201, quoted, and how I applied it
- Settlement, `exchange/SETTLEMENT-2026-10-01.md` line 98: "One words document; nothing waits; no real person reads an unseated word." (unit WS-1).
- Full text, `exchange/RULINGS_2026-09-30.md` line 468 (both in the claude-continuation-20260923 worktree): "Until you seat a sentence it renders only on a fictional campus under a DRAFT mark; on a real campus it cannot render and its capability stays off, listed on the activation sheet."
- `exchange/PRESUMED_RULINGS.md` has no row for ruling 201 itself. Its line 2240 keeps "R201's applicable unseated-word mark" separate from R147's "DRAFT, not locked".
- Applied: every sentence I changed or added renders beside "DRAFT — not seated". That is the mark the words file uses (`WORDS-TO-SEAT-2026-10-01.md` §1 heading; W-61).
- `ponytail:` comments name the ceiling: the mark is static text, and WS-1's instrument is the upgrade that refuses unseated words on a real campus.

## What the brief asked that I did not do, and why
1. **A single symlink for node_modules.** It left git status dirty, so I removed it as told. I used an ignored real directory of per-entry links instead (item 5).
2. **A green build.** The build fails at tsc on FD1's own bytes. I left FD1's reviewed file as it is; the cure is yours to dispatch.
3. **A green full suite.** FD-I fails, also before any change of mine. Not fixed; a cure is needed.
4. **Saving the report file.** Not attempted (see top).

Disclosed additions beyond the brief:
- One assertion added to FD1's reviewed FD-PM test (`expect.soft(document.querySelectorAll('main')).toHaveLength(1)` after mount). It was seen red under sabotage.
- A third `tel:` link (555-0100 Facilities, a demo number already on main) in the served help.
- Four extra runs: items 7, 10, 11 and 16.

## Open concerns
1. **FD-I is order-dependent, not tree-dependent.** It is the cure that is needed.
   - Established: the web tree equals FD1's (item 4). FD1 ran FD-I alone (their `run-incumbent-replacement/invocation.json`: `--testNamePattern "FD-I: …"`, result "Tests 1 passed | 28 skipped (29)"). Here it fails in the whole a11y file and in the full suite.
   - Not established (a hypothesis): the shared `router` singleton keeps the previous test's `/console` matches. The next mount briefly renders ConsoleShell, which fires the three console reads.
2. **The build is red.** `fireEvent` is imported and never used in web/src/FrontDoor.test.tsx line 2. The cure is a one-token edit to FD1's reviewed bytes.
3. **The done sentence follows the brief, but the record disputes it.** The brief asks for "use it to ask about the report"; `WORDS-TO-SEAT` row W-18 says "No route or channel accepts the reference." On main, `GET /api/reports/{report_id}` takes the full report id, not the 8-character card prefix shown. I made it conditional ("Use it if you ask…") and marked it DRAFT, but whether it is true is not established. It is for the founder to seat or strike.
4. **Same-class false sentences I did not touch.** The sending banner ("If this page closes before confirmation, your report is NOT saved") makes the same false non-receipt claim. The queued banner's "it will be picked up" is W-19 in the words file. Both are out of the brief's scope.
5. "You can send them again" may create a duplicate if the first send had committed.
6. **Ceiling (`ponytail:` in index.html).** If the app mounts and then fails at its React root outside the router's boundaries, only the header remains. A server-rendered help page is the upgrade.
7. **No real-browser check.** All evidence is jsdom plus the built dist/index.html. The FD1 browser journey re-run against this branch is owed, and only that run can retire `observed-help-gap`.
8. Two marks now appear on one page: R147's "DRAFT, not locked" in the header and R201's "DRAFT — not seated" by the sentences.

## Revert
Nothing was pushed, so leaving the branch unmerged is already a revert. For an append-only revert on the branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit a224c9e10b45614c7089fcedfe2dd69cd9dcab61 d4d2a3e888071ab035db917085c224785b9a6fe0`

Branch sha pushed: none (local head a224c9e10b45614c7089fcedfe2dd69cd9dcab61).

Logs are in the scratchpad: /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4848/ (step1-test.log, diag-a11y-file.log, wsh-red.log, wsh-green.log, sabotage-dup.log, wrw-red.log, wrw-green.log, sabotage-noscript.log, step4-test.log, step4-build.log, diag-vite-build.log).


---

*Cure report (the same maker, resumed), appended by the hand verbatim from its hand-back. Harness figures for the cure: 263,720 tokens, 23 tool uses, 345 s.*

M-FD1 CURE REPORT. Maker 4848; worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848; branch claude/fd1-web-4848. Built on a224c9e10b45614c7089fcedfe2dd69cd9dcab61, which was the branch head when I started (`git rev-parse HEAD`). Clock: 02:30:42 to 02:35:04 IST, read from `date`. Nothing pushed. This text is the whole report; I wrote no report file.

**Headline: all three cures are committed separately, each witness went red then green, and on the final tree the full suite and the build both pass.**
- Full suite: " Test Files  15 passed (15)" / "      Tests  407 passed (407)"
- Build: "✓ built in 109ms" (exit 0)

## Commits
- Cure 1: 7863acb69e432047ea3ca16f05253588b37a2b36, "FD-1 web: drop the unused fireEvent import so the build passes tsc". Numstat: `1 1 web/src/FrontDoor.test.tsx`.
- Cure 2: 11306b25d5319487603344f7044377d7e0851e05, "FD-1 web: the a11y mount loads the router's new location before rendering". Numstat: `5 0 web/src/a11y.test.tsx`.
- Cure 3: f2c1efb431debadfdef78d843d85325b091e85de, "FD-1 web: the done receipt promises no use the reference does not have". Numstat: `4 2 web/src/FrontDoor.honest.test.tsx`, `1 1 web/src/ReportPage.tsx`.
- `git log -1 --format='%(trailers)'` on each of the three commits prints the trailer pair `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `git diff --numstat a224c9e1 HEAD` (all three cures together):
  - 4 2 web/src/FrontDoor.honest.test.tsx
  - 1 1 web/src/FrontDoor.test.tsx
  - 1 1 web/src/ReportPage.tsx
  - 5 0 web/src/a11y.test.tsx
- Whole branch against main, `git diff --numstat a2eed0dfb HEAD` summed by awk: `+1011/-144 14 paths`.
- Files changed by the cures, at HEAD (sha256 first 16 hex, then lines):
  - 93ae852dac4e14e1 210 web/src/FrontDoor.test.tsx
  - 042de65734b46b5c 580 web/src/a11y.test.tsx
  - 6b31428a6171f64c 303 web/src/ReportPage.tsx
  - 29c6a65d1b09ef23 74 web/src/FrontDoor.honest.test.tsx
- The other ten files are unchanged since my first report (sha256 as listed there).

## Cure 1: the build
1. Red: `npm --prefix web run build` exited 1 with "src/FrontDoor.test.tsx(2,15): error TS6133: 'fireEvent' is declared but its value is never read."
2. Change: removed `fireEvent` from the import on line 2. It was the only use of that name in the file.
3. Green: the same command exited 0 with "✓ built in 103ms".
4. Once that error was gone, tsc printed nothing else, so there was nothing further to report or stop for.

## Cure 2: FD-I order-dependence
**The cause is confirmed by measurement, and it is in test setup, not product code.**

Runs before any change:
- FD-I alone, `npm --prefix web test -- src/a11y.test.tsx -t "FD-I"`: exit 0, "      Tests  1 passed | 28 skipped (29)".
- The whole file in order, `npm --prefix web test -- src/a11y.test.tsx`: exit 1, "      Tests  1 failed | 28 passed (29)". Same failure as before: "→ unexpected requests remain visible even if caught by product: expected [ '1: GET /api/console/queue', …(2) ] to deeply equal []".

What I read:
- `web/router.tsx`: one `createRouter` at module scope, exported as a singleton.
- The fixture's `dispose`/`finish` (FrontDoor.fixture.tsx lines 136–139 and 83–92): it only reports the requests it recorded, so it is not the cause.
- In the installed `@tanstack/router-core` `router.update`: a new history updates the location only. The stores are created once (`if (!this.stores …)`), so the old matches survive.
- In `Transitioner.js`: `router.load()` runs in a layout effect after the first commit, so that first commit renders whatever matches the router already holds.

Measurement, with temporary logging that I reverted with `git checkout --` (git status clean afterwards):
- In file order, just before FD-I's mount, the router held `{"location":"/console","matches":["__root__","/console"],"status":"idle"}`.
- The three unexpected reads came from the console components' own code:
  - `/api/console/queue` at console/Storm.tsx:208:5
  - `/api/console/send-posture` at console/ConsoleShell.tsx:527:5
  - `/api/console/session/whoami` at console/ConsoleShell.tsx:105:5 (via :125:19)
- Alone, the router held `{"location":"/","matches":[],"status":"idle"}`.

So the hypothesis holds: the shared router kept the previous test's `/console` matches, and the next mount briefly rendered ConsoleShell, which fired the three reads. Production builds the router once per page load, so this only arises when tests remount the same router. The root is the test's mount helper.

The cure: in `web/src/a11y.test.tsx`'s `at()`, `await r.load()` after `r.update(...)` and before `render(...)`, with a four-line comment naming the measurement. FD-I's assertions are byte-identical; nothing is filtered and nothing is loosened; no product code was touched.

Runs after the change:
- Whole file in order: exit 0, "      Tests  29 passed (29)".
- Full suite: exit 0, " Test Files  15 passed (15)" / "      Tests  407 passed (407)".

**The same pattern exists in four other mount helpers, which I did not touch.**
- Sites: `web/src/FrontDoor.fixture.tsx:126` (FD1's fixture `at`), `web/src/console/ConsoleShell.test.tsx:66`, `web/src/console/LateDisposition.test.tsx:81,107`, `web/src/console/Ledger.test.tsx:381,412`.
- One measurement on the fixture, with temporary logging, reverted. I counted mounts where the router held non-empty matches for a different path than the one being mounted. In `src/FrontDoor.test.tsx` (31 passed) there were 5:
  - `/ -> /emergency-help` (1)
  - `/emergency-help -> /` (2)
  - `/emergency-help -> /no-such-fd1-component-page` (1)
  - `/no-such-fd1-component-page -> /` (1)
- None of those 5 makes a test fail today: the stale pages fire only posture reads, which the fixture accepts.
- I did not measure the console sites. Applying the same one-line cure to these helpers is the next unit's scope, not this brief's smallest cure.

## Cure 3: the done receipt
1. Witness changed first. W-RW done now asserts `Your report is on the record under reference ${CARD.slice(0, 8)}. Keep this reference for your records.` and refuses `/use it if you ask|ask about this report/i`.
2. Red, `npm --prefix web test -- src/FrontDoor.honest.test.tsx`: exit 1, "      Tests  1 failed | 2 passed (3)". Arrows: "→ expected 'Received. Your report is on the recor…' to contain 'Your report is on the record under re…'" and "→ expected 'Received. Your report is on the recor…' not to match /use it if you ask|ask about this rep…/i".
3. Change in ReportPage.tsx. The done receipt now reads exactly: "Received. Your report is on the record under reference {first 8 of card id}. Keep this reference for your records. DRAFT — not seated"
4. Green, same command: exit 0, "      Tests  3 passed (3)".
5. **How I read "replace the third sentence".** I replaced both "Keep this reference." and "Use it if you ask about this report." with your one sentence. Replacing only the second would have printed "Keep this reference." twice. The witness's contiguous assertion refuses that duplicate.

## Final tree (f2c1efb4)
- `npm --prefix web test`: exit 0, " Test Files  15 passed (15)" / "      Tests  407 passed (407)".
- `npm --prefix web run build`: exit 0, "✓ built in 109ms".
- `git status --porcelain` is empty. The only leftovers are ignored: web/node_modules (the directory of links), web/.cache, web/dist and web/tsconfig.tsbuildinfo.

## What I did not do, and why
- **The two same-class false sentences are untouched, as you instructed; they are the next unit's scope.**
  - The sending banner, ReportPage.tsx:197: "…your report is NOT saved."
  - The queued banner, ReportPage.tsx:230: "…and it will be picked up."
- **The four sibling mount helpers are not cured** (see Cure 2); the brief asked for the smallest cure, and FD-I goes through the a11y helper.
- **Runs beyond the brief's list:**
  - Two temporary-logging measurement runs (the a11y file in order, and FD-I alone).
  - One fixture measurement run of `src/FrontDoor.test.tsx`.
  - One extra build after cure 3, on the final tree.
  - All logging edits were reverted before any commit.

## Revert
Append-only, on the branch: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit f2c1efb431debadfdef78d843d85325b091e85de 11306b25d5319487603344f7044377d7e0851e05 7863acb69e432047ea3ca16f05253588b37a2b36`

Branch sha pushed: none. Local head is f2c1efb431debadfdef78d843d85325b091e85de.

Logs are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4848/: cure1-build-red.log, cure1-build-green.log, cure2-fdi-isolated.log, cure2-file-red.log, cure2-diag-file.log, cure2-diag-isolated.log, cure2-file-green.log, cure2-diag-fixture.log, cure2-suite-green.log, cure3-red.log, cure3-green.log, final-suite.log, final-build.log.


---

*Cure-2 report (the same maker, resumed after the two doors), appended by the hand verbatim from its hand-back.*

M-FD1 CURE-2 REPORT. Maker 4848; worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848; branch claude/fd1-web-4848. Built on f2c1efb431debadfdef78d843d85325b091e85de (the branch head at the start). Clock from `date`: 03:00:42 to 03:24:11 IST. Nothing pushed. I read both door reports whole before changing anything. This text is the whole report; I wrote no report file.

**Headline: all three cures are committed separately, each seen red first.** On the final tree (30fc3379):
- The checker module passes: "Ran 4 tests in 0.012s" / "OK".
- The full web suite passes: " Test Files  15 passed (15)" / "      Tests  407 passed (407)".
- The build passes: "✓ built in 111ms".

**The flake did not reproduce on an idle machine** (0 of 20 file runs, 0 of 10 suite runs). I established its root by instrumentation and by forcing the losing order deterministically (details under cure 2).

## Commits
1. 5e11b6a654c1d45b96aa64de56d61bc178cb2c59, "checker: the member-surface floor reads the served header as the "always" line (ruling 64)". Numstat `169 11 packages/spine/tests/test_member_surface_floor.py`. Committed alone, with the body the brief asked for.
2. 0133874f9412b0c54534083cda4abcae0ed51104, "FD-1 web: the focus tests await the focus, not the text that precedes it". Numstat `8 3 web/src/FrontDoor.test.tsx`.
3. 30fc3379ee2c4c7e8193274cc1f46a253396e099, "FD-1 web: the FD1 fixture's mount loads the router's new location first". Numstat `5 0 web/src/FrontDoor.fixture.tsx`.

- Each commit's trailers parse to `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- The whole branch against main (`git diff --numstat a2eed0dfb HEAD`, summed) is `+1190/-155 15 paths`. The only path outside web/ is the one checker file.
- sha256 (first 16 hex) and line counts at HEAD:
  - `150cf6038325f442` 464 packages/spine/tests/test_member_surface_floor.py
  - `851d5361fc5a6328` 215 web/src/FrontDoor.test.tsx
  - `af9366d048d98ce2` 155 web/src/FrontDoor.fixture.tsx

## Cure 1: the oracle checker (bypass door A1), ruling 64
**Red first, on the branch.** The command was `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_member_surface_floor -v`. I ran it from the worktree root through `python3 -c` with `os.chdir`, so that no `cd` sat in a command chain. It exited 1 with "Ran 4 tests in 0.004s" / "FAILED (failures=2)":
- the root-route test: "AssertionError: '<SafetyLine' not found in '() => <SafetyFrame><Outlet /></SafetyFrame>'";
- the Stranded test: "'<SafetyLine' not found in '{ return ( <SafetyFrame> …"

**No database is needed:** the module only reads files.

**What the old test protected.** The root route's component, and Stranded's body, each had to render the token `<SafetyLine` at brace depth 0, with no guard in front of it.

**What the revision protects.** One helper, `_assert_the_always_line`, is called by both tests. So neither test passes on the frame's name alone. It checks:
1. **The served header.** `web/index.html` is read from disk and parsed with the standard library's HTML parser. It must contain exactly one `#standing-safety` header, as a direct child of `<body>`. That keeps it outside `#root`, `<noscript>` and `<template>`. It must also have:
   - no hidden, inert, aria-hidden, display:none or visibility:hidden on it or any ancestor;
   - no blocking script before it;
   - links to tel:911, tel:555-0199 and /emergency-help;
   - the text 911 and 555-0199.
2. **The frame, rendered unconditionally.** The root component and Stranded's body must render `<SafetyFrame` at depth 0. This is each test's own assertion.
3. **The frame's one guard.** SafetyFrame must render `<SafetyLine` behind exactly one guard, `{!present && (...)}`, and:
   - `present` must be `useContext(StandingSafetyPresence)`;
   - the context must default to `false`;
   - the only providers in non-test `.tsx` files must be the frame's own and main.tsx's;
   - main.tsx's value must be `document.getElementById('standing-safety') !== null`.

The test count is unchanged at 4. I read `test_suite_integrity`: it checks only that every defined test method is collected. I did not run it.

**Green after:** exit 0, "Ran 4 tests in 0.010s" / "OK".

**Sabotages, each in a fresh scratch copy** (`scratchpad/4848/tools/sabotage_checker.py`). The baseline copy gave "Ran 4 tests in 0.006s / OK". Every sabotage turned the checker red:

| Sabotage | Result |
|---|---|
| S-A: static header removed from index.html | FAILED (failures=2): "0 != 1 : the served page has no standing header …" |
| S-B: frame removed from Stranded | FAILED (failures=1): "'<SafetyFrame' not found in …" |
| S-C: guard changed to `{false && (` | FAILED (failures=2): "the frame's line is not behind `{!present && (` …" |
| S-D: main.tsx `value={true}` | FAILED (failures=2): regex on getElementById did not match |
| S-E: `createContext(true)` | FAILED (failures=2) |
| S-F: header moved inside #root | FAILED (failures=2): "['html', 'body', 'div'] != ['html', 'body']" |
| S-G: header wrapped in `<noscript>` | FAILED (failures=2): "['html', 'body', 'noscript'] != ['html', 'body']" |

## Cure 2: the flaky test (bypass door A5)
**Counts before the cure, on an idle machine:**
- `npm --prefix web test -- src/FrontDoor.test.tsx` ×20: 20 of 20 exited 0, with 0 failures.
- `npm --prefix web test` ×10: 10 of 10 gave "Tests  407 passed (407)".

**Under load.** I ran 12 parallel copies of the file in a scratch archive of HEAD, 13 times; each test therefore ran 156 times.
- "FD-C returned true … focus once" failed once, at lines 48–49, with the door's exact symptoms: "expected <body>… to be <div id="report-status" …>" and "expected "focus" to be called 1 times, but got 0 times".
- The sibling "FD-C StrictMode deflection focuses guidance and seals once for a report" failed twice, at lines 186 and 190: "expected <body>… to be <h1 tabindex="-1">" and "expected +0 to be 1".
- All three reds came in the first three runs. A further 10 runs with the cache cleared before each were all green.

**Where the product moves focus:** ReportPage's passive effect `useEffect(() => { if (completion > 0 && …) statusRef.current?.focus() }, [completion, state])`. The Deflection component's heading focus and its seal POST are also passive effects.

**How the test observed it:** `waitFor(text contains 'Received.')`, then an instant check of `activeElement` and the call count. RTL's `asyncWrapper` (pure.js:83–103) resolves `waitFor` on the DOM mutation and then drains with `setTimeout(0)`. React's scheduler runs its next task through `setImmediate`, with a 5 ms frame (scheduler.development.js:210–218).

**The root, measured.** I instrumented the 12 copies and ran them 6 times (72 executions):
- At the moment the text first became visible: "focus calls=0 active=false" in 72 of 72.
- After the drain: "focus calls=1 active=true" in 72 of 72.

So the test read focus before the effect that moves it, and passed only when RTL's drain lost the race to React's scheduler. The product itself is deterministic.

**Forced losing order.** In scratch only, a 3 ms busy microtask ran after the drain timer was scheduled:
- original target test: red 5 of 5, with the door's symptoms at the same assertions;
- cured target test: green 5 of 5;
- original deflection test, both variants: red 5 of 5;
- cured deflection test: green 5 of 5.

**The cure, in the tests' observation.** At three sites, the instant `expect.soft(document.activeElement).toBe(…)` became `await waitFor(() => expect(document.activeElement).toBe(…), { timeout: 2000 })`. The exact counts follow unchanged: focus 1, then focus 2, and the seal 1 or 0. No retry, skip, sleep or looser count; the waits are hard.

**The cured tests still bite** (scratch sabotages of the product):
- F1, focus removed: red.
- F2, focus called twice: red, "expected "focus" to be called 1 times, but got 2 times".
- F3, deflection heading focus removed: both variants red.

**After the cure:**
- The file alone ×20: 20 of 20 gave "Tests  31 passed (31)".
- The suite ×5: 5 of 5 gave "Tests  407 passed (407)".

## Cure 3: the fixture (bypass door A4, ordinary door A3)
- Change: `await router.load()` after `router.update(...)` in `FrontDoor.fixture.tsx`'s `at()`, with the same four-line comment as in a11y.
- Red first, with temporary logging before render over `src/FrontDoor.test.tsx` and `src/FrontDoor.honest.test.tsx` ("Tests  34 passed (34)"): 32 mounts, of which 5 started stale:
  - "/ from /emergency-help" ×2
  - "/ from /no-such-fd1-component-page" ×1
  - "/emergency-help from /" ×1
  - "/no-such-fd1-component-page from /emergency-help" ×1
- After: 0 of 32 stale. I removed the logging before committing.
- Suite after: "Tests  407 passed (407)". The file alone ×5 after the fixture change: 5 of 5 gave "Tests  31 passed (31)".

## What I did not do, and why
- **Left untouched as instructed:** the two false sentences (sending at ReportPage.tsx:196-197, queued at :229-230), which are the next unit's scope; the console test helpers; and everything outside web/ except the one checker file.
- **The deflection test is a disclosed widening.** I cured it beside the named test because it has the same root, and I measured it red under load and under the forced order.
- **Not run:** `test_suite_integrity` and every other Python module, because the brief allowed only the checker.
- **Extra scratch runs:** the load runs, the instrumented runs, the forced-order runs and the sabotage runs.

## Open concerns
- **The checker needs its own three doors.** It is a checker change under ruling 64, and the brief named no doors for this revision.
- **The revised checker passes only with this branch's bytes.** Main has no static header, so the module travels with this branch.
- **The cascade is out of reach.** The checker is a source scan and cannot see CSS from stylesheets. FD-PM's `getComputedStyle` checks cover that at jsdom level.
- **F1's red is masked.** When the product's focus is removed, the hard `waitFor` times out, and the fixture's `finish()` in `finally` throws "every selected deliberate submission was exercised", which hides the timeout message. The test is still red. This masking already existed in the file for any hard failure mid-test.
- **No real-browser run.** The `observed-help-gap` browser re-run is still owed.

## Revert
Append-only, on the branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit 30fc3379ee2c4c7e8193274cc1f46a253396e099 0133874f9412b0c54534083cda4abcae0ed51104 5e11b6a654c1d45b96aa64de56d61bc178cb2c59`

Branch sha pushed: none. Local head is 30fc3379ee2c4c7e8193274cc1f46a253396e099.

Logs are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4848/:
- cure 1: cure4-checker-red.log, cure4-checker-green.log, and the sab-checker/ copies;
- cure 2: flake-before/, load-before-1..13.log, load-diag-1..6.log, cold-before-1..10.log, race-1..5.log, race-defl-1..5.log, focus-sab-F1..F3.log, flake-after/;
- cure 3: cure6-probe-before.log, cure6-probe-after.log, cure6-suite.log, cure6-file-1..5.log;
- final tree: final2-checker.log, final2-build.log.
