*Saved by the orchestrator from investigator 4829's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4829 — the notify, audience, delivery, proof and instrument plans: every D-row and F-row as it stands today (report-only)

## Basis

**Who ran this.** Investigator 4829, Claude Opus 5.5. My definition pins extra-high effort. The founder asked for high. I ran as defined and cannot observe the setting.

**Clock (`date`).** Start: Thu Oct 1 15:56:29 IST 2026. Last read: 16:14:34 IST, taken just before I wrote this hand-back.

**Trees.**
- C is at `claude/checkpoint-continuation-20260923` = `26fadf2db`. `origin/main` = `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Both verified by `git rev-parse`.
- Product and canon were read only through `git -C C show/grep origin/main:…`.
- The ten unit branches named in COMMON.md exist on origin at the tips TS§A states, verified by `git rev-parse origin/claude/<name>`.

**File keys used in the table.** All are under P = `C/exchange/session-prepared-2026-09-25/investigations/` unless marked.

| key | file |
|---|---|
| SM, SME | `sms-accept-rung-INV-4749/SMS1-PLAN.md`, `…/SMS1-PLAN-ERRATA-1.md` |
| SC1…SC5 | `send-crash-recovery-PLAN-INV-4684/PLAN.md`, `PLAN-V2.md` … `PLAN-V5.md` (SC4 = V4; SC4E = `PLAN-V4-ERRATA-1.md`) |
| RAE | `ra1-living-audience-PLAN-INV-4763/PLAN-ERRATA-1.md` (it supersedes PLAN.md whole) |
| AR | `ar1-addition-ride-PLAN-INV-4812/PLAN.md` |
| AU, AUE | `au2-audience-step2-PLAN-INV-4764/PLAN.md`, `…/PLAN-ERRATA-1.md` |
| LK | `lk1-lk2-approval-locks-PLAN-INV-4762/PLAN.md` |
| LA | `la1-member-language-PLAN-INV-4811/PLAN.md` |
| AO1, AO3, AO4, AO5 | `as-of-valid-time-PLAN-INV-4693/PLAN.md`, `-V3`, `-V4`, `-V5` |
| TH | `th1-whole-campus-proof-PLAN-INV-4753/PLAN.md` |
| AD2, ADE | `adapters-to-seams-PLAN-INV-4730/PLAN-V2.md`, `…/PLAN-V2-ERRATA-1.md` |
| R0 | `adapters-R0-provider-shapes-INV-4744/R0-RECORD.md` |
| ORP, OR2, OR3 | `or1-cp1-instrument-units-PLAN-INV-4734/PLANS.md`, `PLAN-A-V2-AND-PLAN-B-ERRATA-1.md`, `PLAN-A-V3-AND-PLAN-B-ERRATA-2.md` |
| TD | `test-db-template-PLAN-INV-4735/PLAN.md` |
| G1, G2 | `governed-0127-amendment-2-PLAN-INV-4692/PLAN.md`, `PLAN-V2.md` |
| LP | `landing-plan-INV-4705/LANDING-PLAN.md` |
| FA | `founder-acts-DRAFTS-INV-4707/REPORT.md` |

Other abbreviations:
- **Door reports** are named `D<id>` under `P/../doors/<unit>-PLAN-DOOR-<id>/`. An R suffix means the latest re-check.
- **TS§X** is the THIRD STOP section of `C/exchange/HANDOFF-2026-10-01-usage-limit-stop.md`.
- **QR** is `C/exchange/QUESTIONS-RESERVED-2026-10-01.md`, with its batch letter (QR-D, QR-E-n …).
- **NR** means NOT RESERVED ANYWHERE.
- **PR-184 1st** means taken by PR-184's rule ("The plan's first recommendation is taken on every decision except those named here", `C/exchange/PRESUMED_RULINGS.md:1883`).
- **R** marks the plan's recommended option. **★** marks the ambitious option (the complete and true version for the person).

**What I read.**

Read whole:
- COMMON.md and the scope brief
- QR
- `PROVISIONAL_SETTINGS.md`
- the THIRD STOP section (handoff note :131–205)
- SME
- D4767 re-check
- RAE sections §1–§3 and §6–§8
- AUE E-1…E-15 and its disagreements
- ADE (all of it)
- OR3

Read in part:
- **Rulings:** `RULINGS_2026-09-30.md` :61–140 and :298–459 (rulings 130–141 and 161–197).
- **Presumed rulings:** PR-129, PR-136, PR-137, PR-149…PR-156, PR-182…PR-191.
- **SMS-1:** SM :1–240 and :425–541.
- **Send-crash:** SC5 :1–104, :805–904, :946–976 and :1315–1478; SC1 §6–§7; SC2 §6–§7; SC3 §6–§7; SC4 §6–§7; D4688 RECHECK-V5 :140–219.
- **RA-1:** D4774 re-check advisories.
- **AR-1:** AR :1–12, :147–346 and :457–581; D4822 advisory titles and A9–A11.
- **AU-2:** AU :121–240 and :329–448; D4791 re-check advisories.
- **LK:** LK :383–452 and :651–770; D4771 advisories.
- **LA-1:** LA :96–275 and :384–518; D4821 A1 and A6–A9.
- **As-of:** AO5 :1–60 and :600–660; AO1 §6–§7; AO3 and AO4 decisions; D4701 RECHECK-4 advisories.
- **TH-1:** TH :101–280 and :437–551; D4760 titles and A7–A9.
- **Adapters:** AD2 :172–386 and :552–721; R0 :57–66 and :650–697.
- **OR-1 / CP-1:** ORP :442–624; OR2 :360–539.
- **Template-DB:** TD :282–329 and :461–550.
- **0127 amendment 2:** G1 :400–489; G2 :193–242 and :459–568; D4699 re-check verdict.
- **Landing plan:** LP :1–24 and :404–524.
- **Founder acts:** FA :1–95, :160–614 and :770–819.
- **Program:** PROGRAM-PHASE-1 §B (:233–742).
- **Docket:** DOCKET-2026-09-26 lines 1078–1150, by grep.
- **Audit:** AUDIT-4780, by grep.
- **Verified on `origin/main`:** `send.py:153`, `restore_reach.py:60–102`, `confession.py:178–190`, `correction.py:191`, `CaseRoom.tsx:352`, `Escalations.tsx:473`, `LateDisposition.tsx:110`, `ACTIVATION_SHEET.md:132,152`, `WIRE_GATE_CHECKLIST.md:84`, and the presence of `exchange/procurement/*` and `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`.

Not read:
- the plans' witness sections (§5) beyond the rows that cite them;
- R0's provider sections 1–4;
- canon (`GROUNDWORK.md`, `ARCHITECTURE.md`, `DECISIONS.md`), except as the plans quote it.

**Where the brief or the scope brief disagrees with the bytes.** Everything else checked true: the C tip, `origin/main`, rulings 122–197 in C, main's rulings stopping at 160, PR-191, PS-15, and the ten branches.
1. The task says "fifteen plan folders". The scope lists 15 items, which are **16 folders**: the adapters plan and R0's record are separate folders.
2. The scope says "U1…U5" for the adapters. The plan has **U0–U6**: ADE:292–298, where U0 is the no-`.env` guard and U6 is WIRE-SEL.
3. "Read each plan's … erratas": **LK-1/LK-2 has no errata in the record.** The folder holds `PLAN.md` only (`ls`). The extraction of investigator 4762's Errata 1 was refused by the harness (docket 20:57:20Z), and TS§B3 replaces it with a fresh door brief.
4. Send-crash's "latest version" (SC5) is **not self-contained** by its own door's finding (D4688 RECHECK-V5 A1). A maker must also read SC4 §1.9–1.10 and §5.3, and the errata owed for this has no agent (docket 17:53:30Z).
5. **The as-of plan reuses D-numbers across versions.** v1's D1–D9 (AO1:302–321) are not v3's D1–D4 (AO3:639–650) or v4's D5–D6 (AO4:600–609). I list v5's set plus the v1 rows that still bind.
6. **Adapters F-4 ("what 100 stamps a day counts") was overtaken** by ruling 191 (1,200 a day per campus across two authorities). The plan was never re-cut. By `grep -rln '1,200'` over C `exchange/`, the only files carrying the new number are `PROVISIONAL_SETTINGS.md`, the rulings file and TH-1 witness maker 4809's report.

**Counts.**
- **Rows in the table: 279.** Definition: one row per D-row and per F-row in each plan's latest version, plus founder items a plan lists outside D/F numbering (IF-2 §8, as-of §10, founder-acts "For the founder"), plus named ceilings or door forks that act as decisions (marked O-, NB-, A-, C-).
- Command: `wc -l < <S>/4829/row-ids.txt` → `279`. The id list mirrors the table one to one. Per plan, by `cut … | uniq -c`: SMS-1 15 · IF-2 35 · RA-1 24 · AR-1 25 · AU-2 22 · LK 15 · LA-1 19 · as-of 17 · TH-1 15 · adapters 30 + R0 2 · OR-1 10 · CP-1 7 · template-DB 12 · 0127-am2 11 · landing 6 · founder-acts 14.

## The table

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is | options (plan's order; R = recommended; ★ = ambitious) | taken | smaller? | asked? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SMS-1 D-1 | SM:431-440; SME:113-119; PR-190(3) | A carrier failure after "delivered" is refused loudly; the person stays "reached" (interim, presumed). | A carrier's retraction makes the person unreached, so a human goes. | the hand (PR-190(3)) | SMS-1: witnesses `f1322b98`, builder next (TS§C10) | F5 — spoof-resistance vs duplicates-over-drops; Twilio sending undelivered-after-delivered is not established (SM:527) | cheap (one `_DLR_MOVE` key; SME:117) | (a) refuse loudly R — a retraction reaches no human; (b) demote ★ — a forged word un-reaches someone | (a), PR-190(3) | partly — a person whose delivery the carrier retracts gets no human | PR-190 by number (QR §3); NR as a question |
| SMS-1 D-2 | SM:442 | The wire and channel are sealed on every receipt move made through the door. | same | — | SMS-1 | H | cheap | in SMS-1 R★ / in U5 only | SMS-1 | no | — |
| SMS-1 D-3 | SM:173-178,:444; SME:103 | No migration; 0089's column comment still says SMS accept = `gateway_accepted`. | — | — | DL-2 named as its carrier (PROGRAM:471, not planned) | H | cheap | none R / comment-only migration | none | no (a maintainer reads one stale comment) | — |
| SMS-1 D-4 | SM:446 | Whichever of r17 and SMS-1 lands second carries ride-back's `dispatched`. | — | — | SMS-1 | H | cheap | — | — | no | — |
| SMS-1 D-5 | SM:448-451; SME:291 | SMS-1 stacks on DL-1's cure. | — | — | L11 DL-1, ready (TS§C2) | H | cheap | DL-1 first R / fallback | DL-1 first | no | — |
| SMS-1 D-6 | SM:453 | The 30-minute SMS clock is witnessed on seated rows (W-4, E-2), never by a real lapse. | One run where a real lapse opens the task and pages. | plan default | SMS-1 | H | cheap | no real wait R (~1 s) / real 61 s wait | none | partly — the lapse path is never driven in real time | — |
| SMS-1 D-7 | SM:455; SME:292 | Journey 4 and the loop's first test read the rung by symbol. | — | — | SMS-1 | H | cheap | rename R | rename | no | — |
| SMS-1 D-8 | SM:457 | Both `carrier_delivered` keys are dropped; a legacy row is refused loudly. | — | — | SMS-1 | H | cheap | drop R / keep identity | drop | no | — |
| SMS-1 D-9 | SM:459; SME:183-188 | Moved assertions go in the register entry, judged by the bypass door. | — | — | SMS-1 | H | cheap | ordinary door / register R (A10) | register | no (stricter) | — |
| SMS-1 D-10 | SME:294 | U5's status route must pass `door="sms"` and its wire. | — | — | U5 (adapters; no maker dispatched) | H | cheap | — | — | no | — |
| SMS-1 D-11 | SME:295 | Order: records 161–171 → DL-1 → SMS-1 → SB-1 → U5. | — | — | L12 records, owed (TS§C3) | H | cheap | cite rulings R / canon only | cite | no | — |
| SMS-1 F-2 | SM:467-475; SME:127-131 | Answered by ruling 171: the case room keys the fate by its recorded reason. SB-1's plan brief is written but was never dispatched. | The operator reads why an email was withheld. | — | SB-1, not dispatched (TS§C "Also standing") | F3 — his word | cheap | (a) key by reason, plus his word R★ / (b) the literal is enough | (a), ruling 171 | no | ruling 171 |
| SMS-1 F-3 | SM:477-480 | DM-1's brownout fork (4828's scope). | — | — | DM-1 | F5 | — | QR C-1a's options | — | — | QR C-1a |
| SMS-1 O-1 | SME:133-136; main `Escalations.tsx:473` | "No one is unreached — every notice's audience has been reached…" renders while recipients are inside an open window (email 60 min; SMS 30 after SMS-1). | Calm only when no person is unconfirmed. | silent ("carried to him in the digest") | NO OWNER | F3 — his seated words (A44-RAT) | cheap | none offered | unchanged | yes — the operator is told nobody is unreached when people are unconfirmed | NR (QR grep "calm" / "No one is unreached" = 0) |
| SMS-1 O-2 | SME:138-140; main `LateDisposition.tsx:110` | The sentence names only email provider acceptance as not reach. | Names both channels. | — | the hand's word queue; no unit | F3 — operator words | cheap | DRAFT redraft | unchanged | partly — incomplete, not false | NR (QR grep "late-disposition" = 0) |
| IF-2 D1 | SC1:391-396; PR-129(2); PR-136; SC5:1317 | Reaper and claimant both skip a locked item; nobody waits on the rail item. | canon's `acknowledged` written by dispatch | PR-129 | IF-2: v5 SAFE (D4688), errata A1 owed; **not in TS§D** | H | cheap | first form R / `acknowledged` (moves journey 4's E\*) | first | partly — a frozen claimant strands its item until its session ends (PR-137 A2) | — |
| IF-2 D2 | SC1:397-401 | Recovery runs inside `_dispatch`, gated on the seam. | Recovery on every campus. | PR-129 1st | IF-2 | H | cheap | (A) inside R — "a campus without a seam recovers nothing" / (B) its own organ (a checker change) | (A) | partly — a seamless campus recovers nothing | — |
| IF-2 D3 | SC1:402-405 | Activation plus the existing `release_deferred`. | — | — | IF-2 | H | cheap | (A) R / (B) `resume_send` | (A) | no | — |
| IF-2 D4 | SC1:406; PS-5/13 | Constants marked PROVISIONAL, entered in the register. | — | — | IF-2 | H | cheap | constants R / `send_policy` rows | constants | no | — |
| IF-2 D6 | SC1:408 | `mark_ambiguous` isolates each row. | — | — | IF-2 | H | cheap | isolate R / one error per race | isolate | no | — |
| IF-2 D7 | SC1:409; SC3:688 | The read lists only what needs a human now. | — | — | IF-2 | H | cheap | now R / full history | now | no | — |
| IF-2 D8 | SC1:410 | The hand creates the register (done under ruling 188). | — | — | done | H | — | — | done | no | — |
| IF-2 D9 | SC5:1324,:1375-1378 | Ordinary, bypass and design doors. | — | — | IF-2 | H | cheap | — | all three | no | — |
| IF-2 D10 | SC2:551-554; PR-187(1); SC5:1325 | Journey 4's four false sentences are corrected in the landing. | — | PR-187 reversed the docketing | IF-2 | H | cheap | docket R / correct | correct | no (the larger road) | — |
| IF-2 D11 | SC2:555-558 | Witnesses in `test_send_deferral`. | — | — | IF-2 | H | — | — | (A) | no | — |
| IF-2 D12 | SC2:559 | The read is named `rail`. | — | — | IF-2 | H | — | — | (A) | no | — |
| IF-2 D13 | SC4:1144-1145; PR-152 | An ended ordinary send returns to `pending_approval` for a fresh signature. | — | — | IF-2 | H | cheap | return R / widened `record_approval` (surfaces keep "approved") | return | no | — |
| IF-2 D14 | SC4:1146 | The ending's page goes in the page lane, at any hour. | — | — | IF-2 | H | cheap | — | — | no | — |
| IF-2 D15 | SC4:1147 | One count for "shown" and "ended" (crash reaps count). | — | — | IF-2 (fork §8.3) | H | cheap | — | one | no | — |
| IF-2 D16 | SC4:1148 | `_release` does not count a freeze or cap that moved since the claim. | — | — | IF-2 | H | cheap | — | cure | no | — |
| IF-2 D17 | SC4:1149; SC5:946-976; PR-182 | The ending is sealed `notice.send_ended`; its 807-byte cell is enacted in the unit. | — | — | IF-2 | H — ruling 151 delegates the cell; he strikes after | cheap | reuse `notice.updated` / new literal R / no move | new literal | no | ruling 151 |
| IF-2 D18 | SC5:17,:1333 | The ended-confession flag rides `Confession.send_ended`. | — | — | IF-2 | H | cheap | — | A1 | no | — |
| IF-2 D19 | SC5:43-45,:1334 | The Delivery panel renders nothing for an ended confession; the kicker shows raw `send_ended`. | A seated sentence: the apology was ended and a human goes to each person. | plan (PR-186's "adds no element") | IF-2 | H (the words are F3) | cheap | raw word / nothing R | nothing | partly — the operator gets a raw word, no sentence | — |
| IF-2 D20 | SC5:13-14,:1335,:1392-1396 | The Holds slot reads `obligation · send_ended`, marked, with no act; the withdraw has no screen. | The operator can release the hold from the screen. | plan | U4 → SC-3 (PROGRAM:711) | H (147 lock) | cheap | — | no act | partly — the withdraw is API-only | — |
| IF-2 D21 | SC5:20,:1336 | Plain INSERT for ended-send tasks. | — | — | IF-2 | H | — | — | — | no | — |
| IF-2 D22 | SC5:21,:1337 | Per-candidate isolation (id and type, never the sentence). | — | — | IF-2 | H | — | — | — | no | — |
| IF-2 D23 | SC5:19,:1338 | Harmed set first; no unreachable runtime assertion. | — | — | IF-2 | H | — | — | — | no | — |
| IF-2 E-26 | SC5:827,:1339; PR-137(1) | No per-step lock-wait cure; a frozen peer can stall a healthy worker's beat. | A bound on every worker lock wait. | PR-137 (the door's 2nd option) | RS-2 (PROGRAM:729, "plans first"); **not in TS§D** | H (the idle-in-transaction limit is his, PR-137) | cheap | per-step / class cure later R | later | partly — a stalled beat delays every organ | — |
| IF-2 F-1 | SC1:417-425; SC3:698-719 | Ruled: end visibly, page, fresh approval. | — | — | IF-2 | — | — | (a) show / (b) end + page ★ (canon's letter) / (c) page, never end (the planner's 1st) | (b), ruling 130 | no | ruling 130 |
| IF-2 F-2 | SC3:721-747 | Ruled, but unbuilt: main still drops an ordinary person whose only leg is ambiguous "PERMANENTLY" (`restore_reach.py:98`). | — | — | IF-2 | — | — | (a) borrowed word / (b) nobody / (c) new word | (c)+(a), ruling 131 | no (ruled) | ruling 131 |
| IF-2 F-3 | SC3:749-767; SC5:1398 | The rail read is API-only; its words are unseated. | An operator screen with seated words. | plan default | SC-3 (PROGRAM:711) | H for the screen; F3 for the words | cheap | (a) seat words R / (b) raw / (c) API-only | (c) meanwhile | partly — stuck sends are invisible without an API client | NR (not among §8's seven; T-4780 row 16) |
| IF-2 F-4(v4) | SC4:1173-1181 | Superseded: a human goes; a new correction is needed. | — | — | IF-2 | — | — | (a) as built / (b) machine withdraw / (c) re-confess | ruling 154 | no | ruling 154 |
| IF-2 §8.1 | SC5:1408-1415 | Five DRAFT sentences; surfaces and pages render raw. | Seated words. | — | IF-2 | F3 | cheap | seat R / strike | raw meanwhile | partly — people read raw machine words | QR-D |
| IF-2 §8.2 | SC5:805-819,:1416-1418 | 3 and 1,800 s ratified provisional; 60 s ("unknown") and 30 s (grace) unratified. | All four ratified. | — | IF-2 | ruling 72 makes them his | cheap | ratify / name others | 3/1800 (ruling 190) | no | ruling 190 (two); QR-D (rest) |
| IF-2 §8.3 | SC5:1419-1423 | Built (a): a dead worker's claim counts toward ending an approved send. | — | — | IF-2 | F? — a reading of his ruling 130's words ("refused again and again at re-validation") | cheap | (a) one count R (canon §5.7) / (b) re-validation only — a crash loop is never ended or paged | (a) meanwhile | no | QR-D |
| IF-2 §8.4 | SC5:833-838,:1424-1432 | Meanwhile (a): a reopened card is held for ever. Road 2 (an apology that expired unsent) tasks nobody (driven twice). | Every harmed person reached; the card released by a named human's sealed act. | plan meanwhile | IF-2 plus an unnamed later unit | F1 — the correction law and canon §5.9's row (ruling 95) | cheap now | (a) accept / (b) complete when tasks resolved (road 1 only) / (c) supersede by name ★R (both roads) | (a) | yes — road 2's harmed residents are never reached | QR-D |
| IF-2 §8.5 | SC5:1433-1437; main `confession.py:183-186` | Harmed people's tasks open `high_need = false`; a most-at-risk harmed person is not paged. | Need computed for named-harm people as for everyone. | plan meanwhile | IF-2 plus "its own unit" (none named) | F? — reading of ruling 4's most-at-risk clause | cheap | compute R / keep / all harmed high-need | keep | yes — a most-at-risk harmed person waits as ordinary | QR-D |
| IF-2 §8.6 | SC5:1438-1440; main `CaseRoom.tsx:352` | His drawn "The correction reaches the same audience through the same machinery." renders on an ended apology. | Withheld there, with the tie kept. | plan meanwhile | IF-2 | F3 — his ratified fragment | cheap | withhold R / keep, declared | keep | yes — the operator reads a false sentence | QR-D |
| IF-2 §8.7 | SC5:1441 | Two changed screens go to his weekly lock. | — | — | IF-2 | F3 (ruling 147) | cheap | — | — | no | ruling 147 |
| IF-2 C-A2 | SC5:828 | A strand whose case token was revoked, with none live, rests unlisted. | Listed. | plan | LK-3 (PROGRAM:453) | H | cheap | — | named | no (unreachable: no writer of `revoked_at`) | — |
| RA-1 D-1 | RAE:511 | The organ runs inside `_sweep`, first, with its own catch. | — | — | RA-1: built `767a9d41`, ordinary door owed (TS§C8) | H | costly (built) | inside R / new organ (re-binding) | inside | no | — |
| RA-1 D-2 | RAE:512,:241 | One digest column remembers only the last delta (D, D′, D re-parks). | — | — | RA-1 | H | costly | column R / table | column | no | — |
| RA-1 D-3 | RAE:513 | Seeds stored on `impact_snapshots.seeds`. | — | — | RA-1 | H | costly | column R / payload key (export) | column | no | — |
| RA-1 D-4 | RAE:514 | B = `_signed_audience` members. | — | — | RA-1 | H | costly | R / `_approved_people` | R | no | — |
| RA-1 D-5 | RAE:515; D4774R A5 | Private imports; `audience_delta.py`'s "unused" header becomes partly false. | — | — | RA-1 | H | cheap | as is R / public names | as is | no | — |
| RA-1 D-6 | RAE:516 | No statespec model action for the park. | — | — | RA-1 | H | cheap | none R / `audience_park` | none | no | — |
| RA-1 D-7 | RAE:517 | `NO_MAGNITUDE_SEEDS.why` is amended. | — | — | RA-1 | H | — | — | R | no | — |
| RA-1 D-8 | RAE:518 | No per-beat bound (0.14 s at 10 notices). | — | — | RA-1 | H | cheap | none R / courtesy bound | none | no (scale unmeasured, RAE:673) | — |
| RA-1 D-9 | RAE:519 | Base r17, or `main` after r17. | — | — | RA-1 | H | — | — | — | no | — |
| RA-1 D-10 | RAE:301-302,:520 | The surface comes after the core; until then TaskRow's kicker "the clock noticed silence" is false for a park. | A true kicker at landing. | plan | RA-1 U-S, unbuilt | H (147) | cheap | after R / same landing | after | partly — the operator reads a wrong reason meanwhile | — |
| RA-1 D-11 | RAE:521 | W4 kept. | — | — | RA-1 | H | — | — | keep | no | — |
| RA-1 D-12 | RAE:105,:522 | Reads nothing on a non-synthetic tenant until §10 access logging is ON. | The comparison runs on every campus, with access logging built. | the hand's choice | NO OWNER for §10 access logging (T2→T3, his gate) | H (F-1 is his) | cheap | enclosure R / rely on T2→T3 | enclosure | partly — on a real campus no change is ever seen or parked | — |
| RA-1 D-13 | RAE:226-232,:523 | The AU-2 coupling is named only; AU-2c carries C (AUE E-4). | — | — | AU-2c | H | cheap | name R / refusal predicate now | name | no | — |
| RA-1 D-14 | RAE:524 | One copy of row 6's numbers. | — | — | RA-1 | H | — | — | reuse | no | — |
| RA-1 D-15 | RAE:133,:525 | Unkeyed sha256 over member refs: "enumerable", on no shred clock. | A keyed digest, or one reached by a shred path. | plan | NO OWNER (membership shred clock unbuilt) | F? — person-derived data with no erasure path | costly (built) | unkeyed R / keyed (new key custody) | unkeyed | partly — a person's membership change leaves an unerasable trace | — |
| RA-1 D-16 | RAE:526; PS-9 | The record step yields after 250 ms (provisional). | — | — | RA-1 | H (PS-9) | cheap | 250 R / 100 ms | 250 | no | — |
| RA-1 F-1 | RAE:534-556 | Counts only, plus the enclosure, built as the hand's choice after his "[No preference]". | The answering human sees who changed and can reach them. | the hand | RA-1 | F5 — who may see membership changes | cheap | (1) enclosure + counts R / (2) all tenants / (3) full lists ★ | (1) | partly — the human cannot see whom the change concerns | NR as amended ("goes back to him in the next digest", RAE:556; QR names only RA-1 F-3/F-4) |
| RA-1 F-2a | RAE:560-562 | Ruled: a within-guard addition is recorded and nothing is sent; the ride is ordered (ruling 185). | — | — | AR-1 (refused, TS§C15) | — | — | record + row R / park | ruling 175 | no | ruling 175 |
| RA-1 F-2b | RAE:564-574 | Within-guard departures are recorded; nobody is asked; canon's ratification queue is unbuilt. | Canon's "proposed narrowing queued for operator ratification". | plan | NO OWNER | F1 — departs canon §5.5's letter | cheap | (1) record + name the queue R / (2) park every departure ★ | (1) | partly — a departure is never reviewed (nothing is applied) | NR |
| RA-1 F-3 | RAE:576-582 | The G-A14-a row words are drafted. | — | — | RA-1 | F3 (ruling 175) | cheap | reword R / keep | — | no | QR-D |
| RA-1 F-4 | RAE:584-592 | Five DRAFT words; Holds renders the kind raw. | Seated. | — | RA-1 U-S | F3 | cheap | — | raw | partly | QR-D |
| RA-1 F-5 | RAE:594-596 | A park pages after hours (arm 1), the hand's choice. | — | the hand | RA-1 | F? — his "no preference" | cheap | page / no page | page | no | "[No preference]" (rulings file :390) |
| RA-1 F-6 | RAE:598-600 | Pre-flight changes are uncovered until the fence learns the band (G-21). | Covered before the notice flies. | plan | NO OWNER (`G-21`: 0 hits in PROGRAM and in main's ledger) | F? | cheap | information | — | partly | NR |
| RA-1 F-7 | RAE:602-619 | Ruled: per direction on \|B\|; n = 0 parks any addition. | — | — | RA-1 | — | — | per direction R / gross churn | (1), ruling 178 | no | ruling 178 |
| AR-1 D-1 | AR:461 | The ride runs inside RA-1's record transaction. | — | — | AR-1: plan REFUSED (D4822 B1), errata owed (TS§C15) | H | cheap | R / separate step | R | no | — |
| AR-1 D-2 | AR:462 | Queued rows driven by `release_deferred`. | — | — | AR-1 | H | cheap | R / new outbox type | R | no | — |
| AR-1 D-3 | AR:463 | Extract the mint law from `run_send`. | — | — | AR-1 | H | cheap | R / second copy | R | no | — |
| AR-1 D-4 | AR:464 | Three rider columns on `delivery_projections` (need and person kept out of the export). | — | — | AR-1 | H | cheap | R / new table / chain-read rejected | R | no | — |
| AR-1 D-5 | AR:465 | Digest anchored in `approvals`. | — | — | AR-1 | H | cheap | R / payload key | R | no | — |
| AR-1 D-6 | AR:466 | Anchor checked in `load_addition_policy`. | — | — | AR-1 | H | cheap | R / in `load_token` | R | no | — |
| AR-1 D-7 | AR:467; D4822 A6 | No drive-time revocation check; the token's revocation term is unchecked at the ride. | — | — | LK-3 | H | cheap | not built R / new `why` | not built | no (no writer of `revoked_at`) | — |
| AR-1 D-8 | AR:468; D4822 A7 | Riders counted against the cap in the hold check; a lowered cap stops the signed people's held rows too. | — | — | AR-1 | H | cheap | R / ride-only check | R | no | — |
| AR-1 D-9 | AR:469 | New task kind `addition_ride_parked`. | — | — | AR-1 | H | — | — | R | no | — |
| AR-1 D-10 | AR:470 | Witnesses in `test_living_audience.py`. | — | — | AR-1 | H | — | — | R | no | — |
| AR-1 D-11 | AR:471 | `delivery_ride_is_whole` kept as an unwitnessed belt. | — | — | AR-1 | H | — | — | keep | no | — |
| AR-1 D-12 | AR:472 | Rider channels = the notice's existing row channels. | — | — | AR-1 | H | — | R / seal dict | R | no (not stated) | — |
| AR-1 D-13 | AR:473 | Seal actor is RA-1's. | — | — | AR-1 | H | — | — | R | no | — |
| AR-1 D-14 | AR:474 | Ordinary and bypass doors. | — | — | AR-1 | H | — | R / ordinary only | R | no | — |
| AR-1 F-1 | AR:482-486 | Meanwhile (1): the policy lives as long as the notice. | — | — | AR-1 | H — canon's "while a notice is notice_active" | cheap | (1) with the notice R / (2) 72 h / (3) the approver sets it ★ | (1) | no | QR-G |
| AR-1 F-2 | AR:488-493 | Riders are re-notified by correction (G-21 unbuilt). | — | — | AR-1; G-21 has no owner | F1 — correction revision | cheap | (1) R / (2) a late joiner re-touches the approver ★ / (3) preface (refused, D-086) | (1) | no | QR-G |
| AR-1 F-3 | AR:495-498 | The notice's class decides; a declared high-need rider of a routine notice waits until 07:00. | A declared high-need person is never held. | plan | AR-1 | F1 — a canon cell | cheap | (1) class R / (2) never held ★ / (3) riders only | (1) | partly | QR-G |
| AR-1 F-4 | AR:500-502 | Row words for the moved row. | — | — | AR-1 | F3 (ruling 175) | cheap | (1) RED now R / (2) at landing | — | no | QR-G |
| AR-1 F-5 | AR:504-508; D4822 A9 | Built (1): past the E9.2 cap the whole batch parks, counts only; the human does not see who. | Each owed person gets a last-inch task with a true reason. | plan default, although (2) is its R | AR-1 | H mechanism (rulings 131/183's shape); F3 for the new reason word | cheap | (1) park, counts / (2) per-person tasks ★R / (3) E9.2's second approval | (1) meanwhile | yes — people owed the notice past the cap are unseen and unreached | QR-G |
| AR-1 F-6 | AR:510-513; D4822 A9 | Meanwhile the approver is shown nothing of the authority the click mints (the line is null). | The policy's terms in the view he signs. | plan | AR-1 / LK-1 | F3 | cheap | (1) DRAFT line R / (2) terms in LK-1's view ★ / (3) a second gesture | (1) | yes — authority over future riders is signed unseen | QR-G |
| AR-1 F-7 | AR:515-518 | SEC-7's identity-diff threshold is unbuilt; the enclosure holds it. | Full SEC-7. | plan | T2→T3 gate (his) | F? — a real-campus guard and its value (ruling 72) | cheap | (1) named unbuilt R / (2) provisional value / (3) full SEC-7 ★ | (1) | partly — no identity-diff guard on a real campus | QR-G |
| AR-1 F-8 | AR:520-522 | Built (1): each rider seal carries `member_ref` into the permanent export. | A delivery-row reference keeps person↔place out of the export. | plan default, although (2) is its R | AR-1 | F4 — the chain is permanent; F1 — departs canon's letter | irreversible for a person once sealed | (1) canon's letter / (2) row ref R | (1) built | yes — a rider's person↔place pair is exported for ever | QR-G |
| AR-1 A4 | D4822 A4 | A refused ride leaves no chain record. | The refusal is sealed. | — | AR-1 errata | H | cheap | seal key / name the gap | owed | partly | QR-G |
| AR-1 A8 | D4822 A8 | A margin-only newcomer can ride on a declined notice once AU-2c lands. | A declined margin stays out. | — | AU-2c | H | cheap | — | owed | partly | QR-G |
| AR-1 A10 | D4822 A10 | A re-entering withdrawn member is never ridden or tasked; additions in a parked delta never ride after a human answers. | Each such person reaches a named human. | silent | NO OWNER (the door asks only that costs be stated) | F? | cheap | — | unaddressed | yes — people who joined in a large wave are never told by that notice | NR (Batch G names A4 and A8 only) |
| AU-2 D-1 | AU:331 | No candidate rule rows ship; until he ratifies F-1, no class gets doubt expansion. | — | — | AU-2c waits on F-1 | H | cheap | none R / BUILD_AUTHORED rows | none | partly — every margin is untold until his word | — |
| AU-2 D-2 | AU:332 | Scalars are code constants quoting §7d. | — | — | AU-2 | H | — | R / `send_policy` rows | R | no | — |
| AU-2 D-3 | AU:333; AUE:302-304 | `newest_leaf` returns None and never raises. | — | — | AU-2 | H | — | — | R | no | — |
| AU-2 D-4 | AU:334; AUE:164-167 | New words `impact.margin_ratified` and `impact.margin_declined`. | — | — | AU-2d | H (words F3) | cheap | reuse R / new words | new (2nd) | no (the larger road) | — |
| AU-2 D-5 | AU:335; AUE:186-188,:396-398 | `artifact_hash` unchanged; the guard waits for the folded event (one beat). | — | — | AU-2d | H | cheap | R / decision in the artifact | R | no | — |
| AU-2 D-6 | AU:336 | Module `test_who_else_is_told`. | — | — | AU-2 | H | — | — | R | no | — |
| AU-2 D-7 | AU:337; AUE:306 | AU-2d owns the census and register. | — | — | AU-2d | H | — | — | replaced | no | — |
| AU-2 D-8 | AU:338; AUE:359 | One doubt hop from the certain set, sealed `hops:1`. | — | plan | AU-2c | F? — bounds who is told; F-10 drafts it into canon | cheap | engine rule R / per-row column | rule | partly — people two doubt hops away are never included | via QR-E-8 (canon text) |
| AU-2 D-9 | AU:339 | Composite version string. | — | — | AU-2 | H | — | — | R | no | — |
| AU-2 D-10 | AU:340 | The hop count is always recorded. | — | — | AU-2 | H | — | — | R | no | — |
| AU-2 D-11 | AUE:307 | Stale assessments refreshed in `_sweep`. | — | — | AU-2b | H | cheap | `_sweep` R / IF-2's step | R | no | — |
| AU-2 F-1 | AUE:313-318 | Unanswered; AU-2c waits. | All 36 classes ruled, with `stale_policy` and traces. | — | AU-2c | F1 — his walled lane (ruling 156) | cheap | (1) ratify the hand's draft R / (2) publish the founder-lane table ★ / (3) two canon rows only | — | — | QR-E-1 |
| AU-2 F-2 | AUE:319-321 | Unanswered. | Route declarers are told when any segment closes. | — | AU-2c | F1 | cheap | (1) ratify ★R / (2) defer | — | — | QR-E-2 |
| AU-2 F-3 | AU:372-375 | Ruled W: the notice waits for the approval act; an approver under time pressure is pushed toward a decline. | — | — | AU-2d | — | — | W R / P | W, ruling 179 | partly (as ruled) | ruling 179 |
| AU-2 F-4 | AUE:323-326 | Unanswered. | — | — | AU-2d | F1 — canon cell ARCH:705-707 | cheap | (1) mirror count R / (2) declared population ★ / (3) C + M | — | — | QR-E-3 |
| AU-2 F-5 | AU:379; AUE:327-329 | Default (2): the reporter cannot be asked on cards that have a margin. | The reporter can still be asked. | plan default | AU-2 | F1 — a reading of D-058 | cheap | (1) ★R it does not count / (2) the letter | (2) meanwhile | yes | QR-E-4 |
| AU-2 F-6 | AU:381; AUE:330-332 | Default (2): high-need people in a parked margin may be declined. | Never parked or declined. | plan default | AU-2d | F5 | cheap | (1) ★R / (2) the letter | (2) meanwhile | yes — a rushed decline leaves the most at-risk untold | QR-E-5 |
| AU-2 F-7 | AUE:333-346; D4791 B3 | Unanswered; AU-2a is not built, so today an unobserved departure on a stale record still narrows the audience. | No stale departure silently narrows; nobody is stranded by the cap. | — | AU-2a waits | F5 | cheap | (1) A cap-protect R / B E9.2 second approval ★ / C / D / E; (2)(i) outside ★R / (ii) inside; (3)(c) R / (b) unbounded ★ / (a) S-1 | — | yes today — canon's "a day-old departure list may never silently narrow" is unmet | QR-E-6 |
| AU-2 F-8 | AU:388 | Closed: 48 h provisional. | — | — | — | — | — | — | ruling 192 | no | ruling 192 |
| AU-2 F-9 | AUE:348-355 | DRAFT words. | Seated. | — | AU-2d | F3 | cheap | — | — | — | QR-E-7 |
| AU-2 F-10 | AUE:356-361 | Canon texts drafted before → after. | — | — | AU-2 | F1 | cheap | — | — | — | QR-E-8 |
| AU-2 F-11 | AUE:362-366 | Built as ruled: a declined person gets no notice, no appeal, no decay. | Notice, appeal and decay legs. | plan meanwhile | AU-2d plus the member units | F1 — `3_Engineering.md:2173` (sealed §18) | cheap | (1) ★R add the legs / (2) §18 precedent row / (3) co-sign | decline as ruled | yes — declined people are never told they were left out | QR-E-9 |
| LK D-1 | LK:653-657 | A pre-token approval is refused at the wire, counted, and ended by IF-2. | — | — | LK-1/2: plan SAFE (D4771), errata never saved, fresh door owed (TS§B3) | H (ruling 163) | cheap | (a) wire R / (b) claim (strands for ever) / (c) immediate end | (a) | partly — the audience waits ~30 min plus beats, versus (c) | — |
| LK D-2 | LK:658-660 | The token is loaded at the fence and the hold check only. | — | — | LK-2 | H | — | (a) R / (b) | (a) | no | — |
| LK D-3 | LK:662-664 | No per-item re-validation under a token lock. | — | — | LK-3 | H | cheap | (a) not built R / (b) | (a) | no (no writer) | — |
| LK D-4 | LK:665-667 | Lineage lock in `locking.py`. | — | — | LK-1 | H | — | — | (a) | no | — |
| LK D-5 | LK:668-670; D4771 A17 | The review GET takes lineage, card and notice locks (write-strength). | — | — | LK-1 | H | cheap | (a) R / (b) RR snapshot | (a) | no | — |
| LK D-6 | LK:671-673 | All pending dockets re-derived under the parser (one copy definition). | — | — | LK-1 | H | cheap | (a) R / (b) → F-4 | (a) | no | — |
| LK D-7 | LK:674-676 | Ordinary door plus the wire-path second door. | — | — | LK-2 | H | — | — | (a) | no | — |
| LK D-8 | LK:677-680 | Cause-neutral 409 sentence. | — | — | LK-1 | H (words F3) | cheap | (a) R / (b) G-1's | (a) | no | QR-D (via F-3) |
| LK D-9 | LK:681-683 | Witnesses in existing modules. | — | — | LK | H | — | — | (a) | no | — |
| LK D-10 | LK:684-686 | Three makers, one landing. | — | — | LK-1 | H | — | — | (a) | no | — |
| LK F-1 | LK:694-699; D4771 A11 | Conditional: default is the design door's no-mark; the door asks for 1st/2nd recommendations. | — | — | LK-1 | F3 / F1 (his D10 set) | cheap | catalog routine / widen `_FOUNDER_D10` / off the ruled surface | — | — | QR-D |
| LK F-2 | LK:700; D4771 A13 | Held rows of a pre-token send already in flight are refused at release (hand's default after "[No preference]"). | — | the hand | LK-2 | H — ruling 163's letter | cheap | (1) refuse R / (2) let it finish | (1) | partly — those people wait for re-approval | "[No preference]" (rulings file :390) |
| LK F-3 | LK:701-707 | Server sentences, plus one case-room draft (null). | Seated. | — | LK | F3 | cheap | — | — | — | QR-D |
| LK F-4 | LK:708 | Live only under D-6(b). | — | — | — | — | — | — | not live | no | — |
| LK canon | LK:709 | AS BUILT note for §5.6 lock 1, drafted. | — | — | LK-2 | F1 (ruling 95 digest) | cheap | — | — | — | NR (not in QR) |
| LA-1 D-1 | LA:386-388 | New `spine.member_languages` table. | — | — | LA-1: SAFE (D4821), errata owed (TS§C14) | H | cheap | R / column on contacts | R | no | — |
| LA-1 D-2 | LA:389-391 | Language column on `notice_templates`. | — | — | LA-1 | H | — | R / variants table | R | no | — |
| LA-1 D-3 | LA:392 | `DEFAULT 'en'` kept. | — | — | LA-1 | H | — | — | R | no | — |
| LA-1 D-4 | LA:393 | Conditional hash fields. | — | — | LA-1 | H | — | R / mandatory | R | no | — |
| LA-1 D-5 | LA:394 | Language frozen at the mint (residual R-1). | Chosen at the drive. | plan | LA-1 | H | cheap | mint R / drive | mint | partly — a language change after the mint is not followed | — |
| LA-1 D-6 | LA:395; D4821 A7 | The DRAFT mark binds only on a synthetic tenant; on a real campus a no-variant reader is recorded as `english`. | A distinct class for "English because none exists". | plan | LA-1 | H (mark is F3) | cheap | enclosure R / none | enclosure | partly — the operator cannot see who got English instead | — |
| LA-1 D-7 | LA:396 | Every ratified variant is bound. | — | — | LA-1 | H | — | R / audience's languages | R | no | — |
| LA-1 D-8 | LA:397; D4821 A1 | Refuse the approval on a broken variant; the door says this is the wrong sole guard; the hand takes A1 (a)+(b)+(c) (TS§C14). | Slot equality plus a corpus witness; skip over block. | — | LA-1 errata | H | cheap | refuse R / skip | cure taken | no (cured toward the person) | — |
| LA-1 D-9 | LA:398 | `release_in_force` keyed on English rows. | — | — | LA-1 | H | — | — | R | no | — |
| LA-1 D-10 | LA:399 | Module name. | — | — | LA-1 | H | — | — | R | no | — |
| LA-1 D-11 | LA:136-137,:400 | LA-1 builds no writer; no production path puts a language on the record. | The roster and the member declare it. | plan (YAGNI) | SIS adapter (SC-P2.sis, unbuilt) / MB-2 | H | cheap | none R / helper | none | partly — in Phase 1 only fixture members have a language | — |
| LA-1 D-12 | LA:401 | One landing, three doors. | — | — | LA-1 | H | — | — | R | no | — |
| LA-1 F-1 | LA:407-415 | Buildable (1): `es-MX` is refused at rest; the member becomes "unknown". | — | — | LA-1 | H — engineering of a vocabulary under ruling 187 | cheap | (1) subtag+script R / (2) BCP 47 lookup ★ / (3) closed set | (1) | partly | QR-F |
| LA-1 F-2 | LA:417-423 | The DRAFT mark is English, after the body. | The mark in the reader's language. | — | LA-1 | F3 | cheap | (1) R / (2) first / (3) in their language ★ | (1) | partly — a reader of no English cannot read the mark (D4821 A9) | QR-F |
| LA-1 F-3 | LA:425-431 | Unknown → English, unmarked; nobody is asked. | The member is asked at the record door. | plan | MB-2 (later) | H (mechanism) / F3 (words) | cheap | (1) R / (2) offer / (3) ask ★ | (1) | partly | QR-F |
| LA-1 F-4 | LA:433-441 | No production language until he acts. | — | — | his acts (rulings 141, 187) | F1/F2 | cheap | (1) native review + his ratification ★R / (2) his alone / (3) reviewer | — | — | QR-F |
| LA-1 F-5 | LA:443-449; D4821 A9 | The operator's typed line goes into a variant in English. | Typed and signed per language. | plan | LA-1 | F5 | cheap | (1) R / (2) English marked / (3) per language ★ | (1) | partly — the most action-critical line reaches them in English | QR-F |
| LA-1 F-6 | LA:451-456; D4821 A8 | Language on the delivery row only; frozen, no shred path. | Provable and erasable. | plan | LA-1 | F4/F5 — a permanent national-origin proxy vs proof | costly once landed | (1) row only R / (2) sealed ★ | (1) | partly | QR-F |
| LA-1 A6 | D4821 A6 | Composition counts identify people at small audiences. | Suppressed at `K_THRESHOLD`. | — | LA-1 errata | H (or his under F-6) | cheap | suppress / ask him | owed | partly | QR-F (A6) |
| AO D1 | AO3:641-643 | U1-B after the ride-back's integration. | — | — | IF-6/IF-6b: v5 SAFE (D4701 R4); **not in TS§D** | H | — | R / beside | R | no | — |
| AO D2 | AO3:644-646 | Pin and anchor edits treated as ruling-64 changes. | — | — | IF-6 | H | — | R / maintenance | R | no | — |
| AO D3 | AO3:647-649 | Locks per key. | — | — | IF-6 | H | — | R / per campus | R | no | — |
| AO D4 | AO3:650; AO5:649 | Two CHECKs as unwitnessed belts. | — | — | IF-6 | H | — | R / drop | R | no | — |
| AO D5 | AO4:602-605; PR-153 | Backfill without UPDATE (generated column). | — | — | IF-6 | H | — | R / UPDATE sequence | R | no | — |
| AO D6 | AO4:606-608; AO5:647 | Plain ValueError; `NotYetFinal` arrives with the first caller. | — | — | IF-6 | H | — | R / subclass | R | no | — |
| AO D12 | AO5:256 | The answer is the row as the database held it at K; no retraction field. | — | — | IF-6 | H | — | — | R | no | — |
| AO guard | AO5:650-652 | Isolation guard placed before the session and card guards. | — | — | IF-6 | H | — | first R / second | first | no | — |
| AO v1-D2 | AO1:308-311; T-4780 row 37 | The graph half is out; G-A9-a stays partial. | "What was true" covers graph changes too. | plan | NO OWNER ("tenant activation's work") | H | cheap | out R / card-scoped read | out | partly | — |
| AO v1-D3 | AO1:312 | Rows only; entities with no rows are not named. | — | plan | IF-6 | H | — | rows R / name empties | rows | partly | — |
| AO v1-D5 | AO1:317 | 0051's UNIQUE blocks a correction that changes only `valid_to`. | An end-date correction can be recorded. | plan ("do not touch") | NO OWNER (T-4780 row 37) | H | cheap | out of scope | — | partly — a wrong end date cannot be corrected alone | — |
| AO FF-1 | AO1:325-333 | Ruled: take `btree_gist`; his runbook verify line is owed. | — | — | his act (FA §5) | F2 | cheap | (a) take R / (b) trigger / (c) / (d) defer | (a), ruling 133 | no | ruling 133 |
| AO FF-12 | AO2 (via PR-145); ruling 132 | Ruled: database-stamped belief time. | — | — | IF-6 | — | — | (c) R / (a) | (c), ruling 132 | no | ruling 132 |
| AO FF-2 | AO1:334-336; AO3:637 | Dropped in v3 ("not raised"): the read refuses closed cards. | Closed cards answerable once the access log exists. | silent — dropped | NO OWNER | F? — widens who reads person-location history | cheap | (1) active only R / (2) closed once logged | (1) | yes — the cards "a stranger usually asks about" are unanswerable | NR (T-4780 row 36: 0 hits) |
| AO FF-3 | AO1:337; AO3:637 | Dropped: membership history is not in the export or read by the verifier. | A stranger can verify who was where. | silent — dropped | NO OWNER | F1 (bound verifier, export format) / F4 (permanence) | cheap | "Not planned; it is his" | none | yes — the as-of claim is unverifiable by a stranger | NR |
| AO §10-lines | AO5:635-637; D4701 R4 A5 | Two digest lines drafted; the door measured corrections. | — | — | IF-6 | F3 (his digest) | cheap | — | — | — | NR as a question |
| AO §10-runbook | AO5:629-633 | His verify line, drafted. | — | — | his act | F2 | cheap | — | owed | — | ruling 133; ACTIVATION_SHEET §5 |
| TH-1 D-1 | TH:439-442 | New typed table `chain_checkpoints`. | — | — | TH-1: built `8db17903`, doors owed (TS§C9) | H | costly | R / scope column | R | no | — |
| TH-1 D-2 | TH:443-445 | The floor fires only when neither a card nor the chain verified. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-3 | TH:446-448 | No `--tenant`. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-4 | TH:449-451; D4760 A8; docket 22:38Z | The hand took the 2nd option: walk down from the highest head. | — | — | TH-1 | H | cheap | every row R / walk down | walk down | no | — |
| TH-1 D-5 | TH:452-454 | Only a non-array is UNUSABLE. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-6 | TH:455-457 | W-2 kept. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-7 | TH:458-460 | Strict types. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-8 | TH:461-463 | `chain_head` prefix. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-9 | TH:464-466 | Two register entries. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 D-10 | TH:467-469 | EXPORT_FORMAT says the bundle has no card register. | — | — | TH-1 | H | — | R / omit | R | no (more honest) | — |
| TH-1 D-11 | TH:470-472 | The bypass door answers ruling 123. | — | — | TH-1 | H | — | R | R | no | — |
| TH-1 F-1 | TH:476-484 | Ruled: the held fix lands first; blocked on his permission rule (ruling 194). | — | — | his act, then landing | — | — | (a) R / (b) / (c) | (a), ruling 162 | no | ruling 162 |
| TH-1 F-2 | TH:486 | The public verifier mirror lags the shipped rules. | — | — | PF-5 (PROGRAM:541) | F2 — a network push | cheap | — | — | partly | QR-D |
| TH-1 F-3 | TH:488 | Legacy bundles declare no format version, against canon ARCH:1249-1250. | Every export declares its version. | plan default | TH-1 | H — conforming to canon; the re-binding is the hand's (ruling 123) | cheap | lawful default kept | default | partly | QR-D |
| TH-1 AN-1 | TH:529-535; PS-14 | Named, not built; no code cap (builder 4823: "no ceiling is enforced in code"). | Per-campus batched anchor and a code cap before any real authority. | silent — no plan | NO OWNER (0 hits in PROGRAM and TS) | H | cheap | — | — | partly — activation of real authorities is blocked | — |
| AD D-1 | AD2:554-557; PR-184 | Global insert-only ledger, 100 a day, deployment-wide. Never re-cut for ruling 191 (1,200 a day per campus, two authorities). | Per-campus ceiling sized to the cadence (ruling 191). | PR-184 1st, now stale | U4 (adapters; no maker) | H — conform to ruling 191 | cheap | (A) global R / (B) per campus | (A) | yes at activation — one busy campus spends the deployment's 100; proofs stop until 00:00 UTC | ruling 191 (unreconciled) |
| AD D-2 | AD2:558 | `post_bounded` lives in `notify/provider.py`. | — | — | U1 | H | — | R | R | no | — |
| AD D-3 | AD2:559 | 5xx → ambiguous (sound once IF-2's task exists). | — | — | U1 | H | cheap | R / failed | R | partly — an ambiguous person waits on IF-2, unbuilt | — |
| AD D-4 | AD2:560-562 | SNS certificate fetched from the one host; auto-confirm. | — | — | U5 | H | — | R / pinned PEM | R | no | — |
| AD D-5 | AD2:563 | SignatureVersion "2" only. | — | — | U5 | H | — | R | R | no | — |
| AD D-6 | AD2:564-570 | New routes in one landing, after the stack. | — | — | U5 | H | — | R | R | no | — |
| AD D-7 | AD2:571-576; ADE:263-266 | No provider-published SNS vector; independent validator before the door; hedge kept. | — | — | U5 | H | cheap | — | R | partly (hedged) | — |
| AD D-8 | AD2:577 | U6 after the stack. | — | — | U6 | H | — | R | R | no | — |
| AD D-9 | AD2:578 | Mind live boot line ("prevents nothing"). | — | — | U2 | H | — | R / skip | R | no | — |
| AD D-10 | AD2:579 | Module names. | — | — | U* | H | — | — | R | no | — |
| AD D-11 | AD2:580 | Witness maker ≠ builder. | — | — | U* | H | — | — | R | no | — |
| AD D-12 | AD2:581; ADE:240-242 | One Twilio 429 retry; its "[Q]" quotation is not byte-verified. | — | — | U1 | H | — | R / failed | R | no | — |
| AD D-13 | AD2:582 | The 10 s bound answers the safety line. | — | — | U5 | H | — | R / no bound | R | partly — a slow texter gets only the safety line (the report is still filed) | — |
| AD D-14 | AD2:583 | `run62.sh`'s loader is replaced by a presence check. | — | — | U0 | H | — | R | R | no | — |
| AD D-15 | AD2:584; ADE:276 | 300 s backoff, lost on restart. | — | — | U4 | H | — | R / none | R | no | — |
| AD D-16 | AD2:585-589 | Ledger states. | — | — | the hand | H | — | — | R | no | — |
| AD D-17 | ADE:69-75; docket 17:30:49Z | The carrier-report route is folded into U5. | — | — | U5 | H | — | U5 R / DLR-1 | U5 | no | — |
| AD NB-issuer | AD2:263 | The "issued by Amazon SNS" check is not built. | Built once its form is documented. | plan | NO OWNER | H | cheap | — | named | no | — |
| AD NB-freshness | AD2:272 | No SNS Timestamp freshness refusal. | — | plan | NO OWNER | H | cheap | — | named | no | — |
| AD NB-hardbounce | AD2:272; main `send.py:1564-1573` | Ruling 6's hard-bounce suppression is a "named follow-on"; a hard bounce writes no suppression. | Hard → failed + endpoint suppression (ruling 6). | plan | NO OWNER (PROGRAM 0 hits, TS 0 hits for "bounce") | H — ruling 6 already settles it | cheap | — | none | partly at activation — a dead address is retried each notice | — |
| AD NB-resolver | AD2:179 | Name resolution is bounded only by the OS resolver. | — | — | U1 | H | — | — | named | no | — |
| AD F-1 | AD2:663-667; ADE:320-324 | Unanswered. | — | — | — | F2 | cheap | he runs it R / the hand after his word | — | — | QR-D |
| AD F-2 | AD2:669-674 | Unanswered; built as `ses-sandbox`. | — | — | U3 | F2 | cheap | R / plain "ses" | — | no | QR-D |
| AD F-3 | AD2:676-684; ADE:331-343 | Unanswered; the replay fix is owned by FD-2 (D-09, ruling 196). | — | — | FD-2 / his act | F2 | cheap | (a) real numbers + replay fix R / (b) his phone | — | — | QR-D |
| AD F-4 | AD2:686-693; ADE:345-351 | The 100 is superseded by ruling 191; the counting scope is not re-drafted. | — | — | U4 | H — 191 answered the number | cheap | as drafted R / per campus | — | — | ruling 191 (in effect) |
| AD F-5 | AD2:695-704; ADE:353-362 | The signer tries both; a failing Sectigo stamp waits. | Two authorities that both verify. | — | his | F1/F2 — trust width; (b) touches the verifier | cheap | (a) / (b) / (c) / (d) (sets 139's second authority aside) | — | partly | QR-D |
| AD F-6 | AD2:706-709; ADE:364-375 | Unanswered. | — | — | his | F2 | cheap | he places R / the hand commits | — | — | QR-D |
| AD F-7 | AD2:711-718; ADE:377-384 | The key's presence switches paid runs. | — | — | his | F2 — money | cheap | key + guards R / per-run flag | — | — | QR-D |
| AD F-8 | AD2:720-721; ADE:386-388 | Existing SMS replies and opt-out lines become real words to real people. | Seated before activation. | — | his | F3 | cheap | — | — | — | QR-D |
| AD F-9 | ADE:390-397 | Provisional numbers; PS-9 lists only some. | — | — | his (ruling 72) | F? (ratification) | cheap | — | — | — | QR-D |
| R0 creds | R0:59-65; ADE:263-266 | Three documented example credentials are quoted; KV-A1 is assembled at run time. | — | — | the hand | H | cheap | — | — | no | — |
| R0 not-established | R0:650-697 | e.g. "Which carriers or regions return no DLR (so a message stays `sent`)". | — | silent | NO OWNER | H | cheap | — | — | see "What nobody has named" | — |
| OR D-A1 | OR2:361; OR3:285 | `test_section22_seal.py`. | — | — | OR-1: v3 written, **no door re-check**; not in TS§D | H | — | R | R | no | — |
| OR D-A2 | OR2:362 | Waiver-withheld drives; never claims AC-8 met. | — | — | OR-1 | H | — | R | R | no | — |
| OR D-A3 | OR2:363 | One σ method. | — | — | OR-1 | H | — | R | R | no | — |
| OR D-A4 | OR2:364 | The pin (reds on good news). | — | — | OR-1 | H | — | R | R | no | — |
| OR D-A5 | OR2:365 | Both halves of W2. | — | — | OR-1 | H | — | — | R | no | — |
| OR D-A6 | OR2:366 | Literal `python3`. | — | — | OR-1 | H | — | — | R | no | — |
| OR D-A7 | OR2:367 | The timeout branch is not driven. | — | — | OR-1 | H | — | R | R | partly | — |
| OR D-A8 | OR2:368 | Subprocess copies. | — | — | OR-1 | H | — | R | R | no | — |
| OR D-A9 | OR2:369 | OR-1i lands now. | — | — | OR-1i | H | — | R | R | no (the larger road) | — |
| OR F-A1 | OR3:297-352 | Unanswered: the sealed oracle can read a gate row as passed without its assertions running (a class). | His cure at his slot (P4), plus OR-1i. | — | his | F1 — `evals/run_evals.py` is sealed | cheap | (1) his cure + OR-1i R / (2) accept / (3) dynamic / (4) OR-1i alone | — | — | QR-D |
| CP D-B1 | ORP:566; OR2:479-484 | Eleven axes; U8's zero-tolerance `over_inclusive`, U4's band and degradation are not axes. | Every zero-tolerance class in a matrix. | plan | CP-1: SAFE, **no maker**; not in TS§D | H | cheap | four axes R / + U4 band | first | partly — wrong-recipient errors are not visible as a matrix | — |
| CP D-B2 | ORP:567 | Per run, not per stratum. | — | — | CP-1 | H | — | R | R | partly | — |
| CP D-B3 | ORP:568-572 | Paid fires record no pairs until CP-1b. | — | — | CP-1b | H | — | R | R | partly | — |
| CP D-B4 | ORP:573 | W3 inside the incumbent loop. | — | — | CP-1 | H | — | R | R | no | — |
| CP D-B5 | ORP:574 | Row shape. | — | — | CP-1 | H | — | R | R | no | — |
| CP F-B1 | ORP:578-590; T-4780 row 56 | The code binds the alphabetically first three languages; the fix (CP-1c) is not in PROGRAM. | The campus's named three are bound. | — | his; CP-1c has no owner | F1 — the floor of record | cheap | (i) campus's three (drafted en, es, zh-Hans) R / (ii) largest three / (iii) every language | — | yes — the language floor checks the wrong lanes | QR-D |
| CP F-B2 | ORP:592-597; T-4780 row 57 | A harm-direction miss outside the ZERO_TOLERANCE strata counts only toward 90%. | It fails the grade. | — | his | F1 — floor law | cheap | (i) fail R / (ii) report only | report only | yes — an emergency graded non-emergency can pass | NR (PR-184 named it; QR lists only F-B1) |
| TD D1 | TD:463 | B: template clone in `db_util.py` (one bound file). | — | — | template-DB: built `fd31329c`, 2 refusals, words cure owed (TS§C6) | H | costly | B R / A | B | no | — |
| TD D2 | TD:464-466 | `StandingWorkerReconnects` on clones. | — | — | template-DB | H | — | R | R | no | — |
| TD D3 | TD:467 | Witnesses in `test_gate_shards`. | — | — | template-DB | H | — | R | R | no | — |
| TD D4 | TD:468 | `docker exec`. | — | — | template-DB | H | — | R | R | no | — |
| TD D5 | TD:469 | Fingerprint = measured query; `ALTER SYSTEM` ceiling named. | — | — | template-DB | H | — | R / + `pg_file_settings` | R | partly | — |
| TD D6 | TD:470 | Drop the clone eagerly. | — | — | template-DB | H | — | R | R | no | — |
| TD D7 | TD:471; PR-188(8) | The container is removed at exit only when this process built it. | — | — | template-DB | H | — | leave R / atexit | 2nd, conditional | no | — |
| TD D8 | TD:472 | WAL_LOG. | — | — | template-DB | H | — | R | R | no | — |
| TD D9 | TD:473; D4816; D4817 | Structural guard; four cluster-wide leftovers the old fixture destroyed now survive (doors driven). | — | plan | template-DB cure | H | cheap | structural R / per-clone dump | structural | partly (no person) | — |
| TD D10 | TD:474 | The orchestrator's full oracle is the done-evidence. | — | — | template-DB | H | — | R | R | no | — |
| TD disc-1 | TD:483-486 | `SPINE_SHARDS` 6→8 not asked (sealed). | — | — | his | F1 | cheap | — | not asked | no | not asked by design |
| TD disc-2 | TD:487; TS§C6 | `statespec_shards.py:49-51` says "unconditional docker rm -f" (stale); his sealed file. | — | — | his | F1 | cheap | — | — | no | NR (QR grep "statespec_shards" = 0) |
| AM2 D-1 | G2:463-468 | 0127 amended in place; landed once at L8. | — | — | landed | H | costly | R / new migration | R | no | — |
| AM2 D-2 | G2:469-472 | E-16 kept out. | — | — | RS-1 (PROGRAM:729) | H | — | R | R | no | — |
| AM2 D-3 | G2:473-475 | E-W6's replacement treated as a checker change. | — | — | landed | H | — | R | R | no | — |
| AM2 D-4 | G2:476 | E-17's two clauses. | — | — | landed | H | — | R | R | no | — |
| AM2 D-5 | G2:477-479 | E-21 kept out. | — | — | RS-1 | H | — | R | R | partly | — |
| AM2 D-6 | G2:480 | Placement in the cure class. | — | — | landed | H | — | R | R | no | — |
| AM2 D-7 | G2:481 | Probe legs inside the end-to-end witnesses. | — | — | landed | H | — | R | R | no | — |
| AM2 D-8 | G2:482 | Witnesses after E-W6b. | — | — | landed | H | — | R | R | no | — |
| AM2 D-9 | G2:483 | PR-133(2) words in commit 2. | — | — | landed | H | — | R | R | no | — |
| AM2 F-1 | G2:489-502 | Ruled: a page per transfer. Unbuilt: one lifetime page; re-manualization is not re-paged. | — | — | EM-3 — **unplanned** (QR C-1a; PROGRAM:348; TS 0 hits) | — | cheap | (A) keep R / (B) / (C) / (D) | (C)+(D), ruling 129 | yes until built — a human acting by hand is not told the machine resumed | ruling 129 |
| AM2 F-2 | G2:504 | Flagged ahead: an enclosure at `eh_context` would refuse a human's confirmation on a real campus. | — | — | RS-1 (E-21's unit) | F5 — may an enclosure refuse a human act | cheap | — | — | — | NR |
| LP F(d) | LP:444-447; PR-149(2) | 0127 entered `main` once, at L8. | — | — | done | H | — | (d) R / hold L8 | (d) | no | — |
| LP FF-4 | LP:499-501; PR-149(3); docket 1017 | Contract landed as `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md` (verified on `main`). | — | the hand (reversed its own placement of FF-4) | done | H (his strike) | cheap | (a) R / (b) / (c) | (a) | no | told; PR-149(3) |
| LP R125 | LP:502-504 | Ruled: ruling 125 governs. | — | — | — | — | — | (a) R / (b) | ruling 152 | no | ruling 152 |
| LP mech | LP:406-418; PR-149(7) | Transformed copies; #52 not carried. | — | — | done | H | — | — | R | no | — |
| LP merge | PR-149(5) | Merges by rebase, while §4.6 and `land.sh` say squash; the divergence is named. | — | — | the hand | H | cheap | — | rebase | no | — |
| LP basis | PR-149(6); PR-154(4) | `Landing-Basis: founder 2026-09-30 · ruling 122`. | — | — | done | H | — | — | — | no | — |
| FA-1 | FA:551-557,:777 | Seven of AC-14's twelve lanes are nameable; five sit in a walled file. | Twelve lanes written and reviewed. | — | ruling 156 path; TW-1 | F1 — his lane | cheap | publish / confirm R | — | partly — five languages' writers are untested | ruling 156 governs; not in QR |
| FA-2 | FA:468,:778 | AC-7's 24 journeys, 3 modalities, pairings and 6 profiles are unnamed. | Named, so the audit can be contracted. | — | ruling 156; G-A7-b | F1 | cheap | publish R | — | partly | ruling 156; not in QR |
| FA-3 | FA:779-784 | The auditor cannot reach the product (build machine only). | — | — | his (Q12 deferred, ruling 141) | F2 | cheap | staging / exposure / package / supervised | — | partly | NR |
| FA-4 | FA:785 | Matrix column or CDC scoring not in the audit. | — | — | his | F2 — money/contract | cheap | — | — | partly | NR |
| FA-5 | FA:786 | SES recipient wall. | — | — | his | F2 | cheap | — | — | — | NR (adapters F-2 is adjacent) |
| FA-6 | FA:787 | First real text, even to his phone. | — | — | his | F2 | cheap | — | — | — | QR-D via adapters F-3 |
| FA-7 | FA:788 | GROUNDWORK §6 and DECISIONS:693-694 plan a six-criteria SMS-provider bake-off; rulings name Twilio; nothing settles it. | — | silent | his | F1 — canon | cheap | — | — | — | NR (QR grep "bake" = 0) |
| FA-8 | FA:789 | Timestamp pin custody. | — | — | his | F2 | cheap | tracked / local | — | — | QR-D via adapters F-6 |
| FA-9 | FA:790-793 | What the week-12 key ceremony covers. | — | — | his | F1/F2 | cheap | — | — | — | NR |
| FA-10 | FA:794-799 | Native-speaker contract terms. | — | — | his | F2 | cheap | — | — | — | NR |
| FA-11 | FA:800 | Seven hand-back phrases proposed. | — | — | his | F3 | cheap | adopt / change | — | no | NR |
| FA-12 | FA:801; main `WIRE_GATE_CHECKLIST.md:84` | "$200/mo" breaker unratified; absent from `PROVISIONAL_SETTINGS.md`. | — | silent | his | F2 — money | cheap | confirm / name | — | no | NR |
| FA-13 | main `ACTIVATION_SHEET.md:132,:152` | The sheet says "at most 100 stamps a day"; ruling 191 says 1,200 per campus. | Sheet true to 191. | — | records (L12) | H — words | cheap | — | — | partly — he would ratify a stale number | — |
| FA-14 | FA:78-86 | The sheet orders his acts by likelihood. | — | — | the hand | H | — | — | — | no | — |

## Every D-row where the smaller road stands (the person's loss)

- **SMS-1 D-1** — refusing a carrier's late failure: a person whose delivery is retracted gets no human.
- **SMS-1 D-6** — the 30-minute lapse is never driven in real time (a witness, not a person loss).
- **IF-2 D1** — a frozen claimant strands its item until its session ends.
- **IF-2 D2** — a campus without a seam recovers nothing.
- **IF-2 D19 / D20** — an ended apology shows a raw word, offers no act, and its withdraw is API-only.
- **IF-2 E-26** — a stalled worker beat delays every person's organ.
- **RA-1 D-10** — the operator reads a false kicker until U-S lands.
- **RA-1 D-12** — on a real campus no living-audience change is ever seen.
- **RA-1 D-15** — an unerasable person-derived digest.
- **AR-1 F-5 and F-8** — plan defaults set against their own recommendations: people past the cap are unseen; a person↔place pair goes into the export.
- **AU-2 D-1** — every margin is untold until his F-1 word.
- **AU-2 D-8** — people two doubt hops away are never told.
- **AU-2 F-5 and F-6** — defaults are canon's letter: the reporter cannot be asked; high-need margin people can be declined.
- **LK D-1** — up to ~30 minutes plus beats before a pre-token audience can be re-approved.
- **LA-1 D-5, D-6, D-11** — a stale language after the mint; on a real campus a no-variant reader is recorded as "english"; no production writer of language.
- **AO v1-D2 and v1-D5** — the graph half is unanswered; a `valid_to`-only correction is impossible.
- **CP D-B1** — wrong-recipient errors are not a matrix axis.
- **AD D-1** — a deployment-wide 100-a-day counter, never re-cut to ruling 191.
- **AD D-13** — a slow texter gets only the safety line.

## Every F-row still unanswered

**Truly the founder's (F1–F5, F?):**
- SMS-1 D-1(b) [F5] · O-1 [F3, NR] · O-2 [F3, NR]
- IF-2 §8.1 [F3] · §8.2 (the two unratified) · §8.3 [F?] · §8.4 [F1] · §8.5 [F?] · §8.6 [F3] · F-3's words [F3, NR]
- RA-1 F-1 as amended [F5, NR] · F-2b [F1, NR] · F-3 / F-4 [F3] · F-6 [F?, NR]
- AR-1 F-2 [F1] · F-3 [F1] · F-4 [F3] · F-5's reason word [F3] · F-6 [F3] · F-7 [F?] · F-8 [F4/F1] · A10 [F?, NR]
- AU-2 F-1 / F-2 / F-4 / F-5 / F-10 / F-11 [F1] · F-6 / F-7 [F5] · F-9 [F3] · D-8 [F?]
- LK F-1 [F3/F1] · F-3 [F3] · canon note [F1, NR]
- LA-1 F-2 [F3] · F-4 [F1/F2] · F-5 [F5] · F-6 [F4/F5]
- AO FF-2 [F?, NR] · FF-3 [F1/F4, NR] · §10 lines [F3]
- TH-1 F-2 [F2]
- AD F-1 / F-2 / F-3 / F-5 / F-6 / F-7 [F2] · F-8 [F3] · F-9 [72]
- OR F-A1 [F1] · CP F-B1 [F1] · CP F-B2 [F1, NR]
- AM2 F-2 [F5, NR]
- FA-1, FA-2, FA-7, FA-9 [F1] · FA-3, FA-4, FA-5, FA-6, FA-8, FA-10, FA-12 [F2] · FA-11 [F3]

**Decidable by the hand (H), passed upward out of caution:**
- **AR-1 F-1** — canon's "while notice_active" decides it; (1) tells more people.
- **AR-1 F-5's mechanism** — rulings 131 and 183 already rule "a human goes, under a true word"; only the new word is his.
- **AR-1 A4** — a seal key.
- **LA-1 F-1** — a code CHECK under ruling 187's settled attribute.
- **LA-1 F-3's mechanism** — asking at the record door is a later member unit.
- **RA-1 F-5 and LK F-2** — his "[No preference]"; the hand's defaults stand as presumptions.
- **TH-1 F-3** — canon already requires a format version; the bound-verifier re-binding is the hand's under ruling 123.
- **AD F-4** — ruling 191 answered the number; the counting scope is engineering.
- **AD D-1** — conform the plan to ruling 191.
- **IF-2 F-3's screen** — SC-3; only the words are his.

## Drafted words, verbatim (for seating or striking)

**SMS-1**
- SM:473 — *"not sent — the text reached them first"*. Answered by ruling 171; unrendered until seated.
- SME:140 — *"…and a provider's acceptance on either channel…"*.
- SM:500 (ledger, AC-3) — "a provider's accept is `dispatched` on both channels; only a carrier's (SMS) or recipient MX's (email) report earns `gateway_accepted` (ruling 161)".
- SM:501 (J-3) — "reached by the fake carrier's report the test plays (the library seam until U5)".

**IF-2**
- SC5:1409 — *"nobody can say whether the guidance reached them — the send left and its answer never came back, so the last inch is a human's to walk."*
- SC5:1410 — *"the send to them was ended before it left, and the apology will not go out on that approval — a named human goes to them."*
- SC5:1411 — *"Send ended — it could not go out and waits for a fresh signature."*
- SC5:1412 — *"A send of protective guidance was ended: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. A named human may approve it afresh, or reject it — open the case."*
- SC5:1413 — *"An apology to people our guidance harmed was ended before it went out: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. The law confesses a correction once, so a new apology needs a new correction. A last-inch task is open for each person it was meant for, so that a named human reaches them."*
- SC5:817 — register row.
- SC5:819 — "A send is ended after three counted failures to put it on the wire over at least 1,800 s — both numbers provisional under your ruling 72; refusals at re-validation and claims a dead worker left behind both count."
- SC5:950-963 — canon cell, `send_ended *(minted in 0129 — … actor the system_job notify.dispatch, never a human act)*`, 807 bytes, sha256 `10c4f7d0…`.
- SC5:967-975 — five digest lines (`notice.send_ended`, `outcome_unknown`, `send_ended`, `send_dead_letter`, the withdraw-without-screen line).

**RA-1**
- RAE:562 (ledger, the hand's DRAFT) — "Canon's addition ride (§5.5; the AdditionPolicyToken, §5.6): a within-guard addition to a standing notice's audience receives the current notice under the approval's addition policy — unbuilt (`issue_token` has no production caller; `notice.addition_dispatched` has no producer); witness owed."
- RAE:580 (G-A14-a) — "A standing notice's living audience is compared, by identity, with the audience its approval bound; a change beyond §7d row 6 (more than 5% or more than 25 members, in either direction) parks for a named human, and nothing is sent to the changed audience."
- RAE:588-592:
  - (i) "the audience changed beyond the guard"
  - (ii) "What you did about the changed audience, in your words" / "Hold to answer"
  - (iii) "{added} people now in the affected place were not in the audience you approved; {dropped} are no longer in it. Nothing was sent to them."
  - (iv) "Audience re-checked"
- RAE:207 (sealed cause, read by the verifier) — "observed, not applied: added a, dropped d, against n approved and still owed; guard: more than 1/20 or more than 25 in either direction (GROUNDWORK §7d row 6)". D4774R A4 asks that it be formatted from the seed.

**AR-1**
- AR:333 — "people who joined could not be sent this notice"
- AR:334 — "What you did for the people who joined, in your words"
- AR:335 — "{k} people who joined after you signed were sent this notice"
- AR:336 — "Sent to a person who joined"
- AR:337 — "If someone joins this audience while the notice stands, within the limits you approve, they will receive these same words."
- AR:501 (ledger) — "Canon's addition ride: a within-guard addition to a standing notice receives the signed notice under the AdditionPolicyToken minted at approval and anchored in the approval; each ride seals `notice.addition_dispatched`".
- AR:524 — canon AS BUILT note: "the token is minted in `record_approval`'s transaction, anchored in `approvals.addition_policy_digest`, validated at each ride, and sealed `notice.addition_dispatched{notice_id, policy_ref, member_ref}`".

**AU-2**
- AU:391 — "{c} certain · {d} at the margin · {s} on stale records".
- AU:396 (member) — "You were told because you are listed at a place next to the one affected; when we cannot rule someone out, we include them."
- AUE:350 — "Waiting for your decision · {d} people at the margin ({pct}% of {population} is the ceiling)".
- AUE:351 — "Include them — {d} more people will be told" / "Leave them out — {d} people will not be told by this notice (reason recorded)".
- AUE:352 — "Including them would put this notice over the send cap of {cap}; a second approval is needed and is not built yet. Leave them out to send to {c} people now."
- AUE:353 — `impact.margin_ratified` ("a named human includes the doubt margin beyond the ceiling") and `impact.margin_declined` ("a named human leaves the doubt margin out of this notice, with a reason").
- AUE:357-361 — five canon cells before → after:
  - GROUNDWORK:212-213 "criteria engine v1 (…)" → "criteria engine v2 (… doubt-expansion rules for every issue class, the staleness axis and the ceiling — ruling 166; the fictional rules replaced at the pilot)";
  - GROUNDWORK:371-372;
  - ARCH:418-425 (one doubt hop; the adjacency convention; F-7(3) placeholder);
  - ARCH:705-707;
  - ARCH:431-435.

**LK**
- LK:702 — "This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming."
- LK:703 — "The notice changed while its review was opening. Review it again before approving."
- LK:704 — "This notice is no longer awaiting approval."
- LK:705 — "No sealed assessment exists in this notice's lineage. No approval review is available."
- LK:706 — `NO_CASE_TOKEN` "notice {id}'s approval was recorded before approvals carried a token: it does not send — a named human's fresh approval is the only way on (ruling 163)".
- LK:707 — "This approval was made before approvals carried a token, so it could not send. Review it and sign again to send it."
- LK:709 — canon note: "The epoch fence loads the approval's case token through `load_token` at `proceed_to_wire` and at every held release; an approval without one is refused at the wire (ruling 163)."

**LA-1**
- LA:267 (member mark) — *"This message is in English. We do not have it in your language yet."*
- LA:468 (ledger) — `| SC-P1.member-language | scope | A member's language on the record; the notice composes in it where a ratified template in that language exists, and says plainly when it is English instead (F-002, ruled 2026-07-20; the founder's word of 2026-10-01). The attribute's writers (the roster adapter; the member's own declaration) are not built | — |  | n/a | FORKS.md | RED |`
- LA:473 (canon ARCH:80-83) — "…console i18n is deferred; guidance reaches a member in their recorded language where a ratified template in that language exists, and in English, marked as English, where none does (F-002, ruled 2026-07-20)."
- LA:475 (§5.6) — "A template release carries each ratified language's bodies beside English; a notice is composed for each member from the body in their recorded language when the release carries one, otherwise from English with his mark; the machine never translates."

**As-of**
- AO5:631 (runbook) — "· `btree_gist` extension present (`SELECT extname FROM pg_extension WHERE extname IN ('pgcrypto','btree_gist') ORDER BY 1` returns both)".
- AO5:636 (digest) — "If a change to who-was-where is left half-finished in two-phase commit, questions about 'now' for that campus are refused until someone finishes or cancels it. Our database is set so this cannot happen today."
- AO5:637 (digest) — "Very rarely, two campuses share the marker that says 'a change is still being written'. Then a change at one makes the other's questions about 'now' wait for a retry too. Answers are never wrong because of it — only refused for a moment." D4701 R4 A5 measured both lines as needing correction ("refused while that change is still being written, which nothing yet limits in time").

**TH-1**
- TH:254-257 — stranger-facing verifier lines, which the plan says need no seating (TH:490):
  - "anchored: chain seq 1..3 of campus <campus> at <T3> (chain checkpoint <K3>)"
  - "unverified: chain checkpoint <K> [chain]"
  - "malformed: chain checkpoint row #<i> (checkpoint <K>) [<field>] <defect>"

**Adapters**
- AD2:606-610 — ledger rows G-I-1g, 2g, 3g, 4g, 6g.
- ADE:118-119 — redrafted G-I-1g and G-I-2g.
- ADE:63 — "an SMS the provider took reads `dispatched` (ruling 161, once SMS-1 lands; `gateway_accepted` as built before it). Only the carrier's delivery report, through U5's status route, moves it to `gateway_accepted`, and only that counts as reached."
- ADE:274 — "sectigo asks 15 s between requests; the anchor waits for the next beat".
- AD2:238 — "not sent: the sandbox allows one message per run (ruling 97)".

**0127 amendment 2**
- G2:508 — the wording he reads: "The fake accepted contact 1's referral", never "contact 1 was reached".

**Founder acts**
- FA:800 — his hand-back phrases: "the SES values are in place", "the stamp settings are in place", "the verify line is in", "the key ceremony is done", "the Twilio number is verified", "the real seats exist", "AC-3's twelve are published at…".

**Register entries** (CHECKER_CHANGES; the hand's under rulings 64/89, not seated): OR3:258-265, OR3:354-360, ORP:519-525, TD:522-536, G2:534-547.

## Provisional numbers the plans set that are NOT in `PROVISIONAL_SETTINGS.md`

- **Adapters** (AD2; ADE:390-397, F-9). PS-9 holds only "5.0 / 20.0 / 5.0 / 10.0 / 300 s". Missing:
  - inbound caps of 64 KiB for Twilio (AD2:226) and 1 MiB for SNS (AD2:251);
  - the 64 KiB response read `MAX` (AD2:185);
  - the 1 s pause before the one Twilio 429 retry (AD2:206);
  - Sectigo spacing of 15 s (AD2:278);
  - the SNS certificate fetch at connect 2 s / total 5 s, with a cache of 8 entries (AD2:255);
  - `TSA_DAILY_CEILING = 100` deployment-wide (AD2:285). PS-14 supersedes it with a different scope (per campus, 1,200), and the plan is unchanged.
- **AU-2:** one doubt hop (`hops:1`, AU:338). It is not labelled provisional, but it bounds who is told.
- **RA-1:** `IMPACT_WINDOW = (1 d, 7 d)` is made a shared constant that both the first look and the organ now read (RAE:151). The value is existing; it is not in the register.
- **Founder acts:** the live-model budget breaker of $200/mo (main `WIRE_GATE_CHECKLIST.md:84`; FA:801). Unratified.
- **AR-1:** none under the defaults. F-1(2) would add 72 h (AR:484).
- **Instrument constants, not labelled provisional:**
  - OR-1's `timeout=120` per drive (OR3:186);
  - IF-2 v5's SLA references of 30/240 min, which are existing values (SC5:830).
- **Plans that set none:** SMS-1, LK, LA-1, as-of, TH-1, template-DB, 0127-am2. TH-1's ≤5,760 a day is PS-11. IF-2's 60 s and 30 s are in PS-5.

## The ones that matter most

1. **IF-2 is SAFE (plan v5) but has no place in the restore point's order** (TS§D has 0 lines that schedule it). Until it lands:
   - main drops an ordinary person whose only send is ambiguous "PERMANENTLY" (`restore_reach.py:98`);
   - a send refused again and again is never ended or paged.
2. **IF-2 §8.4, road 2:** harmed residents of an apology that expired unsent are never tasked, and the card never closes (driven twice, D4688 RECHECK-V5).
3. **Ruling 183's HR-1 has no plan and no slot** (TS 0 hits). Harmed people held as `never_sent` / `no_last_inch` are still untasked on main (`correction.py:191`).
4. **IF-2 §8.5:** a harmed person in the most-at-risk class gets an ordinary task and no page (`confession.py:183-186`).
5. **AU-2 F-7 (AU-2a unbuilt):** today a stale, unobserved departure still narrows the audience. A person still living there is not told, against canon's "a day-old departure list may never silently narrow".
6. **AU-2 F-11:** people declined at signing are told nothing and have no appeal. Ruling 179 is built without its Judgment legs.
7. **AR-1 F-5 (default (1)):** people owed a standing notice past the cap are counted, never shown, never tasked.
8. **AR-1 A10:** people who joined in a delta that parked are never told after a human answers. A withdrawn member who re-enters is never ridden. NO OWNER.
9. **AR-1 F-8 (default (1)):** each rider's `member_ref` enters the permanent, exported chain — person↔place for ever, irreversible once sealed.
10. **IF-2 §8.6 and SMS-1 O-1:** operators read his own sentences where they are false. "The correction reaches the same audience…" shows on an ended apology. "No one is unreached" shows while people sit inside open windows. O-1 is reserved nowhere.
11. **AD D-1 vs ruling 191, plus the landed activation sheet** (`ACTIVATION_SHEET.md:132,152` still "100 a day"). At activation one busy campus would exhaust a deployment-wide 100 and every campus's proof would stop until midnight UTC.
12. **AM2 F-1 → ruling 129 → EM-3 unplanned:** a desk human acting by hand is not told the machine resumed, and a re-manualized emergency is not re-paged.
13. **CP F-B1 / F-B2:** the emergency floor's language leg checks the alphabetically first three languages, and an emergency mis-graded outside the zero-tolerance strata can still pass. F-B2 is reserved nowhere.
14. **LA-1:** today every member reads English, unmarked. On a real campus D-6 records a no-variant reader as "english", so nobody can see who got English instead (D4821 A7).
15. **AO FF-2 / FF-3 (dropped, NR):** the as-of read refuses the closed cards a stranger usually asks about, and no stranger can verify who was where.

## What nobody has named

- **The restore point's order (TS§D) schedules none of** IF-2, IF-6/IF-6b (as-of), the adapters U0–U4/U6, OR-1/OR-1i, CP-1, EM-3, HR-1, FZ-1, AN-1, VF-1, DL-2 or RS-2 (E-26). By `grep -o` over TS (handoff note lines ≥131), each of IF-6, as-of, U0, U6, OR-1, CP-1, EM-3, HR-1, FZ-1, AN-1, VF-1, DL-2, E-26, PF-1 and MD-1 has 0 hits. IF-2, LK-1 and LK-2 appear only as dependencies. Several of these are SAFE plans with no next act and no agent.
- **Carriers that never send a delivery report** ("Which carriers or regions return no DLR (so a message stays `sent`)", R0:650-697) are not established. Under ruling 161, every text to such a person reads unreached at 30 minutes, for ever: a task each time, and a page if high-need. DM-1 covers a transient brownout, not a permanent carrier. NO OWNER.
- **SMS-1 §9:** 0091's timeout CHECK admits fractional minutes, while `restore_reach._policy` truncates with `int()`, so "a ratified 0.5 would become 0" (SM:532). No owner. `cascade.py:73-77`'s stale sentence is also unowned (SM:531).
- **New person-derived columns with no erasure path keep accumulating:**
  - RA-1's unkeyed `living_delta_digest` (RAE:133);
  - LA-1's frozen `composed_language` and an undeletable `member_languages` table (D4821 A8).

  Meanwhile the membership shred clock is unbuilt.
- **IF-2 v5 is not self-contained** (D4688 RECHECK-V5 A1). The errata that would make it buildable has no agent, because planner 4684's id was in the refused read.
- **The LK-1/LK-2 errata exists only in a dead transcript.** Its 17 advisories, including a measured deadlock (D4771 A1), are unapplied, and LK-2 gates AR-1, AU-2b and FZ-1.
- **Ruling 6's eventual hard-bounce policy** waits on "the real SES adapter", while that adapter's plan names it "a named follow-on" (AD2:272). Neither carries it.
- **GROUNDWORK's SMS-provider bake-off** (FA:788) was never asked after rulings 71, 85 and 138 named Twilio.

## Could not verify

- Every first red, σ and runtime in the plans: predicted by their authors, not run by me.
- Whether IF-2, IF-6, the adapters, OR-1 and CP-1 have a dispatch planned outside TS. I read TS, the docket's tail and QR only.
- The LK errata's content: not in the record.
- G-21's owner beyond 0 hits in PROGRAM-PHASE-1.md and main's ledger.
- Whether `hops:1`, `IMPACT_WINDOW` or the adapters' extra numbers were entered anywhere else in C. I checked `PROVISIONAL_SETTINGS.md` only.
- The founder-lane, sealed-lane and runbook contents: walled, not opened.
- Canon cell texts beyond what the plans quote.

## Closure

- **Scratch:** `<S>/4829/row-ids.txt` (the 279 ids, used only for the count). Nothing else was written. No tracked file was edited.
- **No** container, test, network, `gh`, push, stash or worktree. No agent spawned.
- **Refusals:** the harness refused nothing.
- **Walls:** no walled path opened. One `grep -rl 'hard-bounce'` over C `exchange/` printed many file names from copied product trees (no walled path among them). I disclose it as noise, not used as evidence.
- **My slips:**
  - a first `--include=*.md` grep failed under zsh's glob and was re-run correctly;
  - one wide grep for unit ids (`U4`) returned unrelated matches and was discarded.
