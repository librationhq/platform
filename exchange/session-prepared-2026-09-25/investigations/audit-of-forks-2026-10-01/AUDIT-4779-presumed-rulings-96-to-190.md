*Saved by the orchestrator from investigator 4779 (audit of forks: PR-96 to PR-190)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4779: audit of every fork in presumed rulings PR-96 to PR-190

**Clock:** `date` gave Thu Oct 1 02:31:09 IST 2026 (start 02:15:22 IST).

**Model:** Claude Opus 5.5 under this agent definition, which pins extra-high effort. The founder asked for high. I cannot observe or change my effort level from inside the run, so what I ran as is what the definition pins.

## Basis

**What I read.**
- The common brief and my scope file, whole.
- `exchange/THE_HANDOFF.md` §8, whole.
- The source: `exchange/PRESUMED_RULINGS.md` lines 1150–1938, whole (332,019 bytes), in C at `cbff5cbe1`.
- C moved to `be172a47c` while I worked. `git diff -U0` shows that file and the 10-01 handoff note unchanged; `RULINGS_2026-09-30.md` only gained lines 391–404 (rulings 176–180). Every line cited below holds at both tips.
- Revisit sources, whole: `RULINGS_2026-09-30.md` (1–404) and `HANDOFF-2026-10-01-usage-limit-stop.md`.
- Revisit sources, by token scan: `DOCKET-2026-09-26.md`, the 09-29/09-30 handoff notes, `exchange/digests/*.md`, `CHECKER_CHANGES.md`, the Phase-1 program, and the second-amendment plan v2.

**Counts.**
- 95 entries read (PR-96 to PR-190).
- 69 entries yield rows; 26 are not forks and are listed below the table.
- Multi-item entries: PR-188 has 11 numbered items; PR-189 has 17 plus one unnumbered model note; PR-190 has 11. Every numbered item gets its own row.
- 124 rows in all.

**Where "today" was verified.**
- `main` means `origin/main` `85434a0e`. Its product tree equals `aec4670b`: `git diff --stat aec4670b 85434a0e -- packages web db tools` prints nothing.
- r17 means `d3c31be4`.
- Verification was read-only `git grep`/`git show` in the W2 object store. I made no scratch worktree, because read-only commands need none.

**Abbreviations in the table.**
- `P:n` = `PRESUMED_RULINGS.md` line n
- `R30:n` = `RULINGS_2026-09-30.md`
- `D:n` = `DOCKET-2026-09-26.md`
- `H:n` = `HANDOFF-2026-10-01-usage-limit-stop.md`
- `PROG:n` = `…/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md`
- `AM2:n` = `…/governed-0127-amendment-2-PLAN-INV-4692/PLAN-V2.md`
- "scan" = my token scan of the rulings files, digests, docket and the 09-29 to 10-01 handoff notes in C
- "H queue" = the next-steps list at H:56–67

**Slips, disclosed.**
- One read-only command chain used `cd` (the errors ledger's named mistake). It had no effect, and all later commands used absolute paths.
- `grep` here is ugrep and refused one regex ("exceeds complexity limits"), so I switched to a Python scan. That was a tool error, not a harness refusal.
- There were no harness refusals. No walled path was opened or printed. No tracked byte changed: `git status --porcelain` shows 0 lines in both my worktree and C.

## The table

| # | date | cite | the fork in one line | the options as offered, in their order, and whose cost was stated | what we chose, quoted | deferral marker | revisited? | what a person on the fictional campus gets today | what the other road would have given them | classification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 09-29 | PR-97 P:1159–1165; PR-110 P:1281 | Real 30-min page deadline vs the sealed 1800 s oracle cap | Raise cap ("recording cap increase refused" P:1163, sealed); fake the clock (rejected); separate explicit run (chosen). Only the chosen road's cost stated | "retain every assertion and real clock" | green-outside-gate | PASS at fa196756 (D:846) and at 276fde73 (D:940); no later run found by scan | main test_governed_handoff.py:3141 `acceptance_real_thirty_minute…` exists outside default discovery; CI never runs it | Every landing re-proves the 30-min stale page | partly — clock kept real, but the proof is two manual runs; amendment 2 and the E-27 cure landed later with no recorded re-run |
| 2 | 09-29 | PR-107 P:1252 | Census checker hit the usage limit | Fresh checker (uncosted); non-author root review (chosen) | "Root, who did not author the candidate, independently reviews" | none | — | n/a (two integers) | A fresh agent's review | no — root built none of it |
| 3 | 09-29 | PR-109 P:1270 | Five failures: product or witness; one refusal spelling | Edit witnesses; cure product (chosen). Spelling: adopt it into the vocabulary, or leave it | "All five are product defects"; spelling "reconciled as a disclosed product spelling with no adopted-vocabulary entry and no witness" | non-behavioural (spelling); claimed→reconcile "out of scope and docketed" | Reconcile built as U3 (P:1344, P:1400); spelling never | 0127 whole on main (L8); per-hunk not re-read | — | no — tests unchanged; one code left unwitnessed |
| 4 | 09-29 | PR-112 P:1299 | Permit guard names authority before claim | Witness; product (chosen) | "Product." | none | — | not verified | — | no |
| 5 | 09-29 | PR-113(1) P:1308 | Living-loop element: the hand's checker change or his admission (FF-3) | First: the hand's, disclosed. Second: his | "the hand does not read it as his (FF-3's first recommendation), disclosed here so he may say otherwise" | his act | Ruling 124 (R30:25), ruling 123 (R30:19) | main test_living_loop.py:1287 `"emergency_handoff"` first | — | no — later ruled the hand's |
| 6 | 09-29 | PR-113(2) P:1308 | E-3: keep or drop eh_receipt's host-clock comparison | Keep; drop per contract (chosen) | "Drop that one comparison; keep every DB-clock and format check" | none | Built PR-117(4) | not re-read | — | no — contract forbids fake wall clock for decisions |
| 7 | 09-29 | PR-113(4) P:1308 | E-4…E-11 adopted in bulk | Plan's first recs; second recs not costed in the entry | "as the plan's first recommendations, each an engineering reading inside the ceiling" | none | PR-115: E-8's first rec "amends the adopted contract's appendix" (P:1326) | — | — | partly — one bulk "engineering" first was a contract amendment; a door, not the hand, caught it |
| 8 | 09-29 | PR-115 P:1326 → PR-121 P:1376–1379 | E-8: make `backend_conflict` reachable, or leave it unreachable | PR-115 took second (reachable); PR-121 back to first (frozen fake). Second "preserved for the founder" | "the reading is recorded and nothing changes"; second option "is preserved for the founder if he wants the word reachable" | his act | never — 0 hits backend_conflict/E-8 in rulings, digests, handoffs (scan) | main 0127:178 CHECK lists 'backend_conflict'; handoff_fake.py:257/260/264 bare `Lookup("conflict")` → recorded `outcome_unknown` | The episode recorded under its true word | partly — safety identical by the entry's own reasoning (P:1377); the truthful road parked as his, never put to him |
| 9 | 09-29 | PR-121 P:1376 | E-12: a reason for a refused ratification proof | Accept finite behaviour (chosen); new closed reason (contract; his) | "the finite behaviour is accepted and recorded" | his act | never — 0 hits E-12/artifact_proof_refused in rulings/digests (scan) | main 0127:178 CHECK has no such reason; handoff.py:806 uses the code only as a load refusal; episode paged, no reason given | A manual reason saying why | partly — paged and visible; the reason road never brought |
| 10 | 09-29 | PR-121 P:1376; PR-123 P:1392 | F2/F3 → residuals E-14, E-15 | Fold; residual (chosen) | "recorded as residuals of the 'un-nominated, paged, visible' class (E-14, E-15)" | later unit | F2 qualified (P:1392); E-14/E-15 in no docket, handoff or program line (scan) → never | not verified | — | partly — visible and paged; never scheduled |
| 11 | 09-29 | PR-116 P:1335 | Three literal rows in canon's table: hand writes, or leave red for him | Hand drafts; integrates under his live word | "the accountable hand integrates under the founder's live word" | his act | Ruling 151 confirms "the three handoff words L8 already carried into canon" (R30:228) | main (L8), not re-read | — | no — ratified after |
| 12 | 09-29 | PR-117(3) P:1344; PR-119 A7 P:1360 | Owed-page predicate: page at the first deadline even after an accepted contact, or only when overdue/manual | Earlier page (chosen); later page second "if the founder reads §4 that way" | "over-paging a seam is the safer failure" | none | This predicate never ruled; ruling 129 changed dedup (R30:55) | not re-read | Fewer, later pages | no — the protective road |
| 13 | 09-29 | PR-118 P:1352–1355 | The hand extends his §11 register and the lexicon under a guard, or leaves it red as his question | Extend with `null` (chosen) | "mints no sentence: every new entry is `null`" | his act (undo) | never by him: no ruling names PR-118; ruling 151 covers canon's word table only (R30:230) | main lexicon.ts:201, :272 `null` → operator sees raw event codes | His words for three events | no — raw is the safe direction |
| 14 | 09-29 | PR-120(1) P:1368 | Substring reader-scan false positive: sharpen the checker or respell the product | Respell (chosen); sharpening "docketed as a candidate … for the checker-change register" | "The reader scan is not weakened." | later unit | never (scan incl. CHECKER_CHANGES) | main console_api.py:3503/3528/3566 `await req.body()`; test_notice_templates.py:1794 still `"t.body" in` | A scan of reads, not spellings | partly — code bent to a blunt instrument; the hazard stays |
| 15 | 09-29 | PR-122 P:1384 | Canon enumeration lag: hand adds dated text, or leaves it his | Hand (chosen) | "Additions only, dated, in each section's own voice" | his act (undo) | Ruling 151: "PR-122's undo path is closed" (R30:230) | main (L8) | — | no |
| 16 | 09-29 | PR-123 A1 P:1392 | E-16 mirror arm on the clock-regression path | Fold; residual (chosen), first rec "key the mirror's claimed arm on `NEW.recovery_pending`" | "a residual for the next reviewed 0127 amendment unit" | later unit | Left out of amendment 2 (AM2:3, :469–470 "no lawful witness"); RS-1 "Each plans first" (PROG:729); not in H queue → never | not verified (door: fails closed) | — | partly — fails closed; never scheduled |
| 17 | 09-29 | PR-123 A4 P:1392 | E-17: pinned artifact re-pinned at binding | Residual after C-P | "recorded for a reviewed amendment with its own red-first witness after C-P" | later unit | Built in amendment 2 (AM2:135; PR-158); landed L8 | main 0127 whole | — | no — came back and was built |
| 18 | 09-29 | PR-124 P:1400 | C-W16a certifies a breach: fix witness or product | Witness (chosen) | "The cure is a witness correction, not a product change" | none | — | — | — | no — moved to the ruled behaviour |
| 19 | 09-29 | PR-125 R5 P:1408–1409 | Restoration defect: (a) fail-closed in performer, or (b) guard amendment | (a) chosen; (b) "belongs with E-16 and E-17" | "cured in the performer, fail-closed (its option (a))" | ceiling (E-19) | E-19 built, R5 lifted (AM2:113–127; PR-158; L8) | main handoff.py has no `_CURRENT` (grep empty) | — | no — the smaller road lived one day |
| 20 | 09-29 | PR-125 P:1408 | FF-5 (a second fake store under one store_uuid); E-20 | FF-5 his; E-20 no change | "Door 4679 A6 → FF-5, the founder's" | his act | never — 0 hits FF-5 (scan) | not verified | — | partly — named his, never brought |
| 21 | 09-29 | PR-126(4)(5) P:1416 | Texter in danger: discover and page now; the end waits | Minimal form (chosen); end = FF-8, his | "built in its minimal lawful form"; "What the hand does NOT decide" | his act | Ruling 126 option E (R30:37–41); EM-1 witnesses only, builder unbriefed (H:21, H:65) | main handoff.py:852–868 `_SMS_ONLY_ENGAGED` pages on-call; test_overlay_release.py:239 "card stays unclosable until the founder rules (FF-8)" | A human's recorded attempt, then confirmation, closes it | partly — protective half built; the ruled end unbuilt |
| 22 | 09-29 | PR-126(7) P:1416 | G-A1-b, G-A16-a, G-A9-a/c not started | Now or later, reasons given | "Not started, with the reason" | later unit | G-A9 → IF-6/IF-6b queued (H:64); G-A16-a after ruling 140; G-A1-b never re-planned (scan) | main ledger :159, :178, :180, :203 RED | — | no — ordering; G-A1-b not revisited |
| 23 | 09-29 | PR-127 P:1424 | E-21: sweep_pages' stale arm reads no enclosure | Cure now; residual (chosen) | "the cure is the enclosure at the store, and its unit carries the stale arm's witness" | later unit | Out of amendment 2 (AM2:477); RS-1 (PROG:729); not in H queue → never | main paging.py:109–117 selects every overdue page of the tenant, no synthetic test | — | partly — no real campus exists; never scheduled |
| 24 | 09-29 | PR-127 P:1424 | E-22, E-23, E-24 | Residuals | "Residuals, recorded, none built" | ceiling | E-24 → RS-1 (PROG:729); E-22/E-23 in no program unit (scan) → never | not verified | — | partly |
| 25 | 09-29 | PR-127 A2 P:1424 | One lifetime page: a parked ladder's human may never be told | Contract rule; to him | "goes to the founder with it" | his act | Ruling 129 page per transfer (R30:55–59); EM-3 queued (H:64) | main 0120:121 `page_one_per_subject` UNIQUE stands | A re-page when responsibility returns | no — he chose the larger road; unbuilt |
| 26 | 09-29 | PR-128 P:1432 | E-25/S1: new emergencies sink under old; a backlog pages 20/beat | Residual; told him | "the open list is oldest-first with a limit of fifty, so new emergencies sink below old ones" | later unit | Ruling 128 (R30:49); EM-3 "plus E-25" (PROG:348) queued | main handoff.py:591 `ORDER BY origin_at,episode_id LIMIT %s`; no count page | Newest first; one page naming the count | partly — ruled; unbuilt |
| 27 | 09-29 | PR-129 B1 P:1440 | Never-twice: lock/recheck, or canon's `acknowledged` written by dispatch | First form (chosen); second "NOT taken now" | "the cleaner meaning of `executed` and NOT taken now: it moves journey 4's E* assertion, a checker change" | none named | never (scan; the digest 09-30-0900:108 hit is unrelated) | main send-crash unbuilt; ledger :181 G-A10-a RED | An `executed` that means sent and acknowledged | partly — the canon-faithful meaning set aside for a checker change's cost; not revisited |
| 28 | 09-29 | PR-129 F-1 P:1440 | A send refused forever: page, never end (planner's first), or canon's visible dead-letter | Hand told him the first departs from canon | "F-1's first recommendation (page, never end) departs from canon's letter" | his act | Ruling 130 took canon's letter, offered first (R30:63–67) | main unbuilt | — | no — reordered in the ambitious direction |
| 29 | 09-29 | PR-130 P:1448 | Ride-back: mint `verification.negative` now, or record a No on the row only | Row only (chosen); cost told | "this unit mints no word and edits no canon" | his act | Rulings 134, 135, 150 (R30:89–99, 220–224) | r17 0128/ride_back.py carry the word; main lacks it (ledger :153 G-LS-1 RED) | — | no — interim lasted hours |
| 30 | 09-29 | PR-130 FF-A P:1448 | Who approves each ask: (A) named operator, or (B) standing authority | (A) presumed | "built under option (A)" | his act | Ruling 136 confirmed and added an earned rung (R30:101–105) | r17 approve behind require_operator (console_api.py:145–146) | — | no |
| 31 | 09-29 | PR-132 P:1464 | Oracle RED on a bound file; the guard refused the hand's one-line binding | Route around (named, refused) or hold for him | "The binding is the founder's to authorize or to make (FF-9)." | his act | Ruling 123 (R30:19), 142 | Re-bound (PR-141), on main via L8 | — | no — a refusal honoured |
| 32 | 09-29 | PR-133 A2 P:1472 | Fence check: one of four clauses witnessed | Second construction; call it a ceiling (chosen) | "A2 is recorded as a ceiling, not a defect" | ceiling | never | not re-read | — | no — defence in depth the loader cannot violate (door) |
| 33 | 09-29 | PR-134(1) D10 P:1480 | Stale docstrings in bound journeys | Leave, docketed for his binding act | "left untouched and docketed for the founder's next binding act" | his act | Superseded by PR-187(1), same-landing rule (P:1908) | unbuilt | — | no — reversed toward the stricter rule |
| 34 | 09-29 | PR-134(2) P:1480 | A reporter's No: close `closed_unverified` (a false word), or hold visibly | Hold | "The machine therefore never closes a NO" | his act | Ruling 134 (R30:89–93) | r17 | — | no |
| 35 | 09-29 | PR-135 A3 P:1488 | A console list of held asks | Build now; not now | "a list read of held asks is NOT built now" | later unit | FF-C ruled 134; see row 69 | r17 Holds.tsx:126 raw codes | — | partly — see row 69 |
| 36 | 09-29 | PR-135 A5 P:1488 | Quiet hours for the ask | Honour; send anytime | "the ask honours the ratified quiet hours" | none | — | r17, not re-read | — | no — the larger road |
| 37 | 09-29 | PR-136 P:1496 | Reaper/claimant waits | SKIP LOCKED both sides; A4 widened | "A4 adopted beyond its letter" | none | — | unbuilt | — | no |
| 38 | 09-29 | PR-137 A1 P:1504 | Lock waits in two recovery steps: per-step cures (door's first), or ceiling + worker-wide cure (second) | Second | "the sweep's and the activation's lock waits are NOT given per-step cures in this unit"; the idle-in-transaction limit "which is the founder's" | ceiling + later unit (E-26) | RS-2 "Each plans first" (PROG:729); not in H queue; idle-in-transaction 0 hits (scan) → never | main worker.py:374–392 `_connect` = `psycopg.connect(dsn, autocommit=True)`, no lock/idle timeout | A worker a frozen peer cannot stall | yes — ceiling disclosed instead of cured; unit never planned; his item never brought |
| 39 | 09-29 | PR-138/142/164/165 | E-27: leave a door's reading, or measure and cure | Measured 40/40, then cured | "E-27 is REAL by measurement and its cure is its own unit" (P:1544) | none | Closed PR-165 (P:1730) | main handoff.py:995 `_uncertain(conn, tenant_id, attempt_id, cause)` (L8) | — | no |
| 40 | 09-29 | PR-139 D4 P:1520 | Belief time: writer stamps, or database stamps | Put to him before the harness | "is the founder's (FF-12), and is put to him now" | his act | Ruling 132, database clock (R30:75–79) | main and r17: `memberships_believed_at` absent; ledger :178 G-A9-a RED | — | no — brought with the larger road; he took it |
| 41 | 09-29 | PR-139 A10 P:1520 | As-of e2e witness: essential-set candidate, or integration witness | Integration | "it is not a candidate for the essential set, because the feature has, by design, no public entry" | non-behavioural classification | never | unbuilt | — | no — definitional, disclosed |
| 42 | 09-29 | PR-140(2) P:1528 | E-28: the arm's oldest-first order unwitnessed | Now; with the next unit (chosen) | "is OWED, as residual E-28" | later unit | Program EM-1 carries it (PROG:331); builder unbriefed (H:65) | not verified | — | partly |
| 43 | 09-29 | PR-140(6) P:1528 | The texter's number carried by `report.received` into the route export | Cure; record for G-A16-c (chosen) | "recorded as evidence for ledger row G-A16-c"; "no real number exists in any tree" | later unit | No unit for G-A16-c in the H queue | main ledger :205 G-A16-c RED; the carry itself not traced by me | A verifiable export without a texter's number | partly — person-data in the proof export parked on a RED row |
| 44 | 09-29 | PR-141 P:1536 | E-29: the bound-file contract's only guard is review; root made the re-binding | Guard owed | "A guard inside the gate is owed" | later unit | RS-3 (PROG:729); not in H queue → never | main: no file under packages/tools/evals names CHECKER_CHANGES (grep empty) | — | partly — the instrument cannot tell reviewed from unreviewed |
| 45 | 09-29 | PR-144 D-6 P:1560 | Reporter page server-rendered; member tokens deferred | Design round | "whether member tokens apply to a server page is settled by the member design round" | later (design round) | Ruling 147; round not held (no record found) | r17, not re-read | — | no — ruling 147: functional work does not wait |
| 46 | 09-29 | PR-144 P:1560 | Ride-back numbers | Provisional (ruling 72) | "three provisional numbers (900 s, 300 s, 2)" | provisional | Told in digest 2026-09-30-0900.md:75; no ratification found (scan) | r17, not re-read | — | partly — provisional, unratified |
| 47 | 09-29 | PR-145 P:1568 | E-30: `recorded_at` may not follow `seq` | Measure later | "This is a reading, not a measurement" | later (measurement) | RS-4 (PROG:729); kept out (P:1875); PROG:1012 says it may bear on IF-6 → never measured | not verified | — | partly |
| 48 | 09-29 | PR-146 A1 P:1576; PR-149 P:1601 | Reporter page can offer a Yes its POST refuses | Leave it, said plainly; state-dependent buttons (design round) | "left so, said plainly where a reader of the route would look" | ceiling → member design round | Round not held | r17, not re-read | A page that never offers a refused answer | partly |
| 49 | 09-29 | PR-146 A11 P:1576; PR-173 A2 P:1794 | Escalation label for a second No | Kind-aware label; leave | "a kind-aware label belongs to the operator-screens work under ruling 147"; later "named as a false operator-facing sentence" | his act (seating) | Not seated | r17 Holds.tsx:541 renders "escalation · the clock noticed silence" | An operator told a reporter said No twice | partly — a false operator sentence stands on r17 |
| 50 | 09-29 | PR-147 P:1584 | As-of B1: refuse a non-final K (a), or narrow the promise (b) | (a) | "The door's (b) — keep the window and narrow the sentence — is not taken" | none | PR-153, PR-183 | unbuilt | — | no — the promise kept |
| 51 | 09-29 | PR-148(4) P:1592 | Shard capacity: template DB, or wider sealed partition (his) | Engineering first | "The engineering option is taken first" | later | Template-DB witnesses red, builder unbriefed (H:19, :65) | main db_util.py, no template (grep empty) | — | no |
| 52 | 09-29 | PR-149(2) P:1600 | Land 0127 now and amend in place, or once final | Once final | "The root nevertheless lands 0127 ONCE, in its final form" | none | L8 (PR-179) | main 0127 | — | no — the harder road |
| 53 | 09-29 | PR-149(3) P:1600 | Handoff contract: his FF-4, or a records act | Records; told him | "settled by the hand as records, not brought as a fork" | none | Told in digests 09-30-0900:58 and 09-30-evening:27; no ruling | main exchange/GOVERNED_HANDOFF_CONTRACT_4650.md present | — | no — disclosed |
| 54 | 09-29 | PR-150(4) P:1609 | E-31: a card a human confirms mid-discovery may get a live, paged episode | Measure later | "An agent that builds nothing measures it." | later (measurement) | never — only D:956 (scan) | not verified | No false page after a confirmation | partly |
| 55 | 09-29 | PR-152 P:1625 | Ended confession: re-confess, or keep the law | To him | "a fork, because it touches what a harmed person is promised" | his act | Ruling 154 (R30:246–250) | unbuilt | — | no |
| 56 | 09-29 | PR-153 P:1634 | As-of plan door: now, or held for the weekly limit | Held | "the account's weekly limit is the scarce thing" | later | "The capacity hold on the two plan doors is over" (P:1851) | — | — | no |
| 57 | 09-30 | PR-154 A3 P:1642; PR-157(3) P:1666; PR-163 P:1714 | Fresh unit doors for #41, #43–44, or composition/landing door | No fresh doors | "recorded as the weaker coverage it is"; "no fresh unit doors for #41 and #43–44" | none | PR-163: "built none" was false (door 4645 made #41); re-cut, still no fresh doors | Landed in L1 | — | partly — independence at ruling 89's letter |
| 58 | 09-30 | PR-155(2) P:1650; PR-164 P:1722; PR-165 P:1730 | Budget cap-edge false refusal: ~70 s acceptance witness, or claim by reading | Reading; organ race kept as evidence | "recorded as a disclosed unwitnessed claim, not a residual" | reasoned-not-driven | never | main: cure landed (L8); claim unwitnessed | — | yes — the campaign's own acceptance_ pattern (row 1) declined, and the item left every owed list |
| 59 | 09-30 | PR-155(3) P:1650 | E-32: a human claim stamped before an FK wait | Own unit later | "its own unit, after this one" | later unit | "stays a residual of its own" (P:1730); not in H queue → never | not verified | — | partly — stale stamp only (14.5–16.8 ms) |
| 60 | 09-30 | PR-158(4)(5) P:1674 | E-W6b's E* question; the ladder resumes in more cases before ruling 129's page | Queue behind landings; tell him | "the digest tells the founder that the machine now resumes in more cases before his page rule (129) is built" | later unit (EM-3) | Ruling 159; EM-3 queued (H:64) | main 0120:121 page_one_per_subject | The paged human told on resume | partly — told; unbuilt |
| 61 | 09-30 | PR-159 P:1682 | W-PRIV's vacuous privacy scan | Make it bite; disclose (chosen) | "W-PRIV's vacuous scan stays as disclosed" | green-by-construction | never (0 later hits, scan) | r17, not re-read | — | partly — a privacy witness admitted vacuous |
| 62 | 09-30 | PR-160 P:1690 | Round-3 witness commit: own door, or the build's door | Build's door | "No separate door on commit 3."; "about a quarter-million tokens against a weekly limit at 61%" | none | Build door re-ran all red, sabotaged E1 (P:1761, P:1793) | r17 | — | partly — door dropped for budget; covered by the next door |
| 63 | 09-30 | PR-167 P:1746 | Ruling 123 reaches a pre-ruling re-binding, or fork to him | Govern | "The first: ruling 123 governs." | none | — | — | — | no — the stricter reading |
| 64 | 09-30 | PR-170 P:1770; PR-172 P:1786 | Red/stale intermediate trees; one reviewer per unit | Land as disclosed history; landing door as the second checker | "The RED intermediate trees land as history, disclosed"; "One non-builder reviewer per unit meets ruling 89's letter" | none | Rebase is ruling 57's (RULINGS_2026-09-24.md:1242) | main carries them | — | partly — bisect can stop on red; independence at the letter |
| 65 | 09-30 | PR-173(4)(6) P:1794; PR-176 P:1819 | Trigger refusals, dead-token lock, `wire: null` | Later witness unit; defect of record | "owed witnesses, recorded for a later witness unit, not this one"; "a defect of record, not of behaviour" | later unit | "Owed, recorded, not blocking"; not in H queue → never scheduled | r17, not re-read per item | — | partly |
| 66 | 09-30 | PR-175(2)(3) P:1811; PR-176 P:1819 | Two sabotages survived; `closable` has no synthetic term | Hold the pair; owe witnesses (chosen) | "owed witnesses … by a witness maker in a later small unit" | later unit | Not in H queue → never scheduled | r17 ride_back.py:482–505 `closable`: tenant predicate, no synthetic term; tautology sabotage "stays green" (P:1810) | A close no predicate slip can reach | partly — integration proceeded on "not blocking" |
| 67 | 09-30 | PR-177 P:1827 | Ruling 147 reaches a pre-ruling control | Yes; only new screens | "Yes — by the same reading given ruling 123" | none | — | main Ledger.tsx:356 mark | — | no |
| 68 | 09-30 | PR-178 P:1835 | Design door's eight strike items | Cure now; his weekly lock | "the hand prepares no cure before his word" | his act | Weekly lock not found in the record | not re-read | — | no — his act |
| 69 | 09-30 | PR-181(2) P:1859 | The ask's operator face (approve act + Holds row) | Own unit | "owed before an operator can use the ride-back from the console at all" | later unit | 0 hits in digests/handoffs (scan); absent from H queue while the pair is queued to land (H:61) | r17: approve via API only (console_api.py:145–146); no web call to `/ride-back` (grep empty) | An operator approves an ask from a screen | partly — ruling 136's named-operator act has no screen and no scheduled unit |
| 70 | 09-30 | PR-179 P:1843 | Merge L8 when the CI door cannot read it | Merge under ruling 28's proviso | "Yes — merged as the live turn's act" | his act (cap) | Ruling 155 (R30:252–256) | main | — | no — confirmed |
| 71 | 09-30 | PR-180(2) P:1851 | Queue: the texted emergency's end (EM-1) first, or doored plans first | Doored plans first | "departs from the program's 'EM-1 first' only because two doored plans are nearer to a build" | later | EM-1 moved to lane M; "lands after EM-2 and PII-1" (H:65) | main: SMS distress card unclosable (test_overlay_release.py:239) | The texter's lawful end sooner | partly — the person-in-danger unit went behind readier units |
| 72 | 09-30 | PR-182 P:1867 | Ending a send: reuse `notice.updated`, new literal, or no move | New literal | "A new literal, sealed in the ending's own transaction" | cell (ruling 151 now the hand's) | — | main/r17 `send_ended` absent | — | no — the larger road |
| 73 | 09-30 | PR-182 A8 P:1867 | One count, or re-validation refusals only | One; fork to him | "the alternative (count re-validation refusals only) is offered to him as a fork" | his act | Pending ("the count fork", H:45) | unbuilt | — | no — pending |
| 74 | 09-30 | PR-184 EM-2 D-3 P:1883 | Reserved words: exactly ruling 127, or widen (the SOS emoji, "S.O.S.", "9-1-1") | Exact; widening put to him | "exactly the recorded reading of ruling 127 is built" | his act | PR-187(3) added the fold; extra forms still owed (H:45) | main app.py:762–766: reserved word gets the forced redirect reply, no hold; EM-2 on a branch (H:18) | Separated/emoji forms held and paged | partly — narrower safety reading built; wider waits on him |
| 75 | 09-30 | PR-184 MB-1 D-1 P:1883 | Receipt on the operator-session secret, or a dedicated key | HMAC now; dedicated key "before any real campus" | "the HMAC receipt is enough while the door opens only on a fictional campus" | pilot/real campus | never (0 hits, scan) | unbuilt (MB-1 witnesses, H:22) | A receipt a rotation cannot void | partly — deferred to activation, no owner |
| 76 | 09-30 | PR-184 EM-1 F-1/F-2 P:1883 | Equal protection for texters | To him | "equal protection for texters and how a named human reaches a texter at all" | his act | Not ruled in 150–180 ("equal protection" only R30:41) | main: SMS arm pages; no automatic ladder for texters | A texter on the same ladder | partly — the hand's stated destination (R30:41) pending |
| 77 | 09-30 | PR-185(3) P:1891 | Two document rows: widen ledger grammar, or stay RED with a test owed | Stay RED | "a small test that reads each document's claims against the tree, is recorded as owed" | later unit | Not in H queue | main ledger :174 G-A7-c, :208 G-J4-a RED | — | no — kept RED honestly |
| 78 | 09-30 | PR-186(2) P:1899 | Ruling 147's mark on CaseRoom: widen the census, or no mark | No mark | "an instrument change (ruling 64) bought for a label, and is not made" | later (doors) | Send-crash unbuilt | — | — | partly — mark omitted for an instrument's cost |
| 79 | 09-30 | PR-187(1) P:1908 | Bound-file words made false: later unit, or same landing | Same landing | "`main` never carries an end-to-end journey that says the opposite of what the tree does" | none | — | — | — | no — stricter |
| 80 | 09-30 | PR-187(7) P:1908 | Refusal/outage words on the member's door: his seating, or the hand's | Hand's, marked for striking | "this narrows the hand's reading of ruling 144" | his act (strike) | Listed his to strike (P:1910) | unbuilt | His seated words | partly — a member-facing door settled as ordinary engineering, disclosed |
| 81 | 09-30 | PR-187(10) P:1908 | Two missing store guards (overlay column; a staged row naming another campus's card) | Schedule later | "named as store units to be scheduled with the program's own" | later unit | Not in H queue → never scheduled | not verified | — | partly |
| 82 | 09-30 | PR-188(1) P:1917 | #316 | — | "Pull request 316 is closed unmerged." | — | — | — | — | not a fork: a refusal obeyed |
| 83 | 09-30 | PR-188(2) | Records tool's unpinned properties | Ceiling | "named as ceilings in the register note and owed as a small follow-up" | ceiling | never scheduled | records checkout only | — | partly — no person effect |
| 84 | 09-30 | PR-188(3) | DL-1 advisories; RED row for the twelve conditions | — | "the landing adds a RED row for the twelve named conditions" | none | — | — | — | no |
| 85 | 09-30 | PR-188(4) | Ledger step 1 | — | — | — | — | — | — | not a fork |
| 86 | 09-30 | PR-188(5) | EM-2: a web report with a reserved word is NOT held | Add witness | — | none | — | — | — | no — gap closed |
| 87 | 09-30 | PR-188(6) | Send-crash: raw state, not "pending"; withdraw screen | Own unit | "the withdraw act's screen is its own unit in the screens family" | later unit | Not in H queue | unbuilt | A screen to withdraw a dead send | partly |
| 88 | 09-30 | PR-188(7) | Five plans to doors; docket mechanism | Precedent | "the precedent exactly" | none | — | — | — | no |
| 89 | 09-30 | PR-188(8) | Template-DB A6 | — | — | none | — | — | — | no |
| 90 | 09-30 | PR-188(9) | PII-1 first recs | — | — | none | — | — | — | no |
| 91 | 09-30 | PR-188(10) | SMS accept rung vs canon's table | To him | "The SMS accept rung is a real collision and the founder's" | his act | Ruling 161 (R30:300–303) | main send.py:153 `_ACCEPT_STATE = {"sms": "gateway_accepted", …}`: a provider accept counts as reached; SMS-1 refused by door 4767 (H:31) | Only a carrier report counts as reached | no — brought and ruled; unbuilt |
| 92 | 09-30 | PR-188(11) | TH-1, OV planned | — | — | — | — | — | — | not a fork (rulings 158, 160) |
| 93 | 09-30 | PR-189(1) P:1926 | Bitmask decimal by computation | — | — | — | — | — | — | not a fork |
| 94 | 09-30 | PR-189(2) | OR-1: the gate-fooling class stated once | Text only | "which ends this line of refusal" | his act (sealed oracle) | OR-1 F-A1 owed (H:45) | main: sealed oracle unchanged | A gate row that cannot fool the oracle | partly — known hole awaits his act |
| 95 | 09-30 | PR-189(3) | EM-1 after PII-1 | Ordering | "the ceiling is stated until then" | ordering | H:65 | — | — | partly (see row 71) |
| 96 | 09-30 | PR-189(4) | Adapters errata; example key never committed | — | — | none | — | — | — | no |
| 97 | 09-30 | PR-189(5) | MB-1 merged-state default | D10 default; D10m his | "the merged state renders D10 by default (it discloses nothing)" | his act | Pending | — | — | no — the non-disclosing default |
| 98 | 09-30 | PR-189(6) | A regenerated docket: instrument change or not | Not | "is not a separate instrument change; a change to what a docket refuses is" | none | Not found put to him (scan) | — | — | partly — the hand's reading narrows ruling 64 |
| 99 | 09-30 | PR-189(7) | Send-crash v5 to door | — | — | — | — | — | — | not a fork |
| 100 | 09-30 | PR-189(8) | TH-1 to door | — | — | — | — | — | — | not a fork |
| 101 | 09-30 | PR-189(9) | OV to door | — | — | — | — | — | — | not a fork |
| 102 | 09-30 | PR-189(10) | PII-1 advisories; a walled path stops the maker | — | — | none | — | — | — | no |
| 103 | 09-30 | PR-189(11) | Template-DB extra witness | — | — | none | — | — | — | no |
| 104 | 09-30 | PR-189(12) | DL-1 delta | — | — | — | — | — | — | not a fork |
| 105 | 09-30 | PR-189(13) | EM-2: one witness green by design | — | "six red, one green by design" | green-by-construction | — | — | — | no — doctrine's green-at-birth form |
| 106 | 09-30 | PR-189(14) | Ledger step 1 door | — | — | — | — | — | — | not a fork |
| 107 | 09-30 | PR-189(15) | Hand cherry-picks the held fix | — | "a mechanical act too small to brief, disclosed" | none | Door 4755 SAFE (H:14) | — | — | no |
| 108 | 09-30 | PR-189(16) | SMS-1 planned | — | — | — | — | — | — | not a fork |
| 109 | 09-30 | PR-189(17) | LK-2, RA-1 planned | — | — | — | — | — | — | not a fork |
| 110 | 09-30 | PR-189 model note P:1927 | — | — | — | — | — | — | — | not a fork |
| 111 | 09-30 | PR-190(1) P:1935 | Merge #317 | — | "it is not presumed — it is his" | — | — | — | — | not a fork |
| 112 | 09-30 | PR-190(2) | Carrier route in U5 | First rec | "investigator 4730's first recommendation" | none | — | — | — | no |
| 113 | 09-30 | PR-190(3) | Failure after a carrier-reported delivery | Refuse loudly | "the hand's interim posture, not law" | provisional | Pending | — | — | no — the loud option |
| 114 | 09-30 | PR-190(4) | Accept-stamp set | Explicit constant | "the door's first option" | none | — | — | — | no |
| 115 | 09-30 | PR-190(5) | Three "no preference" answers | Hand's first recs | "counts only in Phase 1; refuse at release; a park pages" | his act (reversible) | — | unbuilt | — | no — privacy-minimal or protective, disclosed as the hand's |
| 116 | 09-30 | PR-190(6) | RA-1 magnitude guard built before his answer | Build on; F-7 | "built on meanwhile and goes to him as F-7" | provisional | Ruling 178 ruled the same reading (R30:400) | unbuilt | — | no |
| 117 | 09-30 | PR-190(7) | MB-1 builder reads no prototype | — | — | — | — | — | — | not a fork |
| 118 | 09-30 | PR-190(8) | DM-1 after TH-1 | Ordering | "it is not owed before rulings 167 or 168" | ordering | — | — | — | no |
| 119 | 09-30 | PR-190(9) | Guard-refused re-binding | Wait for him | "is not routed around" | his act | Rulings 176, 180 (R30:394–404) | Held fix unlanded | — | no |
| 120 | 09-30 | PR-190(10) | Backups pushed | — | — | — | — | — | — | not a fork |
| 121 | 09-30 | PR-190(11) | Model record | — | — | — | — | — | — | not a fork |
| 122 | 09-29 | PR-117(2)(4) P:1344 | Waits beyond the sealed shard; E-8/E-12 as investigation | acceptance_ methods; "a fork if not" | "explicit `acceptance_` methods for any wait the sealed 1800-second shard cannot carry" | green-outside-gate | C-W15c, C-W22 PASS at 276fde73 (D:936, :940) | not re-read | Gate-run proof | partly (as row 1) |
| 123 | 09-29 | PR-119 A5 P:1360 | Uncertain fence COMMIT ACK: plan's simplification, or TC U1 | U1 | "TRANSITION-CORRECTION U1 governs, not §3.5's shorter sentence" | none | — | not re-read | — | no — the fuller road |
| 124 | 09-29 | PR-120(2) P:1368 | Census for card-free literals: excuse, or extend | Extend | "The census is extended in its own shape, not excused" | none | — | not re-read | — | no |

## Entries read that are not forks (26, no row)

- **Execution, parse and bind cures with no alternative:** PR-96, 98, 99, 100, 101, 102, 103, 104, 105, 106.
- **Records, sequencing or measurement acts:**
  - PR-108 (stop record)
  - PR-110 (its acceptance run is folded into row 1)
  - PR-111 (anchor measurement)
  - PR-114 (integration; a flake cured product-side, no alternative argued)
  - PR-131 (plan cleared)
  - PR-143 (the rulings received)
  - PR-161, 162 (dispatch records)
  - PR-166 (merge)
  - PR-169 (re-binding by the builder under ruling 123)
  - PR-171 (door charge)
  - PR-174 (advisories; it names the proof authority as a precondition)
- **Corrections of false sentences, or the door's cure taken exactly:**
  - PR-151 (the hand's PR-149 wording corrected to the planner's form)
  - PR-156
  - PR-163 (its fork is in row 57)
  - PR-168
  - PR-183

## Cross-cut: named "for the founder" or "a later unit", with no later hit anywhere

This is by my scan of the rulings, digests, docket, handoff notes and the H queue in C:
- **Founder items never brought:**
  - E-8's reachable `backend_conflict` (row 8) and E-12's refused-proof reason (row 9)
  - FF-5 (row 20)
  - The idle-in-transaction limit (row 38)
  - MB-1's dedicated receipt key (row 75)
- **Residual units never planned or dispatched:** E-14, E-15, E-16, E-21, E-22, E-23, E-24, E-26, E-29, E-30, E-31, E-32. RS-1 to RS-5 exist only as one line at PROG:729.
- **Owed items with no scheduled unit:**
  - The ride-back ask's operator face (row 69)
  - The two surviving sabotages (row 66)
  - The two missing store guards (row 81)
  - The reader-scan sharpening (row 14)
  - The unwitnessed cap-edge claim, reclassified "not a residual" (row 58)
- **Timing caveat:** every "never" is as of C `be172a47c`. Most items are 0.5 to 2 days old, so "never" here means "not yet taken up by any record", not "abandoned".

## Could not verify

- Whether the 30-min page acceptance was re-run after 276fde73. My docket scan found none; a run recorded elsewhere would not be seen.
- That `report.received` carries the sender's number into the route export (row 43). It is door 4695's claim; I did not trace the export.
- The absence of a two-tenant `closable` witness and of an E-28 order witness (rows 42, 66). I only grepped for them; I did not read every test.
- The E-16, E-22, E-23, E-24, E-31 and E-32 behaviours at main. I did not construct any of them.
- The r17 page, Holds and quiet-hours behaviour (rows 36, 45, 46, 48). I did not read those modules whole.
- Whether any digest carries E-8, E-12 or FF-5 in other words. My scan matched exact tokens only.
- A no-`.env` witness at main (PR-187(6)). The grep was ambiguous, so I give it no row verdict.
- The founder's weekly design lock (row 68). No record of it was found; absence is not established.
