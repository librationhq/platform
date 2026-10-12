# DOOR-FD1-a — the ordinary door over the FD-1 web branch f2c1efb4 (worker 4851)

*Disclosure by the hand: the door returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

---

# DOOR FD-1 (a), ordinary: worker 4851 on `claude/fd1-web-4848` @ f2c1efb4

**Report file: NOT SAVED.** I did not try to write `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-a-ordinary.md`. My harness tells sub-agents not to write report .md files, and my door walls say I write nothing in any worktree. This text is the whole report, for the root to save verbatim.

**Clock (read from `date`):** started 02:39:19 IST, ended 02:47:46 IST, Sun Oct 11 2026.

**Footprint:**
- I ran the web suite and the build in W, as the brief allows. They wrote only ignored files, and the build created one empty ignored directory, `W/web/node_modules/.vite-temp`, at 02:41.
- Every sabotage and probe ran in `<scratchpad>/4851/copy/web`. That copy came from `git archive f2c1efb4 web`, with per-entry module links like W's.
- At the end, `git -C W status --porcelain` printed nothing, HEAD is still f2c1efb431debadfdef78d843d85325b091e85de, and the launching worktree's status is unchanged from session start.

**Disclosures in the maker's report (`M-FD1-report.md`), re-derived first:**
- **What it did not do.** The two same-class sentences are untouched: the sending banner at ReportPage.tsx:196-197 and the queued banner at :229-230. The four sibling mount helpers are not cured. There is no real-browser run. It wrote no report file.
- **The four helpers.** I confirmed them with `git grep -n 'router\.update(\|r\.update(\|\.load()' f2c1efb4 -- web/src`. That finds web/src/FrontDoor.fixture.tsx:126, console/ConsoleShell.test.tsx:66, console/LateDisposition.test.tsx:81 and :107, and console/Ledger.test.tsx:381 and :412. Only a11y.test.tsx:56 has `await r.load()`.
- **The duplicate-send concern.** The client sends no idempotency key (ReportPage.tsx:93-96). See A5.

## Mandate 1: commit 1 equals FD1's web tree
- `git -C W rev-parse d4d2a3e8:web` printed `8391024da409486a968dec7ee2b22249700304c2`. `git -C T rev-parse 17aecbdb:web` printed the same `8391024da409486a968dec7ee2b22249700304c2`.
- `git -C W diff --numstat a2eed0dfb d4d2a3e8 | awk …` printed `+903/-143 13 paths`.
- The patches are identical. `git -C T diff f05c1bc6 17aecbdb -- web | shasum -a 256` and `git -C W diff a2eed0dfb d4d2a3e8 -- web | shasum -a 256` both print `25277a8dc1d6297b…`.
- Main's web/ did not move between FD1's base and this base: `git diff --stat f05c1bc6 a2eed0dfb -- web` printed nothing, exit 0.
- Nothing outside web/:
  - `git diff --name-status a2eed0dfb f2c1efb4 | grep -v $'\tweb/'` printed nothing (grep exit 1).
  - `git diff-tree -r --name-only` per commit showed no non-web path in any of the five.
  - The parent chain is linear: a2eed0dfb → d4d2a3e8 → a224c9e1 → 7863acb6 → 11306b25 → f2c1efb4.
- No sealed path is touched. `tools/session.py` SEALED (lines 108-121) holds no web/ path, and `web/.gitignore` is not the sealed root `.gitignore`.

## Mandate 2: the served help
**What `web/index.html` serves at HEAD:**
- The standing header (lines 9-17) sits outside `#root`, with `tel:911` and `tel:555-0199`.
- `#root` (lines 18-37) holds a `<main>` (lines 23-36) before the module script at line 38. The main has an h1, `tel:` links to 911, 555-0199 and 555-0100, guidance text, and `<small>DRAFT — not seated</small>`.
- Main's index.html was `<div id="root"></div>` plus the script.
- `dist/index.html` after the build keeps the same main (lines 25-38). The module script is in the head; module scripts run deferred.

**Probe P1: a real `new JSDOM(html)` with scripts disabled (runScripts unset), run in scratch:**
- "P1 main? true in #root? true in noscript? false"
- "P1 main before script? true"
- "P1 main tels ["tel:911","tel:555-0199","tel:555-0100"]"
- "P1 header tels ["tel:911","tel:555-0199"] header in #root? false"
- Main text: "If someone may be in danger Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers. This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo). DRAFT — not seated"
- **Keyboard.** All three anchors are in the tab order: tabIndex 0, no tabindex attribute, focus() succeeded, no hidden/aria-hidden/inert ancestor, display inline. For example: "P1 anchor tel:911 tabIndex 0 tabindexAttr null focused true hiddenAncestor false display inline". 555-0199 and 555-0100 print the same.

**The app replaces the served help rather than duplicating it:**
- main.tsx:10 calls `ReactDOM.createRoot(document.getElementById('root')!).render(...)`. That is createRoot, not hydrate, and React's first commit clears the container.
- Probe P2 (served body, then createRoot render) printed "P2 mains 1 root h1 App header tels ["tel:911","tel:555-0199"]".
- The maker's FD-PM assertion (production-mount test, line 40, `document.querySelectorAll('main')` toHaveLength(1)) checks the same thing with the actual main.tsx. `staticDocument()` (FrontDoor.fixture.tsx:107-116) loads the real index.html body first, and FD-PM is green in the suite.

**The ceiling, measured (P3, P4):**
- P3, the first render throws outside any boundary: "root children 0 served main present false root text "" header tels ["tel:911","tel:555-0199"]".
- P4, the app mounts, then throws on a later update: "P4 before: mains 1 App" became "P4 after: … root children 0 mains 0 header tels ["tel:911","tel:555-0199"]".
- So the maker's stated ceiling (index.html:21-22) holds. A root-level throw empties `#root`, the served help goes with it, and only the header's two numbers remain. See A1.

## Mandate 3: the receipts at HEAD
- **failed** (ReportPage.tsx:204-214): "We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now. DRAFT — not seated".
  - Both numbers are `tel:` links.
  - No "not received".
  - It holds on every failure path. At lines 98 and 101-103, a non-2xx reply, a bad body or a network error all show "could not confirm", which is true even when the server committed.
- **done** (ReportPage.tsx:215-223): "Received. Your report is on the record under reference {card_id.slice(0,8)}. Keep this reference for your records. DRAFT — not seated".
  - No named owner and no promised use or route for the reference.
- Both carry the DRAFT mark, and the ruling-201 ponytail comment sits at lines 201-203.
- **sending and queued are untouched.** With leading whitespace stripped and lines joined, the banner hashes are equal on main, at commit 1 and at HEAD: sending `7f47ce6bb1f42d78`, queued `63d8f9e60f5ef2ba`.
- **Both untouched sentences are still false:**
  - :196-197 says "If this page closes before confirmation, your report is NOT saved." The POST may already be committed when the page closes. This is words-file W-16.
  - :229-230 says "…it is saved, it is not lost, and it will be picked up." This is W-19, whose ground is "A queued report the machine destroys is never picked up" (C `exchange/WORDS-TO-SEAT-2026-10-01.md` line 10). I took that ground from the record and did not measure it.
  - Both are the next unit's scope.
- **The record agrees.** The settlement (C `exchange/SETTLEMENT-2026-10-01.md` line 30) names both old done sentences false. Ruling 201 (C `exchange/RULINGS_2026-09-30.md` line 468) lets owning units correct them to true drafts under the DRAFT mark.

## Mandate 4: the a11y cure, the suite and the build
**The cure.** `git diff 7863acb6 11306b25` adds 5 lines to `at()` in web/src/a11y.test.tsx (lines 52-56): a comment and `await r.load()` after `r.update(...)`, before `render`.

**FD-I is unchanged.**
- The FD-I body (19 lines from `it('FD-I:` to its closing `})`) has sha256 `75609c93b35c31b3…` at both 17aecbdb and HEAD (`cmp` exit 0).
- The whole-file diff from 17aecbdb to HEAD is only those 5 added lines.

**Runs in W:**
- `npm --prefix web test -- src/a11y.test.tsx`, exit 0: " Test Files  1 passed (1)" / "      Tests  29 passed (29)".
- `npm --prefix web test -- src/a11y.test.tsx -t "FD-I"`, exit 0: " Test Files  1 passed (1)" / "      Tests  1 passed | 28 skipped (29)".
- `npm --prefix web test`, exit 0: " Test Files  15 passed (15)" / "      Tests  407 passed (407)".
- `npm --prefix web run build`, exit 0: "✓ built in 112ms".

**Judgment: root cure, not a mask.** I read the installed `@tanstack/router-core` 1.171.15, `dist/esm/router.js`:
- At :89-95, `update()` swaps the history and re-parses `latestLocation`.
- At :114-119, the stores are created once (`if (!this.stores …)`).
- At :133, `stores.location` is set only when the basepath changes.

So matches stay stale until `load()` runs, which is the cause the maker measured. Loading before render removes that stale state. No assertion was changed and no request was filtered. The fixture's unexpected-request check is not loosened. A fresh router per test would be the other cure, but router.tsx:1-5 deliberately makes tests assert the real singleton.

One caveat, from my reading: the test's first frame is now a loaded frame. No a11y test asserts the first frame (each one waits for `main`), so I see no lost property.

## Mandate 5: attacks in scratch, `npm --prefix web test -- src/FrontDoor.honest.test.tsx`
Each change was applied once, with a replace-count of 1 asserted.
- Baseline, exit 0: "      Tests  3 passed (3)".
- S1, served `<main>` removed, exit 1: "→ a main landmark before any script: expected null not to be null" / "      Tests  1 failed | 2 passed (3)".
- S2, help wrapped in `<noscript>`, exit 1: "→ expected <noscript><main>…(4)</main></noscript> to be null" / "      Tests  1 failed | 2 passed (3)".
- S3, "Not received." put back before the new sentence (so the other assertions still hold), exit 1: "→ expected 'Not received. We could not confirm th…' not to match /not received/i" / "      Tests  1 failed | 2 passed (3)".
- S4, "A named person owns what happens next." appended to the done receipt, exit 1: "→ expected 'Received. Your report is on the recor…' not to match /named person|owns what happens next/i" / "      Tests  1 failed | 2 passed (3)".
- S5, "Use it if you ask about this report." appended beside the new sentence, exit 1: "→ expected 'Received. Your report is on the recor…' not to match /use it if you ask|ask about this rep…/i" / "      Tests  1 failed | 2 passed (3)".
- S5x, the exact old "Keep this reference. Use it if you ask about this report.", exit 1: "→ … to contain 'Your report is on the record under re…'" and "→ … not to match /use it if you ask|ask about this rep…/i" / "      Tests  1 failed | 2 passed (3)".
- Restored afterwards; `cmp` against the pristine copies printed nothing.

## Mandate 6: fictional data
I ran main's `packages/spine/pii.py` (copied to scratch, run with `python3 -I`) over every line of the 14 files at HEAD and over every added line of `git diff -U0 a2eed0dfb f2c1efb4`.
- `non_fictional_pii` found **0 hits**.
- `DIALLING_URI`: every `tel:` points at 911 or a 555-01xx number. The only two hits with no number are the CSS selector `a[href^="tel:"]` at web/src/FrontDoor.honest.test.tsx:28 and :71 (selector, no digits).
- Tokens on added lines: 911 ×22, 555-01xx ×18, fiction e-mail ×1.
- Across the 14 files: `git grep -o` finds 555-0100 ×7 and 555-0199 ×14. Both numbers are already on main (main's web/ has 555-0100 ×3 and 555-0199 ×5). A separate seven-digit scan found no number outside 555-01xx.
- E-mail: web/src/FrontDoor.fixture.tsx:57 and web/src/ReportPage.tsx:16 are both domain example.edu; the latter is on main.
- No real person or campus name; the institution-name scan found 0.

## Mandate 7: disclosure for a public pull request (14 files at HEAD)
- Absolute account paths, tilde paths, URLs, loopback or other hostnames, coordinates: **0**.
- Credential class: 3 hits, all false positives on the filename `tokens.css`: web/src/main.tsx:4, web/src/router.tsx:12, web/vitest.config.ts:34.
- E-mail class: the two example.edu lines in mandate 6.
- See A8 for one internal HTML comment that ships.

## Mandate 8: facts for the landing message
**Commits (each carries the trailer pair `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`):**
- d4d2a3e888071ab035db917085c224785b9a6fe0
- a224c9e10b45614c7089fcedfe2dd69cd9dcab61
- 7863acb69e432047ea3ca16f05253588b37a2b36
- 11306b25d5319487603344f7044377d7e0851e05
- f2c1efb431debadfdef78d843d85325b091e85de (branch head)

**`git diff --numstat a2eed0dfb f2c1efb4`, summed:** `+1011/-144 14 paths`.
- 1 0 web/.gitignore
- 29 1 web/index.html
- 1 1 web/src/EmergencyHelp.tsx
- 150 0 web/src/FrontDoor.fixture.tsx
- 74 0 web/src/FrontDoor.honest.test.tsx
- 53 0 web/src/FrontDoor.production-error.test.tsx
- 191 0 web/src/FrontDoor.production-mount.test.tsx
- 210 0 web/src/FrontDoor.test.tsx
- 124 60 web/src/ReportPage.tsx
- 129 9 web/src/SafetyLine.tsx
- 23 18 web/src/a11y.test.tsx
- 7 1 web/src/main.tsx
- 16 54 web/src/router.tsx
- 3 0 web/vitest.config.ts

**Suite and build:** " Test Files  15 passed (15)" / "      Tests  407 passed (407)", and "✓ built in 112ms".

**The new sentences, verbatim:** the served text exactly as P1 printed it in mandate 2, plus the failed and done receipts quoted in mandate 3.

## BLOCKING
**None.**

## Advisory
- **A1. A root-level throw still leaves only the header.** I measured it in P3 and P4: `#root` is emptied and the served help is removed. The maker disclosed this ceiling at index.html:21-22.
  - It is no worse than main, whose `#root` was empty.
  - The upgrade is a server-rendered help page, or a root-level error handler in main.tsx that restores the help.
- **A2. Focus loss when the app mounts (not measured; my reading).** A keyboard user focused on one of the served-main `tel:` links when React clears `#root` would lose focus to the body.
  - The header's links come first in DOM order and survive the mount.
  - FD-PM's startup focus check covers only the header anchor.
- **A3. The same stale-router pattern sits in four other test files**, at the lines listed in the disclosures section. Today they cause no failure. Carrying the a11y cure into them is the next unit's work.
- **A4. Two false sentences remain:** sending, ReportPage.tsx:196-197 (W-16), and queued, :229-230 (W-19). They are unchanged from main and are the next unit's recorded scope.
- **A5. Duplicate sends are possible but unmeasured.** "You can send them again" after a server-committed send may create a second report. The client sends no idempotency key (ReportPage.tsx:93-96).
  - The server has a content-keyed near-duplicate throttle (packages/spine/intake/damper.py:58, :812). I did not measure its effect on a resend.
- **A6. "To reach someone by phone" (ReportPage.tsx:209) hints that a person answers Facilities.** It is the same kind of claim the settlement objects to ("no presence measured"), though it is not a promise of ownership.
  - It sits under the DRAFT mark on demo numbers. Seating or striking it is the founder's call under ruling 201.
- **A7. Commit 1 swaps one of main's a11y tests for FD-I.** It replaces "the stranded page carries the line IN ITS OWN SUBTREE" with FD-I (FD1's "Instrument replacement").
  - That is a checker change carried in FD1's reviewed bytes.
  - I checked byte equality only. I did not re-judge the replacement's coverage; I read only that its standalone ErrorPage part asserts one banner plus lineContract.
- **A8. An internal comment ships to every visitor.** The `ponytail:` HTML comment at index.html:19-22 reaches dist/index.html:21-24. It holds no path and no secret, but it is an internal note in public bytes.
- **A9. No commit carries a `Landing-Basis:` paragraph.** The landing commit must carry one for `evals/check_landing.py`.
- **A10. The DRAFT mark is static.** The served help renders on any campus. The real-campus refusal ruling 201 describes needs WS-1's instrument, as the maker's ponytail comments say.
- **A11. Two marks now share one page:** "DRAFT, not locked" in the header and "DRAFT — not seated" by the sentences.

## Could not verify
- Real-browser behaviour. That covers the 2026-10-04 "unavailable" mode, where the entry returned 503 and the help page had `helpMainCount` 0 (run-r3 RESULT.json lines 30-37), now showing the served help; `tel:` dialling; and screen-reader output. Everything here is jsdom plus the built `dist/index.html`. Only the owed FD1 browser re-run can retire `observed-help-gap`.
- Whether FD1's 13 paths were reviewed. I verified byte equality with 17aecbdb only, not FD1's review record.
- The maker's red-before-green history. I saw only my own sabotages go red.
- W-19's ground (a queued report can be destroyed), taken from the words file.
- What a resend does on the server (A5).

SAFE
