*Saved by the orchestrator from investigator 4830's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis

**Who ran this.** Investigator 4830, Claude Opus 5.5 (`claude-opus-5-5`). I cannot observe my effort setting. COMMON says the definition pins extra-high and the founder asked for high; I ran as defined. Report-only: I edited nothing tracked, ran no test, started no container and used no network or `gh`. Every read used `git -C <C> show/grep origin/main:…` or C's `exchange/` records.

**Clock.** Start `Thu Oct 1 15:56:28 IST 2026`; end `Thu Oct 1 16:17:07 IST 2026` (both from `date`).

**Read whole:**
- COMMON.md and SCOPE-4830.
- THE_HANDOFF §8.
- `PRESUMED_RULINGS.md` PR-109 to PR-191 (lines 1267–1946).
- The THIRD STOP (`HANDOFF-2026-10-01-usage-limit-stop.md:131–204`) and that file's §5–§7 (lines 56–84).
- `QUESTIONS-RESERVED-2026-10-01.md`.
- `RULINGS_2026-09-30.md` BATCH 16–20.
- Digests `2026-09-30-evening.md` and `2026-10-01-night.md`.
- Docket lines 838–901, 959–967, 984, 1025–1148.

**Read in part:**
- The Advisory and Could-not-verify sections of all 192 corpus reports, extracted by heading.
- The whole report only where a disposition was unclear (4677 §10, the 4820 advisories, the 4740/4741 advisories).
- `AUDIT-OF-FORKS` by grep, and `PROGRAM-PHASE-1.md` by grep plus lines 935–952 and 586–712.
- On `origin/main`: the activation sheet, the register, `lexicon.ts`, `Holds.tsx`, 0127, journey 1, the CI workflow and the Dockerfile, each by grep.

**The corpus.** Run `git -C C log --since=2026-09-29 --name-only --format= -- …/doors …/makers | sort -u`. It gives 224 `.md` paths. Of these, 192 carry a heading matching `/advis/i` or `/could not (verify|judge|determine)|not verified/i` (`S/4830/extract.py`).

**Brief facts the bytes contradict:**
1. **COMMON says THIRD STOP §C is "the state of every unit in flight".** It is "The sixteen hand-backs" only. These units do not appear in THIRD STOP §C or its §D roadmap:
   - Named only in the first stop's §5 (same file): send-crash IF-2's errata (door 4688 V5 A1–A10), as-of IF-6, EM-3, OV-2/OV-3/QR-1, VF-1, the ledger step 2.
   - Named in neither stop: HR-1 (ruling 183), FZ-1 (ruling 184), the operator screens (SC-1/2), the adapters (AD/U5), OR-1/CP-1, NP-1.
   - Counted with `grep -c` over lines 131–204 against 1–130.
2. **SCOPE says PR-152…PR-191 "each adjudicates a wave of hand-backs".** PR-152, PR-153 and PR-155 adjudicate single plans, and PR-190/191 record only presumptions. 51 of the 124 agent ids in the corpus appear in no PR section; they are adjudicated only in docket lines and THIRD STOP §C (`S/4830/map.py`; word-boundary match per PR section).
3. **SCOPE says every report "carries ## Advisory and ## Could not verify".** 125 of the 192 carry an Advisory section; makers' reports almost never do. Headings vary ("What I could not verify", "N. Could not verify").
4. **"Flat \*.md reports of 2026-09-29 and later" are only two files:** `governed-cut-c-PLAN-DOOR-4659.md` and `…-v2-…`.

**Counts.**
- Distinct numbered advisories (report, `(R-)?A\d+`): **1,118**. 631 are in paths containing `PLAN`; 487 are not (`landing-plan-DOOR-4708` is lowercase, so it counts as non-plan).
- **Non-plan 487, by my reading of the adjudication record** (`S/4830/tally.txt`, not a mechanical count):
  - cured or owned: 286 (15 of these are door 4820's, put to the founder via THIRD STOP §B5);
  - records-only, noted: 110;
  - **deferred-unowned: 55**;
  - **never adjudicated: 21**;
  - **to the founder, not in the reserved file or the restore point: 15** (6 of these, door 4723's, went only in the 09-30 evening digest).
- **Plan 631:** 627 were folded into a later plan version, errata or maker brief; 4 exceptions are rows below.
- I merged duplicates (the same finding by two doors) into one row and moved every witness gap to Part 3.

## The table

### Part 1 — advisories deferred-unowned (D), never adjudicated (N), or to the founder but not reserved (F)

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is |
|---|---|---|---|---|---|---|---|
| door 4654 A5 (N) | `doors/governed-refusal-names-DOOR-4654/REPORT.md:199`; docket :848 | 0127's `authority_bound` reassigns predecessor/predecessor_seq after its immutable check; the door says "unestablished either way". | A measurement or guard showing a filled seq cannot change at binding. | silent — recorded as unestablished | NO OWNER | H — 0127 engineering | cheap |
| door 4658 A4 (D) | `…tenant-census-DOOR-4658/REPORT.md:264`; docket :845 | Running `test_tenant_coherence` alone leaves its container and volume up; "noted for single-module hand runs". | The class removes what it built, or the template fixture covers it. | hand: "noted" | NO OWNER | H | cheap |
| door 4661 A2 (D) | `…replay-format-DOOR-4661/REPORT.md:201`; docket :860 | `GovernedHandoffCutBProducer` cannot run twice in one database (a fixed request id gives 409). | The class can be re-run, so a flake can be counted. | hand: "repeat single methods, never the class" | NO OWNER | H | cheap |
| door 4661 A3 (D) | `:205`; docket :861 | One instant is formatted three ways across read surfaces; "a consistency wart for a later read-surface unit". | One spelling of a time on every read an operator or stranger compares. | hand: deferred to "a later read-surface unit" | NO OWNER — no such unit in the program or handoff | H | cheap |
| door 4665 A4 · door 4674 A1 (N) | `…instruments-DOOR-4665/REPORT.md:190`; `…human-act-census-DOOR-4674/REPORT.md:236` | Canon's table says "seated in the fold's human-act census" (a class, not a store guarantee); the census message says the module "seals". | Canon and messages say exactly what the store guarantees. | silent | NO OWNER | F1 — ARCHITECTURE.md wording | cheap |
| door 4669 A2, A4, A5 (D) | `…console-lexicon-DOOR-4669/REPORT.md:179,187,191`; PR-122 | `origin/main:web/src/console/lexicon.ts:94–96` still reads "eighty-one that remain … newest … 0102" (verified); two looser notes. | The map's comments are true today. | hand (PR-122): "docketed for the register's next touch" | NO OWNER | H | cheap |
| door 4671 A1 (D) | `…reader-scan-DOOR-4671/REPORT.md:169`; docket :886 | The OnlyReader `"t.body"` scan gives false positives and misses aliases. It was sent to the register "through CHECKER_CHANGES.md"; main's register has no such entry (grep 0). | A bounded scan entered with its doors. | hand: deferred to the register | NO OWNER | H — ruling 64 | cheap |
| door 4675 A1 (D) | `…canon-lag-DOOR-4675/REPORT.md:176` | ARCHITECTURE.md §5.9 calls two different CHECKs "the CHECK" (`:1594` "the same CHECK pins"). | Each CHECK is named. | hand: "P3, name card_scope when next touched" | NO OWNER | F1 — canon | cheap |
| door 4675 A3 · 4665 A2 (F) | `:187`; docket :901 | Canon's "nullable only for system-scoped" is qualified by dated notes, not amended. Whether the rule changes is FF-4b. | His ruling, then one canon edit. | hand → founder | Listed at `PROGRAM-PHASE-1.md:948`; **not in the reserved file or any digest** | F1 — canon | cheap |
| door 4678 A5 = E-20 (D) | `…performer-DOOR-4678/REPORT.md:340`; PR-125(3) | A persistent refusal re-claims each lease and spends a never-refunded permit; "unreachable by its reading … no change". | A guard or witness that stops permit burn on a refusal that cannot clear. | hand (PR-125) | NO OWNER — not in RS-1…5 | H | cheap |
| door 4678 recheck A4 = E-22 (D) | `…/recheck/REPORT.md:270`; PR-127(3) | The `callback_error` `_uncertain` call has no IDLE check. | The same IDLE guard as U8/A5, or a ceiling named in code. | hand: "Residuals, recorded, none built" | NO OWNER | H | cheap |
| door 4679 A2, A3 (D) | `…BYPASS-DOOR-4679/REPORT.md:172,175`; PR-125(3) | The stopped-before list sees only `organ()` calls. A stop requested mid-sweep does not interrupt the sweep, for every organ. | An operator's stop is honoured inside long sweeps, witnessed. | hand: "ceilings that predate the unit … recorded" | NO OWNER | H | cheap |
| door 4679 A6 = FF-5 (F) | `:186`; PR-125(3) | A second fake store with the same `store_uuid` yields a second simulated contact for one attempt; "the fake is frozen". | His ruling: unfreeze, or a stated limit before activation. | hand → founder | `PROGRAM-PHASE-1.md:948`; **not reserved** | F1 — contract §7 freezes the fake | cheap |
| door 4679 recheck A3 = E-23 (D) | `…/recheck/REPORT.md:186`; PR-127(3) | `statement_timeout` does not bound COMMIT-time deferred triggers; contract §5's 2000 ms bound does not reach them. | The bound is enforced at COMMIT, or the contract sentence is corrected. | hand: residual | NO OWNER | F? — the contract's stated bound | cheap |
| door 4704 (explain) A2 · 4716 L2-recheck A2 (N) | `stranger-explain-verdict-BYPASS-DOOR-4704/REPORT.md:149`; docket :984 | A verdict line led by U+FEFF is ignored rather than refused by the named replay's check ("by reading only"). | Refuse any unrecognised leading character; one witness. | silent — carried forward, never decided | NO OWNER | H — bound instrument (ruling 123) | cheap |
| door 4716 L8 A6 (D) | `l1-LANDING-DOOR-4716/L8-REPORT.md:192`; PR-179(4) | The performer errors every beat on `synthetic=false` (the column's default), called "a design fact for the first real campus"; `ACTIVATION_SHEET.md` has 0 "synthetic" lines. | The activation sheet names the flip and what each organ does on a real campus. | hand: a dated note only | NO OWNER | F2 — real campus | cheap |
| door 4725 A6 (D) | `l8-GUARD-REPINS-BYPASS-DOOR-4725/REPORT.md:206` | The 30-minute stale-seal acceptance is outside default discovery: not in the gate, and nothing re-runs it. | Scheduled acceptance runs with retained output. | hand: disclosed in L8's body | NO OWNER | F1 if a gate row (sealed `run_evals.py`); else H | cheap |
| door 4710 (part 14) A4 (D) | `records-part-14-DOOR-4710/REPORT.md:129`; docket :967 | No instrument guards the account-name redaction in records landings; "an instrument change … if wanted". | A records guard refuses a home-account name. | hand: "if wanted" | NO OWNER | H | cheap |
| door 4710 (cure re-check) A1–A3 (D) | `…REPORT-COPY-REPORT-CURE-RECHECK.md:168–175`; PR-188(2) | copy-report has two unwitnessed properties, an unconstrained kind word, and a source-line-only disclosure; "owed as a small follow-up". | Two witnesses, a constrained kind word, the landed line named. | hand (PR-188) | NO OWNER | H | cheap |
| door 4737 A4, A5 · recheck A4 (D) | `ledger-after-r16-DOOR-4737/REPORT.md:158–161`; `…R2-STEP1-RECHECK.md:139`; docket :1059 | `WAITS_FOUNDER` still pins moved rows, and a row deleted with its id passes ("the owed instrument unit"). Ledger step 2 is absent from the THIRD STOP. | The instrument unit planned and doored; step 2 on the restore point. | hand: "joins the owed instrument unit" | Step 2: first stop §5 step 6 only; instrument unit: NO OWNER | H — bound test (64/123) | cheap |
| door 4723 (Ledger cutoff) A1, A3–A7 (F) | `ledger-cutoff-DESIGN-DOOR-4723/REPORT.md:187–221`; PR-178(2) | Eight strike items on the landed Ledger control went only to evening digest item 5 ("no screenshot exists yet"). They are absent from the reserved file and THIRD STOP §B5. | Screenshots made; items reserved; locked or struck. | hand: weekly lock via digest | 09-30 evening digest only; dropped from the restore point | F3 — operator screen (147) | cheap |
| door 4723 A2, A8 (D) | `:195`, `:230`; PR-178(3),(4) | The `who` class leaves help text in the body face ("recorded as owed"). Missing live regions and aria-label are said to "join the accessibility audit's scope". | A composition cure; announcements fixed and AT-tested. | hand | NO OWNER (A8: scope document not checked by me) | H (A2); F2 (A8, the auditor) | cheap |
| door 4723 (Holds) A1–A2 · 4720 A2 · 4689 V3 A11 · 4793 A4, A5 (D/F) | `ride-back-HOLDS-DESIGN-DOOR-4723/REPORT.md:193–198`; `ride-back-BUILD-DOOR-4720/REPORT.md:373`; PR-181(2) | On main, approving an ask is API-only. A second No reads "escalation · the clock noticed silence" (`Holds.tsx:541`, verified). A failed or suppressed ask shows nothing. | The ask's operator face: approve control, ask-state row, true words, design door and mark. | hand (PR-181): "its own unit" | NO OWNER — screens Errata 1 names it "outside"; not in the program or THIRD STOP | F3 (the sentence); H (the unit) | cheap |
| door 4720 A6, A9 · 4793 A9, A10 (F) | `ride-back-BUILD-DOOR-4720/REPORT.md:387,400`; `rideback-pair-LANDING-DOOR-4793/REPORT.md:281,285` | The reporter is told nothing of what her No leads to; a dead link shows raw JSON; operator words are the builder's own; ruling 134's "visible" is met only by raw facts; the ask page uses inline style. | Each put to him with drafts; the member design round (MB-D) run. | hand (PR-173(2), PR-181(5)): "through the digest" | No digest since carries them; not reserved; MB-D covers design only | F3 | cheap |
| door 4720 A8 (D) | `:397`; PR-173(6) | RECOVER seals the ask with `wire: null`; "owed to the next ride-back cure, recorded". | The recovered seal records its wire, witnessed. | hand: "recorded" | NO OWNER — no ride-back cure unit | H | costly to reverse — sealed facts are permanent once written |
| door 4720 A12 (N) | `:405`; PR-173(8) | `askable`'s one-person term passes no `withdrawn` set; "opened as a question for the orchestrator's reading of the audience law". No answer is recorded. | The hand reads the law; the term is fixed or its ceiling stated. | silent | NO OWNER | H | cheap |
| door 4720 U-CU A3 · PR-174(6) · PR-176 (D) | `U-CU-REPORT.md:222` | The lapsed row persists after close (silent panel). The DB guard is blind to an inherited `setUpClass` (checker change "recorded as owed"). Stale sentences remain at `test_console_holds.py:1107` and `test_lifecycle.py:983`. | Panel shape decided; the guard follows bases; sentences dated. | hand: "recorded as owed" | NO OWNER | H | cheap |
| door 4722 A6 (D) | `ride-back-PAIR-BYPASS-DOOR-4722/REPORT.md:190`; PR-175(6) | The census pins `ride_back.py`'s one `_human` constant carrying three literals, so a fourth human seal through it is invisible. | The census counts literals per site. | hand: "recorded against the instrument" | NO OWNER | H — ruling 64 | cheap |
| door 4793 A11 (D) | `:286`; docket :1130 | Two small words ("the hand" for the maker; G-LS-1's "texts the seated question") were "owed after L10"; L10 carried only A2 and A6. | Dated corrections. | hand | NO OWNER — not in L12's contents (THIRD STOP §C3) | F3 — a ledger row's words (175) | cheap |
| door 4782 A3 (F) | `pii1-phone-guard-ORDINARY-DOOR-4782/REPORT.md:234`; docket :1109 | Real numbers in still-blind spellings (`00` prefix, `+33 6 …`, eleven digits starting 1) reach the model on main, "driven through the intake and the SMS route"; F-2 is "the founder's". | His ruling on the band, then the guard. | hand → founder | **Not in the reserved file or any digest** | F2 — real person-data to a model provider | costly to reverse at real use |
| door 4815 A5 (D) | `pii1-e164-LANDING-DOOR-4815/REPORT.md:279`; THIRD STOP §C1 | `test_fictional_register.py:284–285` on main says "none is an assignable number"; neither door established it. | The comment corrected, with a door and register line. | hand: "a later checker-file correction" | NO OWNER | H | cheap |
| door 4801 A4, A6, A7, A9, A10 (N) | `em1-texted-end-ORDINARY-DOOR-4801/REPORT.md:278–296`; docket :1141 | Unadjudicated: `sms_only` twins unpinned; W-9's one sentence for two cases; Holds.tsx's eight drafts pass the guard by whole-file exemption; ruling 126 vs G-A4-a. | Each decided before EM-1 lands. | silent — §C16 cites only 4802 A2/A3 and A8 | NO OWNER | H; A9 F3 (operator words unreviewed) | cheap |
| door 4806 A4, A6 (D); A10 (N) | `ov1-never-deleted-ORDINARY-DOOR-4806/REPORT.md:252,257,268` | The claim-order test reads 0010's text, not the live index. `test_console.py:1012–1019` measures a DELETE no longer done. The map's trigger column misses CONSTRAINT TRIGGERs. | Instruments re-aimed and counted. | hand: "later units"; A10 silent | NO OWNER | H | cheap |
| door 4817 A4 (N) | `test-db-template-BYPASS-DOOR-4817/REPORT.md:232` | Classes set a fixed `SPINE_SESSION_SECRET` and never restore it, so a token from one class is valid in the next. | Classes restore it. | silent — §C6 cites other items | NO OWNER | H | cheap |
| door 4818 A6 (F) | `mb1-receipt-door-ORDINARY-DOOR-4818/REPORT.md:267`; THIRD STOP §C5 | After MB-1, ruling 117's telling is readable on a fictional campus only; "A6 → the digest". No digest has been written since. | Put to him with its person cost. | hand → digest | **Not in any digest or the reserved file** | F2/F3 — what a real member is told | cheap |
| door 4818 A7, A8, A12 (N) | `:271,:273,:282` | The status page is in English with no notice of it. The banner change reaches every campus, so a real-campus reporter gets no handle. A mangled link shows the SPA or a 404. | Mark English as LA-1 rules; decide the real-campus banner; a refusal page. | silent — not in §C5 | NO OWNER | F3 | cheap |
| door 4688 RECHECK-2 A2 (F) | `send-crash-recovery-PLAN-DOOR-4688/RECHECK-2-REPORT.md`; PR-137(1) | The idle-in-transaction limit on the worker's role is "the founder's". The activation sheet has 0 "idle" lines. | His number, on the activation sheet. | hand → founder | **Not reserved** | F2 — deployment setting | cheap |
| door 4688 V5 A6 (D) | `…RECHECK-V5-REPORT.md`; docket :1067 | An incumbent Holds sentence false for an ordinary approved notice ("end the notice below…", `Holds.tsx:454`) stays on main; its cure is assigned to U4, the withdraw screen. | The sentence corrected now, or SC-3 landed. | hand: assigned to U4 | SC-3 in the program (depends on LK-1); not on the THIRD STOP | F3 | cheap |
| door 4741 A5 · PR-184 EM-1 F-2 (F) | `em1-texted-emergency-end-PLAN-DOOR-4741/REPORT.md:178`; PR-184 | A texter's number is shielded from every console role, so no lawful channel exists for a named human to reach them. F-2 was to go "by the next question batch". | His ruling on the channel. | hand → founder | **Not in the reserved file** (Batch D omits it) | F2/F5 | costly — a person in danger |
| door 4740 A1/A13 · v2 A1 · PR-184/PR-189(5) (F) | `member-receipt-door-PLAN-DOOR-4740/V2-RECHECK-REPORT.md:228` | MB-1/NP-1 F-2…F-6 (not-campus appeal clause, corrected notice's page, approver's name, the receipt's lifetime) and D10m were "to the founder by the next batch". | Each put to him. | hand → founder | **Not reserved**: grep for lifetime, D10m, approver's name returns 0 | F3/F5 | cheap |

### Part 2 — the could-not-verify classes

Counting method:
- 1,182 bullets were extracted from the Could-not-verify sections of 192 reports (`S/4830/cnv.py`).
- A report counts in a class if any of its bullets matches the class pattern (`S/4830/tight.py`; the patterns are in the file).
- "Added" is the git add date of the file into C.

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is |
|---|---|---|---|---|---|---|---|
| CNV-py312 | 55 reports (`3\.12`); first `governed-tenant-census-DOOR-4658:272` (added 09-29 15:57); last `em2-…-4784/REPORT-CURE-RECHECK` (10-01 12:15) | "CI installs 3.12, which is not the same oracle" (4658:272); "Python 3.12 (CI's interpreter) and Linux OpenSSL: only 3.14.3 and OpenSSL 3.6.3 were run" (4823:247). | CI runs the interpreter the image ships (`Dockerfile:58` 3.14). | his ruling 10 of 09-02, "ALIGN CI TO 3.14", unexecuted (`ai-code-gates.yml:53` still `"3.12"`, verified) | Ruling 10 (his act) | F1 — sealed workflow | cheap |
| CNV-linux | 48 reports; first 4679:198 (09-29 22:55); last 4816 | "CI or Linux behaviour: all runs were local … not the CI oracle" (4679:198); "CI's OpenSSL 3.0.13 was not measured" (4743:367). | A Linux/OpenSSL run of each unit before landing. | silent — each landing's CI is the only run | Landing CI (partial); EV-1 per PR-185(2) | H | cheap |
| CNV-browser/AT | 13 reports; first 4720:413 (09-30 11:52); last 4803 errata | "Browser rendering … I read the HTML and ran vitest only" (4720:413); "A real browser or assistive technology" (4818:289). | A browser CI job plus a human AT pass on every member surface. | plan default | SC-4 (`PROGRAM-PHASE-1.md:712`, needs his sealed CI job); ruling 141 auditor search | F1/F2 | cheap |
| CNV-oracle | 48 reports; first 4654:215; last 4816 | "the full oracle is outside my never-line" (4654:215); "The full oracle and db/apply_harness.py with 0129 (the never-line)" (4823:249). | The oracle at integration and on landing CI. | by design | Landing ceremony (rulings 89, 169) | H | cheap |
| CNV-shard | 59 reports; first 4668:366; last 4816 | "the shard behaviour of this module … is not measured" (4668:366); "Seconds per shard after the re-deal were not measured" (4804:308). | Shard walls measured on CI against 1,800 s. | silent | Template-DB unit (PR-148(4); THIRD STOP §C6, refused, cure pending); landing CI | H | cheap |
| CNV-real | 12 reports; first 4701 R4:148; last 4824:220 | "The deployed database's max_prepared_transactions, RDS" (4701:148); "Whether Twilio posts delivered or undelivered status for a TwiML <Message> reply" (4824:220). | The provider's own behaviour observed before real use. | by ruling | ACTIVATION_SHEET §1–§8; rulings 138, 143, 167, 168 | F2 | costly at activation |
| CNV-concurrency | 38 reports; first 4654:214; last 4823:251 | "rests on … BEFORE ROW trigger semantics, not on a concurrent measurement" (4654:214); "Two workers and a lost COMMIT acknowledgement: by reading only" (4823:251). | Two-worker drives as witnesses. | silent | NO OWNER as a class (RS-2/E-26 partial) | H | cheap |
| CNV-rate | 7 reports; first 4661:222; last 4806 | "Whether microseconds are uniformly distributed" (4661:222); "σ12's bite rate (2 of 2; no rate measured)" (4804:308). | Rates measured over n runs. | silent | NO OWNER | H | cheap |
| CNV-reading | 76 reports (`by reading\|reading only\|not driven`); first 4654:211; last 4822 | "established by reading only" (4654:211); "page.sent … not driven by me" (4823:253). | Driven or witnessed. | silent | NO OWNER | H | cheap |
| CNV-E\* (doctrine S2) | 47 reports (`E\\?\*`); first 4659:269 (09-29 16:55); last 4784 re-check | "Not run: journey 1, the living loop, and the rest of E\* under C" (4659:269); "Doctrine S2 (whether E\* also refuses each σ) was not measured" (4808:212). | Every E\* test run under each σ, as the doctrine's §3 step 4 requires. | hand (PR-127): "the full oracle measures the tip, not the σ's" | NO OWNER | H | cheap — but the doctrine's signal test cannot be applied until then |
| CNV-effort | 36 reports | "my agent definition pins xhigh; the founder asked for high" (4654:216); "My own effort setting" (4815:304). | Effort set as he asked, and observable. | silent | NO OWNER | F? — harness/config | cheap |
| CNV-tokens | 14 reports | "My own token cost" (4706:238); "the tokens spent" (4815:304). | Cost measured per agent, including the orchestrator. | silent | THIRD STOP §F: "the orchestrator's own spend is not measured" | F? — his standing principle | cheap |
| CNV-load | 9 reports | "every timing was taken under another hand's oracle load" (4733:196); "load1 ran 3–28" (4808:214). | Idle-machine or CI figures. | silent | NO OWNER | H | cheap |
| CNV-ids | 12 reports | "Whether each reused id is one agent" (4708:376; 4716 L6:194). | Independence established from ids. | — | His id read (rulings 170/177/193), never completed; moot for a fresh session | H | cheap |
| CNV-vitest | 19 reports | "Linux, Python 3.12 and vitest on Linux; node_modules built by npm ci" (4708:372); "vitest and the web build" (4821:199). | vitest on each unit. | silent | Landing CI | H | cheap |
| CNV-apply-harness | 13 reports | "its container name is the fixed spine-scratch-pg" (4725:213); "db/apply_harness.py with 0129" (4823:249). | A `--container` flag. | hand: "A later instrument unit may give it a --container flag" (THIRD STOP §E9) | NO OWNER | H | cheap |
| CNV-walled | 44 reports (broad pattern) | "The founder-lane table, its stale_policy and traces A/B. Walled, never opened" (4791 errata:200); "Its tree-walking legs read the walled paths" (4751:262). | He supplies what only he holds. | by law | Reserved file Batch E, E-1 | F (hold-close) | cheap |
| CNV-reach | 11 reports | "Whether libpq can ever produce P-W4's state by itself" (4690:202); "Reach in real operation … not established" (4699 V2:132). | Reach shown or ruled out. | silent | NO OWNER | H | cheap |

### Part 3 — unwitnessed hunks the doors and makers named

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is |
|---|---|---|---|---|---|---|---|
| door 4654 A4 | `governed-refusal-names-DOOR-4654/REPORT.md:189`; docket :848 | Six cured 0127 refusals have no in-tree witness: progress DELETE, NEW-side routing, filled-seq binding, replica same-value UPDATE, an episode_id moved, three `eh_proof_immutable` sites. | Each a witness with a written failure mode. | hand: "recorded as candidate witnesses, none written after the fact" | NO OWNER | H | cheap |
| maker 4677 §10 · door 4678 :280,:285,:351 | `makers/governed-cut-c-performer-4677/REPORT.md` §10 | The clock-regression manualization (R16) and the `first_due_at_db` null refusal are unwitnessed ("needs a database clock override, which is forbidden"). | An override-free construction, or a ruling allowing one. | plan default | NO OWNER | H | cheap |
| door 4690 A2 | `governed-cut-c-paths-WITNESS-DOOR-4690/REPORT.md:178`; PR-133(4) | P-W5 witnesses one of the fence check's four clauses; the artifact id/sha, index-bound and raw-hash clauses can be dropped with all green. | Each clause bitten. | hand: "recorded as a ceiling, not a defect" | NO OWNER | H | cheap |
| maker 4717 · door 4719 · PR-165(i) | PR-165 | The budget's cap-edge false refusal "is closed by reading and has NO witness" (about 70 s wait); five misplacements bite no witness. | An acceptance-class witness of the cap edge. | hand: "a disclosed unwitnessed claim, not a residual" | NO OWNER | H | cheap |
| door 4674 A4 | `governed-human-act-census-DOOR-4674/REPORT.md:250` | A declared-machine seal of `emergency_handoff.artifact_revoked` is refused by nothing (measured sealed 1); inert today. | Refused, or witnessed inert. | silent | NO OWNER | H | cheap |
| door 4714 A7 · PR-159 | `ride-back-WITNESS-DOOR-4714/REPORT.md:106` | W-PRIV's escalation-row privacy scan is vacuous by construction; "stays as disclosed". | A privacy scan that can fail. | hand | NO OWNER | H | cheap |
| door 4720 A5 · 4722 A5 | `ride-back-BUILD-DOOR-4720/REPORT.md:383` | On main, 0128's `ride_back_ask_moves` six refusals have no witness. Verified: no test deletes or truncates asks; only `test_migrations.py:1712` prose names it. | Each refusal witnessed, so a reporter's recorded No cannot be rewritten silently. | hand (PR-173(4)): "a later witness unit" | NO OWNER | H | cheap |
| door 4720 A11 | `:404` | "A dead token takes no lock" is unwitnessed. | A lock-holding witness. | hand: later unit | NO OWNER | H | cheap |
| door 4722 A1 (D-ENCL-TENANT) | `ride-back-PAIR-BYPASS-DOOR-4722/REPORT.md:171` | `closable`'s tenant predicate (`ride_back.py:482`) can be a tautology with every test green; tooth two's `_SCOPING` cannot see it. | A two-campus witness and a tightened tooth two. | hand (PR-175(2)): "a later small unit" | NO OWNER | H | cheap |
| door 4722 A2 (D-TOK-SHAPE) | `:176` | The UUID shape of the answer route's token is unwitnessed; a non-UUID token 500s. | A non-UUID-token witness. | hand: later unit | NO OWNER | H | cheap |
| door 4722 A3 | `:179` | `closable` has no `synthetic` term, so on a flipped campus a lapsed ask closes the card `closed_unverified`. | One clause plus a witness. | hand (PR-175(3)): "owed" | NO OWNER | H | cheap |
| door 4793 A3 | `rideback-pair-LANDING-DOOR-4793/REPORT.md:268` | W-NO's assertion 16 is not re-asserted after the proof beat. | A post-proof-beat assertion. | hand: "owed after L10" | NO OWNER | H | cheap |
| door 4806 A3 (d2, d4) | `ov1-never-deleted-ORDINARY-DOOR-4806/REPORT.md:132–133,248` | `_FINISH_SQL`'s `drained_at IS NULL` and the tie's `reconciled_at IS NULL` are unwitnessed; the door asked for them to be named among the ceilings. | Witnessed, or named. | silent — not in §C7 | NEVER ADJUDICATED | H | cheap |
| makers 4787/4770 s15, s20, s22 (s21) | `makers/ov1-never-deleted-BUILDER-4787/REPORT.md:156–165` | Uncaught: finish-first in the poison arm (0110 is the belt), the claim index's partiality, D8's rowcount (cannot fire). | Witnessed where it matters (finish-first). | brief: "I added no witnesses" | Named ceilings in OV-1's drafted register entry | H | cheap |
| door 4807 A4 | `ov1-never-deleted-BYPASS-DOOR-4807/REPORT.md:174` | About 30 present-row queue reads are unaudited; seven moved reads pass a DELETING product, so never-delete rests on W1/W2 alone. | The reads audited. | silent | NEVER ADJUDICATED | H | cheap |
| door 4818 A2–A4 · makers 4766/4795 | `mb1-receipt-door-BUILDER-4795/REPORT.md:128–135` | MB-1: U1 (MAC domain prefix), **U2 (the role-type filter — the only guard on `{owner role}`)**, U3 (`include_in_schema`), U4 (the mint's except), and the S:50 branch are unwitnessed. | A known-answer receipt, a non-role owner case, an OpenAPI assertion, a forced mint failure. | hand (THIRD STOP §C5): "a later witness unit" | NO OWNER | H | cheap |
| door 4816 own1–own4 · 4817 σT, σH · maker 4752 | `test-db-template-ORDINARY-DOOR-4816/REPORT.md:126–135`; `…BYPASS-DOOR-4817/REPORT.md:94–99` | The `t\|` term and the exit hook's owner check are unwitnessed. Under σH a foreign live container is destroyed. | Cheap witnesses made. | hand: "Optional cheap witnesses" | THIRD STOP §C6 — optional only | H | cheap |
| maker 4823 U1, U2 | `makers/th1-whole-chain-BUILDER-4823/REPORT.md:132–135` | TH-1: the A7 join's head-hash condition and the holds' chain lines survive their sabotage; "A witness for them is another agent's to write". | Witnesses before landing. | builder: disclosed | TH-1's doors (§C9); no witness unit | H | cheap |
| maker 4809 | docket :1142 | TH-1's W-1 lacks `len(F.obj["chain_checkpoints"]) == 2` — "a witness change for a non-builder". | Added by a non-builder. | silent — §C9 omits it | NEVER ADJUDICATED | H | cheap |
| door 4801 A2 (D2), A3 | `em1-texted-end-ORDINARY-DOOR-4801/REPORT.md:271,275` | EM-1's card-row `FOR UPDATE` is unwitnessed (the builder dropped the rowcount check relying on it); "never sends" is measured, not witnessed. | "Witness the lock or name the ceiling", decided. | silent | NEVER ADJUDICATED | H | cheap |
| door 4782 A1, A6 · 4783 A1, A2 · maker 4758 | `pii1-phone-guard-BYPASS-DOOR-4783/REPORT.md:169–173` | On main, the σ `\+1`→`\+[17]` admits a `+7 … 555 01xx` real shape with every test green; the hex look-behind's only witness walks the tree and cannot run under sabotage. | One-digit-country and look-behind witnesses. | hand: "one later witness unit" (docket :1105, :1109) | NO OWNER | H | cheap |
| door 4755 A1, A2 · 4773 A4 | `percard-sort-r2-ORDINARY-DOOR-4755/REPORT.md:223,232` | Non-finite `seq` flips verifier verdicts; "events[] file order decides no verdict" rests on one line with no witness. | VF-1 built before TH-1 relies on it. | hand: VF-1 | VF-1 — first stop §5 step 7 only; not on the THIRD STOP | H | cheap |
| door 4695 A5 · 4741 store finding | `sms-distress-DOOR-4695/REPORT.md:294`; docket :1038 | The store accepts a staged deflection seal for an SMS card. A staged row naming another campus's card "is admitted and sealed into the first campus's chain". | Store guards refuse both, red first. | hand (PR-187(10)): "store units to be scheduled" | NO OWNER (audit §9 names "the cross-campus staging guard") | H | cheap now; a contaminated chain is permanent |

## The ones that matter most

1. **The ride-back's operator face (door 4723/4720 A2/4793 A4).** On the fictional campus, an operator whose reporter has twice said "not fixed" is shown "the clock noticed silence" (`Holds.tsx:541`), cannot approve an ask from any screen, and sees nothing when an ask fails.
2. **The reporter's recorded No (0128 trigger, 4720 A5).** No witness guards the No's row, so a later edit could silently let it be rewritten or deleted.
3. **`closable` (door 4722 A1/A3).** Its tenant scoping and its missing `synthetic` term are unwitnessed; a regression could close another campus's card unverified, or a real campus's card after a flip.
4. **MB-1's U2 (door 4818).** The only guard keeping a non-role owner off a member's status page has no witness; a regression would disclose who owns her report.
5. **PII-1 (doors 4782/4783).** A one-hunk regression would admit a real `+7` number as fiction. Separately, real numbers in `00` and `+33 6` spellings reach the model today, and his F-2 on that is in no batch.
6. **The E-27 cap edge (PR-165(i)).** A lawful emergency contact refused at the budget's cap edge is "closed by reading" with no witness, so a regression would refuse a campus's next contact unseen.
7. **EM-1's card-row lock (door 4801 A2).** It is unwitnessed and nobody decided whether to witness or name it; a concurrent confirm and human attempt could mis-record a texter's emergency.
8. **Reaching a texter (door 4741 A5 / PR-184 EM-1 F-2).** No named human has any lawful way to reach a texter in danger, and the question is not in the reserved file.
9. **The real-campus banner (door 4818 A8/A13).** On a real campus a reporter now gets "Received. Your report is on the record." and no handle at all; nobody adjudicated it.
10. **The English status page (door 4818 A7).** A non-English member reads an English status page with no notice that it is English.
11. **The receipt's lifetime and status words (MB-1/NP-1 F-6, door 4818 A6).** These questions are in no batch: receipts never expire, and ruling 117's telling now reaches only fictional campuses.
12. **Activation (door 4716 L8 A6, 4688 RECHECK-2 A2).** At a real campus's activation the performer errors on every beat, and the activation sheet says nothing of the `synthetic` flip or the idle-transaction limit.
13. **Stop and permits (door 4679 A3, E-20).** An operator's stop does not interrupt a running sweep, and a refusal that cannot clear burns a permit every lease, starving later emergencies on that campus.
14. **CI's interpreter (CNV-py312, ruling 10 unexecuted).** "CI green" is on Python 3.12, which no campus runs; EM-2's reserved-word rule differs between 3.12 and 3.14 (door 4784: 27 code points; 11 outlined capitals held on 3.14 only).
15. **Cross-campus staging (door 4741 store finding).** A staged row naming another campus's card is sealed into the wrong campus's chain, and no unit owns the guard.

## What nobody has named

- **The restore point omits units whose doors' advisories are owed.** The THIRD STOP (§C/§D) does not name:
  - the operator screens (4739's eleven Errata-1 advisories; PR-189(6) says the U1 witness maker was dispatched, but my search found no dispatch line in the docket);
  - the adapters' Errata-1 re-check (4743) and OR-1 v3 (4742);
  - send-crash IF-2's self-contained errata (4688 V5 A1–A10);
  - as-of IF-6, EM-3, VF-1, the ledger step 2;
  - HR-1 and FZ-1 (rulings 183/184).
  
  A fresh agent following §D alone reaches none of these.
- **LK-1/LK-2's errata is not in the record.** It carried door 4771's A1, a driven deadlock cycle; the fifth harness refusal (docket :1101) blocked its extraction. The fix lives only in an unreachable transcript.
- **Some adjudications were never written.** PR-191(5) says door 4750's adjudication "was never written because the guard refused the docket read". The agent-ids read is still refused, so the recurring "reused ids are one agent" question cannot be answered by anyone.
- **"Owed to the next records part" items are not in L12's described contents** (THIRD STOP §C3): 4710 PR317 A1–A6, 4737 recheck A3's nine digest lines, 4793 A11.
- **A rule the doors enforce is not written down.** Door 4701 (RECHECK-2) did not find "a witness must FAIL, not ERROR" stated in `exchange/TESTING_DOCTRINE.md`.
- **Some founder items are only in the program's list.** FF-4b and FF-5 appear in `PROGRAM-PHASE-1.md:948`'s "Rulings asked" list but in no reserved batch.

## Could not verify

- **Plan-door folding.** I did not diff each errata or v2 against each plan-door advisory. The 627 "folded" count rests on the adjudication text and the doors' own re-check verdicts.
- **My tallies are readings, not mechanical counts.** In particular: whether 4669 A4/A5's notes were later corrected on main, and whether 4723 A8 is inside `procurement/ACCESSIBILITY_AUDIT_SCOPE.md`.
- **The screens dispatch.** Whether the screens U1 witness maker was ever dispatched.
- **`DOOR_HARD_TIMEOUT`'s current value.** No `gh`; relayed from ruling 195's recording.
- **The CNV class counts are keyword matches.** Bullets can fall into several classes, and 394 of 1,182 bullets matched none of the 22 broad patterns in `cnv2.py`, so they are unclassified.
- **Earliest/latest dates** are git add dates into C; many reports were committed at 12:15 on 10-01, after they were written.
- **The Holds sentence "recalled in the case-room".** My grep did not match it, so only `Holds.tsx:454` is verified for 4688 V5 A6.

## Closure

- **Scratch** (all under `S/4830/`): `extract.py`, `items.py`, `map.py`, `show.py`, `cnv.py`, `cnv2.py`, `tight.py`, `tally.txt`, `sections.json`, `adv_items.json`, `cnv_bullets.json`, `cnv_classes.json`, `cnv_unclassed.json`, `since0929.txt`, `added_dates.txt`, `folders.txt`, `map.txt`.
- **Refusals:** none by the harness.
- **My slips:**
  1. My first folder listing used an unquoted zsh glob that errored on artifact folders. It was read-only and replaced by a Python walk.
  2. An in-place edit of `cnv.py` broke its indentation; I rewrote it as `cnv2.py`.
  3. One broad E\* regex mis-matched; I replaced it with the tight pattern in `tight.py`.
  4. The 1,182 advisory items and 1,182 CNV bullets are the same number by coincidence. I checked: they come from different files and lines.
- No walled path was opened or printed. No `cd` was used in any chain.
