*Saved by the orchestrator from investigator 4828's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4828 — the settlement sweep, scope 4828: the intake, emergency, front-door, member and screens plans (every D-row and F-row as it stands today)

## Basis

- **Who I ran as.** Investigator 4828, Claude Opus 5.5 (`claude-opus-5-5`), report-only. I cannot see the effort setting that was applied to me; the brief says the definition pins extra-high and the founder asked for high. I spawned no agents, used no network and no `gh`, started no container and ran no test. I wrote only under `<S>/4828/`.
- **Clock (`date`).** Start: Thu Oct 1 15:56:28 IST 2026. The last read before writing: 16:11:21 IST. I did not run `date` after writing, because this report is the final call.
- **Tips, re-verified.** C is `26fadf2db` on `claude/checkpoint-continuation-20260923`. `origin/main` is `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. All ten unlanded unit refs that COMMON names resolve (`git rev-parse`): `767a9d41`, `69b312ff`, `f1322b98`, `8db17903`, `093314c0`, `df4ffa79`, `985fec62`, `c9d9b1cc`, `fd31329c`, `3d383b9d`. `origin/main:exchange/RULINGS_2026-09-30.md` ends at `## 160`, and C's copy runs to 197.
- **Read whole:**
  - COMMON.md and the SCOPE file;
  - THE_HANDOFF §8;
  - `PROVISIONAL_SETTINGS.md`;
  - `QUESTIONS-RESERVED-2026-10-01.md`;
  - the THIRD STOP (handoff :131-205);
  - `AUDIT-OF-FORKS-2026-10-01.md`;
  - PR-184 to PR-191;
  - EM-1's v2 Errata 1, SMS-distress Amendment 1, DM-1's DECISIONS-AFTER-ERRATA-1, and the ride-back v2 Amendment 1.
- **Read in part.** For each plan, the decision and fork sections whole (§6 and §7), plus every errata's corrections to them:
  - EM-1 v1 §6–§7 and v2 §1–§9;
  - EM-2 §1.6–§9;
  - SMS-distress §6–§7;
  - GS-1 §1–§9;
  - TL-1 brief, §1.1, §2–§3, §6–§9;
  - FD-1 §1–§3 and §6–§8, plus errata E-3 to E-8 and E-18 to E-23;
  - OV §1.4–§3 and §6–§8;
  - DM-1 §6–§7, plus errata E-11, E-13, E-15 to E-18;
  - PII-1 §1–§3 and §6–§9;
  - MB v2 §1.1–§3 and §6–founder list, plus v1 F-5 and F-6;
  - screens §1, §6–§7, plus errata E1.5–E3 and E6–founder list;
  - ride-back v2 §6–§7, v3 §1.9–§3 and §6–§7, plus Errata REV-2 §1.3–§3;
  - the scope brief whole.
- **Door reports read in part:**
  - 4738 (advisories);
  - 4800 (decisions judged and advisories);
  - 4824 (person view, B1, advisories);
  - 4761 (person view, advisories);
  - 4806 (A1);
  - 4783 (its one-line answer).
- **Briefs read in part** (the hand's decision lines): 4803, 4740, 4738, 4739, 4792, 4751, 4761, 4824.
- **Docket read in part:** lines 1110–1148 and 1051.
- **The bytes, re-read on `main`:**
  - `TRIPWIRE_VERSION = "v1.6"` (`tripwire.py:39`);
  - no `tel:911` in `web/index.html` or `SafetyLine.tsx`;
  - no `record_contact_attempt`, `receipt_door.py`, `receipts_dark.py`, `test_front_door.py`, `texter_replies`, `Triage.tsx`, `Closing.tsx` or `Corrections.tsx`;
  - `ride_back.py` present;
  - `DELETE FROM spine.intake_overflow` at `damper.py:980`, `:1015` and `:1103`;
  - `handoff.py:836-840` keeps web `engaged` cards out of discovery;
  - `pii.py:30-40` "NOT CHECKED … names … postal addresses";
  - `correction.py:9-13` "THE WIRING … is NOT built here".
- **The bytes, re-read on branches:**
  - EM-1 `df4ffa79`: belt at `console_api.py:1180`; W-14 at `EXPORT_FORMAT.md:590`;
  - MB-1 `c9d9b1cc`: `receipt_door.py:131` `"merged": "unknown"` and `:153-154` `hmac.new(session._secret(),`.
- **Brief facts the bytes contradict, or that need a correction:**
  1. SCOPE names `member-receipt-door-PLAN-INV-4732` as "(MB-1/MB-2)". The plan is "PLAN v2 for MB-1 (the receipt's door) and NP-1 (the notice page …)" (MB:3). **MB-2, the code door, has no plan anywhere.**
  2. SCOPE names `ov1-ov2-flood-queue` as "(OV-1…4)". The plan covers OV-1 and OV-2 only (OV:3). OV-3 exists only in ruling 172's reading (R:372-374), and OV-4 only in FD:204-210. **Neither has a plan.**
  3. PR-187 (PRS:1910) speaks of "the scope brief's seventeen questions". The brief has **20** `### Q` headings (`grep -c '^### Q' SB` → 20), of which Q8 "is not asked" (SB:795), so **19 were posed**.
  4. PR-189 (6) (PRS:1926) says the screens' "U1 witness maker is dispatched on r17". I found no screens witness brief in `P/briefs/`, no maker report in `P/makers/`, no branch (`git branch -r` grep for screen/triage/sc), and no `agent-ids.md` line (grep screen/SC-1/U1 gives only U11x makers). The docket's dispatch line of that wave (DOCKET:1051) lists no screens maker. **The dispatch is not established.**
- **Notation.** In `options`, `*` marks the plan's recommended option and `†` marks the ambitious option, meaning the complete and true version for the person, which is sometimes the restrained one.
- **Path aliases:**
  - `P` = `C/exchange/session-prepared-2026-09-25`, and `INV` = `P/investigations`.
  - EM1v1, EM1v2 and EM1e are `INV/em1-…-4728/PLAN.md`, `PLAN-V2.md` and `PLAN-V2-ERRATA-1.md`.
  - EM2 is `INV/em2-…-4729/PLAN.md`.
  - SD and SDa are `INV/sms-distress-…-4683/PLAN.md` and `PLAN-AMENDMENT-1.md`.
  - GS is `INV/tw2-grave-stems-…-4789/PLAN.md`.
  - TL is `INV/tl1-…-4810/PLAN.md`.
  - FD and FDe are `INV/fd1-…-4790/PLAN.md` and `PLAN-ERRATA-1.md`.
  - OV is `INV/ov1-ov2-…-4754/PLAN.md`.
  - DM, DMe and DMd are `INV/dm1-…-4769/PLAN.md`, `PLAN-ERRATA-1.md` and `DECISIONS-AFTER-ERRATA-1.md`.
  - PII is `INV/pii1-…-4748/PLAN.md`.
  - MB is `INV/member-receipt-door-…-4732/PLAN-V2.md`, and MBv1 is its `PLAN.md`.
  - SC and SCe are `INV/operator-screens-…-4731/PLAN.md` and `ERRATA-1.md`.
  - RB2, RBa, RB3 and RBe are `INV/ride-back-…-4685/PLAN-V2.md`, `PLAN-V2-AMENDMENT-1.md`, `PLAN-V3.md` and `PLAN-V3-ERRATA-1-REV-2.md`.
  - SB is `INV/phase1-scope-decisions-INV-4736/DECISION-BRIEF.md`.
  - QR = `C/exchange/QUESTIONS-RESERVED-2026-10-01.md`; PRS = `C/exchange/PRESUMED_RULINGS.md`; R = `C/exchange/RULINGS_2026-09-30.md`; PS = `C/exchange/PROVISIONAL_SETTINGS.md`.
  - TS = the THIRD STOP, `C/exchange/HANDOFF-2026-10-01-usage-limit-stop.md:131-205`.
  - PROG = `INV/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md`.
- **The one count used throughout, "N in TS".** The number of occurrences of a unit's name in TS. Command: `sed -n '131,205p' HANDOFF…md > <S>/4828/third-stop.txt; grep -o '<name>' third-stop.txt | wc -l`. The results:

| unit | N in TS | unit | N in TS | unit | N in TS |
|---|---|---|---|---|---|
| OV-2 | 0 | EM-4 | 0 | SB-1 | 1 |
| OV-3 | 1 | EM-5 | 0 | U5 | 3 |
| OV-4 | 0 | IF-6 | 0 | MB-2 | 0 |
| QR-1 | 0 | LK-1 | 6 | MB-1s | 0 |
| EM-3 | 0 | LK-2 | 9 | TW-3 | 0 |
| SC-1 | 0 | SC-2 | 0 | "screens" | 0 |
| HR-1 | 0 | FZ-1 | 0 | TL-1b | 0 |
| FD-3 | 1 | FD-2 | 2 | VR-3 | 0 |
| RX-1 | 0 | | | | |

## The table

**Row count, by hand from the table below** (one row per D-row or F-row, plus the residual rows each plan or door named):

| plan | rows | plan | rows | plan | rows |
|---|---|---|---|---|---|
| EM-1 | 18 | FD-1 | 19 | screens | 20 |
| EM-2 | 16 | OV | 19 | ride-back | 26 |
| SMS-distress | 14 | DM-1 | 23 | scope brief | 20 |
| GS-1 | 15 | PII-1 | 9 | | |
| TL-1 | 20 | MB-1/NP-1 | 24 | **total** | **243** |

The columns are COMMON's eight, then `options | taken | smaller? | asked?`. `asked?` is "—" for D-rows.

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider | settling it is | options | taken | smaller? | asked? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EM-1 D-1 | EM1v1:603-606; PRS:1883 | Built branch `df4ffa79` stages `human_recorded` with no store guard; "A forged attempt only makes the confirmation available" | the store refuses a malformed human attempt itself | the hand's recommendation (PR-184 "no migration and no store guard") | EM-1 build (TS §C.16 waits on 194, EM-2, MB-1) | H — store engineering | cheap | (1)* no migration; (2)† ALWAYS trigger on `event_staging`: 01NN, anchor 106→107, register, bypass door | (1), PR-184 | partly: the fold's census is the only net | — |
| EM-1 D-2 | EM1v1:608-613 | lane M on the `main` carrying the pair (now landed, #318) | the same | — | EM-1 build | H | cheap | (1)* lane M per PR-180; (2) r17 with the pair | neither: "lane M, built on the main that carries the pair" (PR-184) | no | — |
| EM-1 D-3 | EM1v1:615-617 | word cures made, prefixes kept (v2 §1.8) | true words for a texted card | — | EM-1 build | H | cheap | (1)*† make them; (2) leave and disclose | (1) (EM1v2:379) | no | — |
| EM-1 D-4 | EM1v1:619-621 | no idempotency; "A lost-acknowledgment retry records a duplicate" | one attempt is one record | the plan's default, taken by the hand | EM-1 build | H | cheap (no migration) | (1)* none; (2)† `request_id` under the card lock | (1) | partly: a duplicate permanent seal | — |
| EM-1 D-5 | EM1v1:623-625 | no race witness; "D-5's race interleavings" not established (EM1v2:472) | the lock witnessed | the hand's recommendation | EM-1 build | H | cheap | (1)* none; (2)† two-thread witness, about +20 s | (1) | partly | — |
| EM-1 D-6 | EM1v1:627-629 | no synthetic-campus gate on the act | the same: the act sends nothing (restraint) | — | EM-1 build | H | cheap | (1)*† none; (2) refuse non-synthetic campuses | (1) | no | — |
| EM-1 D-7 | EM1v1:631-633 | E-28's witness as a new method | the same | — | EM-1 build | H | cheap | (1)* new method; (2) assertion in W3 | (1) | no | — |
| EM-1 D-8 | EM1v1:635-637 | Holds read carries `sms_only: bool` only | the Holds panel shows who tried and when, "for shift handover" | the hand's recommendation | EM-1 build | H (its words are F3) | cheap | (1)* `sms_only`; (2)† `human_attempts:[{by,recorded_at}]` | (1) | yes: the next shift's operator sees attempts only in the raw Ledger | — |
| EM-1 D-9 | EM1v1:639-641 | end-to-end witness in its own class and database | the same | — | EM-1 build | H | cheap | (1)* new class; (2) extend W1 (saves about 18 s) | (1) | no | — |
| EM-1 D-10 | EM1v2:382-384 | person-data belt at the route only (`df4ffa79` `console_api.py:1180`) | every path into the seal is guarded | the plan's default (PR-188 (7)) | EM-1 build | H | irreversible once a value is sealed | (1)* route only; (2)† also inside `record_contact_attempt` | (1) | partly: a future non-route caller bypasses the belt | — |
| EM-1 D-11 | EM1v2:385-387 | W-14 as a new `##` section (`EXPORT_FORMAT.md:590` on the branch) | the same | — | EM-1 build | H | cheap | (1)* new section; (2) sentence in the governed subsection | (1) | no | — |
| EM-1 S-1 | EM1v2:390-398; PRS:1908 (10) | a bare overlay UPDATE on a web card "pre-empts that person's automatic ladder for good" (measured, door 4741); no guard | an overlay that moves only along §5.8's edges with its fact | silent: "named as store units to be scheduled" (PR-187 (10)) and never scheduled | **NO OWNER** (absent from PROG, TS and the ledger by grep) | H | cheap to schedule; a migration to build | one design: deferred ALWAYS trigger; 01NN, ALWAYS +1, 4 fixtures rewritten; tie mechanism open | unscheduled | yes | — |
| EM-1 S-2 | EM1v2:399-401, :475-481; EM1e:169-170 | campus A can stage an event naming campus B's card; sealed in A's chain; "the published verifier said GREEN" (measured at r17) | the store refuses a cross-campus card reference | silent | **NO OWNER** (audit §2.7: "in no queue") | H | cheap to schedule | composite FK on `event_staging`*; not on `spine.events` (lock cost); fixture count unmeasured | unscheduled | yes | — |
| EM-1 E1 | EM1e:24-61; PRS:1926 (3) | EM-1 lands after PII-1; PII-1 landed (#319), so the `+1`-ten-digit blindness is cured on `main` | the same | — | EM-1 build | H | cheap | add a route pattern; land after PII-1* | after PII-1 | no | — |
| EM-1 F-1 | EM1v1:645-665; EM1e:141-151; SB:683-708 | ruling 182 took "The same ladder, in Phase 1"; TL-1's plan is REFUSED (door 4824 B1); "the build is blocked until F-8 is answered" (QR:116) | a texter's emergency gets the web's automatic ladder | — (he took the ambitious road) | TL-1 (TS §C.13: errata owed) | answered (182); the residue F-8 is F1 | costly to reverse | (a)*† DLR-keyed ladder after AD-1/2 and EM-4; (b) ladder from the hold itself; (c) human path forever | 182, in Phase 1 | no | ruling 182 |
| EM-1 F-2 | EM1v1:667-678; EM1e:153-167; SB:712-730 (Q10b) | built as (i): staff "use the campus's own means"; the texter's number still shows in the Ledger and the export to any signed-in operator (EM1e:154-158) | a named, reasoned, sealed reveal for a live texted emergency, with the Ledger and export gap closed | the build default (i) | NO unit; Q10b unanswered | F5 — reach versus a person's privacy (AC-16) | costly to reverse (an access fact is vocabulary) | (i) record-only [second]; (ii)*† sealed reveal; (iii) masked bridge (his activation) | (i) meanwhile | yes: ruling 126's own "call-back" has no lawful channel | QR:49 "the scope brief's remainder" (not asked) |
| EM-1 canon cell | EM1v2:514-520 | not enacted | canon states the texted attempt | — | none | F1 — canon prose | cheap | ratify as drafted*; his own words | unanswered | — | **NOT RESERVED** by name in QR |
| EM-1 words | EM1v2:240-258; EM1e:48-49, :132-137 | on the branch only; "DRAFT — not seated" comments, not on `main` | seated words | — | EM-1 build | F3 | cheap | seat, amend or strike | unanswered | — | QR:49 "the DRAFT sentences of every unit"; TS §B.5 |
| EM-2 D-1 | EM2:448-450 | witnesses in `test_sms_inbound` | the same | — | EM-2 (TS §C.4, waits on 194) | H | cheap | (1)* `test_sms_inbound`; (2) `test_overlay_release` | (1) | no | — |
| EM-2 D-2 | EM2:451-453 | a new database class | the same | — | EM-2 | H | cheap | (1)* new class; (2) methods on the incumbent | (1) | no | — |
| EM-2 D-3 | EM2:454-458; D4738:265-275 (A4, A5); PRS:1883, :1908 (3) | exactly the recorded reading; 🆘, "S.O.S.", "9-1-1" are not held; ZWSP/ZWJ/soft-hyphen inside "SOS" are not held; Cyrillic ЅОЅ is not held | every form a person in danger uses is held ("a miss costs far more", ruling 127) | the hand reversed the plan's first (PR-184 D-3) | EM-2 | F? — it widens ruling 127's recorded words, and his own value sentence points to holding them | cheap | (1)* include 🆘 ("one line"); (2) exact reading; (3)† all forms | (2) plus the fold (PR-187 (3)) | yes: a texter sending 🆘 or "9-1-1" gets reply-only, no hold, no page | QR:49 "EM-2's extra forms" (not asked) |
| EM-2 D-4 | EM2:459-461 | every token reserved ("URGENT URGENT" held) | the same | — | EM-2 | H | cheap | (1)*† all tokens; (2) exactly one | (1) | no | — |
| EM-2 D-5 | EM2:462-464 | `reserved_word{version,hit}` sealed | the same | — | EM-2 | H | cheap | (1)* seal it; (2) nothing | (1) | no | — |
| EM-2 D-6 | EM2:465-467 | burst carve-out, cap binds | the same | — | EM-2 | H | cheap | (1)* yes; (2) defer identical bursts 60 s | (1) | no | — |
| EM-2 D-7 | EM2:468-470 | reuses `tripwire_lexicon`; the operator sees that raw code for a text the lexicon did not match | a lane naming the true cause | the hand (the plan's first) | EM-2 | H (a word would be F3) | costly (migrations) | (1)* reuse; (2) new lane: two CHECKs, index, `_CLAIM_SQL` | (1) | partly: a misleading operator code | — |
| EM-2 D-8 | EM2:471-474; PRS:1908 (1) | EM-2's own landing corrects journey 1 | the same | — | EM-2 | H | cheap | (1)* inside r17's re-binding; (2) EM-2 re-binds itself | (2)-shape by PR-187 (1) | no | — |
| EM-2 D-9 | EM2:475-477 | lands before EM-1 | the same | — | EM-2 | H | cheap | (1)* yes; (2) wait | (1) | no | — |
| EM-2 D-10 | EM2:478-480; D4738:281-285 | optional channel; the cure folded every consumer into one `intake._verdicts` (TS §C.4) | the same | — | EM-2 | H | cheap | (1)* optional; (2) required | (1), with the cure | no | — |
| EM-2 D-11 | EM2:481-483; :285 | precision of 911/SOS "not established"; its home is TW-2 (G-A14-c), which is unplanned (PROG:665-668) | false-alarm rate measured per AC-14 lane | the hand (the plan's first) | PROG TW-2 row, no plan; 0 in TS | H | cheap | (1)* TW-2; (2) a self-authored probe set | (1) | partly: unmeasured | — |
| EM-2 D-12 | EM2:484-486 | "`EMERGENCY\n<signature>` is not held, and that is disclosed" | — (restraint: (2) would hold "URGENT\nprinter out of toner", which ruling 127 excluded) | — | EM-2 | H | cheap | (1)*† no stripping; (2) first-line rule | (1) | partly | — |
| EM-2 F-1 | EM2:489-493; SB:797 | four English words only | the campus's languages' reserved words held | the build default | none | F? — extends ruling 127; native review is his (84, 141) | cheap | (a) keep four; (b) Spanish now; (c)*† top languages | (a) meanwhile | yes: "SOCORRO" is reply-only, unless a Spanish tripwire stem catches it (not established) | **NOT RESERVED** by name (QR names only "extra forms") |
| EM-2 F-2 | EM2:494-497 | the incumbent reply "…still received. … received." | the duplication removed; no promise of a page | — | none | F3 | cheap | seat the draft*; keep the incumbent | unanswered | — | QR:49 DRAFT sentences |
| EM-2 F-3 | EM2:498-502 | a "tell", not a fork: a false alarm's card is unclosable until EM-1 | — | — | EM-2's digest line | H | cheap | digest line* | not established that it was written | — | n/a |
| EM-2 F-4 | EM2:503-506; D4738:294-297 | §5.9 "any" row omits the reserved word; the statespec description follows the cell | canon names the control | — | none | F1 | cheap | ratify the draft | unanswered | — | **NOT RESERVED** |
| SD D1 | SD:427-430; SDa:30 | every report `member_sms` (on `main`, `handoff.py:858-864`) | the same | — | IF-1, landed | H | cheap | (1)* narrowest; (2) no `member_web` | (1) | no | — |
| SD D2 | SD:431-433 | separate pass 1b with its own LIMIT | the same | — | IF-1 | H | cheap | (1)* separate; (2) one LIMIT | (1) | no | — |
| SD D3 | SD:434-436; SDa:31 | no re-read under the lock; `ponytail:` "Revisit when a merge performer lands (G-A15-a)" (`handoff.py:851-855`) | — | the hand | RX-1 (PROG, "Plan first"; 0 in TS) | H | cheap | (1)* no; (2)† `_discover_sms` FOR UPDATE (unwitnessable) | (1) | partly: a marked ceiling whose trigger unit is unplanned | — |
| SD D4 | SD:437-439 | one `discovered` count | a split SMS/web count | the hand | IF-1 | H | cheap | (1)* one count; (2) a `discovered_sms` key | (1) | partly: the maintainer cannot see the split | — |
| SD D5 | SD:440-443 | END of `test_overlay_release` | the same | — | IF-1 | H | cheap | (1)*; (2) | (1) | no | — |
| SD D6 | SD:444-447; SDa:32 | C-W3's docstring amended | the same | — | IF-1 | H | cheap | (1)* amend; (2) leave | (1) (the door over the hand's provisional second) | no | — |
| SD D7 | SD:448 | no web-versus-SMS starvation witness | starvation witnessed | the hand | IF-1 | H | cheap | (1)* omit; (2)† add with σ | (1) | partly | — |
| SD D8 | SD:449 | leg folded into W1 | the same | — | IF-1 | H | cheap | (1)*; (2) | (1) | no | — |
| SD FF-8 | SD:453-477; SDa:39 | answered by ruling 126 (option E); EM-1 builds it | — | — | EM-1 | answered | — | A* confirm with no seal; B SMS seal; C own word; D never; E human attempt (amendment) | E (126) | no | ruling 126 |
| SD S1 | SD:479-487; SDa:36 | no bound: "episodes … are ALL paged in the one beat after a contact is configured — the door measured 25 in 0.18 s"; EM-3 has no plan; 0 in TS | one page naming the count (ruling 128) | — (ruled the larger road; never planned) | ruling 128 → EM-3 (PROG:348 "PLAN first"; no folder; 0 in TS) | H — the ruling is given | cheap to schedule | (a)+(c)* no bound now, coalescing planned; (b) 5 discoveries per sweep | (c), ruled; unbuilt | yes, until EM-3 | ruling 128 |
| SD S2 | SD:489-493 | `main`'s Holds `engaged` row promises an act that never comes for SMS | a true sentence for a texted card | — | EM-1 W-1/W-2 (unlanded) | F3 | cheap | seat a sentence*; render raw | drafts on the EM-1 branch | — | QR:49 |
| SD S3 | SD:495-500; SDa:38 | ruling 127; EM-2 unlanded (waits on ruling 194's permission rule) | held and paged | — | EM-2 | answered | — | engage*; reply-only | 127 | no | ruling 127 |
| SD web analogue | SDa:40; TL:641-644; `main` `handoff.py:836-840` | a web `engaged` card whose render callback never arrives "is never discovered … and so never paged" | a web reporter in danger whose page never confirmed is still seen by a human | silent: named "for the hand to classify" (TL:641) | **NO OWNER** (OV-2 covers queued rows only; 0 in TS) | H | cheap to schedule | not offered | — | yes | **NOT RESERVED** |
| SD E-25 | SDa:41 | open list oldest-first, limit 50; new emergencies sink | fresh emergencies are never buried | — | EM-3 (PROG:348 "plus E-25"; no plan; 0 in TS) | H | cheap | — | unbuilt | yes | — |
| GS-1 D-1 | GS:304-307 | two named lists | the same | — | GS-1 (witnesses `69b312ff`; builder next, TS §C.11) | H | cheap | (A)*; (B) | A | no | — |
| GS-1 D-2 | GS:308-311 | the tripwire's own fold | the same | — | GS-1 | H | cheap | (A)*; (B) | A | no | — |
| GS-1 D-3 | GS:312-316; D4800:241-245 | `\s+` lexicon-wide | the same | — | GS-1 | H (the hand read it as not his "aggressiveness" fork) | cheap | (A)*†; (B) new only; (C) none | A | no | — |
| GS-1 D-4 | GS:317-320; D4800:215 | one ordinary door, "enough only with A1 applied" | the same | — | GS-1 | H | cheap | (A)* one door; (B) a bypass door and register | A | partly: no register entry for a person-floor change | — |
| GS-1 D-5 | GS:321-324 | existing modules | the same | — | GS-1 | H | cheap | (A)*; (B) | A | no | — |
| GS-1 D-6 | GS:325-328 | no corpus case enters; 179 stays | ruling 21's held cases enter | the hand | TW-3 (PROG:669; 0 in TS) | H | cheap | (A)*; (B) enter two cases | A | partly | — |
| GS-1 D-7 | GS:329 | pin `"v1.7"` | the same | — | GS-1 | H | cheap | pin* | pin | no | — |
| GS-1 D-8 | GS:330; DOCKET:1116 | renamed GS-1 | the same | — | done | H | cheap | rename* | done | no | — |
| GS-1 F-1 | GS:334-338; QR:27; TS §C.11 | `main` is v1.6: "i want to die" → False (audit §0, at `aec4670b`; tripwire unchanged); the prototype seats **144** entries (65+55+A3's 24); QR A-1 lists **119** for striking | every grave phrase held; a human reads every hit | — | GS-1 (built after EM-2) | F3 — "You strike any stem" (181) | cheap | keep all*†; strike six; hold for review | unanswered; default keep | no | QR A-1; **whether A3's 24 reach his strike list is not established** |
| GS-1 F-2 | GS:339-343; QR:28 | two classes in GS-1; four classes wait on TW-3 (0 in TS) | all six classes seated | the plan's first | TW-3 (PROG row; no plan) | F1 — reconciles his rulings 9, 23, 181 | costly (a release migration) | (a)* two now + TW-3; (b)† all six now; (c) version is the release | unanswered | partly: four classes wait | QR A-2 |
| GS-1 F-3 | GS:344-349; QR:29; D4800:225-227 | a person in crisis is told only "call 911"; a past disclosure is routed to the emergency line; no confidential route | a crisis line and a confidential route, in seated words | the plan's default | none | F3 (words) + F2 (real numbers) | cheap | (1)* canon now, drafts to him; (2)† class-aware help page; (3) nothing | (1) | yes | QR A-3 |
| GS-1 F-4 | GS:350-353; QR:30; D4800:262-264 | U+200B/U+200D/U+00AD inside a stem evade (117/119; 63/64 v1.6) | invisible characters do not defeat the floor | the plan passed it upward | none | H — recall-widening engineering, no word | cheap | (a)*† drop `Cf` in `_fold`; (b) disclose | unanswered | yes meanwhile | QR A-4 |
| GS-1 F-5 | GS:354-355; QR:31 | six common Spanish phrasings miss (measured) | caught now, native-reviewed later | — | none | F3 — stems are his to strike; native review is his (141) | cheap | (1)*† seat now, marked; (2) hold | unanswered | yes meanwhile | QR A-5 |
| GS-1 F-6 | GS:356-358; QR:32 | G-A14-d whole and RED; the E\* admission is owed | the row split truthfully | — | ledger unit | F3 — row metadata his (175) | cheap | (1)* split + admit; (2) whole row | unanswered | — | QR A-6 |
| GS-1 A-7 | QR:113; D4800:246-251 | the narrowing loses five bystander probes; eight inflection forms missed | "she keeps talking about ending her life" held | — | GS-1 | F3 | cheap | (i)(1)* keep narrowing, (2)† seat five; (ii)(1)*† seat eight, (2) hold | unanswered | — | QR A-7 |
| TL-1 D-1 | TL:522-525; D4824:206-208 | (R) the human is paged first and the receipt adds rungs in parallel | the same | — | TL-1 (errata owed; blocked) | F? — a reading of ruling 182 (door A8) | cheap | (R)*; (R′) | R (brief 4824:8) | no | — |
| TL-1 D-2 | TL:526-528 | the machine's half runs in the beat | the same | — | TL-1 | H | cheap | beat*; receipt transaction | beat | no | — |
| TL-1 D-3 | TL:529-530 | a new `texter_replies` table | the same | — | TL-1 | H | cheap | new*; widen projections | new | no | — |
| TL-1 D-4 | TL:531-532; D4824:217 | reuses `delivery.state_changed`; `model.py:800` says it "rides the delivery projection" | a true word | the hand | TL-1 | H | cheap | reuse*; new literal; nothing | reuse | partly | — |
| TL-1 D-5 | TL:533-534 | new `test_texter_ladder` | the same | — | TL-1 | H | cheap | new*; existing | new | no | — |
| TL-1 D-6 | TL:535-537 | reply receipts do not feed DM-1's `t_last` | an emergency-reply-only silence is detected | the hand | TL-1 / DM-1 | H | cheap | (1)* no, a named ceiling; (2) DM-1 errata | (1) | partly | — |
| TL-1 D-7 | TL:538 | an overflowed held text gets no ladder: "a disclosed Phase-1 ceiling" + TL-1b | a queued texter gets the ladder | the hand | TL-1b — **NO OWNER** (0 in TS) | H | cheap | (1)* ceiling + TL-1b; (2) in TL-1 after OV-1 | (1) | yes: a texter queued in a flood | — |
| TL-1 D-8 | TL:539 | base on TH-1 | the same | — | TL-1 | H | cheap | (1)*; (2) split | (1) | no | — |
| TL-1 D-9 | TL:540; D4824:206-208 | revive is not "the machine resumes"; the discovery page stays live | the same | — | TL-1 | F? — a reading of ruling 129 (door A8) | cheap | (1)*; (2) treat as a resume | (1) | no | — |
| TL-1 D-10 | TL:541 | actor `sms_carrier_receipt` | the same | — | TL-1 | H | cheap | (1)*; (2) | (1) | no | — |
| TL-1 D-11 | TL:542 | the later integration restates 0127's bodies whole | the same | — | TL-1 | H | cheap | (1)*; (2) one migration | (1) | no | — |
| TL-1 D-12 | TL:543 | commission an R-0 extension on Twilio TwiML callbacks (needs network) | the provider behaviour established | — | not established dispatched | H | cheap | commission* | default | no | — |
| TL-1 D-13 | TL:544 | S-1's edge list must admit 1c | — | — | S-1 — NO OWNER | H | cheap | note | note | — | — |
| TL-1 F-1 | TL:548-559; D4824:178-185 | carriage-neutral; "no ladder starts in any running process until TL-1c" | a receipt read for every 911 reply | — | TL-1c (unplanned) | F2 — real provider, money, credentials in the app | costly | (1)* TwiML + callback if D-12 confirms; (2)† REST inside the answer (two texts possible; replay mints a paid reply until FD-2); (3) two texts | unanswered | — | QR:116 Batch H |
| TL-1 F-2 | TL:561-567 | built default (a): failed or no receipt → human rung only | the texter least likely to have seen "call 911" still gets the automatic ladder | the build default (182's letter) | TL-1 | F1 — widens contract 4650 §1 | costly | (a) human only [second]; (b)*† ladder after `TEXTER_RECEIPT_WAIT_SECONDS=120` | (a) meanwhile | yes | QR:116 Batch H |
| TL-1 F-3 | TL:574-578 | "Shown a better door" would render for a texted seal | a word true for a text | the build default (1) | TL-1 | F3 | cheap | (1) his sentence; (2)*† keyed by surface | (1) meanwhile | partly | Batch H |
| TL-1 F-4 | TL:580; D4824:212-215 | R-1…R-4 drafts; R-2 "overclaims a fake's acceptance"; R-1 false under TwiML | true operator words | — | TL-1 | F3 | cheap | seat or strike | unanswered | — | Batch H; TS §B.5 |
| TL-1 F-6 | TL:582-585; D4824:216 | no row | a RED row for the texter ladder | — | ledger unit | F3 (175) | cheap | (1)*† new RED row; (2) fold into G-A4-a | unanswered | — | Batch H |
| TL-1 F-7 | TL:587-593; D4824:209-211 | cells drafted; "must not go to him until B1 is cured" | canon tells the truth | — | TL-1 errata | F1 | cheap | ratify*; his words | waits on B1 | — | Batch H |
| TL-1 F-8 | D4824:153-175; QR:116; TS §C.13 | "the plan's own design refuses every revived texter — measured (`store_refused`)"; the build is blocked | a revived texter's ladder runs with a provable first deadline | — | TL-1 (investigator 4810's errata owed) | F1 — contract 4650 lines 55, 193, 195 | costly to reverse | (1)* teach a null first due (contract amendment); (2)† anchor at discovery (a DROP CONSTRAINT weakening; deadline already missed); (3) anchor at receipt (forbidden, :193) | unanswered | — | QR:116 Batch H |
| FD-1 D1 | FD:351; B4803:7 | the static line inside `#root` (unbuilt) | a no-script visitor sees a tappable 911 | — | FD-1 (witness maker after the E-19 cure; TS §C.12) | H | cheap | (1)*† inside root; (2) `<noscript>` (slow or failed scripts blank) | (1) | no | — |
| FD-1 D2 | FD:352 | `tel:` in `SafetyLine` too | the same | — | FD-1 | H | cheap | (1)*†; (2) static copy only | (1) | no | — |
| FD-1 D3 | FD:353 | lane-heads statement | the same | — | FD-1 | H | cheap | (1)*; (2) | (1) | no | — |
| FD-1 D4 | FD:354 | module constant 600 s, PROVISIONAL | per-campus value | the hand | FD-1 | H | cheap | (1)* constant; (2) per-campus (migration) | (1) | partly | — |
| FD-1 D5 | FD:355; FDe:438 | edit the incumbent interval with a register entry | the same | — | FD-1 | H | cheap | (1)*; (2) | (1) | no | — |
| FD-1 D6 | FD:356 | three named modules | the same | — | FD-1 | H | cheap | named | named | no | — |
| FD-1 D7 | FD:357; B4803:7 | changed: the witness maker starts on `main`; the landing rebases | the same | — | FD-1 | H | cheap | (1)* after EM-2/MB-1; (2) first | the hand's variant | no | — |
| FD-1 D8 | FD:358 | receipt in `intake_meta` | the same | — | FD-2 | H | cheap | (1)*; (2) sealed provenance | (1) | no | — |
| FD-1 D9 | FD:359 | disposition only | the same (privacy restraint) | — | FD-2 | H | cheap | (1)*†; (2) store reply text | (1) | no | — |
| FD-1 D10 | FD:360 | no id-shape regex | the same: a genuine text is never refused | — | FD-2 | H | cheap | (1)*†; (2) U5's regex | (1) | no | — |
| FD-1 D11 | FD:361; B4803:7 | handed to OV-2's errata (ruling 173), not written; OV-2 0 in TS | one capability | — | OV-2 — not on the TS roadmap | H | cheap | (1)* replace `render_token`; (2) keep both | deferred | — | — |
| FD-1 D12 | FDe:439 | W4 bound = window (2 s) | the same | — | FD-1 | H | cheap | (1)*; (2) 4 s | (1) presumed | no | — |
| FD-1 D13 | FDe:440 | design door takes E-18's questions | the same | — | FD-1 | H | cheap | — | — | no | — |
| FD-1 F1 | FD:364-375; FDe:346-363; R:450-452 | ruling 196 took (A), the split | all four arcs now | the founder's ruling as framed: (A) first, the ambitious (B) second | FD-1 lane M; FD-2 "before U5" (TS §D); FD-3 after MB-1/OV-1 (no plan) | answered | — | (A)* split; (B)† D-09's migration on `main`; (C) wait | (A) | partly: idempotency and the queued reference later | ruling 196 |
| FD-1 F2 | FD:377-382; FDe:365-387; QR:112 | built default (2): an emergency report "claimed in window 9, against window 5 today"; about 30 minutes after a 30-minute flood | neither an emergency nor an ordinary report starves | the build default | FD-1; asked only after 4790's E-19 cure and 4803's re-check | F5 — two protections in conflict | costly to reverse once landed | (1)† stored per-channel turn (lane S); (2) FIFO past the bound; (3) per-process toggle (lane M, no migration) | unanswered | yes meanwhile | QR B-2 re-shaped (not asked) |
| FD-1 F3 | FD:384-389; FDe:389-393 | not in PS (`grep -c CLAIM_AGE_BOUND PS` → 0) | ratified values | — | FD-1/FD-2 | F5 (600 s: which lane waits) / H (86,400 s) | cheap | ratify | unanswered | — | QR B-3 |
| FD-1 F4 | FD:391 | not enacted | canon tells the claim order | — | FD-1 | F1 | cheap | ratify | unanswered | — | QR B-4 |
| FD-1 F5 | FD:393-398 | queued banner: "It does not have a reference number until then" | a quotable reference, true words | — | FD-3 | F3 | cheap | seat or strike | unanswered | — | QR B-5 |
| FD-1 F6 | FD:400-402 | the emergency lane alarm = 10 min (Registry 14) | a tighter emergency-lane floor (Q-6: 60 s / 5 min / 15 min) | — | OV-4 (no plan; 0 in TS) | F1 — a ratified Registry value | cheap | Q-6's floors†; keep 10 min | unanswered | partly | QR B-6 |
| OV D1 | OV:406-408; brief 4761:6 | grant alone; the owner can still delete finished rows | the store refuses even the owner ("the one store-level cure for §1.3's owner-role old-worker harm") | the hand's recommendation | OV-1 (W1 cure, TS §C.7) | H | cheap | (1)* grant; (2)† refusal (90 `setUp` rewrites) | (1) | partly (finished rows hold no words) | — |
| OV D2 | OV:409-412 | `report_id` with composite FK | the same | — | OV-1 | H | cheap | (1)*; (2) no FK | (1) | no | — |
| OV D3 | OV:413-415 | three partial indexes | the same | — | OV-1 | H | cheap | (1)*; (2) | (1) | no | — |
| OV D4 | OV:416-418 | incumbent modules | the same | — | OV-1 | H | cheap | (1)*; (2) | (1) | no | — |
| OV D5 | OV:419-421 | real 61-s waits | the same | — | OV-1 | H | cheap | (1)*†; (2) rewrite receipt times | (1) | no | — |
| OV D6 | OV:422-424 | `InsufficientPrivilege` only; schema skew is still filed as poison | a valid report never quarantined for a configuration fault | the hand | OV-1 | H | cheap | (1)*; (2)† class 42 | (1) | partly | — |
| OV D7 | OV:425-427 | REVOKE-and-restore construction | the same | — | OV-1 | H | cheap | (1)*; (2) none | (1) | no | — |
| OV D8 | OV:428 | `rowcount == 1` | the same | — | OV-1 | H | cheap | yes* | yes | no | — |
| OV D9 | OV:429-431 | `/api/intake/queued/…` | the same | — | OV-2 | H | cheap | (1)*; (2) | (1) | no | — |
| OV D10 | OV:432-434 | dedicated `render_token` | the same | — | OV-2 | H | cheap | (1)*; (2) `overflow_id` | (1) | no | — |
| OV D11 | OV:435-437 | seal function in `intake.py` | the same | — | OV-2 | H | cheap | (1)*; (2) | (1) | no | — |
| OV D12 | OV:438-440 | no design door for OV-2 | the same (nothing visible) | — | OV-2 | H | cheap | (1)*; (2) | (1) | no | — |
| OV F1 | OV:446-453; R:372-374 | ruling 172 took (b), "the option offered second" | a named role removes old finished rows | — (he took the larger) | OV-3: no plan; 1 in TS; provisional age unset (PS-9 "not yet") | answered; the age is his to ratify (72) | cheap | (a)* keep forever; (b)† maintenance role; (c) owner purge | (b) | no | ruling 172 |
| OV F2 | OV:454-457 | incumbent "the deflection has not been rendered to the person yet" overclaims | a true Holds sentence | — | OV-2 | F3 | cheap | seat the draft*; keep | unanswered | — | QR:49 "OV F2/F3" |
| OV F3 | OV:458-460 | "destroyed" on Quarantine | a true word | — | OV-1 | F3 | cheap | keep*; "set aside" | unanswered | — | QR:49 |
| OV F4 | OV:461-462; R:376-378 | ruling 173: the seal carries the render moment; the OV-2 errata is unwritten | — | — | OV-2 — **0 in TS** | answered | — | (1)* disclose; (2)† extend the payload | (2) | no | ruling 173 |
| OV F5 | OV:463; D4761:166-168 | a Gate A runbook line; the door adds "no old API process serving" | the swap cannot lose reports | — | none | F2 — Gate A deployment is his act | cheap | the line | unanswered | — | **NOT RESERVED** |
| OV A5 / QR-1 | D4761:179; R:380-382 | ruling 174: scrub on re-admission | words live only in the report | — | QR-1: no plan; **0 in TS** | answered | — | (1)† scrub; … | (1) | no | ruling 174 |
| OV A1 (4761) / A1 (4806) | D4761:163-165; D4806 A1; TS §C.7 | a `spine_app` finish naming an unrelated report "commits — words gone, no dead letter"; the hand's call: "name the residual" | the store ties every finish to its report or dead letter | the hand ("A1's third road") | OV-1 cure | H | cheap | xmin tie; UNIQUE; name residual | name residual | yes: a disclosed ceiling, not a cure | — |
| DM-1 D-1 | DM:453 | `(tenant, channel)` grain | the same | — | DM-1a (after TH-1) | H | cheap | (1)*; (2) cross-tenant | (1) | partly | — |
| DM-1 D-2 | DM:454 | N silent lapses | the same | — | DM-1a | H | cheap | (1)*; (2) ratio | (1) | no | — |
| DM-1 D-3 | DM:455 | card-free `degrade.*` after TH-1 | the same | — | DM-1a | H | cheap | (1)*; (2) | (1) | no | — |
| DM-1 D-4 | DM:456 | inside `_sweep` | the same | — | DM-1a | H | cheap | (1)*; (2) new organ | (1) | no | — |
| DM-1 D-5 | DM:457 | task→incident link built | the same | — | DM-1a | H | cheap | (1)*†; (2) | (1) | no | — |
| DM-1 D-6 | DM:458; DMe:478 | withdrawn to F-6; the build uses after-hours only | — | — | see F-6 | — | — | — | withdrawn | — | — |
| DM-1 D-7 | DM:459 | new `test_receipts_dark` | the same | — | DM-1a | H | cheap | (1)*; (2) | (1) | no | — |
| DM-1 D-8 | DM:460; DMe:479, :376 | **seated rows**, not a real wait (the plan's second) | public journey evidence | the errata (E-15) | DM-1a | H | cheap | (1)* lowered window + bounded real wait; (2) seat rows ("not public journey evidence", `test_walked_reach.py:8-10`) | (2) | partly | — |
| DM-1 D-9 | DM:461 | apply-harness probes | the same | — | DM-1a | H | cheap | (1)*; (2) | (1) | no | — |
| DM-1 D-10 | DM:462 | expectation move by the ordinary door | the same | — | DM-1a | H | cheap | (1)*; (2) | (1) | no | — |
| DM-1 D-11 | DM:463-466; DMe:480 | withdrawn to F-7 | — | — | see F-7 | — | — | — | withdrawn | — | — |
| DM-1 D-12 | DM:467 | DM-2 (the model-brownout damper) "plan it as its own unit" — no plan; not in PROG (grep 0) | a model brownout's per-card storm damped | the hand | **NO OWNER** | H | cheap to schedule | (1)* DM-2; (2) widen now | (1), unscheduled | yes | — |
| DM-1 D-13 | DM:468; DMe:481-484 | DM-1a now; DM-1b after F-3/F-4 | the same | — | DM-1a/b | H | cheap | — | the replacement | no | — |
| DM-1 D-14 | DMe:485-487 | admit `max_hold_minutes = 0` | the same | — | DM-1b | H | cheap | (1)* 0 = off; (2) ≥1 + 61 s wait | (1), presumed | no | — |
| DM-1 F-3a | DMe:493-528; QR:72 (C-1a) | built meanwhile D: every person tasked, every high-need person paged one by one | the on-call not buried, and no high-need person unannounced | — | DM-1b | F5 — ruling 4 against canon B-13 | costly | B*; B+† (needs EM-3, unplanned); C [second]; A | unanswered | — | QR C-1a |
| DM-1 F-3b | DMe:518-523; QR:73 (C-1b) | — | harmed people never held | — | DM-1b | F5 | cheap | (i)*† never held; (ii) held | unanswered | — | QR C-1b |
| DM-1 F-4 | DMe:530-535; QR:74 | — | a bounded hold with a human release | — | DM-1b | F5 | cheap | (1)* 30 min; (2)† + release act; (3) unbounded | unanswered | — | QR C-2 |
| DM-1 F-5 = TL-1 C-3 | DMe:537-540; TL:569-572; QR:75 | — | a texter's ladder advances when the machine knows no receipt will come | — | TL-1 + DM-1a | F1 — eligibility on a non-receipt basis amends contract 4650 | costly | (1)*† read DM-1's incident; (2) own clock | unanswered | — | QR C-3 |
| DM-1 F-6 | DMe:542-545; QR:76 | build default after-hours only | the outage page wakes the on-call at any hour | the build default (inherited rule) | DM-1a | F5 | cheap | (1)*† any hour; (2) after hours | (2) meanwhile | partly | QR C-4 (only if C-1a = C or A) |
| DM-1 F-7 | DMe:547-554; QR:77 | no ledger row names B-13 | the gap visible to the Phase 1 predicate | the hand's first (1), SCOPE-PHASE-2 | ledger unit | F3 (175) | cheap | (1)* SCOPE-PHASE-2 R- row; (2)† RED G- row; (3) none | unanswered | (1) is the smaller: the claim can pass without the hold | QR C-5 |
| DM-1 hand-1 | DMd:7 | a missing damper row = "nobody held" | the same | — | DM-1b | H | cheap | refuse; nobody held* | nobody held | no | listed in QR:68 "so he can overrule" |
| DM-1 hand-2 | DMd:8 | no `hold_expired`; the incident stays open until receipts return | the same | — | DM-1b | H | cheap | — | taken | no | QR:68 |
| DM-1 C-6 | DMe:578-580; QR:66 | **not entered**: "storm damper" is in neither `main`'s nor C's `ACTIVATION_SHEET.md` (grep) | he is told before any real SMS account | — | the hand ("the orchestrator enters these") | F3 / F2 | cheap | enter | not entered | yes | QR C-6 |
| PII-1 D-1 | PII:264-266 | V1 `\+\d{8,15}(?!\d)` on `main` (`pii.py:103`) | the same | — | landed #319 | H | cheap | V1*; V1n | V1 | no | — |
| PII-1 D-2 | PII:267 | anchored admission rule, landed | the same | — | landed | H | cheap | (1)*†; (2) | (1) | no | — |
| PII-1 D-3 | PII:268-270 | `%2B` NOT CHECKED (`pii.py:34-35`) | encoded numbers seen too (0 new hits measured) | the hand | landed | H | cheap | (1)* leave; (2)† `(?:\+|%2[Bb])` | (1) | partly | — |
| PII-1 D-4 | PII:271 | three digest pins; bypass door 4783 "NO" | the same | — | landed | H | cheap | pins*; F-1 | pins | no | — |
| PII-1 D-5 | PII:272-274 | W1 in a new module | the same | — | landed | H | cheap | (1)*; (2) | (1) | no | — |
| PII-1 D-6 | PII:275 | the 0111 CHECK is left | the same | — | landed | H | cheap | — | — | no | — |
| PII-1 D-7 | PII:276; PRS:1943 (7) | E\* admission "at its landing by a dated append, door-checked"; whether made is not established | the same | — | records unit L12 | H | cheap | — | — | — | — |
| PII-1 F-1 | PII:280-292 | not triggered: bypass door 4783 "NO" | — | — | — | — | — | (a)* pins; (b); (c) | not triggered | no | n/a |
| PII-1 F-2 | PII:294-296 | an 11-digit run starting 1 and the `00` prefix NOT CHECKED (`pii.py:36-38`) | the guard sees them | the plan's default | none | F? — Q-39's recorded band | cheap | (1)* keep band; (2)† X11 | (1) | partly | **NOT RESERVED** |
| MB-1 D-1 | MB:157-160, :572; PRS:1883 | HMAC keyed by `session._secret()` (`receipt_door.py:153-154` on the branch); "rotating that secret voids every receipt a person holds" | a receipt that survives key rotation, before any real campus | the hand ("taken with an obligation") | the obligation text only (no unit) | H (real-campus activation is F2) | cheap now | (1)* HMAC with obligation; (2)† stored token | (1) | yes at activation | — |
| MB-1 D-2 | MB:573 | 43 characters | the same | — | MB-1 (two refusals; TS §C.5 cure) | H | cheap | (1)*; (2) | (1) | no | — |
| MB-1 D-3 | MB:574 | server-rendered on `ride_back._html` (no `tokens.css`) | member tokens and design | the hand | MB-D (unplanned) | H | cheap | (1)*; (2) inline tokens | (1) | partly | — |
| MB-1 D-4 | MB:575 | per-sentence DRAFT + page mark | the same | — | MB-1 | H | cheap | (1)* | (1) | no | — |
| MB-1 D-5 | MB:576 | enclosure at read and mint (fictional only) | the same (restraint) | — | MB-1 | H | cheap | (1)*† | (1) | no | — |
| MB-1 D-6 | MB:577 | `verified_resolved` before `resolved` shows "done" | the same (conservative) | — | MB-1 | H | cheap | (1)*; (2) | (1) | no | — |
| MB-1 D-7 | MB:578; TS §C.5 (U2) | role fill; the role-type filter is unwitnessed (later unit) | the same | — | a later witness unit (unplanned) | H | cheap | (1)*; (2) never fill | (1) | partly | — |
| MB-1 D-8 | MB:579, :366 | MB-1s: "A texter. Nothing new until MB-1s." | a texter gets a status link | the plan's default | MB-1s — **NO OWNER** (0 in TS; no plan) | H | cheap to schedule | after EM-2* | default | yes | — |
| MB-1 D-9 | MB:580 | deflection foot link | the same | — | MB-1 | H | cheap | (1)* | (1) | no | — |
| MB-1 D-10 | MB:581-587; TS §C.5 | register entries (6) | the same | — | MB-1 landing | H | cheap | — | taken | no | — |
| MB-1 D-11 (v1) | B4740:8-9; PRS:1883 | "reversed by events": the pair first | the same | — | MB-1 | H | cheap | — | reversed | no | — |
| MB-1 D-12 | MB:588 | NP-1's database-failure page is "its own later unit" | a true failure page | the hand | **NO OWNER** | H | cheap | (1)* later; (2) now | (1) | partly | — |
| MB-1 D-13 | MB:589 | `test_member_door` | the same | — | MB-1 | H | cheap | (1)* | (1) | no | — |
| MB-1 D-14 | MB:590-591 | J-1.interrupted AMBER "says which half moved" | the same | — | MB-1 | H | cheap | (1)* | (1) | no | — |
| MB-1 D-15 | MB:592 | matrix row N in NP-1's landing | the same | — | NP-1 (no build found) | H | cheap | (1)* | (1) | no | — |
| MB-1 D-16 | MB:593-598 | narrower predicate adopted | the same | — | NP-1 | H | cheap | (1)*; (2) plain flag | (1), PR-188 (7) | no | — |
| MB-1 F-1 | MB:603-606, :330-353 | drafts on the fictional campus only | seated words | — | MB-1 | F3 | cheap | seat* / strike | unanswered | — | QR:49; TS §B.5 |
| MB-1 F-2 | MB:608-610, :692-695 | not-campus: his first sentence + D8; "no appeal link"; MB-4 unplanned (0 in TS) | an appeal that exists | the plan's default | MB-4 (PROG "Plan first") | F3 | cheap | (1)* + D8; (2) first sentence only | (1) | yes: his seated appeal promise unkept | **NOT RESERVED** |
| MB-1 F-3 | MB:612, :700-703 | a corrected notice's old link: words kept off | — | — | NP-1 | F3/F5 | cheap | keep off*; show with note after harmed are reached | default | — | **NOT RESERVED** |
| MB-1 F-4 | MB:614-617 | the page prints the approver's name | — | — | NP-1 | F5 — staff privacy versus accountability (ruling 100) | cheap | name the staff*; name the role | default | — | **NOT RESERVED** |
| MB-1 F-5 | MBv1:664-667 | not enacted | — | — | none | F1 | cheap | adopt*; leave out | unanswered | — | **NOT RESERVED** |
| MB-1 F-6 | MBv1:669; MB:621, :711-714 | no expiry; voided by secret rotation | — | — | none | F? — any lifetime is a provisional number (72) | cheap | no expiry*; expiry | default | — | **NOT RESERVED** (TS §C.5 names it a ceiling) |
| MB-1 refusal words | MB:320-328; PRS:1908 (7) | "the hand's own under ruling 100" on any campus | — | the hand (narrowed ruling 144's reading) | MB-1 | F3 | cheap | keep*; amend | presumed | — | PR-187 (7) "his to strike"; TS §B.5 A15 |
| MB-1 merged | MB:344-345; PRS:1926 (5); `receipt_door.py:131` | merged → D10 "cannot say where it is now"; D10m to him | the truth that it was joined | the hand | MB-1 | F3 | cheap | D10m; D10* | D10 | partly | not established that it is in QR |
| SC D1 | SC:541-543; SCe:389 | acts on the Storm row (unbuilt; no maker found) | the same | — | PROG SC-1/SC-2; **0 in TS**; PR-189 (6)'s dispatch not established | H | cheap | (1)*; (2) card section | (1) | no | — |
| SC D2 | SC:544-546 | mark per region | the same | — | same | H | cheap | (1)*; (2) | (1) | no | — |
| SC D3 | SC:547-549 | `resolve` added | never offer a path the store refuses | — | same | H | cheap | (1)*†; (2) | (1) | no | — |
| SC D4 | SC:550-552 | TypeScript tuple | the same | — | same | H | cheap | (1)*; (2) Python pin | (1) | partly | — |
| SC D5 | SC:553-555 | journey 1 ⑤ | the same | — | same | H | cheap | (1)*; (2) | (1) | no | — |
| SC D6 | SC:556-558; SCe:390 | native `<select>`, moved to F1 | — | — | F1 | F3 (his lock) | cheap | (1)*; (2) typed | (1) meanwhile | — | QR:49 "screens' twelve" |
| SC D7 | SC:559-561; SCe:390 | `datetime-local`, moved to F1 | — | — | F1 | F3 | cheap | (1)*; (2) | (1) meanwhile | — | QR:49 |
| SC D8 | SC:562-564 | local copies | the same | — | same | H | cheap | (1)*; (2) | (1) | no | — |
| SC D9 | SC:565-567; SCe:391 | census 29/15/14 | the same | — | same | H | cheap | (1)*; (2) "ten" | (1) | no | — |
| SC D10 | SC:568-570 | three landings | the same | — | same | H | cheap | (1)*; (2) | (1) | no | — |
| SC D11 | SC:571-573 | 44px scoped | the same (accessibility) | — | same | H | cheap | (1)*†; (2) | (1) | no | — |
| SC D12 | SCe:392-395; PRS:1917 (7) | the PR-35 precedent exactly | — | the hand | same | H | cheap | (1) per-surface dockets; (2) precedent | (2) | partly | — |
| SC F1 | SCe:401-406 | nothing built | his lock | — | same | F3 | cheap | lock / strike | unanswered | — | QR:49 "the screens' twelve" |
| SC F2 | SCe:407-414; `correction.py:9-13` | "THE WIRING … is NOT built" for routine re-notify | a corrected routine notice reaches its audience | — | **NO OWNER** for the wiring (PROG/TS/QR grep "re-notify" → 0) | F3 (the sentence) / H (the wiring) | cheap | (1)* render only with harmed named; (2) withhold; (3) always | unanswered | yes: wrong routine guidance is never re-told | QR:49 |
| SC F3 | SCe:415-420 | his drawn `.quiet` "Draft correction"; "every click appends one permanent `correction.issued`" | — | — | same | F3 (his drawing); F4 — each press is permanent | costly to reverse | keep*; a hold | unanswered | — | QR:49 |
| SC F4 | SC:586-588 | consequence without a count | — | — | same | F3/F5 (A22) | cheap | (1)*; (2) | unanswered | — | QR:49 |
| SC F5 | SC:589 | a colleague sets the clock, shown | — | — | same | F5 (§11-A39) | cheap | allow*; author only | unanswered | — | QR:49 |
| SC F6 | SCe:422, :489-500 | eleven RESERVED drafts | seated | — | same | F3 | cheap | seat / strike | unanswered | — | QR:49 |
| SC F7 | SC:601 | acts on the locked Storm screen | — | — | same | F3 | cheap | — | unanswered | — | QR:49 |
| SC F8 | SCe:424-431 | D10 v3 (LK-1) not on `main` | — | — | LK-1 | F1/F3 (reserved acceptance behaviour) | cheap | marked*; empty | unanswered | — | QR:49 |
| RB v2 D-1 | RB2:583-595; RBa:23 | no new organ (landed #318) | the same | — | landed | H | cheap | (1)*; (2) | (1) | no | — |
| RB v2 D-2 | RB2:597 | own rail | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-3 | RB2:599 | body-less POSTs | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-4 | RB2:601 | constants with byte-equality | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-5 | RB2:603 | `reporter-of:` actor | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-6 | RB2:605 | `unsure_at` once | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-7 | RB2:607 | refused send on the row only | sealed | the hand | landed | H | cheap | — | taken | partly | — |
| RB v2 D-8 | RB2:609 | promotion rule literal; "overturnable by him" | — | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-9 | RB2:611-613 | own delete trigger | the same | — | landed | H | cheap | (1)*; (2) | (1) | no | — |
| RB v2 D-10 | RB2:615-617; RBa:19-20 | `test_verification` (SECOND) | the same | — | landed | H | cheap | (1); (2)† | (2) | no | — |
| RB v2 D-11 | RB2:619 | bypass door read anchors | the same | — | landed | H | cheap | — | taken | no | — |
| RB v2 D-12 | RB2:621 | landed before IF-2 (PR-180 lanes) | — | — | landed | H | cheap | — | changed | no | — |
| RB v3 D-2 | RB3:481 | Design 1 escalation | the same | — | landed | H | cheap | — | taken | no | — |
| RB v3 D-3 | RB3:482 | GET asks the POST's predicate | the same | — | landed | H | cheap | — | taken | no | — |
| RB v3 D-4 | RB3:483-484 | one migration 0128 | the same | — | landed | H | cheap | (1)*; (2) 0129 split | (1) | no | — |
| RB v3 D-5 | RB3:485; RBe:150-152 | DESIGN.md §11 moved in place; "Please confirm it is not 'sealed in structure'" | — | — | — | F? — DESIGN.md is his law (147) | cheap | — | taken | — | not established |
| RB v3 D-6 | RB3:486; RBe:261 | server page, no `tokens.css` | the member design | the hand | MB-D (unplanned) | H | cheap | (1)*; (2) | (1) | partly | — |
| RB FF-A | RB2:646-654 | ruling 136; pre-wire conditions (the spoofable From) | — | — | activation (handoff §6) | answered; F2 at wire | — | (A)* operator each ask; (B) standing | (A) | no | ruling 136 |
| RB FF-B | RB2:656-666; R:107-111 | ruling 137: web half "not built before that door exists" | web reporters asked at their door | — | VR-3 (PROG; 0 in TS) | answered | — | (1)–(4) | 137 | partly | ruling 137 |
| RB FF-C | RB2:627-644; RB3:490-519 | 134/135; cells ratified (150) | — | — | landed | answered | — | (a)–(e) | (b) | no | 134, 135, 150 |
| RB FF-D | RB2:668-673; RBe:252-257 | three drafts, unwired | seated | — | none | F3 | cheap | seat | unanswered | — | QR:49 |
| RB FF-F | RB2:677 | walled `access.entrance` question | — | — | his lane | F? | — | — | not established | — | **NOT RESERVED** (walled) |
| RB numbers | RB3:255-265; PS-4 | 900/300/2 brought, not ratified | ratified | — | PS-4 | his ratification (72) | cheap | — | brought | — | PS-4 "ratified? no" |
| RB A10 | RBe:260 | a re-ask waits on a human while a second-No escalation is open | — | — | — | F? — a reading of 134 | cheap | — | presumed | — | digest per RBe; not in QR |
| RB A13 | RBe:261 | the page uses no `tokens.css` | — | — | MB-D | F3 | cheap | — | — | — | not in QR |
| RB Yes-ceiling | RBe:262 | "the reporter's page offers a Yes its POST refuses, for up to the ask's 72-hour window" | a truthful page | silent | MB-D — unplanned | F3 | cheap | — | open | yes | **NOT RESERVED** |
| SB Q1 | SB:46-102; R:333-336 | ruling 166: all of step 2 (offered second) | — | — | AU-2 (4829) | answered | — | A†; B* wedge; C | A | no | 166 |
| SB Q2 | SB:106-172; R:328-331, :349 | ruling 165; the §18 row is "his keystrokes" — not typed | — | the hand framed discernment first (audit §2.3) | his act | F1 (sealed `3_Engineering.md`) | cheap | A* discernment row; B judgment, charter first; C none | A | partly | QR:49 "the §18 precedent row" |
| SB Q3 | SB:176-209 | ruling 167 (B) | — | — | U3/U5, activation | answered | — | A; B*; C | B | no | 167 |
| SB Q4 | SB:213-264 | ruling 168 (C); PS-14 | — | — | TH-1/AN-1 | answered | — | A; B; C* | C | partly | 168, 191 |
| SB Q5 | SB:268-304 | the public verifier mirror is stale (one commit, 328 lines; JP-2's reading: accepts an imprint "by presence, not equality") | the stranger's verifier is byte-identical | silent | none | F2 — publishing to a public repository | cheap | A* standing sync; B; C; D | unanswered | yes | QR:49 remainder |
| SB Q6a | SB:308-334; R:285 | ruling 160's option text; ruling 173 | — | — | OV-2 — **0 in TS** | answered | — | A*; B; C | A | no | 160, 173 |
| SB Q6b | SB:338-380 | ruling 160 (B) | — | — | OV-1 | answered | — | A; B*; C; D | B | no | 160 |
| SB Q6c | SB:384-424 | ruling 162 (B) | — | — | held fix (waits on 194) | answered | — | A; B*; C | B | no | 162 |
| SB Q6d | SB:428-468 | ruling 158 (A) | — | — | TH-1 | answered | — | A*; B; C | A | no | 158 |
| SB Q6e | SB:472-498 | ruling 164 (B, afresh) | — | — | RA-1 (4829) | answered | — | A*; B; C | B | no | 164 |
| SB Q6f | SB:502-526 | ruling 163 (A) | — | — | LK-2 | answered | — | A*; B; C | A | no | 163 |
| SB Q7a | SB:530-555 | ruling 159 (A) | — | — | EV-1 | answered | — | A*; B; C | A | no | 159 |
| SB Q7b | SB:559-579 | canon's nullable-`card_id` sentence stays qualified | one true sentence | — | none | F1 | cheap | A*; B | unanswered | — | QR:49 remainder |
| SB Q7c | SB:583-602 | the fake stays frozen (FF-5) | — | — | EM-5 | F? — contract 4650's model | cheap | A*; B | unanswered | — | QR:49 remainder |
| SB Q8 | SB:606-648 | ruling 156; not asked | — | — | floor units | answered | — | — | 156 | no | 156 |
| SB Q9 | SB:652-679 | ruling 157 (B) | — | — | the program | answered | — | A; B*; C | B | no | 157 |
| SB Q10a | SB:683-708; R:410 | ruling 182 took Phase 1 (the brief's first was "not in Phase 1") | — | — | TL-1 (blocked) | answered | — | A*; B; C | in Phase 1 | no | 182 |
| SB Q10b | SB:712-730 | = EM-1 F-2 | see EM-1 F-2 | — | none | F5 | — | (i); (ii)*; (iii) | unanswered | yes | QR:49 remainder |
| SB Q11 | SB:734-760 | four timed-floor readings unruled | no floor lowered by accident | — | FM-1/PF-4 | F1 — floors of record (law 7) | cheap | A* stricter as presumed; B; C | unanswered | — | QR:49 remainder |
| SB Q12 | SB:764-784 | the register's home unruled | — | — | DR-1 | F1 — sealed `3_Engineering.md` | cheap | A*; B | unanswered | — | QR:49 remainder |

## The ones that matter most

These are 15 rows, each a person worse off today on the fictional campus, or at a real campus's activation.

1. **GS-1 F-1** — A student who texts or types "i want to die" or "he assaulted me in the stairwell" is routed as routine today. `main` is `v1.6`, and GS-1's build waits behind EM-2, which waits on the founder's permission rule (ruling 194).
2. **EM-2 D-3** — A texter who sends 🆘, "S.O.S." or "9-1-1" gets only the reply: no hold and no page. A bare "SOS" is held only once EM-2 lands.
3. **TL-1 F-8** — A texter in danger never gets the automatic ladder a web reporter gets. Ruling 182 granted it, but the plan's design refuses every revived texter (measured), and the build is blocked on his contract choice.
4. **SD web analogue** — A web reporter in danger whose browser never confirms the deflection rendered (a closed tab, a crash) is never discovered or paged by the handoff organ (`handoff.py:836-840`), and no unit owns that.
5. **EM-1 (unlanded)** — A texted emergency card on `main` still has no lawful end.
6. **EM-1 F-2** — The ruling's own "call-back" has no lawful channel. Meanwhile any signed-in operator can read the texter's number in the Ledger and the export.
7. **FD-1 F2** — Under a tripwire flood a normal report is never claimed (0 of 12), and FD-1 is unbuilt. Under the build default it would land with, an emergency report waits at least 10 minutes behind overdue rows (window 9 against 5).
8. **FD-1 D1** — A visitor whose scripts are off or failed sees a blank page with no tappable 911. The fix is planned but has no witness maker yet.
9. **OV-1** — At the Gate A role swap, a flood leaves queued reports unclaimable and refuses every new report on that channel. OV-1 is built, but refused on a flaky witness.
10. **EM-1 belt** — A texter's or reporter's name or postal address typed into an attempt reason is sealed permanently into the append-only chain and export. The guard does not check names or addresses (`pii.py:31-32`); only words ask the operator not to.
11. **SD S1** — When an on-call contact is first configured, every accumulated texted emergency pages at once (25 in 0.18 s). The new ones sink below the old in a list of fifty, because EM-3 (ruling 128) is unplanned and absent from the restore point.
12. **MB-1 / MB-2 / MB-1s** — A web reporter has no status link on `main`, and MB-1 carries two refusals. A texter has none planned (MB-1s has no owner). A reporter who loses the link has no code door (MB-2 is unplanned).
13. **MB-1 F-2** — The not-campus and closed pages' seated words promise an appeal that does not exist. That fork is not in the reserved file.
14. **SC F2** — A member who received routine guidance later corrected is never re-told. The routine re-notify wiring "is NOT built" and has no owner.
15. **DM-1 C-6 / F-3** — At SMS activation, a receipts outage tasks every person and pages every high-need person one by one. The activation-sheet warning the errata drafted was never entered.

## What nobody has named

- **The restore point's roadmap silently drops ruled units** (counts from the table in the Basis):
  - at 0 occurrences in TS: OV-2 (rulings 160 and 173), QR-1 (174), EM-3 (128 and 129), HR-1 (183), FZ-1 (184), TL-1b, MB-2, MB-1s, VR-3, TW-3, SC-1/SC-2/"screens";
  - at 1: OV-3 (172), and only as an FK note.
  - The first stop's §5 step 7 (handoff :64) still listed OV-2, OV-3, QR-1 and EM-3. A fresh agent following TS §D lands none of them.
- **PR-189 (6) records a screens witness maker "dispatched"** that no brief, maker report, branch or agent-id shows (Basis, item 4). The screens unit now sits in no roadmap step.
- **No unit owns the store guards** that two doors measured: S-1, the overlay guard, and S-2, the cross-campus staging key. They are "named … to be scheduled" (PR-187 (10)) and are absent from PROG, TS, the ledger and QR.
- **The founder has never been put these plan forks.** The reserved file's Batch D, `QR:49`, does not name them (they are marked "**NOT RESERVED**" in the table):
  - MB-1 F-2…F-6;
  - EM-1's canon cell;
  - EM-2 F-1 (other languages) and F-4 (canon cell);
  - PII-1 F-2;
  - OV F5 (the Gate A runbook line);
  - the ride-back's "Yes cannot be taken" question.
  - PR-184 had promised MB-1 F-2…F-6 to "the next question batch".
- **GS-1's strike list (QR A-1) names 119 stems.** The witness prototype seats 144 entries, adding door 4800's 24-phrase widening. Those 24 additions under ruling 181 are not on his strike list as entered.
- **Two named follow-on units have no plan, no PROG row and no TS mention:** DM-1's D-12, the model-brownout damper DM-2; and MB-1's D-12, NP-1's database-failure page.
- **The person-data guard's ceiling (names, postal addresses) is not stated as EM-1's ceiling.** EM-1's errata states only the phone blindness that PII-1 cured. W-3's "Not their number or name" is a request, not a guard. An append-only seal makes a slip irreversible.

## Each plan's drafted words (verbatim, for seating)

Each is DRAFT and not seated.

- **EM-1 operator drafts (EM1v2:242-249):**
  - W-1: "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If your campus tries to reach them by its own means, record here what was tried and what happened; the handoff can be confirmed after that."
  - W-2: "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt."
  - W-3: "What was tried, by what means, and what happened — in your words. Not their number or name."
  - W-4: "Hold to record your attempt"
  - W-5: "recorded"
  - W-6: "Your attempt is sealed in your name."
  - W-7: "your record of what was tried — never a claim that anyone was reached; the emergency hold stays until a named human confirms the handoff"
  - W-8: "record a contact attempt"
- **EM-1 operator refusal copy** (classed by the ordinary door), EM1v2:250-254 and EM1e:49:
  - W-9: "this card holds a report that did not arrive by text; its contact attempt is the member surface's rendered deflection, not a recorded one"
  - W-10: "the overlay is {state!r}; a contact attempt can be recorded only while the emergency hold is live (engaged or contact_attempted)"
  - W-11: "a contact attempt carries its reason — what was tried to reach the person is the whole of what this records"
  - W-12 and W-13: quoted in full at EM1v2:253-254.
  - W-15: "the attempt's reason was refused: it holds non-fictional person-data ({kinds}); this is a fictional-only system (@example.edu / 555-01xx only), and a person's contact details must never be sealed into the record"
- **EM-1, the rest:**
  - the E-word "Contact attempted" (EM1v2:257);
  - W-14, the export-format sentence (EM1v2:255);
  - the canon §5.8 sentence (EM1v2:515): "for a report that arrived by text, which no surface can show a deflection, the first `contact_attempted` is a named human's own recorded attempt (`redirect.contact_attempted{variant: human_recorded, by, reason}`, sealed with that human as actor and carrying no artifact reference, because no governed send occurred), and each repeated attempt is sealed the same way (the founder's ruling 126)".
- **EM-2:**
  - F-2 (EM2:495): "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was received." and "…received and is queued — not yet processed."
  - F-4 (EM2:505), before: "the emergency tripwire (§5.1, model-free) OR U1 fires". After: "the emergency tripwire (§5.1, model-free) OR U1 fires OR, on SMS, the affirmative control's reserved word (§5.1a(ii); ruling 127)".
- **GS-1 F-3 (GS:348):**
  - "If you are thinking about hurting yourself, you can talk to someone now: {crisis_line}. If you are in danger right now, call 911."
  - "If this already happened and you are safe now, you can talk to someone in confidence: {confidential_resource}. If you are in danger right now, call 911."
- **TL-1 Holds rows (TL:373-376):**
  - R-1: "The 911 reply to this text was accepted by the text provider; the carrier has not reported it delivered yet. The automatic handoff to the safety desk starts only when the carrier reports it delivered."
  - R-2: "The carrier reports the 911 reply was delivered at {HH:MM}. The machine recorded that as its contact attempt; the handoff record shows whether the safety desk was reached."
  - R-3: "The carrier reports the 911 reply was NOT delivered. This person may not have the instruction to call 911. Nothing automatic follows; reaching them is a human's to do."
  - R-4: "There is no record that a text provider accepted the 911 reply."
- **TL-1, the rest:**
  - F-1 (3) (TL:557): "If this is an emergency, call 911 or campus safety now. This repeats our reply to your message."
  - F-3 (TL:576): "Texted a better door — the carrier reports it delivered"
  - F-6 row (TL:583): "the texter's automatic ladder (ruling 182): the carrier's delivered report for the 911 reply seals the SMS deflection and the machine's contact attempt, and the governed safety-desk ladder runs as for a web report; the human on call is paged at discovery — witnessed end to end by `test_texter_ladder`"
  - F-7 cells (TL:589-591): quoted at those lines. They are held until B1 is cured.
- **FD-1:**
  - F5 (FD:395-398): "Your report is saved and waiting in line. It has not been opened yet. This page will say when it is."; the link label "Your report's status"; "Your report could not be opened. A person will look at it."; and optional "To report without this page, call Campus Facilities at 555-0100 (demo)."
  - F4 (FD:391): "…and the overflow queue orders tripwire-lexicon and LEP/low-confidence-language candidates first — until a queued report has waited past the claim bound; past it, the longest-waiting report is claimed first (ruling 3 of 2026-09-02)."
- **OV:**
  - F2 (OV:455): "the machine has no record that the emergency guidance was shown to the person. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt."
  - F3 (OV:460): "set aside".
- **DM-1 escalation-block slots (DMe:325-335):**
  - block label: "Receipts silent — the incident"
  - kicker: "receipts silent" (DM-1b adds "· held" when H > 0); never seen: "no receipts yet"
  - who: "SMS delivery receipts"
  - why, stopped, DM-1a: "No delivery receipt has come back on SMS since {HH:MM}, and {N} people's SMS windows ran out in that silence. Their texts were accepted and may have arrived; the machine cannot prove it. Nothing is held: each person is tasked below by their own clock, and someone with a live second channel is tasked when that window also runs out."
  - why, never seen: "No delivery receipt has ever arrived on SMS for this campus, and {N} people's SMS windows have run out without one. Either receipts are not set up or none has come yet; the machine cannot tell which. Nothing is held: each person is tasked below by their own clock."
  - why, stopped, DM-1b: "Ordinary people's last-inch tasks wait until receipts have been back for {S} minutes or {M} minutes have passed since this began, whichever comes first. Anyone below can be reached by hand now."
  - meta: "silent since {HH:MM} · {N} people · {K} with a task"
  - held person's row: kicker "held · receipts silent"; why "their SMS window ran out while no receipts came back — held for a named human, not dropped"
  - linked task's meta fragment: "while SMS receipts were silent (since {HH:MM})" in DM-1a, and "held while receipts were silent, {HH:MM}–{HH:MM}" when released in DM-1b.
- **DM-1, the rest:**
  - the count draft (DM:499): "{n} unreached · {h} held while receipts are silent · a named human is owed"
  - F-7's two row texts (DMe:553-554)
  - the activation-sheet sentences (DMe:579-580) and the §B-13 canon prose (DMe:565), each quoted at those lines.
- **MB-1 status page (MB:322-353):**
  - the hand's words: TITLE "Report status"; REFUSED "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."; UNAVAILABLE "This page cannot be shown right now. Please try again later."
  - D2 "We have your report. It is with the campus. This page will say what happens next."
  - D3 "We have your report. The campus has not yet decided who will handle it. A person will look at it next."
  - D4 "Your report has been given to the people responsible for it."
  - D5 "The work you reported has been recorded as done."
  - D6 "Your report is closed. The fix held."
  - D8 "If you think that is wrong, report it again and say why."
  - D9 "Your report was opened again. We do not know yet what happens next."
  - D9b (MB:606) "…because something about how it was handled needs to be put right"
  - D10m "Your report was joined with another report of the same problem. The campus handles them together."
  - D10 "The campus has your report, but this page cannot say where it is now."
  - D11 "You do not need to report it again."
  - D12 "Anyone with this link can see this page, so keep it to yourself."
  - D15 "Keep this link to see what happens to your report. We cannot give it to you again."
  - D16 "Keep this link to see what happens to your report:"
- **MB-1 F-5 canon cell (MBv1:665):** "*Phase 1 (ruling 144):* the receipt given at report time is a bearer link that opens that one report's status in the reporter's-return words and nothing else, discloses nothing of any other report or person, is keyed by a capability no public identifier derives, and writes nothing when opened; the member's whole record and standing open through the one-time code."
- **Screens, the eleven RESERVED sentences (SCe:490-500):**
  - "Yes lets its notice reach people who opted out of routine notices."
  - "A named person owns these claims; the next beat routes the card."
  - "The card lands on the desk you name."
  - "This card closes as not the campus's."
  - "The work order closes in our own store."
  - "Your attestation marks the card's work verified."
  - "An attestation is the floor, never the default where a person can be asked."
  - "This card opens again for correction."
  - "Authorizes the apology to the people it named. A live STOP is not passed; that person becomes a last-inch task."
  - "Each entry shows only its word, place and time; its body is withheld from this seat."
  - "Its words, the people it names and its notice are withheld from this seat."
- **Ride-back (RBe:255-257):**
  - "Not fixed: the reporter answered No, and the work reopened."
  - "The reporter has said twice that the fix did not hold."
  - "The reporter answered No; the work is reopened until the next fix."
- **No new member or operator words:** PII-1 (PII:298) and the SMS-distress plan (S2 offers no text).

## Provisional numbers each plan sets that are not in PS

Checked with `grep -c` on PS:

| number | value | plan | derivation (as the plan states it) | in PS? |
|---|---|---|---|---|
| `CLAIM_AGE_BOUND_SECONDS` | 600 | FD-1 (FD:133; FDe:392) | Registry row 14's 10-minute alarm seed | 0 |
| `INBOUND_RECEIPT_SECONDS` | 86400 | FD-2 (FD:197; FDe:393) | a margin over Twilio retries (R-0, [Q]) | 0 |
| `receipts_dark_damper.settle_minutes` | 15 | DM-1 (DM:496; DMe:561) | canon B-14's 15-minute seed | 0 (PS-9 names only "storm N = 10 and a 30-minute hold") |
| `min_cohort` / `max_hold_minutes` | 10 / 30 | DM-1 | (1−q)^10 < 1/1000 for q ≥ 0.5; ruling 4's SMS 30 | by PS-9's prose only (`grep -c min_cohort` → 0) |
| `TEXTER_RECEIPT_WAIT_SECONDS` | 120 | TL-1, only under F-2 (b) (TL:565) | Registry row 15's per-contact step | 0 |
| OV-3's removal age | — | ruling 172 | no value derived (handoff §3: "a derivation is owed") | PS-9 "not yet" |

## Could not verify

- I did not establish whether a few plan defaults were finally taken:
  - TL-1's D-12 R-0 extension was dispatched;
  - DM-1's D-14, FD-1's D12 and MB-1's D-16 stand as first options (each presumed from PR-188 (7)'s "takes each first recommendation").
- Whether EM-2's F-3 digest line, PII-1's E\* admission, or the ride-back's A10/A13 readings reached a digest. I read no digest file.
- Whether the tripwire's Spanish stems catch "EMERGENCIA" or "SOCORRO".
- Whether GS-1 F-4's `Cf` drop would also cure EM-2's reserved-word evasion by format characters.
- The screens maker's dispatch (PR-189 (6)).
- "i want to die" → False on `f05c1bc6`. I rest on the audit's drive at `aec4670b` plus `TRIPWIRE_VERSION = "v1.6"` on `main`, not on a run of my own.
- My grep-based "NO OWNER" and "NOT RESERVED" findings are absences shown by search, not proof (THE_HANDOFF §8).
- I read the plan doors 4687, 4689, 4739, 4740, 4751 and 4792 only through the briefs, PR entries and errata that cite them.

## Closure

- **Scratch left:** `<S>/4828/third-stop.txt`, a copy of the TS lines 131-205, used for the "N in TS" count.
- **Refusals:** the harness refused nothing.
- **My own slips:**
  - One ugrep pattern failed on a complexity limit and printed nothing. I re-ran the search in Python.
  - An early `grep 'S-1 —'` matched "SMS-1 —" and "GS-1 —". I read the hits and did not use them as S-1 evidence.
- **Walls:** I opened no walled path.
