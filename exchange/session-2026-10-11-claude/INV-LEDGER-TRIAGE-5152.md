*Saved verbatim by the orchestrating hand from investigator 5152's SubagentHandback message (the Phase 1 triage of the capability ledger under ruling 283; report-only; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:02 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# INV-LEDGER-TRIAGE-5152: Phase 1 triage of the capability ledger under ruling 283

Investigator 5152. Report-only. The hand saves this text as `INV-LEDGER-TRIAGE-5152.md`. Ruling 283 is at `exchange/RULINGS_2026-10-14.md:21`.

## STATE

**Clock.** Opened Thu Oct 15 21:35:24 IST 2026 and closed Thu Oct 15 21:58:21 IST 2026. Both read with `TZ=Asia/Kolkata date`.

**H, the checkout I worked from.** `<HOME>/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211`, HEAD `61484fd7f`. `git status --porcelain | wc -l` printed 0 at close.

**Which main I read.**
- H's `origin/main` ref is stale at `35ce008d8` (#334). I was not allowed to fetch.
- The record names main as `fafca3cf0`, after MB-1 (#336) and RULINGS-2 (#337) (`STATE-2026-10-11.md:1971`, `:1981`). Those objects are not in H's store.
- So I read main `fafca3cf0` from the hand's idle RULINGS-2 landing clone, `<S>/rulings2-land/clone`. I used only `git log`, `show`, `grep`, `diff --stat`, `ls-tree` and `cat-file`, all read-only. That clone is not the worktree the brief named, so I disclose it.
- The ledger in H is byte-identical to `35ce008d8`'s (`git diff --stat origin/main HEAD -- exchange/CAPABILITY_LEDGER.md` printed nothing).
- The triage below is of main's ledger at `fafca3cf0`, sha256 `4029e04ebed117328d24aa1ba9cd585e742ba72b55574b8c1aead0738748e028`.

**What I read.**
- `exchange/THE_HANDOFF.md` §8, lines 1932–2110, and its curated index.
- Rulings:
  - 107, 108, 113 at `exchange/RULINGS_2026-09-25.md:30/33/48`.
  - All of `RULINGS_2026-10-11.md`, `RULINGS_2026-10-13.md` and `RULINGS_2026-10-14.md`.
  - The rulings of `RULINGS_2026-09-30.md` named below.
- The ledger: its header, and every non-GREEN row in full.
- `packages/spine/tests/test_capability_ledger.py`: its docstring at :1–186 and its pinned sets at :213–294 and :659–666.
- `exchange/TESTING_DOCTRINE.md` §8, lines 70–161.
- `exchange/FLOOR-ENUMERATIONS.md`: its head, and every SEALED — PENDING line.
- `exchange/session-2026-10-11-claude/`:
  - `STATE-2026-10-11.md` and `FOUNDER-BATCH-2026-10-11.md`, by grep.
  - `floors-SUMMARY-2026-10-11.md`.
  - `ledger/M-LEDGER-CORR-round2-report.md`.
  - The floors maker reports named below.
- On main:
  - The docstrings of the test modules added since 2026-09-26.
  - The maker and door reports of the r16 units named below.
  - `worker.py`, `tripwire.py`, `damper.py`, `token.py`, `reassess.py`, `dispatch.py`, `ReportPage.tsx` and migration 0126, at the lines cited.

**What I wrote and deleted.**
- My own files went only under `<S>/5152/`:
  - three parser scripts of my own (run with `python3 -I`);
  - copies of the ledger at `fafca3cf0` and at historical commits;
  - the triage TSV and the generated table.
- `rm -r <S>/5152` returned rc 0 at close, and `ls` then printed "No such file or directory".
- I ran no repo module, no repo test, no container, no `gh` and no fetch.

**Slips, disclosed.**
1. Two command chains began with `cd`: `cd /private/tmp && for …`, and `cd "<H>" 2>/dev/null; grep …`. That is the E-3 class. Every path in both was absolute, and nothing was written outside `<S>/5152`.
2. `git ls-files -- 'exchange/*floors*' …` did not exclude the walled lanes. It printed two walled file names, `exchange/founder-lane/DIRECTED_FLOORS.md` and `exchange/sealed-lane/DIRECTED_FLOORS.md`. I opened neither and used neither.

## THE TWO COUNTINGS

All three countings below are of column 8 (`state`) of the ledger's `| <ID>` table rows. Every row splits on `|` into exactly 10 fields (212/212 rows, checked with awk on NF).

**A. The hand's count today.** Ledger bytes of `f05c1bc6b` (2026-10-01), identical in H and at `35ce008d8`.
- Command: `awk -F'|' '/^\| [A-Z]/ {s=$9; gsub(/^ +| +$/,"",s); c[s]++} …'`.
- Result: 59 GREEN, 60 AMBER, 63 RED, 12 WAITS-FOUNDER, 12 SCOPE-PHASE-2, 3 SCOPE-PHASE-5, 2 SCOPE-PHASE-4, 1 SUPERSEDED→G-J1-b2. That is 212 rows, and it reproduces the hand's figures exactly.

**B. Main now, `fafca3cf0`.** The same command gives 59 GREEN, **61 AMBER, 62 RED**, 12 WAITS-FOUNDER, 12 SCOPE-PHASE-2, 2 SCOPE-PHASE-4, 3 SCOPE-PHASE-5, 1 SUPERSEDED. That is 212 rows.

**Rows that moved since the ledger's last landing.** The last landing is in the window: MB-1, #336, `f3ed1644b`, 2026-10-15 19:49:55 +0530. It is the only ledger commit after `f05c1bc6b`.
- Main has 35 ledger commits: H's 34 plus `f3ed1644b` (`comm -3` of the two `git log --format=%H -- exchange/CAPABILITY_LEDGER.md` lists).
- `git diff -U0 35ce008d8 fafca3cf0 -- exchange/CAPABILITY_LEDGER.md` shows:
  - **J-1.interrupted moved RED → AMBER.** Its mechanism is now `route:GET /r/{receipt}` and its witness is journey 1.
  - J-1 stays AMBER. It gained `route:GET /r/{receipt}` and `test_member_door.py::MemberDoor::test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`, and its capability text changed.
  - J-1.outsider stays AMBER. Its mechanism and text changed.
  - The counts block changed: AMBER 60→61, RED 63→62.
- #337 (`fafca3cf0`) did not touch the ledger.

**C. The 2026-10-14 question's "53 GREEN, 27 AMBER, 15 RED, 70 UNMEASURED".** I could not reproduce or define these figures. They are not established.
- They sum to 165, not 212.
- The hand's record says it "measured before asking" but names no command (`STATE-2026-10-11.md:1931`). `FOUNDER-BATCH-2026-10-11.md:442` calls them "rows".
- I recounted the state column at every one of the 34 ledger commits in H's history with my own parser, in three variants:
  - the plain state;
  - state with floor UNMEASURED overriding it;
  - non-ac rows only.

  None gives 53/27/15/70. The nearest is `40f1bbf2b`, with GREEN 53 but AMBER 60 and RED 61.
- **No evidence cell anywhere says UNMEASURED: 0 of 212 rows.** The word appears only in the floor column, on all 72 `ac` rows; the other 140 rows read `n/a`.
- For contrast, ruling 157's question on 09-30 quoted "59 GREEN, 59 AMBER, 64 RED, 12 waiting on you (212 rows)". That matches the state column exactly at `7d9409626`…`5f149842d`. So the earlier question did use column 8.

**What ruling 283's bar measures against.**
- "Every row GREEN or deferred" is the state column. Today 153 rows are not GREEN: 61 AMBER, 62 RED, 12 WAITS-FOUNDER, 17 SCOPE-PHASE-n and 1 SUPERSEDED.
- "Nothing stays unmeasured" can only mean the floor column. There, 72/72 `ac` rows read UNMEASURED, and `git ls-tree -r origin/main evidence/floors` is empty. The test makes a measured floor a precondition of GREEN for every `ac` row: rule 5 refuses `n/a` on an ac row, rule 6 refuses GREEN with UNMEASURED (`test_capability_ledger.py:23–28`).
- **The "evidence cell says UNMEASURED even if GREEN" set is empty** (0 rows, by the awk on column 7).

## THE TRIAGE TABLE

**Scope and notation.**
- The table covers all 153 non-GREEN rows of main's ledger (`fafca3cf0`), in table order. Each id was classified exactly once; my join script checked 153 classified, 0 missing, 0 duplicates.
- "What GREEN takes" is the row's first unmet precondition, coded (a) RUN, (b) WITNESS, (c) UNIT, (d) HIS, (e) SCOPE, (n) not applicable to a SUPERSEDED row.
- **+F**: every `ac` row also needs its AC floor measured, with a record under `evidence/floors/`, before it can be GREEN. That is test rules 5 and 6.
- Evidence paths are shortened to their last two components and marked `…/`.
- `(:NN)` is a line of `exchange/FLOOR-ENUMERATIONS.md`.
- `STATE:NN` is `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`.
- "5004" is the ledger-correction maker's unlanded branch, `claude/ledger-corr-5004` (`ledger/M-LEDGER-CORR-round2-report.md`).

| id | class | state | evidence cell (first words, ≤ 15) | what GREEN takes | proposed disposition |
|---|---|---|---|---|---|
| L-S2 | loop | AMBER | evals/records/the-62-final.json; …/u11e-terminal-organ-2026-09-24/DOOR-4470.md; evals/records/the-47-split-2026-08-28.json | (c) UNIT — the mind is unbuilt on main; the row's only witness stubs it (test_living_loop.py:58-59, the row's words) | GREEN-BY-UNIT the mind (ruling 253; queued, STATE:1754) — then his key (ruling 268) |
| L-S4.close | loop | AMBER | …/u11h-offspan-draft-2026-09-24/DOOR-4482.md; …/u11j-reopened-drafts-2026-09-24/DOOR-4495.md | (b) WITNESS — the row's own pointer: the resolve road "written, not walked" is G-LS-2's E* test | GREEN-BY-WITNESS (G-LS-2's E* test through the console close route) |
| L-S5.verify | loop | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (c) UNIT — the web reporter's ask and the sample sends are unbuilt (row; ruling 207 after the member's door) | GREEN-BY-UNIT ruling 207's web ask (after MB-2 and U3; unit not named in the record I read) + the sample sends |
| L-S6 | loop | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (c) UNIT — step 2 not invoked (G-LS-3); ruling 166 puts all of step 2 in Phase 1 | GREEN-BY-UNIT AU-2 (ruling 166's reading, RULINGS_2026-09-30.md:352) — after he ratifies the drafted doubt rules |
| L-S7 | loop | AMBER | …/n2-fake-wires-2026-09-24/DOOR-4448.md; …/r1-engine-unit-2026-09-24/DOOR-4522.md | (c) UNIT — fake wires only; Phase 1 now carries the real wire (ruling 251) and one real SES row (ruling 167) | GREEN-BY-UNIT the wire + U3 — then his activations (rulings 254, 256, 167) |
| L-S8 | loop | AMBER | …/u11e-terminal-organ-2026-09-24/DOOR-4470.md; …/u11ec-verified-seal-2026-09-24/DOOR-4493.md; …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — local test authority only; no production signer (G-I-6g) | GREEN-BY-UNIT the production signer (ruling 138) — then one real 60-min run (ruling 168, under 111/139) |
| AC-1 | ac | AMBER | …/u11e-terminal-organ-2026-09-24/DOOR-4470.md; …/r1-engine-unit-2026-09-24/DOOR-4522.md | (d) HIS — floor UNMEASURED; AC-1's eight scenarios SEALED — PENDING (FLOOR-ENUMERATIONS.md:17); also G-A1-a/b, one real SES row (167) | HIS-WORD resolve the sealed-lane read refusal so AC-1's eight scenarios are published (FLOOR-ENUMERATIONS.md:7) |
| AC-2 | ac | AMBER | …/n2c-wire-in-2026-09-24/DOOR-4464.md; evals/records/redoor-d122-2026-08-24.md | (d) HIS — floor UNMEASURED; the six governed send classes SEALED — PENDING (:27); also G-A2-a (act 10), G-A2-b/c | HIS-WORD the same sealed-lane question (AC-2's 18-cell classes) |
| AC-3 | ac | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (d) HIS — floor UNMEASURED; the twelve conditions SEALED — PENDING (:31), his to publish (ruling 149); DL1's two legs landed (#323) | HIS-WORD the same sealed-lane question (AC-3's twelve; ruling 149) |
| AC-4 | ac | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (c) UNIT — floor UNMEASURED, no sealed mark for AC-4; the 32-trace harness is maker 5006's branch (STATE:515), not on main | GREEN-BY-UNIT AC-4 harness (maker 5006; not in the queue at STATE:1754) + EM-4 (SEC-5) |
| AC-5 | ac | AMBER | evidence/maps/worker-latency-analysis-2026-09-24.md | (c) UNIT — floor UNMEASURED; the campaign record is off main (floors/INV-AC5-RERUN-5114.md, GREEN by its own words) | GREEN-BY-UNIT AC-5 (docket) |
| AC-6 | ac | AMBER | evidence/maps/acceptance-2026-09-24.md; evals/records/the-47-split-2026-08-28.json | (d) HIS — floor UNMEASURED; the 824 allocation SEALED — PENDING (:51); graded runs are his fires (ruling 143) | HIS-WORD the same sealed-lane question (AC-6's allocation); and the paid fires (G-A6-c) |
| AC-7 | ac | AMBER | …/w1b-reader-guard-2026-09-24/DOOR-4514.md | (d) HIS — floor UNMEASURED; matrix/journeys/AT pairs/profiles SEALED — PENDING (:59); auditor his (141) | HIS-WORD the same sealed-lane question (AC-7's lists); and the auditor's contract (G-A7-d) |
| AC-8 | ac | AMBER | evidence/maps/acceptance-2026-09-24.md | (d) HIS — floor UNMEASURED; "falsely-reported" and the 1,440 corpus SEALED — PENDING (:67) | HIS-WORD the same sealed-lane question (AC-8's meaning and corpus) |
| AC-9 | ac | RED | (empty) | (d) HIS — mechanism —; AC-9 unit fully doored off main (STATE:989) moves it to AMBER only; 8×4 shapes SEALED — PENDING (:73) | HIS-WORD the same sealed-lane question (AC-9's shapes); GREEN-BY-UNIT AC-9 first for AMBER |
| AC-10 | ac | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (d) HIS — floor UNMEASURED; twelve boundaries SEALED — PENDING (:79); #332 built 5×2×100 (row text stale) | HIS-WORD the same sealed-lane question (AC-10's twelve boundaries) |
| AC-11 | ac | AMBER | evidence/maps/acceptance-2026-09-24.md | (d) HIS — floor UNMEASURED; classes/axes/arrays SEALED — PENDING (:85) | HIS-WORD the same sealed-lane question (AC-11's classes) |
| AC-12 | ac | AMBER | …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md | (d) HIS — floor UNMEASURED; thirty tamper families SEALED — PENDING (:91) and a p99 clause for him (:91) | HIS-WORD the same sealed-lane question (AC-12's families) + the binding p99 |
| AC-13 | ac | RED | (empty) | (d) HIS — mechanism —; 24 scenarios and throttle legs SEALED — PENDING (:97); producer is THE APPEALS | HIS-WORD the same sealed-lane question (AC-13's scenarios); GREEN-BY-UNIT THE APPEALS first for AMBER |
| AC-14 | ac | AMBER | evidence/maps/acceptance-2026-09-24.md | (d) HIS — floor UNMEASURED; twelve lanes and 48 state cases SEALED — PENDING (:103); native reviewers his (141) | HIS-WORD the same sealed-lane question (AC-14's lanes) |
| AC-15 | ac | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (d) HIS — floor UNMEASURED; the 120 replays' schedule law SEALED — PENDING (:109) | HIS-WORD the same sealed-lane question (AC-15's replay law) |
| AC-16 | ac | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (d) HIS — floor UNMEASURED; the 8×2×2 SEALED — PENDING (:115); elevation producer is AC-16's unit | HIS-WORD the same sealed-lane question (AC-16's 8×2×2); GREEN-BY-UNIT AC-16 for the producer |
| G-LS-1 | loop | AMBER | …/rideback-pair-2026-09-30/DOOR-4720.md; …/rideback-pair-2026-09-30/DOOR-4720-U-CU.md; …/rideback-pair-2026-09-30/BYPASS-4722.md | (c) UNIT — "Only the texted half is built" (row); web ask (ruling 207), approve screen (ruling 147); witnesses isolated (admission per ruling 159) | GREEN-BY-UNIT ruling 207's web ask + the approve screen (unnamed) — then E1's admission (ruling 159) |
| G-LS-2 | loop | RED | (empty) | (b) WITNESS — a test row; every mechanism it names is on main (inferred from the row's own capability) | GREEN-BY-WITNESS (ruling 76's story as one E* test, console close, fresh tenant, published CLI) |
| G-LS-3 | loop | AMBER | unsettled: whether step 2 is Phase-1 scope (map §5 item 14: Phase 1 names criteria | (c) UNIT — the `unsettled:` scope question is answered: ruling 166 puts all of step 2 in Phase 1 | GREEN-BY-UNIT AU-2 (ruling 166) — the unsettled mark itself is settled by 166 (a ledger correction owed) |
| L-S4.machine-done | loop | AMBER | exchange/RULINGS_2026-09-25.md; …/machine-done-2026-09-26/DOOR-4610.md | (c) UNIT — ruling 217 answers the row's fork; its reading names unit MD-2 for the two clauses (RULINGS_2026-09-30.md:510) | GREEN-BY-UNIT MD-2 (ruling 217's reading; not on the docket list) |
| L-S7.zero-audience | loop | AMBER | exchange/RULINGS_2026-09-25.md; …/zero-audience-2026-09-26/DOOR-4613.md | (b) WITNESS — "AMBER because both witnesses are isolated" (row) | GREEN-BY-WITNESS (an E* walk of the zero-audience rest) |
| G-A1-a | ac | RED | (empty) | (d) HIS — the generator's 8 scenarios are SEALED — PENDING (:17); machinery may be built (ruling 200) | HIS-WORD the same sealed-lane question (AC-1) |
| G-A1-b | ac | RED | (empty) | (c) UNIT — no late_not_campus performer on main (r16's late-disposition unit is a read only: test_disposition_preflight.py:1-3) | GREEN-BY-UNIT late_not_campus performer (unnamed; new) |
| G-A2-a | ac | RED | exchange/digests/cost-ledger-2026-09-24.md; exchange/digests/2026-09-24.md | (d) HIS — "it lands after the founder's act 10" (row) | HIS-WORD act 10 (G-1 with D10): done, or still owed? |
| G-A2-b | ac | RED | (empty) | (c) UNIT — `load_token` has no production caller on main (token.py:333; grep) | GREEN-BY-UNIT AC-2 (inferred from FOUNDER-BATCH item 29; whether it wires load_token is not established) |
| G-A2-c | ac | RED | (empty) | (d) HIS — AC-2's matrices exist off main (M-AC2-5005 round 4: 8 NOT REFUSED of 54); the 18-cell classes SEALED — PENDING (:27) | HIS-WORD the same sealed-lane question (AC-2); GREEN-BY-UNIT AC-2 for the 54-cell cures |
| G-A2-d | ac | AMBER | unsettled: the map records the policy floors in the epoch NEITHER BUILT, but `test_policy_floors.py` witnesses | (d) HIS — inferred: dispatch.py's docstring files the blast-radius cap as Q-22, no ratified value; the unsettled reading stays a door's | HIS-WORD Q-22: the cap on how many people one signature may reach before a second is required |
| G-A3 | ac | RED | (empty) | (d) HIS — first two legs landed with DL1 (#323; 5004's unlanded correction); the twelve are his to publish (ruling 149) | HIS-WORD the same sealed-lane question (AC-3's twelve) |
| G-A4-a | ac | RED | (empty) | (c) UNIT — SMS deflection seal not established on main; the queued web half rides ruling 160's mark-and-scrub and ruling 173 | GREEN-BY-UNIT queued-deflection unit (rulings 160, 173; unnamed) — SMS seal: owner not established |
| G-A4-b | ac | RED | (empty) | (c) UNIT — ladder built (0127; 5004's correction); SEC-5's issuance limit is EM-4 (RULINGS_2026-09-30.md:436) | GREEN-BY-UNIT EM-4 — and a ledger move naming 0127's ladder |
| G-A4-c | ac | RED | (empty) | (a) RUN — the class is on main (0127; test_governed_handoff.py); the row's mechanism cell is only unfilled (5004) | GREEN-BY-RUN ledger move under ruling 125 + E*/carve-out reading of test_governed_handoff (floor still owed: +F) |
| G-A4-d | ac | RED | (empty) | (c) UNIT — the ≈40-trace matrix is AC-4's harness (32 traces, maker 5006, off main) | GREEN-BY-UNIT AC-4 harness |
| G-A6-a | ac | AMBER | (empty) | (c) UNIT — "No confusion matrix is computed" (row) | GREEN-BY-UNIT confusion-matrix leg of the grading law (unnamed) |
| G-A6-b | ac | RED | (empty) | (d) HIS — "under the sealed allocation" (row); 824 allocation SEALED — PENDING (:51) | HIS-WORD the same sealed-lane question (AC-6) |
| G-A6-c | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (d) HIS — graded runs on the real provider: fires are his (ruling 143); key placement his (ruling 268) | HIS-WORD when to fire the first graded tranche (after the mind lands) |
| G-A7-a | ac | RED | (empty) | (c) UNIT — screens for the 10 API-only acts; ruling 147 derives operator screens, DRAFT until his weekly lock | GREEN-BY-UNIT the ten derived screens (ruling 147; unnamed) |
| G-A7-b | ac | RED | (empty) | (d) HIS — 24 scripts and the profiles SEALED — PENDING (:59) | HIS-WORD the same sealed-lane question (AC-7) |
| G-A7-c | ac | RED | (empty) | (d) HIS — the document is on main (design/ACCESSIBILITY_MATRIX.md, 5004); a document is no mechanism in the ledger's vocabulary (SETTLEMENT-REGISTER-2026-10-01.md:1141); the 50 rows are SEALED — PENDING (:59) | HIS-WORD may a document-only row close on a tracked document, or be superseded onto AC-7? |
| G-A7-d | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (d) HIS — the auditor's 72 runs; the contact and contract are his (ruling 141) | HIS-WORD the auditor's engagement (ruling 141's search) |
| G-A8-a | ac | RED | (empty) | (d) HIS — "falsely-reported" SEALED — PENDING (:67) | HIS-WORD the same sealed-lane question (AC-8) |
| G-A8-b | ac | RED | (empty) | (d) HIS — the 1,440 corpus's surfaces × families SEALED — PENDING (:67) | HIS-WORD the same sealed-lane question (AC-8) |
| G-A9-a | ac | RED | (empty) | (c) UNIT — AC-9 unit (fully doored, off main) builds the system-time half for routing only (M-AC9-5024 round 3 :65); valid time unbuilt | GREEN-BY-UNIT AC-9 + a valid-time unit (unnamed) |
| G-A9-b | ac | RED | (empty) | (d) HIS — 8 × 4 strata SEALED — PENDING (:73); the 24 probes are the hand's derivation (STATE:676) | HIS-WORD the same sealed-lane question (AC-9) |
| G-A9-c | ac | RED | (empty) | (c) UNIT — AC-9 unit builds the 23P01 constraint; "No product writer of the mirror exists" (M-AC9-5024 round 3 :67) | GREEN-BY-UNIT AC-9 + a memberships-mirror writer (unnamed) |
| G-A10-a | ac | RED | (empty) | (c) UNIT — #332 wired resume_send and mark_ambiguous (worker.py:911-985); "No dead-letter, no reaper" still (worker.py:209) | GREEN-BY-UNIT IF-2 (the dead-letter; ruling 190 names it) — and a ledger move for the half #332 built |
| G-A10-b | ac | RED | (empty) | (a) RUN — built by #332: 0130 + reconcile_ambiguous on the 15-minute window (worker.py:202-203; test_ac10_crash_replay) | GREEN-BY-RUN ledger move under ruling 125 citing #332's doors (floor still owed: +F) |
| G-A10-c | ac | RED | (empty) | (c) UNIT — U12, "a different lineage's maker" (row); its status is not in what I read | GREEN-BY-UNIT U12 (status not established) |
| G-A10-d | ac | RED | (empty) | (d) HIS — #332 built 5 kill points × 2 channels × 100; the twelve boundaries SEALED — PENDING (:79) | HIS-WORD the same sealed-lane question (AC-10) |
| G-A11-a | ac | RED | (empty) | (d) HIS — the 24 axes and covering arrays SEALED — PENDING (:85) | HIS-WORD the same sealed-lane question (AC-11) |
| G-A11-b | ac | RED | (empty) | (c) UNIT — "A recipient-resolution property suite" is not on main (row; no module found) | GREEN-BY-UNIT recipient-resolution property suite (unnamed) |
| G-A12-a | ac | RED | (empty) | (c) UNIT — salted commitment and `tsa2_ref` writer missing (row); ruling 258's reading builds the verifier corpus now | GREEN-BY-UNIT AC-12 verifier leg (unnamed) |
| G-A12-b | ac | RED | (empty) | (d) HIS — thirty families SEALED — PENDING (:91) | HIS-WORD the same sealed-lane question (AC-12) |
| G-A13-a | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — the WAITS mark is answered: ruling 144 (receipt + one-time code); MB-1 landed the receipt half (#336) | GREEN-BY-UNIT MB-2 (named in J-1/J-1.interrupted; not on the docket list) |
| G-A13-b | ac | RED | (empty) | (c) UNIT — the appeal producer and route | GREEN-BY-UNIT THE APPEALS (docket; gate running, STATE:1983) |
| G-A13-c | ac | RED | (empty) | (c) UNIT — departed-member door with proofing; ruling 144 keeps canon's stricter door | GREEN-BY-UNIT departed-member door (unnamed) |
| G-A13-d | ac | RED | (empty) | (c) UNIT — first `shred_envelope` caller; ruling 263 names a "record expired" outcome, owner not established | GREEN-BY-UNIT (not established: THE APPEALS or a retention unit) |
| G-A13-e | ac | RED | (empty) | (d) HIS — the 24 scenarios and throttle legs SEALED — PENDING (:97) | HIS-WORD the same sealed-lane question (AC-13) |
| G-A14-a | ac | RED | (empty) | (c) UNIT — `reassess_notice` still has no production caller (escalation.py:39 says so; grep) | GREEN-BY-UNIT RA-1 (ruling 164, planned afresh) |
| G-A14-b | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (d) HIS — the lanes SEALED — PENDING (:103) and the native-speaker review his (rulings 84, 141) | HIS-WORD the same sealed-lane question (AC-14) + the reviewers' engagement |
| G-A14-c | ac | RED | (empty) | (c) UNIT — the per-lane ceiling (RULINGS_2026-09-30.md:436 names TW-2 = G-A14-c) | GREEN-BY-UNIT TW-2 |
| G-A15-a | ac | RED | (empty) | (c) UNIT — no merge performer (handoff.py:855 still waits on it) | GREEN-BY-UNIT merge performer (unnamed) |
| G-A15-b | ac | AMBER | exchange/DOCKET-2026-09-24.md; …/u11i-reterminalize-2026-09-24/DOOR-4525.md | (a) RUN — built (#233); AMBER for one door and the local-TSA path outside HEDGED (row) | GREEN-BY-RUN a door's Linux run of test_terminal_organ and test_living_loop by name (floor still owed: +F) |
| G-A15-c | ac | RED | (empty) | (c) UNIT — retention performers (`retention.*`) absent (row) | GREEN-BY-UNIT retention performers (unnamed; ruling 250's installation is infrastructure) |
| G-A15-d | ac | RED | (empty) | (c) UNIT — restore target and legs absent (row) | GREEN-BY-UNIT restore leg (unnamed) |
| G-A15-e | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — the WAITS mark is answered: ruling 148 makes the ceremony the hand's on a simulator key; the real KEK act stays his | GREEN-BY-UNIT W8-1 (ruling 148) — the real ceremony stays his, outside Phase 1's claim |
| G-A15-f | ac | RED | (empty) | (d) HIS — the 120 replays' schedule law SEALED — PENDING (:109) | HIS-WORD the same sealed-lane question (AC-15) |
| G-A16-a | ac | RED | (empty) | (c) UNIT — the elevation producer | GREEN-BY-UNIT AC-16 (docket) |
| G-A16-b | ac | WAITS-FOUNDER | exchange/RULINGS_2026-09-24.md | (c) UNIT — the WAITS mark is answered for the fictional campus: ruling 140 (the hand seeds the seats); real seats his | GREEN-BY-UNIT REG-1 (inferred: ruling 259 class 5's registry by name) |
| G-A16-c | ac | RED | (empty) | (c) UNIT — shielded export view and the static schema proof absent (row) | GREEN-BY-UNIT shielded export (unnamed) |
| G-A16-d | ac | RED | (empty) | (d) HIS — the 8 × 2 × 2 SEALED — PENDING (:115) | HIS-WORD the same sealed-lane question (AC-16) |
| G-J1-b | journey | SUPERSEDED→G-J1-b2 | exchange/RULINGS_2026-09-25.md; exchange/DOCKET-2026-09-25.md | (n) n/a — SUPERSEDED onto G-J1-b2 (ruling 116); not AMBER, RED or UNMEASURED | none (G-J1-b2 carries the work) |
| G-J4-a | journey | RED | …/u2-landing-floor-2026-09-24/DOOR-4447.md | (d) HIS — the host prerequisite is documented on main (infra/README.md; MAKER-4635 says a document does not meet GREEN); the other road edits the sealed Dockerfile | HIS-WORD is the documented host prerequisite enough to close G-J4-a, or must migrate.py ship in the image (a Dockerfile edit)? |
| G-J4-b | journey | RED | (empty) | (a) RUN — built: test_process_export.py, real API and worker to the published CLI; "E* admission needs a dated doctrine append and an independent door" (its docstring) | GREEN-BY-RUN admission (ruling 159) + a door's run + ledger move |
| G-J4-c | journey | RED | (empty) | (a) RUN — built: packages.spine.operations.beat_watch, test_beat_watch.py, infra/BEAT_WATCH.md; pages at the seam | GREEN-BY-RUN admission (ruling 159) + a door's run + ledger move |
| G-J5-c | journey | RED | exchange/DOCKET-2026-09-24.md | (d) HIS — "a network act" (row): the public mirror's sync is a publication | HIS-WORD may the hand sync the public verifier mirror with P-1 … P-2d, and when? |
| G-I-1g | integration | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — the WAITS mark is answered for the code: ruling 138 builds the adapter to its seam against a local fake | GREEN-BY-UNIT the wire (fully doored, queued) — then his Twilio test credentials (rulings 254, 256) |
| G-I-2g | integration | RED | WIRE_GATE_CHECKLIST.md | (c) UNIT — "It comes after G-I-1g" (row) | GREEN-BY-UNIT the wire — then his credentials (rulings 254, 256) |
| G-I-3g | integration | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — ruling 138 builds the SES adapter to its seam; the real row is his activation (ruling 167) | GREEN-BY-UNIT U3 — then his SES activation (ruling 167) |
| G-I-4g | integration | RED | WIRE_GATE_CHECKLIST.md | (c) UNIT — "It comes after G-I-3g" (row); ruling 167's reading names the signed webhooks U5 | GREEN-BY-UNIT U5 |
| G-I-6g | integration | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — rulings 139 (DigiCert, Sectigo) and 191 answer the name and ceiling; ruling 138 builds the signer to its seam | GREEN-BY-UNIT production signer — then one real run (ruling 168) |
| G-I-7g | integration | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — ceiling ratified (ruling 255); the mind is fully doored and queued | GREEN-BY-UNIT the mind — then his key (ruling 268) and his fire (ruling 143) |
| G-FM-1 | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — the box is honoured now (Docker 15.35 GiB, STATE:435; rulings 96, 258); the AC-5 campaign record is off main | GREEN-BY-UNIT AC-5 (docket) |
| G-FM-2 | ac | WAITS-FOUNDER | evidence/maps/sweep-2-founder-dependencies-2026-09-24.md | (c) UNIT — no load harness (floors summary :18); the box is available (STATE:435) | GREEN-BY-UNIT AC-12 load harness (unnamed) — and his word on the binding p99 (FLOOR-ENUMERATIONS.md:91) |
| G-FM-3 | ac | RED | (empty) | (c) UNIT — "measured throughout G-FM-2" (row); ruling 168: local authority plus one real run | GREEN-BY-UNIT with G-FM-2's harness — then the real run (ruling 168) |
| G-FM-4 | ac | RED | (empty) | (c) UNIT — "It rides G-A15-d" (row) | GREEN-BY-UNIT restore leg (G-A15-d) |
| J-1 | journey | AMBER | evidence/maps/journeys-2026-09-24.md; …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j1-2026-09-25/DOOR-4550.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — "a texter is given no link yet (MB-1s), and there is no member session or record (MB-2)" (row, after #336) | GREEN-BY-UNIT MB-2 and MB-1s (not on the docket list) — then a run naming test_journey_1 |
| J-2 | journey | AMBER | evidence/maps/journeys-2026-09-24.md; …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j2-2026-09-25/DOOR-4552.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — "Ten console acts have no screen" (row) | GREEN-BY-UNIT the ten derived screens (G-A7-a; ruling 147) |
| J-3 | journey | AMBER | evidence/maps/journeys-2026-09-24.md; …/n2c-wire-in-2026-09-24/DOOR-4464.md; …/m4-j3-2026-09-25/DOOR-4551.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — fake wires only, no reply path; the page "carries no content" | GREEN-BY-UNIT the wire — and his word on whether the page's content is Phase 1 (STATE:354 names it his design round) |
| J-4 | journey | AMBER | evidence/maps/journeys-2026-09-24.md; …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j4-2026-09-25/DOOR-4553.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — row stale on four clauses (G-J4-b, G-J4-c, G-J4-d, #332 now on main); "a reaper, a dead-letter … and a restore are not built" still true (worker.py:209; G-A15-d) | GREEN-BY-UNIT IF-2 + the restore leg — then a correction of the stale clauses |
| J-5 | journey | AMBER | evidence/maps/journeys-2026-09-24.md; …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/m4-j5-2026-09-25/DOOR-4549.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (c) UNIT — "The as-of question cannot be asked (AC-9)" (row) | GREEN-BY-UNIT AC-9 (+ the valid-time half) |
| J-1.distress | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/u2e-sms-webhook-2026-09-24/DOOR-4455.md; …/m4-j1-2026-09-25/DOOR-4550.md | (c) UNIT — the SMS dead end; ruling 126 ends a texted emergency by a human's recorded attempt (EM-1); "retry ladder" stale (5004) | GREEN-BY-UNIT EM-1 (docket) — then J6 (ruling 246, the never-rendered web card), TL-1/EM-4 (ruling 182) and the lanes (sealed) |
| J-1.ambiguity | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j1-2026-09-25/DOOR-4550.md; …/m4-j2-2026-09-25/DOOR-4552.md | (c) UNIT — "there is no screen" (row); U3 abstention not walked | GREEN-BY-UNIT the ratify screen (ruling 147; unnamed) + an abstention walk |
| J-all.inaccessible | journey | AMBER | …/w1b-reader-guard-2026-09-24/DOOR-4514.md; …/m4-j2-2026-09-25/DOOR-4552.md | (c) UNIT — "Ten acts have no screen. No assistive-technology run exists" (row) | GREEN-BY-UNIT the ten derived screens — then the auditor's runs (his, ruling 141) |
| J-1.interrupted | journey | AMBER | …/mb1-receipt-door-2026-10-01/DOOR-4818.md; …/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md | (c) UNIT — moved RED → AMBER by #336; "there is no member session … (MB-2's code door is the later cure)" (row) | GREEN-BY-UNIT MB-2 |
| J-2.interrupted | journey | AMBER | …/u2g-console-text-2026-09-24/DOOR-4472.md; …/m4-j2-2026-09-25/DOOR-4552.md | (c) UNIT — "server-side revocation is a seam (a copied token outlives logout)" (row) | GREEN-BY-UNIT server-side session revocation (unnamed) |
| J-2.unavailable | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j2-2026-09-25/DOOR-4552.md | (c) UNIT — seat binding (OP-2; DOOR-OP2-a A4 says the clause is false on OP-2's branch); backup seat (REG-1); pager a seam (I-10) | GREEN-BY-UNIT OP-2 (+ REG-1) — the pager wire per I-10's disposition |
| J-3.stale-approval | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/n2c-wire-in-2026-09-24/DOOR-4464.md; …/m4-j3-2026-09-25/DOOR-4551.md | (d) HIS — "G-1 is not on `main`" (row); G-1 lands after his act 10 (G-A2-a) | HIS-WORD act 10 (shared with G-A2-a) |
| J-3.delivery | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/m4-j3-2026-09-25/DOOR-4551.md | (c) UNIT — ambiguity clauses stale since #332; U11i's holds have no producer (TERM-1 builds performers; ruling 183's HR-1 the tasks); no reaper (IF-2) | GREEN-BY-UNIT TERM-1 (docket) + HR-1 + IF-2 |
| J-all.privacy | journey | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md; …/n2c-wire-in-2026-09-24/DOOR-4464.md; …/m4-j1-2026-09-25/DOOR-4550.md; …/m4-j3-2026-09-25/DOOR-4551.md; …/census-head-options-2026-09-26/DOOR-4605.md; …/census-head-options-2026-09-26/BYPASS-4606.md | (c) UNIT — "Missing: an elevation producer. The export is the whole tenant chain" (row) | GREEN-BY-UNIT AC-16 (docket) + shielded export (G-A16-c) |
| J-1.appeals | journey | RED | (empty) | (c) UNIT — "nothing produces an appeal" (row) | GREEN-BY-UNIT THE APPEALS (docket) |
| G-J1-b2 | journey | AMBER | exchange/RULINGS_2026-09-25.md; …/first-email-optout-2026-09-26/DOOR-4612.md | (b) WITNESS — "AMBER because the act … is witnessed only in isolation and the one E* witness … opens the link only" (row) | GREEN-BY-WITNESS (an E* walk that POSTs the link and shows email withheld) |
| J-1.outsider | journey | AMBER | exchange/RULINGS_2026-09-25.md; …/outsider-2026-09-26/DOOR-4611.md | (d) HIS — "AMBER because the reporter-facing words await the founder's word" (row); no SMS or email carries the link (MB-1s) | HIS-WORD lock the reporter-facing DRAFT sentences at the weekly lock (ruling 147) — then MB-1s |
| I-1 | integration | AMBER | …/n2-fake-wires-2026-09-24/DOOR-4448.md | (c) UNIT — [seam]; the Twilio adapter (G-I-1g) | GREEN-BY-UNIT the wire — then his credentials (rulings 254, 256) |
| I-2 | integration | AMBER | …/u2e-sms-webhook-2026-09-24/DOOR-4455.md | (c) UNIT — [fake]; "It takes JSON, not Twilio's form-encoded body" (row; G-I-2g) | GREEN-BY-UNIT the wire |
| I-3 | integration | AMBER | …/n2-fake-wires-2026-09-24/DOOR-4448.md | (c) UNIT — [seam]; "The real SES adapter lands at the wire gate" (row) | GREEN-BY-UNIT U3 — then his SES activation (ruling 167) |
| I-4 | integration | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (c) UNIT — [sandbox]; unauthenticated webhook (G-I-4g) | GREEN-BY-UNIT U5 |
| I-6 | integration | AMBER | …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/tsa/digicert.txt | (c) UNIT — [charter]; "No production signer posts to either" (row) | GREEN-BY-UNIT production signer — then one real run (ruling 168) |
| I-7 | integration | AMBER | evals/records/the-62-final.json; evals/records/the-47-split-2026-08-28.json | (c) UNIT — [unconfigured]; the mind | GREEN-BY-UNIT the mind — then his key (ruling 268) |
| I-8 | integration | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (b) WITNESS — "The stub's witness is isolated" (row); the stub is "Phase 1's scope" | GREEN-BY-WITNESS (an E* witness of the sealed outage) |
| I-9 | integration | SCOPE-PHASE-2 | …/u2g-console-text-2026-09-24/DOOR-4472.md | (e) SCOPE — SSO is Phase 2 (row; SC-P2.sso; ruling 144: campus sign-on replaces the code in Phase 2) | DEFER Phase 2 — already SCOPE-PHASE-2; Phase 1 is local auth |
| I-10 | integration | AMBER | evals/records/door-page-lane-2026-08-28.md | (d) HIS — [seam]; no ruling I found names a pager wire for Phase 1 | DEFER Phase 2 — the page law runs at the seam; no pager provider is ruled into Phase 1 (inferred) |
| I-11 | integration | AMBER | …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/p2c-pathone-strict-2026-09-24/DOOR-4506.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md | (d) HIS — "AMBER because the public mirror's sync is not established (G-J5-c)" (row) | HIS-WORD the mirror sync (shared with G-J5-c) |
| I-12 | integration | SCOPE-PHASE-2 | infra/README.md | (e) SCOPE — "not an integration in Phase 1 (ruling 85)" (row) | DEFER Phase 2 — already SCOPE-PHASE-2 by ruling 85 |
| I-13 | integration | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — "Phase 2, pulled by demand" (row) | DEFER Phase 2 — already SCOPE-PHASE-2 (SC-P2.sis, SC-P2.reach) |
| R-S1.handoff-state | refusal | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (b) WITNESS — "The witnesses are isolated" (row) | GREEN-BY-WITNESS |
| R-S1.sms-body | refusal | AMBER | …/u2e-sms-webhook-2026-09-24/DOOR-4455.md | (b) WITNESS — "it is not in E\* and not carved out" (row) | GREEN-BY-WITNESS (or a carve-out reading: §8.4's trust-boundary validation precedent, inferred) |
| R-S2.pin | refusal | AMBER | evals/records/door-dispatch-lane-2026-08-29.md | (b) WITNESS — "The witness is isolated" (row) | GREEN-BY-WITNESS |
| R-S7.ceiling | refusal | AMBER | …/r1-engine-unit-2026-09-24/DOOR-4522.md | (b) WITNESS — "The witnesses are isolated; the exhaustive matrix is G-A3" (row); DL1's matrix landed (#323) | GREEN-BY-WITNESS (or GREEN-BY-RUN if a door reads DL1's matrix as the floor's carve-out, inferred) |
| R-S7b.store | refusal | RED | (empty) | (a) RUN — built: migration 0126 (main), test_store_terminal_holds.py; the advisory test inverted since R-1 (test_console_holds.py:794 on) | GREEN-BY-RUN carve-out reading + a door's run + ledger move |
| R-S8.tamper | refusal | AMBER | …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md; …/raw-seq-verdicts-2026-09-26/DOOR-4621.md; …/verdict-shapes-2026-09-26/DOOR-4624.md; …/verifier-nesting-2026-09-26/DOOR-4628.md | (a) RUN — "That run did not include `test_journey_5_verifier_establishes`, and this row's evidence holds no line … green run" (row) | GREEN-BY-RUN one recorded door run naming the three verifier modules green |
| R-S8.truncation | refusal | AMBER | …/p2d-ca-before-egress-2026-09-24/DOOR-4510.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md; …/walkjoin-truncation-2026-09-26/DOOR-4607.md; …/verdict-shapes-2026-09-26/DOOR-4624.md | (a) RUN — same words as R-S8.tamper (row) | GREEN-BY-RUN the same run |
| R-S8.immutable | refusal | AMBER | evals/records/redoor-d124-2026-08-25.md | (a) RUN — "No tracked record shows this module green by name" (row) | GREEN-BY-RUN a door's run naming test_schema_immutability green |
| SC-standing | scope | RED | (empty) | (c) UNIT — held/warned/appeal surface; ruling 144: the one-time code opens record and standing | GREEN-BY-UNIT MB-2 (+ THE APPEALS for the appeal part) |
| SC-P1.dependency-register | scope | RED | GROUNDWORK.md; 3_Engineering.md | (d) HIS — the register is a stub in the sealed 3_Engineering.md (row); the first pin arrives with LOGIN-LOG-1 (ruling 274) | HIS-WORD write the register's first entry in 3_Engineering.md after LOGIN-LOG-1's pin, and may a document row close on it? |
| SC-P1.judge-charter | scope | AMBER | unsettled: no judging feature exists in Phases 1–4 by design (GROUNDWORK §6 cross-phase items); the | (d) HIS — `unsettled:` (row); ruling 165: throttles are discernment, "the charter is still owed before any real judging feature" | HIS-WORD is the Judge-Agent charter owed in Phase 1, or only before the first judging feature (a re-id, since SC-P1 rows cannot carry another phase)? |
| SC-P2.sso | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already; ruling 144 confirms sign-on is Phase 2 |
| SC-P2.cmms-live | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already; Phase 1's port is our own store (I-8) |
| SC-P2.sis | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6, D-023.4 (row) | DEFER Phase 2 — already; pulled by demand |
| SC-P2.reach | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row); ruling 254 keeps real delivery a Phase 2 activation | DEFER Phase 2 — already; ruling 254 |
| SC-P2.redaction-eval | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already |
| SC-P2.criteria-v2 | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row); ruling 166 moved the fictional campus's doubt rules into Phase 1 | DEFER Phase 2 — already; the real campus's ratified rules and freshness stamps stay Phase 2 (166 took the fictional rules) |
| SC-P2.graph-pipeline | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already; real-document runs are T2 |
| SC-P2.hecvat-vpat | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already |
| SC-P2.threat-model | scope | SCOPE-PHASE-2 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 2 — already |
| SC-P4.kill-drill | scope | SCOPE-PHASE-4 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 4 — already |
| SC-P4.live-delivery | scope | SCOPE-PHASE-4 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 4 — already; field DLR fidelity |
| SC-P5.wedges | scope | SCOPE-PHASE-5 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 5 — already |
| SC-P5.perception | scope | SCOPE-PHASE-5 | GROUNDWORK.md | (e) SCOPE — GROUNDWORK §6 (row) | DEFER Phase 5 — already; begun only on his wedge-proof judgment |
| SC-P5.multilingual | scope | SCOPE-PHASE-5 | (empty) | (e) SCOPE — ruling 113 (row); ruling 214 brings only the safety and status sentences into Phase 1 (LA-2) | DEFER Phase 5 — already; ruling 214 keeps the rest of intake Phase 5 |
| G-J4-d | journey | AMBER | …/worker-db-restart-2026-09-25/DOOR-4564.md; …/worker-stop-2026-09-26/DOOR-4588.md; …/hedged-linux-run-2026-09-26/DOOR-4579.md; …/worker-beat-stop-2026-09-26/DOOR-4603.md | (b) WITNESS — "the witnesses are real worker processes … (no §2 artifact)" (row); journey 4 names G-J4-d (test_journey_4_maintainer_recovers.py) | GREEN-BY-WITNESS (or GREEN-BY-RUN if a door finds journey 4 walks the restart, inferred) |
| G-J3-e | journey | RED | (empty) | (a) RUN — built (test_walked_reach.py; restore_reach.py) and ruling 152: "The walked-reach ledger row moves: ruling 125 governs" | GREEN-BY-RUN admission + a door's run + ledger move (ruling 152) |
| G-A14-d | ac | RED | …/for-the-co-founder-2026-09-25/INV-JP-1.md | (c) UNIT — ruling 181 corrects the row's filing as his: the hand drafts the stems, he strikes in the digest | GREEN-BY-UNIT GS-1 (ruling 181; renamed at :436) |
| R-S1.sms-help | refusal | RED | …/for-the-co-founder-2026-09-25/INV-JP-1.md | (a) RUN — built: test_sms_help.py drives the public webhook and reads the card through the queue; "candidates for E\*" (its docstring) | GREEN-BY-RUN admission (ruling 159) + a door's run + ledger move |
| G-A14-e | ac | RED | …/for-the-co-founder-2026-09-25/INV-JP-1.md | (a) RUN — built on main: `_EXACT` carries no leading `\b` (tripwire.py:301); maker 4647's three tests landed (afa45e80d) | GREEN-BY-RUN ledger move + E*/carve-out reading (floor still owed: +F) |
| R-S1.overflow-delete | refusal | RED | …/for-the-co-founder-2026-09-25/INV-JP-7.md | (c) UNIT — the damper still deletes from spine.intake_overflow (damper.py:980, 1015, 1103); ruling 160: never delete, mark and scrub | GREEN-BY-UNIT ruling 160's mark-and-scrub (unnamed; before Gate A, ruling 244) |
| G-A14-f | ac | RED | …/for-the-co-founder-2026-09-25/INV-JP-1.md | (b) WITNESS — built: ReportPage.tsx:44 reads the posture route; its render witness is vitest, which the ledger's witness grammar cannot name (test_capability_ledger.py:218) | GREEN-BY-WITNESS (a Python E* witness of the render, or a checker change for vitest witnesses) |
| G-J3-f | journey | RED | …/m4-j3-2026-09-25/DOOR-4551.md; …/for-the-co-founder-2026-09-25/INV-JP-2.md | (b) WITNESS — "Owed: a witness that refuses both" (row) | GREEN-BY-WITNESS (refuses door 4551's D1 and D2) |

## SUMMARY FOR THE DIGEST

All counts below come from my join script over the 153 rows above. Each row has exactly one code.

### What GREEN takes

| code | rows | by state | by class |
|---|---|---|---|
| (a) RUN | 12 | AMBER 4, RED 8 | refusal 5, journey 3, ac 4 |
| (b) WITNESS | 12 | AMBER 9, RED 3 | refusal 4, loop 3, journey 3, integration 1, ac 1 |
| (c) UNIT | 69 | AMBER 30, RED 30, WAITS-FOUNDER 9 | — |
| (d) HIS | 42 | AMBER 18, RED 21, WAITS-FOUNDER 3 | — |
| (e) SCOPE | 17 | the 17 SCOPE-PHASE-n rows | — |
| (n) n/a | 1 | the SUPERSEDED row, G-J1-b | — |

The six codes sum to 153.

### Proposed disposition

| disposition | rows |
|---|---|
| GREEN-BY-RUN | 12 |
| GREEN-BY-WITNESS | 12 |
| GREEN-BY-UNIT | 69 |
| HIS-WORD | 41 |
| DEFER | 18 (17 already in a later phase + I-10 newly proposed) |
| none | 1 |

These sum to 153. The 42 HIS codes are the 41 HIS-WORD rows plus I-10, whose HIS is proposed as a DEFER.

### Three structural facts the hand should carry with the counts

1. **Every `ac` row needs a measured floor before it can be GREEN.**
   - All 72 `ac` rows carry +F, and there are 0 records under `evidence/floors/` on main.
   - 65 of the 72 ride a floor whose list is SEALED — PENDING. I mapped G-An-x to AC-n, G-FM-1 to AC-5, G-FM-2/3 to AC-12 and G-FM-4 to AC-15, each from the rows' own words.
   - Only the AC-4 family (AC-4 and G-A4-a/b/c/d, 5 rows) and the AC-5 family (AC-5 and G-FM-1, 2 rows) do not.
   - So no `ac` row can turn GREEN until the sealed-lane question is answered, except those 7. The four `ac` RUN rows move RED → AMBER at most.
2. **Ruling 283's "defer" cannot be written on most rows.** The test admits SCOPE-PHASE-n only on `scope` and `integration` rows, and never on a `G-` gap, an `SC-P<n>` row naming another phase, or SC-standing (`test_capability_ledger.py:233–237`, `:659–666`). That leaves **26 of the 153 rows** able to carry a later-phase state: I-1…I-13 except I-5, plus the 14 SC-P2/P4/P5 rows. **127 cannot.** Deferring any of those needs a checker change under ruling 64, or a new state word, and that is itself his.
3. **The ledger is stale on main, so ruling 125's ledger moves are owed before triage counts can be read as state.**
   - 5004's unlanded branch corrects 13 rows' text: AC-1, AC-3, AC-4, AC-6, AC-7, AC-14, AC-15, G-A3, G-A4-b, G-A4-c, G-A6-b, G-A7-c, J-1.distress.
   - Beyond those, I found main's bytes contradicting these rows:
     - Mechanisms built but still shown RED: R-S1.sms-help, G-J3-e, G-J4-b, G-J4-c, R-S7b.store, G-A14-e, G-A14-f, G-A10-b, and half of G-A10-a.
     - Row text stale after #332 (AC-10's landing): AC-10, J-3.delivery, J-4.
     - G-A14-d's filing, corrected by ruling 181.
     - WAITS-FOUNDER marks answered by later rulings: G-A13-a (144), G-A15-e (148), G-A16-b (140), G-I-1g/3g/6g/7g (138, 139, 255), G-FM-1/2 (258's act is done, `STATE:435`).
     - G-LS-3's `unsettled:` mark, answered by 166.
   - The ledger header's "the scope is an open question" (`CAPABILITY_LEDGER.md:99`) is answered by ruling 146. Its reading owes a dated line "when the ledger next lands" (`RULINGS_2026-09-30.md:168`).

### Rows proposed to DEFER, grouped

**Already in a later phase by his word.** GROUNDWORK §6 was locked under D-076, and the rulings are as cited in each row. Listed for confirmation, not asked anew:
- **Phase 2 (12):**
  - I-9, SSO (ruling 144: sign-on replaces the code in Phase 2).
  - I-12, the cloud, "not an integration in Phase 1" (ruling 85).
  - I-13, SIS and push, pulled by demand.
  - SC-P2.sso, SC-P2.cmms-live, SC-P2.sis.
  - SC-P2.reach (ruling 254: real delivery is a Phase 2 activation).
  - SC-P2.redaction-eval.
  - SC-P2.criteria-v2: ruling 166 took the fictional campus's doubt rules into Phase 1; the real campus's ratified rules and freshness stamps remain.
  - SC-P2.graph-pipeline (real-document runs are T2), SC-P2.hecvat-vpat, SC-P2.threat-model.
- **Phase 4 (2):** SC-P4.kill-drill; SC-P4.live-delivery (field DLR fidelity).
- **Phase 5 (3):** SC-P5.wedges; SC-P5.perception (only on his wedge-proof judgment); SC-P5.multilingual (ruling 113; ruling 214 pulls only the safety and status sentences into Phase 1).

**Newly proposed (1).**
- I-10, the on-call pager → Phase 2. "The page law runs at the seam; no ruling I found puts a pager wire in Phase 1." This is inferred.

### Rows that are HIS-WORD, by question

1. **The sealed-lane lists (29 rows).** Question: "Resolve the sealed-lane read refusal (`FLOOR-ENUMERATIONS.md:7`; three options in `REFUSALS-2026-10-11.md`) so the fourteen floors' SEALED — PENDING lists can be published."
   - Rows: AC-1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16; G-A1-a, G-A2-c, G-A3, G-A6-b, G-A7-b, G-A8-a, G-A8-b, G-A9-b, G-A10-d, G-A11-a, G-A12-b, G-A13-e, G-A14-b, G-A15-f, G-A16-d.
   - `grep -c 'SEALED — PENDING'` gives 15 lines: 14 list marks (:17, :27, :31, :51, :59, :67, :73, :79, :85, :91, :97, :103, :109, :115) plus the explanatory line :7. That is presumably ruling 291's "fifteen".
2. **Act 10 (2 rows: G-A2-a, J-3.stale-approval).** "Is your act 10, on which G-1 and D10 land jointly, done or still owed?"
3. **Public mirror (2 rows: G-J5-c, I-11).** "May the hand sync the public verifier mirror with P-1 … P-2d, and when?"
4. **Q-22 (G-A2-d).** "The blast-radius cap: how many people may one named human's signature reach before a second is required?" Inferred from `dispatch.py`'s docstring on main. I found no ruling on Q-22.
5. **First graded tranche (G-A6-c).** "When do you fire the first graded tranche on the real provider (ruling 143), after the mind lands and your key is placed (ruling 268)?"
6. **Auditor (G-A7-d).** "The accessibility auditor's engagement (ruling 141's search): contact and contract."
7. **Document-only row (G-A7-c).** "May a document-only row close on a tracked document (`design/ACCESSIBILITY_MATRIX.md`), or be superseded onto AC-7?" The ledger's mechanism grammar cannot name a document.
8. **Host prerequisite (G-J4-a).** "Is the documented host prerequisite (`infra/README.md`) enough, or must `migrate.py` ship in the image? The latter is a sealed Dockerfile edit."
9. **Dependency register (SC-P1.dependency-register).** "Will you write the dependency register's first entry in the sealed `3_Engineering.md` once LOGIN-LOG-1 pins bcrypt (ruling 274), and may the row close on that document?"
10. **Judge-Agent charter (SC-P1.judge-charter).** "Is the charter owed in Phase 1, or only before the first judging feature (ruling 165)? The second needs a re-id, because an SC-P1 row cannot carry another phase."
11. **Weekly lock (J-1.outsider).** "Lock the reporter-facing DRAFT sentences at the weekly lock (ruling 147)."

Plus the structural question from fact 2: should non-scope rows be deferrable at all, and if so by what state word?

**Acts of his that follow a unit** (not counted as HIS above):
- Placing the mind's key (ruling 268), for L-S2, I-7 and G-I-7g.
- Twilio test credentials (rulings 254, 256), for the wire's rows.
- SES activation (ruling 167), for I-3, G-I-3g and L-S7.
- Ratifying AU-2's drafted doubt rules (ruling 166), for L-S6 and G-LS-3.
- AC-12's binding p99 (`FLOOR-ENUMERATIONS.md:91`), for G-FM-2.
- Whether J-3's notice page content is Phase 1.
- The auditor's runs, for J-all.inaccessible.

### The smallest set of RUNs that would move the most rows

**One door session.** It runs these modules by name, each recorded per module, unpiped:
- `test_journey_5_verifier_establishes`, `test_third_party_verifier` and `test_proof_verify`, on Linux with OpenSSL 3.0.x, following door 4579's precedent. This trio is the most-shared witness: it carries 2 rows.
- `test_schema_immutability`.
- `test_store_terminal_holds`, with its api and upgrade siblings.
- `test_sms_help`.
- `test_walked_reach`.
- `test_process_export`.
- `test_beat_watch`.
- `test_terminal_organ` and `test_living_loop`, on Linux.
- `test_governed_handoff`.
- `test_ac10_crash_replay`.
- Maker 4647's three tripwire tests in `test_intake`, `test_api` and `test_damper`.

**Plus two readings and one landing.**
- Ruling 159 admissions for the sms_help, walked_reach, process_export and beat_watch tests.
- Door readings of carve-out for the store, governed-handoff, AC-10 and tripwire tests.
- One ledger landing under ruling 125.

**What it would move.**
- Up to **8 rows to GREEN**: R-S8.tamper, R-S8.truncation, R-S8.immutable, R-S7b.store, R-S1.sms-help, G-J3-e (ruling 152 already says that row moves), G-J4-b, G-J4-c.
- **3 rows RED → AMBER**: G-A4-c, G-A10-b, G-A14-e. They are held by +F.
- G-A15-b stays AMBER, also held by +F.
- Three WITNESS rows could join if a door reads them so: R-S7.ceiling (DL1's matrix as carve-out), G-J4-d (journey 4 as its E* witness) and R-S1.sms-body (a trust-boundary carve-out). Each is inferred.

### UNITs in dependency order, as the rows and the record name them

**On the docket.** The order is the record's (`STATE:1754/1788`), dependency-true by ruling 282:
1. **THE APPEALS.** Its gate is running (`STATE:1983`). Rows: J-1.appeals, G-A13-b, SC-standing's appeal part, AC-13 to AMBER, and possibly G-A13-d.
2. **EM-1.** It waits on the appeals' entries (`STATE:1986`). Row: J-1.distress.
3. **J6.** It is stacked on EM-1 (`STATE:640`). Row: J-1.distress's web card.
4. **AC-5.** Rows: AC-5, G-FM-1.
5. **REG-1.** Rows: G-A16-b, J-2.unavailable's backup seat. Inferred.
6. **LOGIN-LOG-1.** No row; it brings the first pin for SC-P1.dependency-register.
7. **AC-16.** Its re-cut follows REG-1 (`STATE:1441`). Rows: G-A16-a, J-all.privacy, AC-16's producer.
8. **TERM-1.** Row: J-3.delivery.
9. **The mind.** Rows: L-S2, I-7, G-I-7g.
10. **The wire.** Rows: I-1, I-2, G-I-1g, then G-I-2g, then L-S7 and J-3.
11. **OP-2.** Row: J-2.unavailable.
12. **AC-2.** Rows: G-A2-c's 54-cell, and G-A2-b (inferred).

R-1 and STAGING-1 name no rows. MB-1 landed and moved J-1.interrupted. AC-9 is fully doored off main (`STATE:989`) but absent from the `:1754` list; its rows are AC-9, G-A9-a, G-A9-c and J-5. The AC-4 harness (maker 5006) is off main; its rows are AC-4 and G-A4-d.

**Not on the docket.** These are named by rows or rulings, with the order constraints they state:
- MB-2, the code door. Rows: G-A13-a, SC-standing, J-1, J-1.interrupted. MB-1s, the texter link: rows J-1, J-1.outsider.
- U3 (SES), then U5 (signed webhooks): "G-I-4g … comes after G-I-3g". Rows: I-3, G-I-3g, I-4, G-I-4g.
- Ruling 207's web ask, after MB-2 and U3. Rows: L-S5.verify, G-LS-1.
- The production signer (ruling 138). Rows: L-S8, I-6, G-I-6g; then the real run (ruling 168).
- AU-2, after his ratification (ruling 166). Rows: L-S6, G-LS-3.
- IF-2, the dead-letter (ruling 190), then HR-1 ("after IF-2", ruling 183). Rows: G-A10-a, J-4, J-3.delivery.
- EM-4 / TL-1, which depend on SMS-1 and U5 (ruling 182). Rows: G-A4-b, AC-4, J-1.distress.
- RA-1, then LK-2, then AR-1 (ruling 185). Row: G-A14-a. AR-1 has no row yet; see the gaps below.
- TW-2 (G-A14-c), GS-1 (G-A14-d), W8-1 (G-A15-e), MD-2 (L-S4.machine-done).
- The ten derived screens (ruling 147). Rows: G-A7-a, J-2, J-1.ambiguity, J-all.inaccessible, G-LS-1.
- Ruling 160's mark-and-scrub, before Gate A. Rows: R-S1.overflow-delete, and G-A4-a's queued half.
- The restore leg, then G-FM-4 ("rides G-A15-d"). Rows: G-A15-d, J-4.
- The AC-12 load harness, then G-FM-3 ("throughout G-FM-2"). Row: G-FM-2.
- Unnamed units, each for one row: the AC-12 verifier leg (G-A12-a), the merge performer (G-A15-a), retention performers (G-A15-c), the departed-member door (G-A13-c), the shielded export (G-A16-c), the recipient-resolution property suite (G-A11-b), the confusion-matrix leg (G-A6-a), the late_not_campus performer (G-A1-b), U12 (G-A10-c), the valid-time half and the mirror writer (with AC-9), and server-side revocation (J-2.interrupted).

### Silent gaps: rows the rulings say are owed, absent from main's ledger

`grep -c` on main's ledger gives 0 for "AR-1", "AdditionPolicyToken", "FD-1", "front door", "LA-1", "AP-1" and "any person". The owed rows are:
- Ruling 175: a RED row for the addition ride, AR-1 (`RULINGS_2026-09-30.md:388–390`).
- Ruling 186: FD-1's "four ledger rows" (:420).
- Ruling 187: LA-1's "a ledger row" (:422).
- Ruling 206: AP-1 "with its ledger row" (:484).

Ruling 199 (:466) makes writing these rows the hand's, door-checked.

## Could not verify

- **The 10-14 figures.** What "53 / 27 / 15 / 70" counted is not established. No command is recorded, and none of my reproductions matched.
- **Main's identity.** I read `fafca3cf0` from the hand's clone, not from GitHub. Whether main has moved since 21:00 IST is not established.
- **Witness classes.** No E* or carve-out membership is decided here. Every "admission" or "carve-out reading" is a door's act (ruling 159; the test's ceiling (a)). The RUN rows' green status is not claimed: I ran nothing.
- **Unit status.** The status of units off main (the mind, the wire, AC-2, AC-4, AC-9, OP-2, J6, EM-1, REG-1 and the rest) comes from the hand's state file, which is a claim. I did not verify them against their branches.
- **G-A2-b.** Whether AC-2 puts `load_token` on the wire path.
- **G-A2-d.** Whether E5.3's four-floor test is AC-2's lock 3, and whether Q-22 is still unruled. I found no ruling text for Q-22.
- **G-A4-a.** Who owns the SMS deflection seal.
- **G-A10-c.** U12's status.
- **G-A13-d.** Whether THE APPEALS or a retention unit makes the first `shred_envelope` caller.
- **G-A16-b.** REG-1's scope as ruling 259 class 5's registry is inferred from the name and `STATE:1441`. I did not read REG-1's branch.
- **I-10.** No pager ruling found. My grep of the rulings was not exhaustive for the pager.
- **J-3.** Whether the notice page's content is Phase 1 or the design round's.
- **The r16 rows.** Whether their witnesses meet §2's letter; the docstrings say "candidate" or "no admission".
- **Floor grammar.** Whether a gap row may carry its parent's floor record, or must be superseded onto it, is not established. The floor grammar is per AC (`test_capability_ledger.py:219`).
- **Unit names.** MB-2, MB-1s, U3, U5, MD-2, IF-2, HR-1, EM-4, TL-1, TW-2, GS-1, AU-2 and W8-1 are taken from rows and ruling readings. I did not confirm that any is active work today.
