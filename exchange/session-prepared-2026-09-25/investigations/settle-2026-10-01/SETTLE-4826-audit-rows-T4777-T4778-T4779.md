*Saved by the orchestrator from investigator 4826's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4826: the status today of every "yes" and "partly" row in audit tables T-4777, T-4778 and T-4779

## Basis

**Who ran this, and when**
- I ran as Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I cannot observe or change the effort level from inside the run.
- Clock (`date`, IST): started Thu Oct 1 15:56:29, ended Thu Oct 1 16:10:34.
- The work was report-only:
  - no tracked byte changed (`git status --porcelain` in C prints 0 lines);
  - no network, no `gh`, no container, no test suite;
  - no walled path was opened or printed.

**What I read whole**
- COMMON.md and my scope brief.
- The three audit tables: AUDIT-4777, AUDIT-4778 and AUDIT-4779.
- `C/exchange/AUDIT-OF-FORKS-2026-10-01.md`, `QUESTIONS-RESERVED-2026-10-01.md` and `PROVISIONAL_SETTINGS.md`.
- `HANDOFF-2026-10-01-usage-limit-stop.md`, all 205 lines, including the THIRD STOP.
- `RULINGS_2026-09-30.md` lines 354–458 (batches 13–20, rulings 169–197), plus the text of rulings 123, 126–128, 137, 146–149 and 167.
- PROGRAM-PHASE-1.md Parts B–G (lines 233–1041).
- The docket's tail (lines 1099–1150).
- PR-30, PR-181 and PR-191.
- THE_HANDOFF §8.

**What I read in part (by grep)**
- The plans of EM-1, RA-1, send-crash v5 and operator-screens (INV-4731).
- The reports of TH-1 builder 4823 and EM-1 builder 4788.
- The plan doors 4743, 4739, 4688 and 4771.
- On `origin/main`: the capability ledger rows, and the product bytes cited row by row below.

**Abbreviations**
- M = `origin/main` `f05c1bc6`.
- R30 = C `exchange/RULINGS_2026-09-30.md`.
- RES = C `exchange/QUESTIONS-RESERVED-2026-10-01.md`.
- PRL = C `exchange/PRESUMED_RULINGS.md`.
- PS = C `exchange/PROVISIONAL_SETTINGS.md`.
- PROG = PROGRAM-PHASE-1.md.
- H01-3 = the THIRD STOP section (handoff lines 131–205). H01-1 = the first stop's §5 (lines 56–67).
- DOCKET = C `exchange/DOCKET-2026-09-26.md`.
- LEDGER = M `exchange/CAPABILITY_LEDGER.md`.

**Brief facts checked against the bytes**
- **Contradicted (my scope brief):** "about 6 + 30" for T-4777. By the table's last column it is **3 yes + 30 partly**: rows 47, 61 and 76 are the yes rows. The other two estimates match: T-4778 has 0 + 13 and T-4779 has 2 + 44. Command: `python3 <S>/4826/count.py`, which splits each table row on `" | "` and tests whether the last cell starts with "yes" or "partly".
- **Moved during my run:** C's tip went from `26fadf2db` to `91ac05133`. `git diff --stat` shows only this sweep's briefs, the founder's instruction file and two appended docket lines. None of the other sources I cite changed.
- **Verified, all hold:**
  - `origin/main` = `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`.
  - M's `RULINGS_2026-09-30.md` ends at ruling 160.
  - CAPABILITY_LEDGER.md and ACTIVATION_SHEET.md are on M; PROVISIONAL_SETTINGS.md and QUESTIONS-RESERVED are only in C.
  - All ten unit branches resolve: ra1 `767a9d41`, gs1 `69b312ff`, sms1 `f1322b98`, th1 `8db17903`, dl1 `093314c0`, em1 `df4ffa79`, ov1 `985fec62`, mb1 `c9d9b1cc`, template `fd31329c`, em2 `3d383b9d`.
  - Rulings 176–197 sit in BATCHES 16–20 at R30:392–458.
- **Landings since the audit's verification base `85434a0e`:** two, by `git log 85434a0e..origin/main`:
  - #318, the ride-back pair, `e1273607`;
  - #319, PII-1, `f05c1bc6`.

**Status counts.** Defined as each row's *primary* status: the status of the part still least settled. Command: `awk` over `<S>/4826/status.txt`, which is cross-checked against count.py's 92 ids (0 missing, 0 extra).

| table | rows | SETTLED-BY ruling 176–197 | SETTLED-BY landing | OWNED-BY unit | RESERVED | OPEN — NO OWNER |
|---|---|---|---|---|---|---|
| T-4777 | 33 | 7 | 1 | 12 | 3 | 10 |
| T-4778 | 13 | 1 | 0 | 5 | 0 | 7 |
| T-4779 | 46 | 1 | 1 | 14 | 3 | 27 |
| **all** | **92** | **9** | **2** | **31** | **6** | **44** |

Of the 31 OWNED rows:
- **14 are owned by a unit that is named but not yet planned:**
  - RS-1…RS-5 (5 rows);
  - EM-3 (3);
  - MB-D (3);
  - VR-3, SH-3 and VF-1 (1 each).
- **2 are owned by A1-2 and EV-1,** which wait on other work: A1-2 on items nobody holds, EV-1 on the stack landing.
- **The other 15 sit with units that are planned, built or doored.**

Several duplicate rows across the three tables are marked "= …" below.

## The table

Two columns are added under my scope: *status today* and *whole or narrowed*.

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is | status today | whole or narrowed |
|---|---|---|---|---|---|---|---|---|---|
| T-4777#5 | R30:15-19 (123); R30:442-444 (194) | Bound-file landings need re-bindings; seven wait on 194's permission rule, "As of this recording no such rule exists" (R30:444); the contract still binds 14 files | A replay contract that new organs do not trip, so no person-protecting landing waits on a digest edit | hand's recommendation (FF-9's "change the instrument" offered 4th as "Narrow the instrument") | 194 (the edit path; his act owed); narrowing: NO OWNER | H — narrowing is a ruling-64 instrument change; the rule itself is his act | cheap | OPEN — NO OWNER (recurring cost SETTLED-BY 194: "Permission rule for the hand") | narrowed: 194 gives only the edit path |
| T-4777#8 | R30:37-41 (126); R30:410 (182); H01-3 §C16, §C13 | M test_overlay_release.py:239 "card stays unclosable until the founder rules (FF-8)". EM-1 built `df4ffa79`; doors 4801 SAFE, 4802 NO/SAFE | Human attempt then confirmation closes it (126); the same automatic ladder as web (182) | hand's recommendation (note's (A) first; question offered E first) | EM-1 (built, doored; lands after EM-2, MB-1's cure, design door, 194's rule); TL-1 (plan REFUSED by 4824) | H builds; TL-1's F-8 is F1 (contract 4650 lines 55/195) | cheap | OWNED-BY EM-1 + TL-1 | whole once TL-1 lands; TL-1 build blocked on F-8 |
| T-4777#9 | R30:43-47 (127); RES:49 (Batch D) | M app.py:767 `forced_redirect = keyword in SMS_EMERGENCY_KEYWORDS`: reply only, no hold, no page. EM-2 cured `3d383b9d`, door 4784 SAFE | EMERGENCY/URGENT inside longer texts, and "S.O.S."/"9-1-1"/emoji, also held and paged | founder's ruling as framed ("Any reserved word anywhere" offered 3rd) | EM-2 (after L11/L12 + 194); extra forms RESERVED Batch D; "anywhere" NO OWNER | F1 — widening rewrites his ruling 127's letter | cheap | OWNED-BY EM-2 | narrowed to 127's letter |
| T-4777#10 | R30:49-53 (128); PROG:348-357 | M paging.py:51 "one page per (tenant, subject) ever"; 128: "Until it lands there is no bound" | One page per campus per beat naming how many emergencies wait | silent — EM-3 absent from H01-3 §D's order | EM-3 (PROG "not planned. PLAN first"; RES:61 "unplanned") | H — ruled; page words F3 | cheap | OWNED-BY EM-3 (unplanned) | whole by design; S1's "(c) planned" cap not carried |
| T-4777#11–#36 | — | (not in scope: classed "no") | — | — | — | — | — | — | — |
| T-4777#12 | R30:63-67 (130); R30:428 (190); PS-13 | No dead-letter on M (G-A10-a RED, LEDGER:181). 190 ratified "REFUSED_AFTER_ATTEMPTS = 3 and DEAD_LETTER_MIN_AGE_SECONDS = 1800" | A repeatedly refused send ends visibly and pages a human | hand then (F-1 recommended "page, never end"); canon's letter now ruled | 190 (numbers); IF-2 (send-crash v5 SAFE; errata owed, H01:31; absent from H01-3 §D); words Batch D | H — ruled; words F3 | cheap | OWNED-BY IF-2 (plan doored) | whole |
| T-4777#19 | R30:107-111 (137); PROG:394-400 | On M (#318) only texters are asked; MB-1 (the prerequisite) REFUSED twice, cure owed | Every reporter asked, including a web reporter who never returns | founder's ruling as framed ("Also email web reporters" 3rd) | VR-3 (PROG, "Plan first"; not in H01-3); email road NO OWNER | H for VR-3; F1 to widen 137 | cheap | OWNED-BY VR-3 (unplanned) | narrowed: returners only |
| T-4777#21 | R30:121-125 (139); R30:430 (191); PS-14 | 191: "100 a day is superseded by 1,200 a day per campus". TH-1 build: "no ceiling is enforced in code" (4823 REPORT:79) | A cadence-sized ceiling enforced in code before any real authority | hand then; ambitious road now ruled | 191; cap in code: PF-1 (PROG:517, unplanned); "AN-1" named only in 191's reading | H (cap); switching on F2 | cheap | SETTLED-BY ruling 191 | number whole; enforcement unowned in practice |
| T-4777#28 | R30:168-172 (146) | 146 as offered: "Phases 2 to 5 are built as software behind named simulators … their building never waits". No Phase 2–5 unit in PROG or H01-3 | Later-phase software built in parallel, as ruled | hand's recommendation; parallel half then silent | NO OWNER | H — he already ruled parallel building | cheap | OPEN — NO OWNER | — |
| T-4777#29 | R30:174-178 (147); H30D:63; PROG:586 | Member round never started. 147: "prepared by the hand as three working directions"; H30D:63 adds "once he asks", which the ruling does not say | Three working member directions; his choice made law | the hand (silent narrowing in a note) | MB-D (PROG; not started; not in H01-3) | H — preparation is the hand's; his choice F3 | cheap | OWNED-BY MB-D (not started) | whole if started |
| T-4777#31 | R30:186-190 (149); R30:258-262 (156) | G-A3 RED (LEDGER:164); the twelve unpublished; not in H01-3 §B or RES; DL-1 (ready, L11) builds pairs + sequences | AC-3's twelve conditions built against and floor-measured | hand's recommendation ("You publish"; draft road 2nd) | DL-1 (part); the twelve: his act, tracked in no current list | F1 — 149 makes it his; extending 156's draft road needs his word | cheap | OWNED-BY DL-1 | narrowed: the named leg uncarried |
| T-4777#37 | R30:252-256 (155); R30:446-448 (195) | 195: could-not-judge "does not block"; DOOR_HARD_TIMEOUT "still reads 2800" (R30:448) | An independent CI reader that finishes on every landing | hand (Q2's ambitious B offered 2nd) | 195; the raise is his act (H01-3 §B2) | F1 — his repository variable | cheap | SETTLED-BY ruling 195 | his act owed |
| T-4777#47 (yes) | R30:328-331 (165); RES:49; M 3_Engineering.md:390 | E9.6: throttling a person "is an adverse judgment"; no ruling-165 row in §18 on M; no member door throttles yet | A Judge-Agent charter (gate, notice, appeal) before any person-keyed limit | hand's recommendation ("charter first" 2nd) | RESERVED Batch D ("the §18 precedent row") — typing it only | F1 — sealed canon; E5.1: the litany moves only with the Vision | costly to reverse | RESERVED | narrowed: reconsideration not reserved |
| T-4777#49 | R30:338-341 (167); M GROUNDWORK.md:214-217 | No SES adapter on M; 167: one notice "by SES to your verified address"; canon: "SES to a designated test-mail domain we own" | The promised real email path; SMS real at the pilot | founder's ruling as framed ("Both channels real" 3rd) | adapters U3/AD-3 (INV-4730 v2, door 4743 SAFE re-check; not in H01-3); Batch D F-1…F-9 | F2 — a real send on his accounts | cheap | OWNED-BY adapters unit (planned) | narrowed per 167 |
| T-4777#50 | R30:343-346 (168); R30:430 (191) | 191: "widened to its third road — the freshness floor may be graded on the real authorities"; G-FM-3 RED | Three graded freshness runs on the real authorities | hand then; ambitious road now ruled | 191; PF-4 (PROG:536, unplanned) | F2 — quotas and fees on his accounts | cheap | SETTLED-BY ruling 191 | whole |
| T-4777#57 | R30:386-388 (175); R30:416 (185) | 185: "Build the ride in Phase 1"; AR-1 plan REFUSED by 4822 (21 riders on a 20-person approval) | An added person receives the notice under the AdditionPolicyToken | hand's framing of 175 | AR-1 (errata owed; after RA-1, LK-2; Batch G) H01-3 §C15 | H build; Batch G forks per shape | cheap | SETTLED-BY ruling 185 | whole |
| T-4777#58 | R30:390; PRL:1932 PR-190(5); RES:53 | "counts only in Phase 1", recorded "reversible by his word" | Reviewers see who was added or dropped, purpose-bound and access-logged | the hand (he answered "[No preference]") | RESERVED — RES §3 names PR-190 | H — he declined to prefer | cheap | RESERVED | — |
| T-4777#61 (yes) | R30:412 (183); M correction.py:191 | "whom NOTHING in the machine" will task; 183's unit HR-1 has 0 hits in PROG, H01, RES and DOCKET | A named human for every harmed person unreached, the reason named | silent (dropped after 09-26); now ruled | 183; HR-1 unqueued, unplanned | H — ruled; plan and queue HR-1 | cheap | SETTLED-BY ruling 183 ("A human goes, under a true word") | whole by ruling; unbuilt |
| T-4777#62 | PRL:450 (PR-19); M restore_reach.py:678-683; LEDGER:331 | "ANY named resolution closes this person's last inch"; G-J3-e RED on M; 09-26 digest question unanswered; not in RES | Re-task a person unreached again, or ratify the rule | the hand (presumed) | ledger move: PROG "Existing stack"; the rule NO OWNER | H — matches canon R4a (restore_reach.py:806-808); name it as a presumed ruling | cheap | OPEN — NO OWNER | — |
| T-4777#63 | H25E:36; DOCKET:234, :265 | Engine rows 9, 12 witnesses deleted "under the rule as written"; "a two-hunk σ counts" never put (0 in R30 176+, RES) | Each two-guard law keeps a biting witness | hand | NO OWNER | F1 — reading of his ruling 110; doctrine: no deletion on opinion | cheap | OPEN — NO OWNER | — |
| T-4777#64 | H25E:37; H26N:28 | RLS probe built (#256, #262); other SQL guards "by his reading" — nothing since | A unit witness for every SQL guard | hand | NO OWNER | H — witnesses are engineering | cheap | OPEN — NO OWNER | — |
| T-4777#67 | H26N:29; R30:408 (181); PROG:427 | Stems ruled (181), GS-1 witnesses `69b312ff`; notice page "for what is known" → NP-1 unplanned; Q-13 0 hits (R30, RES, 10-01 digest) | All three answered: stems seated, page carries guidance, Q-13 decided | silent | GS-1; NP-1; Q-13 NO OWNER | F? — Q-13 bears on who reads a report by id (app.py:538) | cheap | OPEN (Q-13); stems SETTLED-BY 181 | narrowed |
| T-4777#69 | H26A:31; DOCKET:1078; H01-1:64 | No non-finite check in M's verifier (grep nan/isfinite: 0); VF-1 named in DOCKET:1078, not in PROG or H01-3 §D | One verdict on every interpreter; NaN seq refused UNUSABLE | maker (disclosed) | VF-1 (named only) | H | cheap | OWNED-BY VF-1 (named only) | whole |
| T-4777#70 | H29S:71 | "Historical false events are not repaired."; existence on the fictional tenant not verified | A correcting event for each false deflection | hand | NO OWNER | H — fictional tenant only | cheap | OPEN — NO OWNER | — |
| T-4777#74 | H29G:87; M test_governed_handoff.py:3141, :3802; races:1375; DOCKET:849 | Three `acceptance_` methods outside discovery; last run at `276fde73`; "must be re-run once paging.py changes" (EM-3 will) | Every landing re-proves the 30-minute stale-page law | hand (the sealed cap stands) | NO OWNER | F1 for a gate road (sealed `run_evals.py` timeout); H for a scheduled run | cheap | OPEN — NO OWNER | — |
| T-4777#76 (yes) | R30:410 (182); PRL:1883 | 182: "The same ladder, in Phase 1"; TL-1 refused by 4824: "The build is blocked until F-8 is answered" (RES:116) | A texter in danger on the web reporter's automatic ladder | silent (dropped); now ruled | TL-1 (errata owed; Batch H) | H build; F-8 is F1 (contract 4650) | costly to reverse (sealed contact/0127 shape) | SETTLED-BY ruling 182 | whole by ruling; blocked |
| T-4777#80 | H29C:42; PROG:729 | E-18 a gloss in RS-5 ("own no rows… Each plans first"); E-20 admitted by reading, never driven | E-18 cured; E-20 driven | hand | E-18: RS-5 (named only); E-20: NO OWNER | H | cheap | OPEN (E-20) | — |
| T-4777#81 | H29C:86; M lexicon.ts:209, :215; PROG:711 | Governed-handoff words map to `null`; no screen; API or raw only | A derived, door-checked screen for the handoff list and the send rail | hand | SC-3 (INV-4731 + errata, door 4739 SAFE; not in H01-3); Batch D "the screens' twelve" | H derive (147); F3 his lock | cheap | OWNED-BY SC-3 (planned) | whole |
| T-4777#82 | H29C:72; LEDGER:337; PROG:170-172 | G-J3-f RED on M: "Owed: a witness that refuses both"; closed by the root's measurement with no door | A door-judged witness refusing both forged approvals | orchestrator | EV-1 (after the stack lands) | H | cheap | OWNED-BY EV-1 | whole |
| T-4777#85 | H30D:76; R30:178 ("Functional work never waits on either") | On M since #318: the page offers a Yes its POST refuses while reopened or held; deferred to the member round | A page offering only acts it honours | hand (deferral the ruling forbids for functional work) | MB-D (not started) | H — a functional defect | cheap | OWNED-BY MB-D (not started) | — |
| T-4777#86 | H30U:23; RES:49 | Sealed oracle reads thirteen measured shapes as passed; latent | An oracle that cannot be fooled | n/a — his sealed file | RESERVED Batch D (OR-1 F-A1) | F1 — sealed `evals/run_evals.py` | cheap | RESERVED | — |
| T-4777#87 | M `f05c1bc6` (#319); DOCKET:1109 | E.164 guard landed. Still blind: a "00" prefix, "+33 6 …", eleven digits starting 1 — "reach the model"; "F-2 … is the founder's"; not in RES | A guard that sees every spelling a real wire carries | hand (residual named his) | landing `f05c1bc6`; residual NO OWNER | F? — no reason found why F-2 is his | irreversible for a person (a real number at a provider) | SETTLED-BY landing `f05c1bc6` | residual OPEN |
| T-4777#88 | H30U:41; PRL:1908 PR-187(10) | Overlay-column and cross-campus staged-row guards "to be scheduled"; in no PROG or H01-3 line | The store refuses a row naming another campus's card | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4777#97 | H25E:30; R30:412 (183) | Ambiguous-reach harmed person held, no task. 183 covers "whatever the record says"; its reading names only `never_sent`, `no_last_inch` | A task for every harmed person with ambiguous reach | hand (unit refused, B1) | 183 (letter); HR-1 unqueued, reading omits it | H | cheap | SETTLED-BY ruling 183 (letter) | narrowed by the reading |
| T-4778 PR-3 | PRL:98 | "The first since signature."; ruling 50 asleep in the parked amendment; never confirmed | His reading of his park rule, confirmed or struck | hand | NO OWNER (RES §3 names PR-190 onward only) | F1 — reading of his ruling 50 | cheap | OPEN — NO OWNER | — |
| T-4778 PR-5 | PRL:158; M fix_plan.md:388-392 | "No." … "The founder is not paged"; cited as its own landing's basis | The park and page ruling 50 owes, or his confirmation | hand | NO OWNER | F1 | cheap | OPEN — NO OWNER | — |
| T-4778 PR-9 | PRL:284; M fix_plan.md:166-168 | Doctrine-min held "no page"; "his to confirm or overturn" | The page ruling 50 owes on a ruling collision | hand | NO OWNER | F1 | cheap | OPEN — NO OWNER | — |
| T-4778 PR-10 | PRL:306, :342, :350 | Late harm reseats an owed slot sealing only `impact.assessed`; the record still treats `impact.expanded` as his (4791 B4, DOCKET:1128) | A reopen recorded as its own act | hand (acted before SR-7's clock) | NO OWNER (with PR-12) | H — ruling 102 gave the word to the hand | cheap | OPEN — NO OWNER | — |
| T-4778 PR-12 | PRL:366; M confession.py:325; test_statespec.py:533 | "As landed stays. No new sealed word."; M still says "until the founder rules which word the reopen carries" | A proof naming the reopen; true comments | hand (cheaper road by its own cost) | NO OWNER | H — rulings 102, 151 | costly to reverse ("one rename migration") | OPEN — NO OWNER | — |
| T-4778 PR-13 | PRL:378; M lexicon.ts:177, :326 | `card.reopened`, `workorder.closed` → `null`; `maxLength` 0 hits in web/src/console | Ruling 90's seatings: operator sentences, bounded inputs | hand (claimed, not done) | SC-2 (INV-4731 covers close/reopen screens; names neither ruling 90 nor maxLength) | H — enacting seated words | cheap | OWNED-BY SC-2 | narrowed |
| T-4778 PR-16 | PRL:414; M worker.py:1358-1363 | "only as long as ONE worker per campus"; nothing enforces it; no row | Witness and re-read under the card lock, or one worker enforced | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4778 PR-28 | PRL:564; R30:310-313 (163); H01-3 §B3 | Tokenless approvals still admitted (G-A2-b RED, LEDGER:161); 163: "Refused; a human re-approves" | Typed authority at the wire; old approvals re-approved | hand (legacy minting presumed); ruled against | LK-2 (door 4771 SAFE, 17 advisories; errata lost to a refusal; fresh door owed) | H | cheap | OWNED-BY LK-2 | whole |
| T-4778 PR-30 | PRL:588; PROG:418-426 | G-A1-b RED (LEDGER:159); "Same-human final discharge adoption and shared store/proof writer ordering remain unresolved"; neither in RES | A late not-campus card disposed with final update and proof | hand (read-only slice) | A1-2 (blocked on those two items); items NO OWNER | F? — "may be his" (PRL:1416) | cheap | OWNED-BY A1-2 (blocked) | — |
| T-4778 PR-53 | PRL:786; M tools/stranger_ceremony.py:2 | "Every real ceremony is unsupported."; no `evidence/stranger` on M | A stranger's fresh-clone ceremony that runs | hand | NO OWNER | F? — a qualified backend may need his accounts (F2) | cheap | OPEN — NO OWNER | — |
| T-4778 PR-64 | PRL:874; H01-3 §C8 | RA-1 built `767a9d41`, seven witnesses green; ordinary door owed; nothing on M | A changed audience parked for a human (AC-14) | hand (evaluator first) | RA-1 (built; lane S) | H | cheap | OWNED-BY RA-1 | whole |
| T-4778 PR-70 | PRL:922; RA-1 PLAN.md:36, :392-400; R30:390 | Custody "mostly already answered in the bytes"; who sees people → counts only; access logging is his T2→T3 gate (ARCH:1979) | The audience observed, purpose-bound, access-logged before real data | hand | RA-1; PR-190(5) in RES §3 | H; F2 the activation gate | cheap | OWNED-BY RA-1 | whole |
| T-4778 PR-81 | PRL:1016; R30:426 (189); PS-12 | M 0127 settings 60 s provisional; 189: the next 0127 amendment "writes Registry row 15's" values; "amendment 3" in no PROG or H01-3 line | Ratified emergency timings in the store | hand (never brought); now ruled | 189; amendment 3 unplanned, unqueued | H | costly to reverse (CHECKed immutable row) | SETTLED-BY ruling 189 | whole by ruling |
| T-4779#1 | PRL:1159-1165 (PR-97) | = T-4777#74 | = T-4777#74 | hand | NO OWNER | F1 gate / H scheduled run | cheap | OPEN — NO OWNER | — |
| T-4779#7 | PRL:1308, :1326 | E-4…E-11 adopted in bulk; a door caught E-8's contract amendment; its live residue is #8 | Each "engineering" first tested before adoption | hand | via #8 | H | cheap | OPEN (via #8) | — |
| T-4779#8 | PRL:1376-1379; M handoff_fake.py:257-264 | `backend_conflict` unreachable, recorded `outcome_unknown`; second road "preserved for the founder" — 0 in RES | The episode recorded under its true word | hand | NO OWNER | F1 — contract 4650 is his to amend (RES:116) | costly to reverse | OPEN — NO OWNER | — |
| T-4779#9 | PRL:1376 (E-12) | No reason for a refused ratification proof; paged; new closed reason never brought (0 in RES) | An operator told why | hand | NO OWNER | F1 — contract/0127 CHECK | costly to reverse | OPEN — NO OWNER | — |
| T-4779#10 | PRL:1376, :1392 | E-14, E-15 "residuals of the 'un-nominated, paged, visible' class"; 0 docket hits | Each residual cured or witnessed | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#14 | PRL:1368; M test_notice_templates.py:1794 | Product respelled for a substring scan; sharpening "docketed as a candidate", never taken | A scan of reads, not spellings | hand | NO OWNER | H — ruling 64 | cheap | OPEN — NO OWNER | — |
| T-4779#16 | PRL:1392; PROG:729 | E-16 fails closed; RS-1 "own no rows. Each plans first." | The mirror arm keyed on `recovery_pending`, witnessed | hand | RS-1 (named only); could ride 189's amendment 3 | H | cheap | OWNED-BY RS-1 (named only) | whole |
| T-4779#21 | PRL:1416 (PR-126) | = T-4777#8 | = T-4777#8 | hand | EM-1 + TL-1 | H; F-8 F1 | cheap | OWNED-BY EM-1 + TL-1 | blocked on F-8 |
| T-4779#23 | PRL:1424 (E-21) | `sweep_pages`' stale arm reads no enclosure (audit cite paging.py:109-117) | The cure at the store with a witness | hand | RS-1 (named only) | H | cheap | OWNED-BY RS-1 (named only) | whole |
| T-4779#24 | PRL:1424 | "Residuals, recorded, none built"; E-24 in RS-1; E-22, E-23 in no unit | Each cured or witnessed | hand | RS-1 (E-24); NO OWNER (E-22, E-23) | H | cheap | OPEN (2 of 3) | — |
| T-4779#26 | PRL:1432; M handoff.py:591 | "ORDER BY origin_at,episode_id LIMIT %s": a new emergency sinks under fifty older; no count page | Newest never sinks; one page naming the count | hand (residual); ruled 128 | EM-3 ("plus E-25", PROG:348; unplanned) | H | cheap | OWNED-BY EM-3 (unplanned) | whole |
| T-4779#27 | PRL:1440 (PR-129 B1) | Canon's `executed` = sent and acknowledged "NOT taken now"; send-crash v5 has 0 hits for "acknowledged" | An `executed` that means sent and acknowledged | hand (checker-change cost) | NO OWNER | H — canon's letter; a ruling-64 change | cheap | OPEN — NO OWNER | — |
| T-4779#35 | PRL:1488; PRL:1856 (PR-181(2)) | On M since #318: no screen lists held asks; PR-181(2) "owed before an operator can use the ride-back from the console at all"; INV-4731 0 hits | An operator sees and approves asks on a screen | hand ("its own unit", never named or queued) | NO OWNER | H derive (147); F3 lock | cheap | OPEN — NO OWNER | — |
| T-4779#38 (yes) | PRL:1504; M worker.py:375-393; PROG:729 | `psycopg.connect(dsn, autocommit=True)`; no lock or idle timeout in worker.py; the idle limit "the founder's", never brought (0 in RES) | A worker a frozen peer cannot stall | hand (per-step cures declined) | RS-2 (E-26, named only); idle limit NO OWNER | H cure; F? idle limit (no stated reason) | cheap | OWNED-BY RS-2 (named only) | narrowed |
| T-4779#42 | PRL:1528; EM-1 PLAN-V2.md:35, :375 | Plan v2 carries "the W-E1, W-I1 and E-28 legs"; EM-1 built; builder report names no E-28 | The arm's oldest-first order witnessed | hand | EM-1 (built, doored) | H | cheap | OWNED-BY EM-1 | whole (built leg not verified) |
| T-4779#43 | PRL:1528 PR-140(6); LEDGER:205; PROG:602-606 | G-A16-c RED; `report.received` may carry the texter's number into the export (door 4695's claim) | A verifiable export with no reporter field | hand | SH-3 (unplanned; "Plan and a bypass door") | H | irreversible for a person once a real export leaves | OWNED-BY SH-3 (unplanned) | whole |
| T-4779#44 | PRL:1536; DOCKET:1103 | `reviewed_base` read by no code; RS-3 "an instrument guard for the replay contract" | A gate that tells reviewed from unreviewed bytes | hand | RS-3 (named only) | H | cheap | OWNED-BY RS-3 (named only) | whole |
| T-4779#46 | PRL:1560; M ride_back.py:127-134; PS-4; PS:19 | On M since #318: 900 s, 300 s, 2 live; PS-4 "ratified? no"; PS:19 sends only PS-3/5/6/7 to him | Ratified or retired by him weekly | hand | register entry; asking NO OWNER | F1 — ruling 72 makes it his | cheap | OPEN — NO OWNER | — |
| T-4779#47 | PRL:1568 (E-30) | "This is a reading, not a measurement"; RS-4 a measurement, named only; may bear on IF-6 (PROG:1012) | E-30 measured | hand | RS-4 (named only) | H | cheap | OWNED-BY RS-4 (named only) | whole |
| T-4779#48 | PRL:1576, :1601 | = T-4777#85 (on M since #318) | = T-4777#85 | hand | MB-D (not started) | H | cheap | OWNED-BY MB-D (not started) | — |
| T-4779#49 | PRL:1576, :1794; M Holds.tsx:541; DOCKET:1131 | On M: "escalation · the clock noticed silence" renders for a second No — "a false operator-facing sentence"; owed to PR-181(2)'s nonexistent unit | An operator told a reporter said No twice | hand | NO OWNER | H correct the falsehood; F3 the wording | cheap | OPEN — NO OWNER | — |
| T-4779#54 | PRL:1609 (E-31) | "An agent that builds nothing measures it." Never measured (DOCKET:956 only) | No false page after a human's confirmation | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#57 | PRL:1642, :1666, :1714 | L1 landed with "no fresh unit doors for #41 and #43–44" | Two independent checkers per landing | hand | NO OWNER (process) | F1 — ruling 89's floor is his | cheap | OPEN — NO OWNER | — |
| T-4779#58 (yes) | PRL:1650, :1722, :1730 | Cap-edge cure on M; claim "a disclosed unwitnessed claim, not a residual"; on no owed list | The ~70 s acceptance witness run | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#59 | PRL:1650, :1730 (E-32) | "stays a residual of its own"; not queued | A claim stamped after its FK wait | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#60 | PRL:1674 | Ladder resumes before 129's page; M 0120 `page_one_per_subject` | The paged human told on resume | hand | EM-3 (unplanned) | H | cheap | OWNED-BY EM-3 (unplanned) | whole |
| T-4779#61 | PRL:1682; M test_verification.py:2837 | W-PRIV on M since #318; "stays as disclosed" (vacuity not re-driven by me) | A privacy witness that bites | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#62 | PRL:1690 | Round-3 commit had no own door; the build door re-ran all reds; landed in #318 `e1273607` | — | hand | n/a | H | cheap | SETTLED-BY landing `e1273607` | whole |
| T-4779#64 | PRL:1770, :1786 | RED intermediate trees on M as history; one reviewer per unit at 89's letter | Bisectable history; two checkers | hand | NO OWNER (process) | F1 — rulings 57, 89 are his | cheap | OPEN — NO OWNER | — |
| T-4779#65 | PRL:1794, :1819 | Trigger refusals, dead-token lock, `wire: null`: "owed witnesses … not this one"; on M since #318, unqueued | Each witnessed | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#66 | PRL:1811; M ride_back.py:482 | `closable` has a tenant predicate and no synthetic term; two σ survived; on M since #318 | A close no predicate slip can reach | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#69 | PRL:1859 | = T-4779#35 | = #35 | hand | NO OWNER | H; F3 | cheap | OPEN — NO OWNER | — |
| T-4779#71 | PRL:1851; H01-3 §C16, §D3 | EM-1 signed, now landing after EM-2 and MB-1 (two refusals, cure owed) and 194's rule | The texter's lawful end on M soonest | hand (ordering) | EM-1 | H | cheap | OWNED-BY EM-1 | — |
| T-4779#74 | PRL:1883 (EM-2 D-3); RES:49 | M: reply only, no hold; extra forms "still owed" | Separated/emoji forms held and paged | hand (exact reading built) | RESERVED Batch D | F1 — widens ruling 127 | cheap | RESERVED | — |
| T-4779#75 | PRL:1883 (MB-1 D-1); H01-3 §C5; M ACTIVATION_SHEET (no "receipt") | HMAC on the operator-session secret; ephemeral per-process key if unset; receipts never expire — "unnamed ceilings" | A receipt a rotation cannot void, on a dedicated key | hand | NO OWNER (not on the activation sheet) | H — engineering; activation F2 | cheap | OPEN — NO OWNER | — |
| T-4779#76 | PRL:1883 | = T-4777#76 | = T-4777#76 | silent; now ruled | TL-1 | H; F-8 F1 | costly to reverse | SETTLED-BY ruling 182 | blocked |
| T-4779#78 | PRL:1899 (PR-186(2)) | CaseRoom carries no "DRAFT, not locked" mark; widening the census "is not made" | Every derived screen marked | hand (instrument cost) | NO OWNER | H — ruling 64 | cheap | OPEN — NO OWNER | — |
| T-4779#80 | PRL:1908 PR-187(7); H01-3 §B5 | MB-1's refusal and outage words are the hand's, for striking; door 4820 A15 on his weekly list | His seated words on the member's door | hand | RESERVED (his strike list, §B5); MB-1 cure owed | F3 | cheap | RESERVED | — |
| T-4779#81 | PRL:1908 | = T-4777#88 | = T-4777#88 | hand | NO OWNER | H | cheap | OPEN — NO OWNER | — |
| T-4779#83 | PRL:1917 PR-188(2) | Records tool's unpinned properties: "owed as a small follow-up"; never scheduled | Properties pinned | hand | NO OWNER | H — no person effect | cheap | OPEN — NO OWNER | — |
| T-4779#87 | PRL:1917 PR-188(6); INV-4731 PLAN:99 | Withdraw route has no screen ("none (SC-3)") | A screen to withdraw a dead send | hand | SC-3 (planned) | H; F3 lock | cheap | OWNED-BY SC-3 | whole |
| T-4779#94 | PRL:1926 PR-189(2) | = T-4777#86 | = T-4777#86 | n/a | RESERVED Batch D | F1 | cheap | RESERVED | — |
| T-4779#95 | PRL:1926 PR-189(3) | = T-4779#71 (PII-1 has since landed) | = #71 | hand | EM-1 | H | cheap | OWNED-BY EM-1 | — |
| T-4779#98 | PRL:1926 PR-189(6) | "is not a separate instrument change"; never put to him (PR-189 predates SR-13) | His reading of his ruling 64 | hand | NO OWNER | F1 — reading of ruling 64 | cheap | OPEN — NO OWNER | — |
| T-4779#122 | PRL:1344 PR-117(2)(4) | = T-4779#1 (C-W15c, C-W22 last PASS at `276fde73`) | = #1 | hand | NO OWNER | F1 / H | cheap | OPEN — NO OWNER | — |

*(The row "T-4777#11–#36" in the table is a placeholder and should be ignored. Rows classed "no" were not audited.)*

**The rows still OPEN — NO OWNER, grouped by what would settle several at once**

1. **One residuals unit that owns ledger rows** (H; give RS-1…5 rows and add the strays): T-4777#80 (E-20), #64; T-4779#10, #24 (E-22/23), #54, #58, #59, #14, #27, #66, #65, #61.
2. **One "operator face for the ride-back" unit** (H with F3 lock; PR-181(2) made real): T-4779#35, #69, #49; plus T-4777#85 / T-4779#48, which are functional despite the design-round deferral.
3. **One store-guards unit** (H): T-4777#88 = T-4779#81.
4. **One founder batch of readings never named** (F1, SR-13 applied backward): PR-3, PR-5, PR-9, T-4777#63, T-4779#98, #57, #64, PS-4 (T-4779#46), PII-1's F-2 (T-4777#87 residual), the idle limit (T-4779#38).
5. **One governed-contract batch** (F1; contract 4650): T-4779#8 (E-8), #9 (E-12), FF-5 (#20). These could ride TL-1's F-8 question and the 0127 amendment 3.
6. **The hand's records cleanup** (H): PR-10/PR-12 (true comments; the reopen word), PR-16, T-4777#62 (name PR-19 as a presumed ruling), T-4777#70, T-4779#83.
7. **Instrument roads** (H, ruling 64): T-4777#5 (narrow the replay contract) and T-4779#78.
8. **Automatic proof of the 30-minute page** (F1 gate or H schedule): T-4777#74 = T-4779#1 = #122.
9. **Scope and promise items:**
   - T-4777#28: a Phase 2 build queue, H by ruling 146.
   - T-4777#67: Q-13, F?.
   - PR-53: the stranger ceremony, F?.
   - T-4779#75: the receipt key, H.

**Rows whose audit class should change on today's bytes**

- **Settled by a ruling since the audit:**
  - T-4777#61 (yes → ruled 183; still unbuilt and unqueued);
  - T-4777#76 and T-4779#76 (yes/partly → ruled 182; blocked on F-8);
  - T-4777#57 (→ ruled 185, the larger road);
  - T-4777#50 (→ ruled 191, the ambitious third road; "no" once his accounts allow);
  - T-4778 PR-81 (→ ruled 189, the ratified cadence; amendment 3 unqueued).
- **Settled by a landing:** T-4777#87 (PII-1 landed `f05c1bc6`). The class becomes "no", with the still-blind band as a new open residual.
- **Settled in a plan:** T-4778 PR-70. RA-1 PLAN.md:36 settles custody "mostly already answered in the bytes".
- **Partly settled:** T-4777#21 (the number is fixed by 191; enforcement is still unowned) and T-4777#37 (ruled 195; his act owed).
- **The reason changes:**
  - T-4777#85 / T-4779#48 — the deferral to the member round contradicts ruling 147's "Functional work never waits on either". The smaller road is the hand's, not his.
  - T-4777#29 — the "once he asks" condition is the hand's addition (H30D:63), not ruling 147's.
- **"No" rows I met that are compromises today:**
  - T-4777#30 — G-A15-e is still WAITS-FOUNDER on M (LEDGER:201) although ruling 148 makes it the hand's.
  - T-4777#11 and #13 (rulings 129 and 131) — their units EM-3 and IF-2 are missing from the restore point's order (H01-3 §D).

## The ones that matter most

1. **T-4777#61 / #97 — harmed people.** A person harmed by our guidance whose delivery reads `never_sent`, `no_last_inch` or ambiguous is a count that "NOTHING in the machine" will task (M correction.py:191). Ruling 183's HR-1 is queued nowhere.
2. **T-4777#76 / T-4779#76 — equal protection for texters.** A texter in danger never reaches the automatic ladder a web reporter gets; TL-1 is blocked on F-8.
3. **T-4777#8 / T-4779#71 — the texted emergency's end.** On M a texted emergency card cannot close (test_overlay_release.py:239). EM-1 is built and signed, but its landing now waits behind MB-1's cure and his permission rule.
4. **T-4777#9 — reserved words.** A person who texts "SOS" or "911" alone gets a reply on M, but no hold and no page. EM-2 is signed and waiting.
5. **T-4777#10 / T-4779#26 / #60 — many emergencies at once.** A new emergency sinks below fifty older ones (handoff.py:591); pages are unbounded; nobody is re-paged on a transfer. EM-3 is unplanned and absent from the restore point.
6. **T-4777#12 — the refused send.** A notice refused again and again keeps trying with no ceiling and nobody is paged. IF-2 appears in the restore point only as a dependency.
7. **T-4779#43 — the export.** The institution's export may tell it who reported, by the texter's number. SH-3 is unplanned.
8. **T-4777#87 residual — still-blind numbers.** A number written "00…" or "+33 6 …" reaches the model on M; the band question is in no batch.
9. **T-4779#49 — a false operator sentence.** An operator reads "the clock noticed silence" when the reporter actually said No twice (M Holds.tsx:541).
10. **T-4779#35 / #69 — no operator screen for the ask.** Operators cannot approve a ride-back ask from the console, so a reporter is asked only if someone drives the API.
11. **T-4777#85 / T-4779#48 — the refused Yes.** A reporter is offered a Yes the server refuses while the card is reopened or held (on M since #318).
12. **T-4779#38 — a stalled beat.** One frozen database peer can stall the beat that runs every person's clocks (worker.py:393: no lock or idle timeout).
13. **T-4777#19 — web reporters.** A web reporter who never returns is never asked whether the fix held.
14. **T-4778 PR-13 — raw event codes.** An operator reading a reopen or a work-order close sees raw event codes (lexicon.ts:177, :326 `null`).
15. **T-4777#47 — throttling a person.** At a real campus, a member could be throttled by identity as "discernment", without the Gate 1 judgment E9.6 requires, once MB-2 builds its code throttle.

## What nobody has named

1. **The restore point's order drops ruled units.** H01-3 §D, the order a fresh agent lands things, names no EM-3, IF-2 (only as a dependency), IF-6, IF-6b, OV-2, QR-1 or VF-1. These are in H01-1 §5's queue, and the first stop's note was superseded as the restore point. Three units that rulings of 2026-10-01 created, plus one cap unit, have **0 hits** in PROG, H01, RES and DOCKET by literal grep:
   - HR-1 (ruling 183);
   - FZ-1 (ruling 184);
   - "amendment 3" to 0127 (ruling 189);
   - AN-1 (ruling 191).

   An agent working from §D alone builds none of them. Absence is grep-based: a different name was not searched beyond "harmed", "two-person", "witness_acks" and "settings row", all 0 in the restore point.
2. **#318 carried r17's "partly" rows onto `main`.** These include:
   - PS-4's unratified 900 s / 300 s / 2 (ride_back.py:127-134);
   - the false escalation label;
   - W-PRIV's disclosed vacuity;
   - `closable` with no synthetic term;
   - the refused Yes;
   - the owed trigger and dead-token witnesses;
   - no operator face.

   No record I read gave any of them an owner at that landing.
3. **The register sends only part of what governs people.** PS:19 sends only PS-3, PS-5, PS-6 and PS-7 to his batch. PS-4 (live on M) and PS-1 (`BEAT_SECONDS`, from which every per-beat bound derives) are not sent.
4. **SR-13 looks forward only.** Ruling 188's naming rule starts at PR-190. PR-1…PR-189, including F-class readings (PR-3, 5, 9, 19, 30, 189(6)), are never named to him by number (RES:53).
5. **Stale "his" sentences on M.**
   - test_overlay_release.py:239 and :417 still say "until the founder rules (FF-8)", after ruling 126.
   - confession.py:325 and test_statespec.py:533 still say the reopen word waits on him, after ruling 102 gave it to the hand.
   - confession.py:954 says "until the founder rules how a confession reaches a closed card"; I did not trace this one.
6. **Rulings narrowed in the readings.**
   - H30D:63 adds "once he asks" to ruling 147's member round.
   - Ruling 183's reading names only two reasons, though its letter is "whatever the record says".
7. **Ruling 191's cap has no builder.** TH-1 was built after ruling 191 with "No number for the ceiling; no ceiling is enforced in code" (4823 REPORT:79).
8. **AC-3's twelve (ruling 149) are tracked in no current list** of his acts: neither H01-3 §B nor RES.
9. **The person-in-danger unit was sequenced behind a member-door unit without anyone putting it as a fork.** EM-1 now lands after MB-1, which carries two refusals, because their journey-1 docstring hunks abut (H01-3 §C16, §D3). Nobody put that ordering to the founder.

## Could not verify

- **The founder's acts after 12:03 IST.** I read no settings file and used no `gh`, so I cannot say whether he added ruling 194's permission rule or raised `DOOR_HARD_TIMEOUT` since then.
- **No behaviour was driven.** These rest on the audit's and the doors' readings plus the presence of the cited lines:
  - W-PRIV's vacuity;
  - `closable`'s surviving σ;
  - the refused Yes;
  - the still-blind PII spellings;
  - E-31 and E-32;
  - whether the export carries the texter's number (T-4779#43).
- **E-28 in EM-1's build (T-4779#42).** The plan carries the E-28 leg, but the builder's report names no E-28, so the built witness is not established.
- **The operator-screens plan's makers.** I could not establish whether INV-4731's units were ever dispatched: PR-189 says the screens "go to their makers", and no maker folder under P/makers names screens.
- **Why some items are called his.** No reason was found in the bytes for PII-1's F-2 band, the idle-in-transaction limit, FF-5 or PR-30's two items.
- **What Q-13 asks exactly.** I did not read it.
- **Unit branches.** I resolved them by `rev-parse` only, and read none of their trees.
- **Every "0 hits" is a literal grep** over the named files. A renamed carrier would not be seen.

## Closure

- **Scratch left** in `<S>/4826/`:
  - `count.py` — the last-column counter;
  - `ctx.py` — a context search, because ugrep refused my regex as "exceeds complexity limits", a tool error and not a harness refusal;
  - `status.txt` — the 92 primary statuses;
  - `third.txt` and `dtail.txt` — copies of the THIRD STOP and the docket tail.
- **Refusals:** none by the harness.
- **My own slips:**
  - I ran command chains before reading THE_HANDOFF §8, which my system prompt asks for first. I read it at the end, before writing this report.
  - One `echo ==` broke under zsh's `=` expansion. It was re-run with the string quoted, and nothing was relied on from the failed run.
  - The table carries a stray placeholder row, "T-4777#11–#36". It is not a row and should be ignored.
- No worktree, container or process of mine remains.
