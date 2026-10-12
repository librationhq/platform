# INV-D — Phase 1 scope, the accessible-reporting front, and units buildable now (worker 4840)

*Disclosure by the hand: the investigator returned this report as its hand-back text and wrote no file, saying its harness forbids report files. Extracted by script from the agent's own transcript and saved verbatim by the accountable hand on 2026-10-11, unedited below the rule. Harness figures for the run: 311,637 tokens, 88 tool uses, 1131 s.*

---

# INV-D — Phase 1 scope, the accessible-reporting front, and units buildable now

*I'm a report-only investigator (Opus 5.5). I changed nothing, ran no tests, started no container, did no fetch, and did not run `tools/session.py`. Clock: `date -u` gave 2026-10-10 20:22:44 UTC, which is 2026-10-11 IST. Paths are written with `~` for the home directory, because records door 4537 treats an account name inside a path as person-data.*

**Save status: not attempted.** I have no Write tool. The harness tells sub-agents not to write report files, and writing one through a shell heredoc would route around that. Please save this text yourself, byte for byte.

**Trees** (each confirmed with `git rev-parse HEAD`):
- **M** — main worktree `~/Work/Libration AI Platform` at `a2eed0dfb42a3416…`, clean.
- **T** — `~/.codex/worktrees/ed40/…` at `820f50b88…`, branch `codex/fd1-front-door-20261002`.
- **C** — `~/Work/.libration-platform-worktrees/claude-continuation-20260923` at `e884b36e9…`.
- **FD1c** — `…/fd1c-native-reporting-20261005` at `afb178b5…`.
- **WF** — `…/fd1c-witness-fixture-20261005` at `1e3b3ace…`.
- **WS** — `…/l12-authority-integration` at `d622f77d…`.

**Disclosures.**
- Two of my read-only commands began with a `cd` (one into M, one into /tmp). Neither wrote anything. It is still the E-3 class of mistake, so I'm naming it.
- No search printed a line from a walled path.
- No key or person-data was printed.

---

## A. The ledger on main

**The instrument.** It is `packages/spine/tests/test_capability_ledger.py` reading `exchange/CAPABILITY_LEDGER.md`.
- The state vocabulary is closed (`STATES` at :214, plus `SCOPE-PHASE-n` and `SUPERSEDED→id`).
- **GREEN** needs four things (ledger :67-73; test rule 6 at :26-28 and :668-690):
  - a mechanism that exists;
  - an E\*/carve-out witness that is not `HEDGED`;
  - a measured floor, or `n/a`;
  - tracked door evidence that shows each witness module run green (rule 13, :51-53).
- **AMBER** means partly built (:74-80). **RED** means the mechanism is `—` (:81). **WAITS-FOUNDER** is allowed only on the 13 pinned gaps (:82).
- There is **no COULD-NOT-JUDGE state**. A door's could-not-verify keeps a row AMBER ("the hedge is never promoted", ledger :91).
- The instrument has two ceilings:
  - Whether a witness is in E\* is a door's reading, not machine-checked (test :137-140).
  - It checks that the columns show a ground for leaving RED, not that the ground is true (:173-182).

**How I counted.**
- The instrument's read-only command prints the counts (`python3 -m packages.spine.tests.test_capability_ledger`, `__main__` at :1268-1272). I did **not** run it: it imports app code (`test_console_route_guard`, :199), and the brief said run no tests.
- Instead I parsed the table with a stdlib script, `python3 -I <scratch>/rows.py exchange/CAPABILITY_LEDGER.md`, which imports nothing from the repo.
- Result: 212 rows, 0 malformed. GREEN 59 · AMBER 60 · RED 63 · WAITS-FOUNDER 12 · SUPERSEDED 1 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3.
- That is identical to the committed `## Counts` block (ledger :103-120). Rule 8 (test :33-35) makes the oracle refuse any difference between the two.

**Definition of a "P1 row" here.** Main's ledger has **no P1/ACT/EXAM/LATER tier column**. Those tiers exist only in the settlement (C `SETTLEMENT-2026-10-01.md:61`, PR-193) and would arrive with the LED-1 re-cut (C :77, :133), which is another investigator's lane.
- So **P1 = every row whose state is not SCOPE-PHASE-n: 195 = 212 − 17**.
- Split: GREEN 59 + AMBER 60 + RED 63 + WAITS-FOUNDER 12 + SUPERSEDED 1 = 195.
- The full table is at the end.

**Four facts about how current that status is.**
1. The ledger file has not changed since `f05c1bc6` (`git log -- exchange/CAPABILITY_LEDGER.md`).
2. The DL1 matrix landed on main at `a2eed0df`, but by its own record "NAMED_CONDITIONS=() and G-A3 RED/UNMEASURED remain" (`evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md:37`).
3. The settlement says four GREEN rows are overstated, and that "51 of 59 GREEN cite one local run at a non-main tree" (C `SETTLEMENT:77`, PR-209).
4. All 72 `ac` rows carry floor `UNMEASURED`, from my parse of (class, floor).

**Not Phase 1 on main: the 17 SCOPE rows** (ids and statements are listed under the table).
- Phase 2: I-9, I-12, I-13, SC-P2.sso, .cmms-live, .sis, .reach, .redaction-eval, .criteria-v2, .graph-pipeline, .hecvat-vpat, .threat-model.
- Phase 4: SC-P4.kill-drill, .live-delivery.
- Phase 5: SC-P5.wedges, .perception, .multilingual.
- **ACT and EXAM units have no rows on main.**
  - ACT: PG-1, VC-1, PO-1, KY-1, LG-1, AV-1, EX-2, SEC-7, ACT-0, ACT-1, PRES-1, JC-1 (C `SETTLEMENT:161-162`, :63).
  - EXAM: LED-1, HON-1, CP-2b, CP-3, WIT-1, INS-1, STR-1, CG-1, EVA-1, BOOT-13, HYG-1, REC-1 (:133, :159-160).
  - LATER: LL-1 and "the seventeen later-phase rows" (:163).

## B. The sixteen floors

**Sources.**
- The floors file `exchange/MERGED_FLOORS_PROPOSAL.md` gives the merged floor per AC (:53-68). It does not give a one-line statement of each AC, so the statements below come from the ledger's AC rows (:137-152).
- The floors' text is hash-pinned (`evals/check_pins.py:25-29`, :294-295, `FLOORS_SHA256`). The pin guards the text; it measures nothing.

**No measurement exists anywhere.**
- `git ls-tree -r --name-only main -- evidence/floors | wc -l` → **0**.
- The ledger's floor rule refuses any measured value that has no dated record there (test :570-591).
- I searched for a floor-run instrument with `git grep -l -i floor -- 'tools/*.py' 'evals/*.py'`. It found check_pins.py (the pin), check_record.py (a quote-length "floor", :54-66), run_evals.py (gate comments, :91-119) and statespec_shards.py (a timing note, :148). **None measures an AC floor.**

| AC | Statement (ledger line) | Merged floor (floors line) | What exists on main toward it | Recorded measurement |
|---|---|---|---|---|
| 1 | Loop reaches `resolved` + `protect_complete`, judged by the shipped verifier in a separate process (:137) | 8 scenarios, ≥30 clean runs, 0 flakes, + D-057/D-059 legs (:53) | loop and journey tests; generator absent (G-A1-a RED :158) | none |
| 2 | No dispatch without approval at the three locks (:138) | 54 + 18 negatives, 200×2 races (:54) | epoch witnesses; matrices absent (G-A2-c :162) | none |
| 3 | Delivery states never coerce upward (:139) | full pair matrix + 1,000 sequences per channel + 12 named conditions (:55) | `test_delivery_receipt_matrix.py` (landed a2eed0df); conditions empty (INTEGRATION.md:37) | none |
| 4 | Emergency redirect, sealed deflection, hold until a named human confirms (:140) | ≈40 traces (:56) | partial witnesses; matrix absent (G-A4-d :168) | none |
| 5 | Model-down landing within 5 s (:141) | 200 runs, ≤5.0 s each (:57) | timed in isolation only; campaign is WAITS-FOUNDER (G-FM-1 :218) | none |
| 6 | Golden set in CI, 179 of 824 authored (:142) | 824 cases + grading law (:58) | `grade()` partial (G-A6-a :169) | none |
| 7 | Accessibility by task completion (:143) | 50-row matrix, 72 manual runs, 4 AT pairs, 6 profiles, CDC ≥90, one-bar network (:59) | readability test + jsdom axe; no AT run; G-A7-a/b/c RED (:172-174), G-A7-d WAITS-FOUNDER (:175) | none |
| 8 | The full oracle including the six GATE_CHECKS (:144) | 24 meta-tests + 1,440-case injection corpus (:60) | 4 gates wired, 2 waived; meta-suite absent (G-A8-a :176) | none |
| 9 | As-of query (:145) | 1,000 histories, 5,024 matches, 23P01 leg (:61) | nothing (RED) | none |
| 10 | Mid-fan-out crash replay (:146) | 3,000 kills + CMMS race + 15-minute window (:62) | create-lease test only (G-A10-d RED :184) | none |
| 11 | Property suites (:147) | 20 classes, 2,000 per property in CI / 20,000 at signoff (:63) | 24 examples per property, shortfall pinned | none |
| 12 | Throughput + withholding/substitution detection (:148) | 2,000 ev/s × 60 min + contention + anchor ≤5 min + 342 fixtures (:64) | tamper refusals; G-FM-2 WAITS-FOUNDER (:219), G-FM-3 RED (:220) | none |
| 13 | Unanchored appeal, departed member, post-shred honesty (:149) | 120-case matrix (:65) | nothing (RED) | none |
| 14 | Emergency floor without the model (:150) | 2,400 utterances in 12 lanes + operational legs (:66) | 2 of 12 lanes, 28 of 2,400 | none |
| 15 | Worst-night composition (:151) | 3×11×16 boundary runs + 120 randomized replays (:67) | model check; harness absent (G-A15-f :202) | none |
| 16 | Reporter shield end to end (:152) | registry matrix + 100+100 + retro-elevation 100/100 + backup-30 + schema proof + leak scan (:68) | read half only; G-A16-a RED (:203) | none |

**Holds on the floors.**
- Thirteen floor units wait on act 3: the founder publishes `FLOOR-ENUMERATIONS.md` (C `SETTLEMENT:197`).
- The timed and load floors run on the pinned small box (floors amendment :108-113).

## C. Accessible reporting (FD1 and FD1c)

**Naming hazard.** The settlement's **FD-1** is D-03 (the no-script `tel:` safety line) plus D-04 (an age bound on the claim order), in lane M (C `RULINGS_2026-09-30.md:452`; `SETTLEMENT:134`). FD-2 (SMS idempotency, needs a migration) and FD-3 (the queued reporter's reference) are separate. **FD-1c** is "explicitly added front-door subplan; P1": submission must work when scripts never load (C `PRESUMED_RULINGS.md:2062`). The Codex branch called "FD1" implements the D-03 web half only. **I did not establish where D-04 stands.**

**What main serves today: no reporting at all without JavaScript.**
- `web/index.html:8-11` is only `<div id="root">` and a module script. There is no `<noscript>`, no form `action`, and no static safety line.
- `web/src/ReportPage.tsx:62-82` and :124 submit by `onSubmit` → `preventDefault` → `fetch` JSON.
- The SPA catch-all returns `index.html` for every non-machine path (`packages/spine/api/app.py:1625-1654`).
- On a rejected fetch the page says "**Not received.** The send failed" (ReportPage.tsx:153-158), although the server may have committed the report. C's inventory calls this an overclaim of what the server knows (`CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md:197`).
- The receipt banner says "A named person owns what happens next; you can ask about this report with that reference" (:163-166). The settlement names both as false sentences a person reads (C `SETTLEMENT:30`).
- **Main does already have native, script-free forms:** `/stop-email/{token}` (app.py:1424-1441, `<form method=post>`) and the ride-back page (`ride_back.py:835`; app.py:1345-1381). These are the pattern for no-JS pages.

**What the branches built.**
- **FD1**, T at `17aecbdb`, not on main (`merge-base --is-ancestor` fails). It changes 13 web paths (`git -C T diff --name-status f05c1bc6 17aecbdb -- web packages tools evals db`):
  - modified: `.gitignore`, `index.html`, `EmergencyHelp.tsx`, `ReportPage.tsx`, `SafetyLine.tsx`, `a11y.test.tsx`, `main.tsx`, `router.tsx`, `vitest.config.ts`;
  - added: `FrontDoor.fixture.tsx`, `FrontDoor.test.tsx`, `FrontDoor.production-mount.test.tsx`, `FrontDoor.production-error.test.tsx`.
  - Its `index.html` puts a static header with `tel:911`, the demo campus-safety number and an "Is this an emergency?" link before `#root`.
  - It keeps the overclaiming sentences: 17aecbdb `ReportPage.tsx:203` and :211-213.
- **FD1c**, `afb178b5`. Note that the brief's two-dot diff shows 147 files, because the branch is based on `f05c1bc6`; its own changes come from the three-dot `git diff --name-status a2eed0dfb...afb178b53 -- . ':!exchange' ':!evidence'`. That gives **17 paths, +2061/−313**: FD1's 13 web paths plus app.py (M), `api/member_front_door.py` (A), `intake/damper.py` (M) and `intake/web_attempts.py` (A).
  - It adds a native help page, entry, form, submission and protected-receipt routes; idempotent attempts; and a 409 on a changed body after commit (FD1c `HANDOFF.md:15-18`; `HANDOFF-R2.md`; `HANDOFF-R3.md`).
  - **It needs a migration:** "`member_web_attempts.sql` is an unnumbered additive migration draft … Root must allocate a migration slot" (HANDOFF.md:19), and "The migration slot remains unallocated and root-owned" (HANDOFF-R3.md:41).
  - **Everything is UNRUN beyond source parse and compile** (HANDOFF-R3.md:39-41).

**Component tests.**
- **34 selected jsdom tests** passed at T: 31 in FrontDoor.test + 1 production-mount + 1 production-error + 1 a11y "FD-I" test, with 28 other a11y tests skipped by the name filter.
  - Source: per-run `vitest.json` (`numTotalTests`/`numPassedTests`), and `PRODUCT-CHECKPOINT.md:19` in T `exchange/fd1-web-product-verification-r2-2026-10-02/`.
  - Commands, from `run-*/invocation.json`: `node web/node_modules/vitest/vitest.mjs run src/FrontDoor.test.tsx --config web/vitest.config.ts --configLoader native --pool=forks --maxWorkers=1`, and the same for the other three files (a11y with `--testNamePattern "FD-I: …"`).
  - History: the baseline was 22 of 34 passing and the first product 27 of 34 (:5).
  - Limits, in its words: "These are jsdom selections. Axe color-contrast remains incomplete" (:21).
- **FD1c witnesses** are not under `packages/spine/tests`, so the gate does not run them.
  - WS `…/witnesses/fd1c-complete-native-2026-10-04/test_fd1c_native.py` holds "19 methods: two incumbent … and 17 future", with "97 named schedules plus one cross-tenant MAC peer" (HANDOFF.md:14-15).
  - WF adds 11 more `def test_` (cleanup 2, owned_operation 2, recovery 5, setup 1, source_material 1), counted with `grep -c "    def test_"`.
  - Status is `"IN_PROGRESS_ALL_UNRUN"` (WF COVERAGE.json). C's inventory says "five mock custody controls passed" (:691); that is a claim I did not verify.
  - One incumbent red was observed: the served page has no native POST form with a narrative field (WS HANDOFF.md:42-46; FD1c HANDOFF.md:9).

**The thirteen families** (C `CODEX-FD1C-R249-COMPLETE-PLAN-R2-2026-10-04.md:170-182`; method map in WS `MANIFEST.json` `family_map`):
1. native help and form;
2. eligibility and erasure;
3. restore and key rotation;
4. tabs, cookies and continuity;
5. canonical separation;
6. native correction (422 with the person's words refilled safely);
7. transaction and idempotency;
8. queue lineage;
9. legacy, poison and WORLD;
10. bounds, abuse and policy;
11. accessibility and recovery;
12. privacy and read compatibility;
13. finite adverse controls.

All thirteen are UNRUN (FD1c HANDOFF.md:29).

**Limits of the browser observations.**
- They ran on a fixture server serving the FD1 build, not main, under a computer-use agent.
- R2 completed only the "smoke" mode. It saw Tab → 911 → demo number → help, then Return, landing on help with one main region (T `run-r2/RESULT.json:43`). Its own limits: "No AT, contrast, responsive/layout floor, … submission/server receipt" (:117).
- R3 "unavailable" mode was an **observed product gap**: the help destination returned status 200 with `"helpMainCount": 0`, `"usableDestinationGuidance": false`, `"standingHeaderOnly": true` (`run-r3/RESULT.json:33-37`).
- R3 "delayed" mode was retained with a timing overrun still to be judged. Its stated limits are "No JS-disabled claim" (:144) and "No phone activation, form submission" (:149).
- Extension effects were present in the browser (grammarly), recorded under R2 "unattributedObservations".

**Where each journey stands.**

| Journey | Main | Branches |
|---|---|---|
| Report without JavaScript | **absent** (index.html:8-11) | FD1: help visible, reporting still needs JS. FD1c: built in source, untested, needs a migration |
| Submission saved before network loss | **absent**, and the failure message overclaims (ReportPage.tsx:153-158) | FD1c source only (families 4 and 7 UNRUN) |
| Duplicate retry | **absent** on web; "a second report is a second card" (ledger :230). SMS idempotency is FD-2, which needs a migration | FD1c source only |
| Unavailable responder | partial, AMBER: stale-clock escalation; the pager is a seam; any seat may answer; no backup seat (ledger :232) | none |
| Consent withdrawal | per-channel STOP is GREEN (:258, :284); email opt-out AMBER (:237); STOP ALL absent (see D2) | the D1 consent unit is "COMPLETE only for the exact fictional D1 native … unit", not on main (inventory :687) |
| Revoked authority | send-path revocation GREEN (:280-281); operator server-side revocation missing (J-2.interrupted AMBER :231, OP-1 needs a migration) | FD1c family 3 UNRUN |
| Missing delivery evidence | AMBER: an ambiguous send is terminal with no reconcile (:234); G-A10-a RED (:181); the DL1 matrix landed but G-A3 is RED | — |
| Keyboard only | **unproved** on main | keyboard reach to help observed on the FD1 fixture (R2 smoke, R3); keyboard reporting unobserved |
| Screen reader / AT | **absent**: "No assistive-technology run has been made" (:143) | none; the auditor is act 11 (C `SETTLEMENT:205`) |
| Layout / contrast | **unproved**: jsdom contrast incomplete; no 320px/200% or degraded profiles | none |

The 2026-10-11 closeout lists the same open set (T `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md:43`, :110).

## D. Units buildable now (no migration, no held prerequisite)

**What cannot be built now: no-JS reporting with honest receipt and retry.** That is FD1c, and it needs a migration slot (FD1c HANDOFF.md:19, R3:41). Building a parallel native form would break the record's "no duplicate forms" (inventory :210).

**Contested files.** `api/app.py` is touched by EM-2 (`claude/em2-reserved-word-build-4759`), QG-1 (`codex/qg1-session-guard-20261001`) and FD1c. `intake/damper.py` is touched by EM-2 and FD1c. `test_journey_1_member_reports.py`, a bound file, is touched by EM-2 and QG-1. Every unit below that names one of these files has to be sequenced against them.

**D1 — FD-1 web: put FD1 on main, cure the R3 help gap, make the receipt words honest.** *First recommendation.*
- **Rows:** J-all.inaccessible :229, J-1.distress :227 (the standing-line part), J-1 :222 (words), AC-7 :143. No row reaches GREEN, because AT is still owed.
- **Behaviour:** the 911 and campus-safety numbers, as working `tel:` links, and substantive help text are in the served HTML on `/` and `/emergency-help` before any script runs or if none ever does, reachable by keyboard; and a failed fetch says "we could not confirm whether it arrived" instead of "Not received", with both false sentences corrected.
- **Builds on:** T `17aecbdb` (13 web paths); R3's red (`run-r3/RESULT.json:33-37`); main ReportPage.tsx:153-166.
- **Owns:** the 13 FD1 web paths only. No Python.
- **Tests:** vitest/jsdom, which runs in the CI `web-tests` job (`.github/workflows/ai-code-gates.yml:120`) and in land.sh. First a red-first witness on main: the served `index.html`, parsed with scripting disabled, must carry the help content for `/emergency-help`. Then the 34 FD1 tests re-run on the integrated tree. Any browser run is a recorded artifact, not a gate.
- **Why no migration and no hold:** it is web only. FD-1 is lane M, step 1 "now" (C `SETTLEMENT:134`, :167). PR287 accepted FD1 and prepared "clean integration without lifting holds" (C `PRESUMED_RULINGS.md:2815`). FD1c is built on 17aecbdb, so landing 17aecbdb first shrinks FD1c's diff rather than forking it.
- **Floor touched:** AC-7's automated layer only.
- **A checker needs:** the red-then-green witness run; the 34 tests on the integrated tree (the prior pass was at a non-main tree, PRODUCT-CHECKPOINT.md:19); the built `dist/index.html` bytes; one script-disabled keyboard run on fictional data, with its limits stated.

**D2 — ST-1: a truthful STOP confirmation and STOP ALL by text.**
- **Rows:** G-J1-b2 :237. It also serves R-S1.sms-stop :258, R-S7.stop :284 and R-S7.emergency :285.
- **Behaviour:** someone who texts STOP ALL, in any spacing or case, has routine notices withheld on every channel the campus holds for her; the reply names what stopped and that emergency alerts still come; and START's reply states its scope (ruling 211, C `RULINGS_2026-09-30.md:494`).
- **What I read on main, not drove:**
  - The keyword set includes `"STOPALL"` but not `"STOP ALL"` (app.py:750-754). A two-word STOP ALL is not a consent keyword, so it continues past :759.
  - `_sms_consent` supersedes only `channel = 'sms'` rows (app.py:919, :950).
- **Builds on:** app.py:243-260, 707-759, 919+; the email stop at app.py:1424-1484; the `member_contacts.opted_out` superseding rows (migration 0069:29, 0081).
- **Owns:** the sms_inbound/consent span of app.py (contested with EM-2, so it goes after EM-2), plus a new `test_stop_all.py`. It must not touch the bound journey tests.
- **Tests:** end to end through `POST /webhooks/sms/inbound` with a 555-01xx number, then a routine notice on the fake wires: email and SMS are withheld, an urgent notice still goes. The anti-oracle must hold: the reply is identical whether or not the number matched.
- **Why no migration:** the settlement places ST-1 in lane M (C `SETTLEMENT:154`). My grep of migrations found no vocabulary CHECK on `member_contacts.source`. **That this needs no migration is not established; the plan decides.**
- **Hold:** "one tap at her own door" waits on MB-2, which is lane S. Carrier keywords are checked at U5, which is activation. The text half is buildable behind the fake (PR-195, C `SETTLEMENT:63`).
- **Floors touched:** none directly.
- **A checker needs:** red on main, green after, and a sabotage (drop the email suppression) that turns it red.

**D3 — EH-1: the web "Is this an emergency?" control reaches the safety-desk handoff regardless of words or model state, and a web engaged card is found and paged.**
- **Rows:** J-1.distress :227, AC-4 :140, part of G-A4-a :165.
- **Builds on:** main `web/src/EmergencyHelp.tsx` (23 lines, static), `triage/handoff.py` (member_web surface :633, :653), migration 0127 (on main), and `POST /api/reports/{id}/deflection-rendered` (app.py:412).
- **Owns:** a new route module, EmergencyHelp.tsx, and a span of `triage/handoff.py`, which EM-1 also owns (PROGRAM :332).
- **Why buildable:** lane M (C `SETTLEMENT:137`). Its plan is in step 2, "now" (:168). It is held only by order: after EL-1 in step 1 (:167).
- **Migration: not established.**
- **Floor touched:** AC-4.
- **A checker needs:** an end-to-end witness from the control to a page with the model down, and a parity check against FD-1c (C `PRESUMED_RULINGS.md:2062`).
- **Recommendation:** plan now; build once `handoff.py` is free.

**D4 — a recorded browser instrument for the member surface: keyboard only, scripts off, 320px/200% zoom, one-bar network, real-browser axe including contrast.**
- **Rows:** part of G-A7-b :173; J-all.inaccessible :229.
- **Builds on:** T `exchange/fd1-browser-journey-2026-10-04/` (fixture_server.py, observer.js, build.mjs, PROTOCOL.md).
- **Owns:** a new tool directory and its records.
- **Holds:**
  - the CI browser job is act 5, a sealed workflow (C `SETTLEMENT:199`);
  - the list of 24 journeys and 6 profiles is act 3 (:197; PROGRAM :713);
  - AT is act 11.
  - The repeatable instrument itself has no hold, but **a browser engine is a new dependency in the locked `web/package-lock.json`, and that choice is yours**.
- **Floor touched:** AC-7.
- **A checker needs:** the same artifact reproduced from a clean clone.

**D5 — OP-2: a page answer is bound to the seat it was addressed to (an unavailable responder).**
- **Rows:** J-2.unavailable :232.
- **Builds on:** `spine.pages.contact_ref` and `acked_by` (0120:112, :117), and `paging.py`.
- **Card:** PROGRAM :720-722 says "Plan first", with no migration and no dependency listed.
- **Owns:** `paging.py` and the ack route in `console_api.py`, which QG-1 also touches.
- **Migration: not established.**
- **A checker needs:** a witness that a seat other than the addressed one is refused, and that a stale page re-pages.

**Not proposed:** NP-1 waits on MB-1 (C `SETTLEMENT:151`). WS-1 is an instrument (:132), and I rank it below person-felt units.

## E. Walls per unit

- **Every unit:**
  - fictional data only (`example.edu`, 555-01xx), under the PII-1 guard on main and PR-201 (C `SETTLEMENT:69`);
  - person-facing words render as DRAFT on the fictional campus only, under ruling 201 (C :98; `PRESUMED_RULINGS.md:2744`); seating them is act 6;
  - no sealed file is touched by D1–D3 or D5;
  - nothing paid, no real email or SMS.
- **D1:** no bound file. Real activation is not armed.
- **D2:** the bound files (`tools/stranger_sources.json` binds 14, including the five journey tests) are off-limits without act 1 (C `SETTLEMENT:195`). The carrier-keyword check is U5/activation. The door half waits on MB-2.
- **D3:** shares `triage/handoff.py` with EM-1. The emergency words follow ruling 201.
- **D4:** CI wiring is act 5. The floor's lists are act 3. Real AT is the auditor, act 11. The dependency is your decision.
- **D5:** shares `console_api.py` with QG-1.

## F. Unknowns

1. Whether ST-1, EH-1 or OP-2 needs a migration. The settlement asserts lane M for the first two; I did not establish it.
2. Where D-04 (the claim age bound, the other half of FD-1) stands.
3. Whether any hold still blocks D1. R3 lists "Q47 and specific holds persist" (`run-r3/RESULT.json:151`), and I found no release record for Q47.
4. What MB-1's cure state is.
5. How EM-2 and QG-1 will land and who will own app.py.
6. Which GREEN rows survive LED-1's re-cut.
7. Inventory statements (C) were quoted as claims and not verified.
8. Where the D1 consent unit's integration package is, and its order behind STORE.

---

## The row table — 195 Phase 1 rows on main (`exchange/CAPABILITY_LEDGER.md` line numbers; statements cut at 85 characters; evidence shown as file names)

**GREEN — 59 rows**

| id | line | statement | evidence |
|---|---|---|---|
| L-S1 | 126 | Intake: a member's report by the web route lands as one typed report through the damp… | DOOR-4470.md, DOOR-4522.md +2 |
| L-S3 | 128 | Route: deterministic routing from the ratified graph release. The human override by r… | DOOR-4470.md, DOOR-4522.md +2 |
| L-S4 | 129 | Work order: organ 9 drafts the work order in our own store, which is the production p… | DOOR-4426.md, DOOR-4522.md +2 |
| L-S5 | 131 | Assign and coordinate: manual assignment, acknowledgement and reassignment, with the… | DOOR-4522.md, DOOR-4579.md |
| L-S7b | 135 | The protect track: guiding moves to protect_complete when the last obligation ends (e… | DOOR-4450.md, DOOR-4522.md |
| I-5 | 243 | [test-TSA] The local test authority: "a LOCAL test-TSA … For tests and a local-TSA de… | DOOR-4454.md, DOOR-4522.md +2 |
| R-S1.body | 252 | Intake refuses a malformed or empty report body with the fixed 422 shape, under a roo… | DOOR-4522.md, DOOR-4472.md |
| R-S1.forged | 253 | Intake refuses a body that forges what the server derives: tier, channel, provenance | DOOR-4522.md, DOOR-4472.md |
| R-S1.oversize | 254 | Intake refuses an oversize reporter reference | DOOR-4522.md, DOOR-4472.md |
| R-S1.deflection | 255 | The deflection seal is refused without a live deflection, and for a malformed id | DOOR-4522.md, DOOR-4472.md |
| R-S1.handoff | 256 | A handoff confirmation without a session is refused (401) | DOOR-4522.md, DOOR-4472.md |
| R-S1.sms-stop | 258 | SMS STOP is honoured: it supersedes, the index refuses reversal, the reply is an anti… | DOOR-4455.md |
| R-S2.funded-key | 260 | The mind refuses itself without the founder's funded key | DOOR-4522.md |
| R-S2.spend | 261 | The spend ceiling refuses before anything reaches the wire | DOOR-4522.md |
| R-S2.malformed | 262 | A malformed model shape is refused, never unpacked (carved out by the doctrine §8.4) | DOOR-4522.md |
| R-S3.session | 264 | The manual route and the ratify route refuse without a witnessed session | DOOR-4522.md |
| R-S3.state | 265 | Ratify or route from the wrong state is a 409, never a 500 | DOOR-4522.md |
| R-S3.blank | 266 | A manual route with a blank owner or a blank reason is refused | DOOR-4522.md |
| R-S3.safety | 267 | A missing safety-adjacent flag is refused, never defaulted | DOOR-4522.md |
| R-S3.overlay | 268 | An engaged emergency overlay refuses not-campus as a 409 | DOOR-4522.md |
| R-S4.lease | 269 | The create lease refuses a second live work order: 100 concurrent creates give exactl… | DOOR-4522.md |
| R-S4.packet | 270 | The work-order packet carries neither the reporter nor the report's content | DOOR-4522.md |
| R-S5.seat | 271 | A ghost or departed seat is refused at assign time, without its reference, and nothin… | DOOR-4522.md |
| R-S5.second | 272 | A second assign is a 409, never a quiet reassignment, and an acknowledged assignment… | DOOR-4522.md |
| R-S5.other-seat | 273 | Another seat's ack is refused (403), and a seat reassigned away cannot ack the old ro… | DOOR-4522.md |
| R-S5.session | 274 | The dispatch acts refuse without a session (401) and write nothing | DOOR-4522.md |
| R-S5.tenant | 275 | A missing or cross-tenant id answers the flat 404, and the rival row stands | DOOR-4522.md |
| R-S5.body | 276 | A body with extra fields or a malformed fact is refused (422) and nothing is written | DOOR-4522.md |
| R-S5.attest-code | 277 | An unknown verification code is refused by naming the set, never the caller's word | DOOR-4522.md |
| R-S5.open-escalation | 278 | An open escalation blocks closing the card as not-campus (409) until a named human an… | DOOR-4522.md |
| R-S7.approve | 279 | The approval refuses a blank reason, a missing or cross-tenant notice (the flat 404),… | DOOR-4522.md |
| R-S7.epoch | 280 | No send reaches the wire when the authorization changed between claim and wire, or wh… | DOOR-4464.md, redoor-d122-2026-08-24.md |
| R-S7.token | 281 | An approval token cannot be built by an ordinary caller, and a revoked token does not… | redoor-d122-2026-08-24.md |
| R-S7.freeze | 282 | A freeze thrown by route refuses the send at the fence; a double throw is a 409 namin… | DOOR-4522.md |
| R-S7.reject | 283 | A refused notice can never fly through any of the three doors, and a flown notice can… | DOOR-4522.md |
| R-S7.stop | 284 | A routine notice honours the member's STOP, including a STOP recorded during the hold | DOOR-4464.md, DOOR-4522.md |
| R-S7.emergency | 285 | An emergency is never silenced: an urgent notice reaches an opted-out member and a ST… | DOOR-4464.md, DOOR-4522.md |
| R-S7.expired | 286 | An expired notice never flies, and the sweeper ends it | DOOR-4522.md |
| R-S7.rail | 287 | The rail refuses a second arm at the schema | DOOR-4522.md |
| R-S7.instruction | 288 | The typed instruction line refuses person data without echoing the value, and a signe… | DOOR-4522.md |
| R-S7.webhook | 289 | The ESP webhook refuses a bad body (422, nothing echoed) and an unknown event word, a… | DOOR-4522.md, DOOR-4472.md |
| R-S7.page | 291 | The notice page carries no other person's anything; a bogus token is a flat 404; a fe… | DOOR-4464.md |
| R-S7b.holds | 292 | A card still holding any of the four holds is refused its terminal (the engine, R-1) | DOOR-4522.md |
| R-S7b.discharge | 293 | A discharge over a live notice is refused and names the honest act; a second discharg… | DOOR-4522.md |
| R-S7b.reject-draft | 294 | Rejecting every draft never completes the protect track (D-057 at the store; the only… | DOOR-4450.md, DOOR-4522.md |
| R-S7b.reopen | 295 | The reopen door refuses 401, 422, the flat 404 and 409, and writes nothing | DOOR-4471.md, DOOR-4522.md |
| R-S8.export-gate | 299 | The card ledger and the export refuse without a session, naming nobody, and answer fl… | DOOR-4522.md |
| R-S8.egress | 301 | The chartered TSA act resolves its pinned anchor before any egress, and the verifier… | DOOR-4510.md, DOOR-4579.md |
| R-OP.session | 302 | The operator session refuses a tampered or expired token, and a login body that tries… | DOOR-4472.md |
| R-OP.census | 303 | Every console route the app serves is gated by `require_operator`, except the named e… | DOOR-4522.md, DOOR-4605.md +2 |
| R-OP.text | 304 | Console text fields refuse a NUL or a lone surrogate without echoing the value, start… | DOOR-4522.md |
| R-OP.reason | 305 | Every route refuses an invisible reason | DOOR-4472.md |
| R-OP.names | 306 | A body that names the acting human is refused; the session names the actor, and nothi… | DOOR-4522.md |
| R-OP.quarantine | 307 | Re-admission refuses a fold-shaped row, and a second readmit is a 409 naming the firs… | DOOR-4522.md |
| R-OP.escalation | 308 | A second close of an escalation is a 409 that names the operator, never the person | DOOR-4522.md |
| R-ALL.tenancy | 309 | No statement touches a tenant-scoped table without its own tenant predicate, and an u… | DOOR-4522.md, DOOR-4563.md |
| R-ALL.roles | 310 | No application role may write anywhere its rule does not grant (the role × surface ma… | DOOR-4522.md, door-page-lane-2026-08-28.md +1 |
| R-ALL.person-data | 311 | The tracked tree carries fictional data only: every email address and telephone numbe… | DOOR-4430.md |
| R-ALL.shield | 312 | The evidence endpoint carries the shield it did not write: a shielded reporter is wit… | DOOR-4522.md, DOOR-4472.md |

**AMBER — 60 rows**

| id | line | statement | evidence |
|---|---|---|---|
| L-S2 | 127 | Understand: the U1–U8 pipeline on pinned models, driven by the worker's beat, with th… | the-62-final.json, DOOR-4470.md +1 |
| L-S4.close | 130 | Work order closed by the console's close route. The loop test closes by a direct `rec… | DOOR-4482.md, DOOR-4495.md |
| L-S5.verify | 132 | The verification floor. Operator attestation is built and witnessed. The reporter rid… | DOOR-4522.md |
| L-S6 | 133 | Assess impact: the deterministic criteria engine runs five of §5.5's six steps and dr… | DOOR-4522.md |
| L-S7 | 134 | Notify: approval, arm, dispatch under the three locks, the notice page and the ESP we… | DOOR-4448.md, DOOR-4522.md |
| L-S8 | 136 | Prove: the per-tenant chain, the per-card Merkle and the anchoring by the beat. The t… | DOOR-4470.md, DOOR-4493.md +2 |
| AC-1 | 137 | The whole loop reaches `resolved` and `protect_complete`, judged by the shipped verif… | DOOR-4470.md, DOOR-4522.md |
| AC-2 | 138 | No dispatch without approval at the three locks: the epoch fence, the schema lock, an… | DOOR-4464.md, redoor-d122-2026-08-24.md |
| AC-3 | 139 | Delivery states never coerce upward: the lawful-move trigger (0089) and the honesty c… | DOOR-4522.md |
| AC-4 | 140 | Emergency redirect, the sealed web deflection, and the hold until a named human confi… | DOOR-4522.md |
| AC-5 | 141 | Model-down landing within 5 s: the landing budget (4.5 s) and the durable breaker. It… | worker-latency-analysis-2026-09-24.md |
| AC-6 | 142 | The eval harness's golden set in CI: 179 of 824 cases authored (13 corpus files and 1… | acceptance-2026-09-24.md, the-47-split-2026-08-28.json |
| AC-7 | 143 | Accessibility by task completion. The automated layer exists: axe on every surface, a… | DOOR-4514.md |
| AC-8 | 144 | The full oracle, including the six GATE_CHECKS executed. Four are wired; two are waiv… | acceptance-2026-09-24.md |
| AC-10 | 146 | Mid-fan-out crash replay. The create lease holds: 100 concurrent creates give 1 row,… | DOOR-4522.md |
| AC-11 | 147 | Property suites. Routing runs at 24 examples per property against a floor of 2,000; t… | acceptance-2026-09-24.md |
| AC-12 | 148 | Sequencer throughput, and a verifier that detects withholding and substitution. The t… | DOOR-4510.md |
| AC-14 | 150 | The emergency floor without the model: the tripwire covers 2 of 12 lanes (English and… | acceptance-2026-09-24.md |
| AC-15 | 151 | The worst-night composition trace. The reopen performer and the H-5 co-gate exist (th… | DOOR-4522.md |
| AC-16 | 152 | The reporter shield end to end. The read half withholds. Nothing sets `shield_level =… | DOOR-4522.md |
| G-LS-1 | 153 | The ride-back ask: a governed send class on `/n/{token}` with the seated sentences (r… | DOOR-4720.md, DOOR-4720-U-CU.md +1 |
| G-LS-3 | 155 | §5.5 step 2, the doubt-margin expansion | unsettled: |
| L-S4.machine-done | 156 | Machine-`done` stays (ruling 115): a `system_job` may assert `work_done` with itself… | RULINGS_2026-09-25.md, DOOR-4610.md |
| L-S7.zero-audience | 157 | The zero-audience rest (ruling 118): a card whose audience count is zero after `prote… | RULINGS_2026-09-25.md, DOOR-4613.md |
| G-A2-d | 163 | Policy floors in the epoch ("NEITHER BUILT", `dispatch.py:36-39`), AC-2's lock 3 | unsettled: |
| G-A6-a | 169 | The grading law as the floor states it. Partly built: `grade()` computes a Wilson int… | — |
| G-A15-b | 198 | The reterminalize performer (U11i). It landed on `main` in #233 (worker.py, holds.py,… | DOCKET-2026-09-24.md, DOOR-4525.md |
| J-1 | 222 | Member, reporting a problem (essential journey 1). The member can report by web or by… | journeys-2026-09-24.md, DOOR-4522.md +2 |
| J-2 | 223 | Operator, accepting responsibility (essential journey 2). The journey can be walked b… | journeys-2026-09-24.md, DOOR-4522.md +2 |
| J-3 | 224 | Recipient, receiving protective guidance (essential journey 3). It runs over the fake… | journeys-2026-09-24.md, DOOR-4464.md +2 |
| J-4 | 225 | Maintainer, recovering a failed system (essential journey 4). The process names the u… | journeys-2026-09-24.md, DOOR-4522.md +2 |
| J-5 | 226 | Verifier, establishing what happened (essential journey 5). A stranger verifies an op… | journeys-2026-09-24.md, DOOR-4510.md +2 |
| J-1.distress | 227 | Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing… | DOOR-4522.md, DOOR-4455.md +1 |
| J-1.ambiguity | 228 | Failure path, ambiguity (J1, J2). U3's ambiguity or abstention lands in `triage_revie… | DOOR-4522.md, DOOR-4550.md +1 |
| J-all.inaccessible | 229 | Failure path, inaccessible interfaces (every journey). There is automated axe and rea… | DOOR-4514.md, DOOR-4552.md |
| J-2.interrupted | 231 | Failure path, interrupted session for an operator (J2). A 12-hour stateless cookie an… | DOOR-4472.md, DOOR-4552.md |
| J-2.unavailable | 232 | Failure path, unavailable staff (J2, J3). Stale clocks open escalation tasks. The aft… | DOOR-4522.md, DOOR-4552.md |
| J-3.stale-approval | 233 | Failure path, stale approvals (J3). The epoch fence re-derives at the wire, and an ex… | DOOR-4522.md, DOOR-4464.md +1 |
| J-3.delivery | 234 | Failure path, delivery failures (J3, J4). A refusal lands `failed` and opens a last-i… | DOOR-4522.md, DOOR-4551.md |
| J-all.privacy | 235 | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, t… | DOOR-4522.md, DOOR-4464.md +4 |
| G-J1-b2 | 237 | Email opt-out is per channel, as today (ruling 116): "email opt-out arrives with the… | RULINGS_2026-09-25.md, DOOR-4612.md |
| J-1.outsider | 238 | Failure path, the outside reporter (ruling 117): a card with no dispatched audience r… | RULINGS_2026-09-25.md, DOOR-4611.md |
| I-1 | 239 | [seam] SMS outbound (Twilio). In the code's words, "NOTHING in this repo can reach a… | DOOR-4448.md |
| I-2 | 240 | [fake] SMS inbound webhook: "fake-Twilio shape", "UNAUTHENTICATED IN THE SANDBOX". It… | DOOR-4455.md |
| I-3 | 241 | [seam] Email outbound (SES): "The real SES adapter lands at the wire gate"; fakes exi… | DOOR-4448.md |
| I-4 | 242 | [sandbox] The ESP delivery-event webhook: "UNAUTHENTICATED IN THE SANDBOX". SES has n… | DOOR-4522.md |
| I-6 | 244 | [charter] The public TSAs (DigiCert, Sectigo): "exactly TWO authorities", reached by… | DOOR-4510.md, digicert.txt |
| I-7 | 245 | [unconfigured] The model providers (anthropic, moonshot, fireworks): "The mind stays… | the-62-final.json, the-47-split-2026-08-28.json |
| I-8 | 246 | [stub] CMMS: "THE STUB CAN NEVER RETURN `Created`", which is Phase 1's scope. Our own… | DOOR-4522.md |
| I-10 | 248 | [seam] The on-call pager: "THE CHANNEL IS THE SEAM … A page row therefore claims only… | door-page-lane-2026-08-28.md |
| I-11 | 249 | [standalone] The published verifier, the in-tree CLI: "STANDALONE ON PURPOSE: python3… | DOOR-4510.md, DOOR-4506.md +1 |
| R-S1.handoff-state | 257 | A handoff in the wrong state is refused with the state named, and a second confirmati… | DOOR-4522.md |
| R-S1.sms-body | 259 | SMS inbound refuses every validation failure with the fixed 400, echoing nothing. The… | DOOR-4455.md |
| R-S2.pin | 263 | A missing model pin or prompt is refused, never defaulted. The witness is isolated | door-dispatch-lane-2026-08-29.md |
| R-S7.ceiling | 290 | A delivery row never claims more than its channel can know: an SMS row can never clai… | DOOR-4522.md |
| R-S8.tamper | 297 | The published verifier refuses a chain, Merkle, timestamp or unanchored tamper by nam… | DOOR-4510.md, DOOR-4579.md +3 |
| R-S8.truncation | 298 | A pinned head that is not reached is refused as truncation, in both verifiers, in the… | DOOR-4510.md, DOOR-4579.md +2 |
| R-S8.immutable | 300 | Every insert-only table refuses UPDATE, DELETE and TRUNCATE, in replica mode too. No… | redoor-d124-2026-08-25.md |
| SC-P1.judge-charter | 315 | The Judge-Agent charter, written before any feature that judges a person | unsettled: |
| G-J4-d | 330 | Was RED at journey 4's landing; the probe and its re-derivation on the real worker ar… | DOOR-4564.md, DOOR-4588.md +2 |

**RED — 63 rows**

| id | line | statement | evidence |
|---|---|---|---|
| AC-9 | 145 | "What did the system know about card X at time T": no as-of query layer exists, and n… | — |
| AC-13 | 149 | The un-anchored appeal, the departed-member door and post-shred honesty. There is no… | — |
| G-LS-2 | 154 | Ruling 76's story as one E\* test: the accessible-entrance opener goes from `POST /ap… | — |
| G-A1-a | 158 | Scenario generator over 8 fictional scenarios, a fresh-tenant runner and a law-2 run… | — |
| G-A1-b | 159 | A performer for `late_not_campus`, with the D-059 leg driven at the store (today it h… | — |
| G-A2-a | 160 | Land G-1 and D10 jointly: approval bound to an authenticated reviewed artifact. Door… | cost-ledger-2026-09-24.md, 2026-09-24.md |
| G-A2-b | 161 | The type check on the send path: `load_token` on the wire path (ruling 77) | — |
| G-A2-c | 162 | The 54 + 18 lock matrices, and a two-thread race harness at claim and wire, 200 × 2 c… | — |
| G-A3 | 164 | Per channel, a generator over the 0089 edge list: every ordered pair, 1,000 seeded se… | — |
| G-A4-a | 165 | The SMS deflection seal, and the writer for the queued web `contact_attempted` | — |
| G-A4-b | 166 | The retry ladder on a provisional cadence (ruling 72), and SEC-5's handoff-issuance l… | — |
| G-A4-c | 167 | The `emergency_handoff` standing-artifact class (a migration) | — |
| G-A4-d | 168 | The ≈40-trace matrix | — |
| G-A6-b | 170 | Author the remaining 645 cases (824 − 179) under the sealed allocation, in the fictio… | — |
| G-A7-a | 172 | Screens for the 10 API-only acts, with focus-to-result and async announcements, copy… | — |
| G-A7-b | 173 | The 24 task scripts, the one-bar network profile and the 6 degraded profiles, as brow… | — |
| G-A7-c | 174 | The 50-row WCAG matrix document | — |
| G-A8-a | 176 | The oracle meta-suite: 24 tests (6 gates × passes, absent, nonzero, falsely-reported)… | — |
| G-A8-b | 177 | The 1,440-case injection corpus: 9 surfaces × 8 families × 16, plus 288 controls | — |
| G-A9-a | 178 | An as-of query layer over `spine.events` (system time) and over the graph and members… | — |
| G-A9-b | 179 | The generative harness: 1,000 histories, 5 queries each, an independent reference mod… | — |
| G-A9-c | 180 | The 23P01 exclusion-constraint leg | — |
| G-A10-a | 181 | `resume_send` and `mark_ambiguous` wired into the beat, a claim reaper and a visible… | — |
| G-A10-b | 182 | Reopen `outcome_ambiguous` for `delivery.resent_on_ambiguity` (a migration), and the… | — |
| G-A10-c | 183 | The coordinated wire/event candidate (U12, a different lineage's maker) | — |
| G-A10-d | 184 | The kill harness: 12 durable boundaries × 250, ≥1,000 per channel, with the seeds kep… | — |
| G-A11-a | 185 | Routing properties from depth 24 to 2,000 per property in CI and 20,000 at signoff, w… | — |
| G-A11-b | 186 | A recipient-resolution property suite over `criteria/*` | — |
| G-A12-a | 187 | The salted-commitment (blob-substitution) check in both verifiers, and the `tsa2_ref`… | — |
| G-A12-b | 188 | The 342-fixture tamper corpus: 30 families × 5, with families 11 and 17 at 100 | — |
| G-A13-b | 190 | The appeal producer and route: `appeal.opened`, answered by the named human, with `ap… | — |
| G-A13-c | 191 | The departed-member door with proofing (a recycled handle alone fails) | — |
| G-A13-d | 192 | The post-shred `record-expired` answer (the first `shred_envelope` caller) | — |
| G-A13-e | 193 | The 120-case identity × record × coverage matrix, with a uniform failure shape | — |
| G-A14-a | 194 | A caller for `reassess_notice`, so that the magnitude guard parks a notice for ratifi… | — |
| G-A14-c | 196 | The ≤10% benign false-redirect ceiling, measured per lane | — |
| G-A15-a | 197 | A merge performer (`card.merged`) with hold transfer | — |
| G-A15-c | 199 | Retention performers: the in-gap shred and hold (`retention.*`) | — |
| G-A15-d | 200 | A restore inside the anchor cadence: a restore target and the re-execution legs | — |
| G-A15-f | 202 | The worst-night harness: 3 boundary runs × 11 perturbations × 16 assertions, and 120… | — |
| G-A16-a | 203 | The elevation producer at route time (own-chain and person-implicating), retro-elevat… | — |
| G-A16-c | 205 | A shielded export view, and the static schema proof that no foreign projection carrie… | — |
| G-A16-d | 206 | The 100 + 100, 100/100 and backup-30 legs over the registry matrix, and the zero-leak… | — |
| G-J4-a | 208 | U2d: ship `infra/migrate.py` in the image, or state the host prerequisite (door 4447… | DOOR-4447.md |
| G-J4-b | 209 | A process-level E\* test: uvicorn and the worker as real processes (not `TestClient`)… | — |
| G-J4-c | 210 | A watcher on `last_beat_at` that pages on a stopped beat | — |
| G-J5-c | 211 | Sync the public verifier mirror with P-1 … P-2d (docket item 4). This is a network ac… | DOCKET-2026-09-24.md |
| G-I-2g | 213 | [absent] The inbound webhook accepts Twilio's form-encoded body and validates the sig… | WIRE_GATE_CHECKLIST.md |
| G-I-4g | 215 | [absent] SNS signature validation on the email events webhook (WIRE_GATE 2c). It come… | WIRE_GATE_CHECKLIST.md |
| G-FM-3 | 220 | AC-12's anchor freshness ≤5 min, measured throughout G-FM-2 | — |
| G-FM-4 | 221 | AC-15's restore leg, timed on the pinned box. It rides G-A15-d | — |
| J-1.interrupted | 230 | Failure path, interrupted session for a member (J1). There is no member session and n… | — |
| J-1.appeals | 236 | Failure path, appeals (J1, J5). The appeal table cannot be removed (0004, 0112), but… | — |
| R-S7b.store | 296 | The store itself refuses a terminal while an audience is owed (I1) or a notice is liv… | — |
| SC-standing | 313 | The member's own standing surface: held, warned, appeal. It is the covenant's promise… | — |
| SC-P1.dependency-register | 314 | The dependency register, live from Phase 1 (E5.7; `GROUNDWORK.md:400`). The constitut… | GROUNDWORK.md, 3_Engineering.md |
| G-J3-e | 331 | A last inch a named human walked stays walked: today the next sweep opens a NEW task… | — |
| G-A14-d | 332 | The six person-danger tripwire classes ruled on 2026-09-02 (ruling 9, RULINGS_2026-09… | INV-JP-1.md |
| R-S1.sms-help | 333 | Ruling 19 (RULINGS_2026-09-02.md line 34): an inbound HELP files a card. Measured by… | INV-JP-1.md |
| G-A14-e | 334 | Ruling 14 loosens the tripwire's leading anchor. Measured by the co-founder account (… | INV-JP-1.md |
| R-S1.overflow-delete | 335 | The Gate A role swap loses reports: spine_app has no DELETE on the spine schema (0116… | INV-JP-7.md |
| G-A14-f | 336 | §5.1a(iv) — the route docstring's own label reads (iii); in ARCHITECTURE.md §5.1a, (i… | INV-JP-1.md |
| G-J3-f | 337 | Journey 3's forged approvals: door 4551's own sabotages D1 (a route sealing a constan… | DOOR-4551.md, INV-JP-2.md |

**WAITS-FOUNDER — 12 rows**

| id | line | statement | evidence |
|---|---|---|---|
| G-A6-c | 171 | The graded runs on the real provider | sweep-2-founder-dependencies-2026-09-24.md |
| G-A7-d | 175 | The 72 manual runs by the professional auditor, over 4 assistive-technology pairs | sweep-2-founder-dependencies-2026-09-24.md |
| G-A13-a | 189 | Member session, and the member's own record and status door (U7). Member authenticati… | sweep-2-founder-dependencies-2026-09-24.md |
| G-A14-b | 195 | The ten missing script lanes (2,372 utterances), and the affirmative-control and forc… | sweep-2-founder-dependencies-2026-09-24.md |
| G-A15-e | 201 | The tenant-exit ceremony with the held/discovery carve-out (W8-1). The KEK act is his | sweep-2-founder-dependencies-2026-09-24.md |
| G-A16-b | 204 | The shield-officer seat and its named-backup seat. Both are his to create (ruling 75) | RULINGS_2026-09-24.md |
| G-I-1g | 212 | [absent] The Twilio adapter behind `SmsAdapter`, witnessed against a local fake that… | sweep-2-founder-dependencies-2026-09-24.md |
| G-I-3g | 214 | [absent] The SES adapter, with fictional mail to his verified recipient only (ruling… | sweep-2-founder-dependencies-2026-09-24.md |
| G-I-6g | 216 | [absent] A production signer: RFC-3161 over HTTP to the authority he names, with the… | sweep-2-founder-dependencies-2026-09-24.md |
| G-I-7g | 217 | [absent] The real mind in a running process, with one rehearsal recorded under law 2.… | sweep-2-founder-dependencies-2026-09-24.md |
| G-FM-1 | 218 | The AC-5 campaign: a separate load generator, a fault-injecting provider (five shapes… | sweep-2-founder-dependencies-2026-09-24.md |
| G-FM-2 | 219 | The AC-12 throughput and contention run: 2,000 ev/s × 60 min on a hot tenant while 3… | sweep-2-founder-dependencies-2026-09-24.md |

**SUPERSEDED — 1 row**

| id | line | statement | evidence |
|---|---|---|---|
| G-J1-b | 207 | An email opt-out door for a member before any first email. Whether an SMS STOP also w… | RULINGS_2026-09-25.md, DOCKET-2026-09-25.md |

**SCOPE-PHASE-n — 17 rows (not Phase 1 on main)**
- I-9 (:247, SCOPE-PHASE-2): Operator SSO (OIDC)
- I-12 (:250, SCOPE-PHASE-2): Cloud (AWS/ECS, Gate A)
- I-13 (:251, SCOPE-PHASE-2): SIS membership adapters and push
- SC-P2.sso (:316): SSO: SAML2 + MDQ + bilateral Entra
- SC-P2.cmms-live (:317): the first CMMS adapter live against a vendor sandbox
- SC-P2.sis (:318): SIS membership adapters, pulled by demand
- SC-P2.reach (:319): SMS and push reach: CSP selection, 10DLC, the Capacitor member app
- SC-P2.redaction-eval (:320): the D-015 pre-model-redaction fidelity eval
- SC-P2.criteria-v2 (:321): criteria engine v2: freshness stamps and doubt-expansion rules
- SC-P2.graph-pipeline (:322): the graph-compilation pipeline v1
- SC-P2.hecvat-vpat (:323): HECVAT 4 and the VPAT ACR
- SC-P2.threat-model (:324): threat-model tests and drills, wired
- SC-P4.kill-drill (:325, SCOPE-PHASE-4): the kill switch and the serious-event transition, drilled
- SC-P4.live-delivery (:326, SCOPE-PHASE-4): live delivery-state measurement in the field
- SC-P5.wedges (:327, SCOPE-PHASE-5): adjacent wedges on the same four objects
- SC-P5.perception (:328, SCOPE-PHASE-5): perception, only on the founder's wedge-proof judgment
- SC-P5.multilingual (:329, SCOPE-PHASE-5): multilingual intake (ruling 113)
