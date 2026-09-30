*Saved by the orchestrator from investigator 4776 (audit of forks: rulings 19-118)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

INVESTIGATOR 4776: THE AUDIT OF EVERY FORK, rulings 19–118. Report-only. Clock from `date`: started Thu Oct 1 02:15:22 IST 2026, handed back Thu Oct 1 02:33:13 IST 2026.

## Basis
- **How I ran.** Model: Claude Opus 5.5 (`claude-opus-5-5`). From inside the run I cannot see the effort level. The brief says the definition pins extra-high and that the founder asked for high.
- **What I changed.** No agents spawned. Nothing tracked was changed in C or in my worktree: `git status` is clean apart from the orchestrator's own untracked AUDIT briefs. I made no W2 worktree. Instead I read `85434a0e` through `git -C <C> show|grep 85434a0e`: `origin/main` resolves to `85434a0e` in both C's repo and W2, so these are the same objects and nothing had to be removed afterwards. I left working copies in `<S>/4776/` (`main__*.md`, `r17__CAPABILITY_LEDGER.md`).
- **One slip.** My first search chained `cd <C> && git grep …`, which is the "cd in a command chain" error that §8 lists. Every later command used `git -C`.
- **Where the rulings live.** C's HEAD `cbff5cbe` does not carry `RULINGS_2026-09-13/-15/-23.md`, and its `STANDING_AUTHORITY.md` has 185 lines against 344 on main. So I read these at M = `85434a0e`:
  - R13 = `exchange/RULINGS_2026-09-13.md`: rulings 19–26, 106 lines.
  - SA = `exchange/STANDING_AUTHORITY.md`: rulings 19–38 and the 2026-09-24 entries, 344 lines.
  - R15 = `RULINGS_2026-09-15.md`: rulings 40–52, 284 lines. At R15:10-11: "no ruling 39 was given".
  - R23 = `RULINGS_2026-09-23.md`: rulings 53–62, 251 lines.
  - R24 = `RULINGS_2026-09-24.md`: rulings 63–99, 1495 lines. Byte-identical in C and M.
  - R25 = `RULINGS_2026-09-25.md`: rulings 100–118, 64 lines. Byte-identical in C and M.
- **Other abbreviations.** R30 = `RULINGS_2026-09-30.md` at M. L = `exchange/CAPABILITY_LEDGER.md` at M. D25 = `exchange/digests/2026-09-25-0900.md`. "rec" = the hand's recommendation.
- **What I read, and the counts.**
  - All six files whole: 2,544 lines, plus THE_HANDOFF §8.
  - 99 numbered rulings: 20 + 23 + 37 + 19.
  - 5 relayed, unnumbered selections from R24:1204-1246.
  - The table below has 104 rows.
- **What I skipped, and why.**
  - Rulings 19–30 of 2026-09-02/-03. They share these numbers but are different rulings (R13:12-18). I left them to 4775.
  - The 03:45 relay (R24:1219-1221 says it was superseded) and the 05:34 relay (the session ended; not a fork).
  - SA's enacted 2026-09-14 amendment (SA:214-224). It carries D2 answers, not rulings 19–118.
- **Where each "today" cell was verified.** At M by grep or by reading the module. M's product tree is `aec4670b`.
  - r17 `d3c31be4` was checked only for ledger rows AC-1, L-S5.verify, G-LS-1, G-LS-2, SC-standing, G-A2-a and G-A2-b. They have the same status as at M.
  - Row totals at M: 212. That is 59 GREEN, 59 AMBER, 64 RED, 12 WAITS-FOUNDER, 17 SCOPE-PHASE-2/4/5 and 1 SUPERSEDED. A row is a line of L starting `| ` followed by a letter or digit, with the header excluded; the status is the last cell. Command: `grep -E "^\| [A-Za-z0-9]" … | grep -v "^| id " | awk -F'|' '{print $(NF-1)}' | sort | uniq -c`.
- **How options were ordered when put to him.**
  - R15:17-19 and R23:7-9: the selected option was listed first and was the rec.
  - R24:10-13: the first option was the rec, and was marked. Exceptions: rulings 78 and 79 carry no rec mark; in 80 he chose a non-rec option; in 96 the rec is letter B.
  - R25: only the selected option is recorded for 100–113. I found no other record of their alternatives in C.
- **Classifications.** Yes: 18. Partly: 30. No: 53. Not established: 3.

| # | date | cite | the fork | options as offered (order; cost) | chose | deferral | revisited? | today (M) | other road | class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 09-13 | R13:20; SA:53 | 19: the hand lands fixes unasked | only selected recorded; hand disclosed "the grant which most reduces how often its errors reach him" (R13:28-29); no costs | "Corrections, cures and mechanical fixes" | none | 61 (R23:199); 89 (R24:989) | none direct (landing authority) | every fix waits on him | no: interest disclosed; three conditions attached |
| 2 | 09-13 | R13:32; SA:89 | 20: where the never-line sits | "As proposed"; a shorter line giving the hand sealed files and protection was declined (R13:42-45); no costs | "As proposed" | none | narrowed by 63, 68, 97, 98 | nothing reaches a mailbox (notify/email.py:4) or real SMS (api/app.py:745-746) | the hand moves its own boundaries | no: the wider wall |
| 3 | 09-13 | R13:47; SA:172 | 21: cure the 14 files teaching the retired door-approval rule | only selected | "One landing, all fourteen, on your word for the sealed pair" | later unit | cut to 2 by 43 (R15:98-106); 60 (R23:189); parked (R24:1214-1216); D25:41 "LAND UNDER 89" | THE_HANDOFF.md:53-56, :79-82; session/STATE.toml:79; session/harness/claude-code.md:90 and 7 other adapters still teach it | boot files state today's rule | yes: ruled 14, cut "for now", verdict to land, still absent; no person effect |
| 4 | 09-13 | R13:58 | 22: does dirty work travel | selected; a patch push was declined (R13:67-68) | "No, and say so plainly in the pause" | none | never | tools/session.py:3236, :3304 | — | no |
| 5 | 09-13 | R13:70; SA:174 | 23: order of work | only selected; SA:174 names another subject (R15:179-181) | "The restraint, then the doctrine, then item 1" | none | 49; 65 | none direct | — | no |
| 6 | 09-13 | R13:77 | 24: the kill list | only selected | "Kill all six" | none | never | no CODEOWNERS at M | token canary kept | partly: canary killed 09-13; a limit stopped both makers "for four days" from 09-19 (R24:699-700); causation not established |
| 7 | 09-13 | R13:87 | 25: shreddable AI prose before item 1 | only selected | "Before item 1" | none | 44 | prose stored in spine.ai_prose and shown in the console evidence view (0124…sql:152-168); shred_envelope has no production caller (envelope.py:84 only); L:192 RED | — | no: harder cure first; the erasure act still has no caller |
| 8 | 09-13 | R13:96 | 26: the AI door's role | only selected | "Correct its words, keep it advisory" | none | 89 (R24:1017) | tools/door.py:32 | — | no |
| 9 | 09-13 | SA:58 | 27: who merges | only selected | "I merge, except checker changes." | none | 46, 54, 57, 64, 89 | none direct | he merges each | partly: its two-checker floor (SA:61) cut to one by 89 (R24:1012-1013) |
| 10 | 09-13 | SA:68 | 28: could-not-judge | only selected | "Record it, don't block." | none | 58 narrowed | evals/check_landing.py:20 | — | no |
| 11 | 09-13 | SA:75 | 29: deletion rule | SILENT (SA:13-16) | as written | none | never | none direct | — | no; "no moral authority" (SA:15) |
| 12 | 09-13 | SA:82 | 30: routine maintenance | HAND, never put to him (SA:17) | as written | none | never | n/a | — | no |
| 13 | 09-13 | SA:102 | 31: a stale stamp | SILENT | "A stale stamp is a reported state, not a blocker." | his act | 45, 62, parked (R24:1214) | crucible/BOOK_0_MANIFEST.md:249 binds fix_plan.md; D25:39 "303 bound paths have moved" | a fresh stamp before the examination | yes: silence made staleness normal (not re-run by me: boot.sh is on my never-line) |
| 14 | 09-13 | SA:107 | 32: credentials | SILENT | the hand never holds one | none | 97 | n/a | — | no |
| 15 | 09-13 | SA:114 | 33: decisions in neither set | RULED; the grant disclosed (SA:122-124) | "Act, log a presumed ruling." | none | SR-7, 100, 101 | exchange/PRESUMED_RULINGS.md at M | he rules each | partly: "the hand decides" becomes the default (see row 81) |
| 16 | 09-13 | SA:130 | 34: rule-cures exempt | SILENT | as written | none | never | n/a | — | no |
| 17 | 09-13 | SA:135 | 35: no stale counts in law | SILENT | as written | none | never | n/a | — | no |
| 18 | 09-13 | SA:143 | 36: citable only if prior | RULED | "No — must predate." | none | never | n/a | — | no |
| 19 | 09-13 | SA:152 | 37: no maker bounds a checker | HAND | as written | none | never | n/a | — | no |
| 20 | 09-13 | SA:158 | 38: evidence retrievable | HAND | as written | none | never | n/a | — | no |
| 21 | 09-15 | R15:35 | 40: checker as required check | rec first: required after CannotRun→0; required as-is; advisory until Codex; advisory forever; hand's interest named (R15:55) | "Required, after CannotRun→0" | none | 55 | n/a | — | no: enforcement first |
| 22 | 09-15 | R15:60 | 41: trailers | rec first; Landing-Basis + warn; Landing-Basis only | "All three, as built." | none | — | n/a | — | no |
| 23 | 09-15 | R15:73 | 42: restraint before Codex | rec first; after | "Before — as soon as green." | none | — | n/a | — | no |
| 24 | 09-15 | R15:83 | 43: doctrine scope | rec first, the cheaper: sealed pair; all fifteen; cut; defer | "Sealed pair only, under ruling 21."; "The other thirteen keep it for now" (R15:104) | later unit | 60; parked; D25:41 | as row 3 | as row 3 | yes: cheaper scope first; remainder never landed |
| 25 | 09-15 | R15:110 | 44: migration 0124 | rec first; P0 waits; he arbitrates | "P0 keeps 0124; Codex renames to 0125." | none | SR-3 | db/migrations/0124_… at M | — | no |
| 26 | 09-15 | R15:121 | 45: stamp cure | rec first, ambitious: both edits; edit 2; advisory; leave red | "Both edits." | later unit | parked; D25:39 "KEEP PARKED" | no §4.2 stamp clause (git grep → none); MANIFEST:249 still binds | a stamp that survives landings | yes: chosen cure parked; tree = "leave it red" |
| 27 | 09-15 | R15:137 | 46: Codex merges | rec first; he merges; Claude hand merges | "Codex merges its own, under ruling 27's conditions" | none | 65 | n/a | — | no |
| 28 | 09-15 | R15:150 | 47: gating | rec first; per-landing clear; 10-min notice | "Autonomous on detection." | none | — | n/a | — | no |
| 29 | 09-15 | R15:162 | 48: erasure scope | rec first, cheaper; leave open; class erase now | "Slice-scoped as built; narrower erase when a real need appears." | later | never | envelope.py:84-108 erases the whole slice; no production caller; L:192, :199 RED | erase one class alone | partly: deferred with no trigger; the built road erases more, not less |
| 30 | 09-15 | R15:174 | 49: disjoint landings first | rec first; strict order | "Yes, disjoint + local checker." | none | suspended by 55 (R23:90-93) | n/a | — | no |
| 31 | 09-15 | R15:196 | 50: second refusal | rec first; keep the page | "Yes, method change replaces the page." | none | 59 | n/a | — | no |
| 32 | 09-15 | R15:216 | 51: canon shape | rec first; §4.7 as written | "Yes, canon shape." | later unit | parked; D25:38 | not in force | — | partly: ruled, then parked |
| 33 | 09-15 | R15:239 | 52: generator | rec first, ambitious; after item 1; none; interest named (R15:255-258) | "Yes, before item 1." | later unit | D25:38 "asleep for the build phase under 89, not repealed" | no generator (git grep "bare numeral\|facts file" in evals/ tools/ scripts/ → none) | counts written by instruments | yes: never built; hand-typed counts remain |
| 34 | 09-23 | R23:25 | 53: who runs restraint's gate | rec and default: "I run them now"; "You run them" | "I run them now" | none | — | n/a | — | partly: interest "was not named to him" (R23:15-16) |
| 35 | 09-23 | R23:43 | 54: delegate three merges | rec: delegate all; keep all (the default); delegate two | "Delegate all three" | none | 64, 89 | n/a | — | partly: same as row 34 |
| 36 | 09-23 | R23:73 | 55: when required | rec: now; after restraint (default); advisory | "Require it now" | none | executed (R23:96-103) | n/a | — | no |
| 37 | 09-23 | R23:105 | 56: evidence landing | rec, ambitious: all 117; 66 reports (default); exempt dir; captures only | "All 117, abbreviated" | later unit | parked; D25:40 re-cut smaller | no evidence/doors path names restraint (0 of 322) | agents' errors retrievable in the repo | yes: parked, re-cut, absent |
| 38 | 09-23 | R23:129 | 57: merge method | rec: --rebase; keep --squash (default) | "--rebase" | none | R24:1245-1246 | THE_HANDOFF.md:1222 and land.sh:612 still teach --squash | — | no (the docs drift) |
| 39 | 09-23 | R23:147 | 58: env failures | rec/default: keep refusing; route to could-not-judge | "Keep refusing" | none | — | n/a | — | no |
| 40 | 09-23 | R23:166 | 59: third refusal | rec/default: park; page you | "Park behind nothing" | none | never | n/a | — | no |
| 41 | 09-23 | R23:183 | 60: the 13 files | rec: all 13; §0.1 only; leave (default) | "Cure all 13" | later unit | parked; D25:41 | as row 3 | as row 3 | yes: as row 3 |
| 42 | 09-23 | R23:199 | 61: one vs two checkers | rec/default: no change; amend 19 | "No change" | none | 89 next day | n/a | — | partly: "the stricter, two" lasted one day |
| 43 | 09-23 | R23:216 | 62: re-freeze when | rec/default, cheaper: not now; right after the stamp | "Not now" | his act | stamp parked | stale (row 13) | freeze before the examination | yes: cheaper first; not run |
| 44 | 09-24 | R24:39 | 63: scanner reads the never-open set | rec A, "Cost: one sentence"; B CI oracle; C he runs it; cost stated for A only | "A — narrow machine exception (Recommended)" | none | SR-2(ii) | n/a | — | no |
| 45 | 09-24 | R24:78 | 64: instrument changes by the hand | rec A; B weekly batches; C keep 27; interest named | "A — SR-1 as written (Recommended)" | none | 89 | CHECKER_CHANGES.md at M | he merges checkers | partly: his merge removed; third door kept |
| 46 | 09-24 | R24:124 | 65: one hand; P0 next | rec A; B; C | "A — one hand; P0 next (Recommended)" | none | 79 | n/a | — | no; "His silence is not a ruling" (R24:187-188) |
| 47 | 09-24 | R24:190 | 66: enactment | rec A, "about ten minutes"; B "Cheapest for you"; C | "A — you commit once today; SR-8 after (Recommended)" | none | 95, 98 | bd1f50a9 on M | — | no: not the cheapest |
| 48 | 09-24 | R24:234 | 67: R2's sentence | rec A, "one sentence"; B; C | "A — strike it; ruling 13's rule instead (Recommended)" | none | — | SA:222 | — | no |
| 49 | 09-24 | R24:268 | 68: vault width | rec A, "one sentence"; B; C | "A — your session reads all; agents none (Recommended)" | none | R24:1445 | n/a | — | no |
| 50 | 09-24 | R24:305 | 69: seat the words, then weekly | rec A (cost stated); B; C not recommended | "A — sit now, then weekly (Recommended)" | none | 90; 100; 125; 150 | SEATED_SENTENCES unchanged since d4a9d8da; no "not seated" marker in product code | — | no (see row 81) |
| 51 | 09-24 | R24:355 | 70: enact D10 v3 now | rec A, "one word"; B reword; C leave G-1 RED | "A — enact D10 v3 now, under 64 (Recommended)" | later unit | 92 | L:138 "G-1 is not on `main`"; L:160 RED | an approval bound to the reviewed artifact | yes: doored SAFE 09-24, never landed, no record of why |
| 52 | 09-24 | R24:390 | 71: AC-1's channels | rec A, "nothing is re-built"; B in-app + SES "as §6 is written"; C email only | "A — SMS + email, as pivoted and built (Recommended)"; "The in-app inbox joins when a pilot demands it." | pilot | 137 in part | only notify/sms.py and notify/email.py; no inbox; both wires fake | the in-app inbox of GROUNDWORK §6 | partly: as-built first |
| 53 | 09-24 | R24:425 | 72: provisional numbers | rec A; B; C ratify each | "A — SR-4, and the amendment today (Recommended)" | provisional | first ratification list at digests/2026-09-30-0900.md:75 | exchange/PROVISIONAL_SETTINGS.md absent at M and in every ref (git log --all); ARCHITECTURE.md:246 at 6.0 s | numbers ratified before use | yes: no register; no ratification found in R30 |
| 54 | 09-24 | R24:462 | 73: week-8 re-forecast | rec A, "nothing from you today"; B AC-6 240; C narrow floors; D keep dates | "A — re-baseline to the critical path; floors unchanged (Recommended)" | none | 146, 157 | L: 212 rows, 64 RED | — | no: floors whole |
| 55 | 09-24 | R24:510 | 74: routed-unassigned clock | rec (i); (ii); (iii) | "(i) the sealed ack_deadline; the 240-min row for overrides (Recommended)" | none | never | escalation.py:250-290 | — | no |
| 56 | 09-24 | R24:546 | 75: elevated cards | rec (b); (a); "(b) is the smaller build" (R24:571) | "(b) hold; count them and make the wait visible (Recommended)" | his act ("neither asked today") | 140 (R30:127-131) | worker.py:1103-1166; L:204 WAITS-FOUNDER | elevated cases reach a work order | partly: smaller first; conservative |
| 57 | 09-24 | R24:573 | 76: which report walks | rec β; α | "β walks it; α is one of AC-1's eight (Recommended)" | none | never | the loop walks utility.electric_power (tests/test_living_loop.py:180); L:137 "β … is not walked"; L:154 RED | the reporter asked if the fix held | partly: ruled but unbuilt; still counted as owed |
| 58 | 09-24 | R24:601 | 77: words or code first | rec A, "one line in your hand"; B token first | "A — amend the sentence to name the tree's mechanism (Recommended)" | later | never | ARCHITECTURE.md:553-562 amended; load_token has no production caller (token.py:333); L:161 RED | the send path refuses by type | yes: words first; code still RED |
| 59 | 09-24 | R24:648 | 78: pilot fact | no rec; build to program; conversation; dated pilot | "A first conversation is live; no date" | Phase 2 | 146 | L:316, :317, :323 SCOPE-PHASE-2; L:247 unconfigured | Phase-2 items behind the skeleton | partly: move-up not reflected; its Amends line borrows an unselected option (R24:1125-1126) |
| 60 | 09-24 | R24:675 | 79: second engineer | no rec | "No hire within ninety days" | none | — | n/a | — | no |
| 61 | 09-24 | R24:696 | 80: parallelism | rec (park when hit) NOT chosen | "A second seat or plan is coming" | his act | 105 | CAMPAIGN_CONTRACT.md:53 "⚠ OPEN" | — | no: more capacity chosen |
| 62 | 09-24 | R24:726 | 81: depth vs breadth | rec; one quarter; shadow-ready first | "Skeleton first; horizon two quarters or more (Recommended)" | Phase 2 | 146, 157 | L:127 understanding witnessed "only on a stand-in" | — | no |
| 63 | 09-24 | R24:765 | 82: witness offices | rec A revive; B fold; C lapse | "A — revive on cadence, run by the checking lineage (Recommended)" | none | never | no run recorded (INV-JP-6.md:288); R24:1465 "waiting, not done" | a monthly outside reader | partly: ruled, not run |
| 64 | 09-24 | R24:789 | 83: ratification recovery | rec A; B; C each item | "A — bounded current replacement (Recommended)" | later | never | not verified | — | not established |
| 65 | 09-24 | R24:815 | 84: Q11/Q12 | rec, cheaper: defer; Q11; Q12; both | "Nothing; both stay deferred (Recommended)" | phase gate | Q12 half by 141; Q11 never | — | hidden-evaluation custody settled | partly |
| 66 | 09-24 | R24:838 | 85: SES / Twilio / AWS | rec; both now; neither | "SES domain this week; Twilio when the pilot shape needs it (Recommended)" | his act; pilot | R24:1455 "Leave … for later"; 111; 138 | L:214 WAITS-FOUNDER; ACTIVATION_SHEET.md:40 | a real-wire email row | partly: "this week" unmet 7 days later |
| 67 | 09-24 | R24:884 | 86: consolidation | rec A; B defer | "A — inventory by the checking lineage; you rule at a sitting (Recommended)" | later | never | sweep-1…:82 "inventory is not produced"; none found at M | — | partly |
| 68 | 09-24 | R24:905 | 87: four small acts | ticks | all four, with his words | his act | bd1f50a9 | 1_Vision.md:110, :140 | — | no |
| 69 | 09-24 | R24:942 | 88: seven standing rules | rec; all but SR-7; all but SR-7 and SR-10 | "Grant all seven as recommended (Recommended)" | none | 101; 125 (R30:27) | digests at M: 09-24, 09-25, 09-26, 09-28, 09-30 ×2; none for 09-27 or 09-29 | collisions wait for him | partly: SR-10 lapsed |
| 70 | 09-24 | R24:989 | 89: lighter process | rec; lighter for all; lighter for product only; interest named only after the question: "fewer doors per landing" (R24:1024-1025) | "Lighter process for all; instruments keep the bypass door (Recommended)" | none | never | n/a (process) | two non-builder checkers | yes: two cut to one; the 09-13 lesson kept only for instruments |
| 71 | 09-24 | R24:1038 | 90: seating | seat all / all but / own words | "Seat all of §1 as drafted" (and §2–§4) | none | 150 | ride-back unbuilt: L:153 RED | — | no |
| 72 | 09-24 | R24:1078 | 91: mind at the top | his words; no options | — | none | — | n/a | — | no |
| 73 | 09-24 | R24:1136 | 92: D10 + G-1 jointly | rec A; B; C; interest "one landing instead of two" | "A — jointly, one landing (Recommended)" | later unit | never | as row 51 | as row 51 | yes |
| 74 | 09-24 | R24:1168 | 93: §22 seal | rec A; B; C | "A — in your enacting commit today, as act 10 (Recommended)" | none | CHECKER_CHANGES.md:17 | ai-code-gates.yml:67-73 | — | no (its purpose, G-1 + D10, never landed) |
| 75 | 09-24 | R24:1252 | 94: addenda shape | rec A; B | "A — verbatim + 67's substitution + dated READ-WITH notes (Recommended)" | none | — | SA:203-255 | — | no |
| 76 | 09-24 | R24:1282 | 95: SR-12 | rec A; B; C; interest named | "A — grant SR-12 as stated (Recommended)" | none | — | n/a | — | partly: six enactments move to the hand |
| 77 | 09-24 | R24:1319 | 96: floors law 4 | letters: A Gate A now, "on your accounts and money"; B small box, rec, "no money"; C floors fall to Phase 2's exit | "B — amend law 4: Phase 1 runs them on the pinned small box (Recommended)" | Phase 2 | never | MERGED_FLOORS_PROPOSAL.md:106-116; L:141, :148, :151 UNMEASURED | staging measured inside Phase 1 | yes: the cheaper road was recommended |
| 78 | 09-24 | R24:1352 | 97: SES sandbox grant | rec A; B | "A — yes, bounded to the sandbox and my verified recipient (Recommended)" | his act | 138 | unexercised (email.py:50) | — | no |
| 79 | 09-24 | R24:1399 | 98: supervised exception | his words; the hand counselled "not under his name" (R24:1403) | his ruling | none | R24:1445 | bd1f50a9 in his identity | he types every step | partly: the harness refused twice (R24:1411, :1423); not routed around; he lifted the classifier |
| 80 | 09-24 | R24:1471 | 99: blessing + testing doctrine | his words | — | his act (pointer) | 103, 110 | no TESTING_DOCTRINE in CLAUDE.md or AGENTS.md at M; last sealed-pair commit bd1f50a9 | the doctrine in both loaders | partly |
| 81 | 09-25 | R25:5 | 100: delegation boundary | only selected recorded | "Promise-line boundary" | none | 101 | a reporter-facing sentence is "The hand's words, under ruling 100" (api/app.py:382-394), not marked draft | he seats every member-facing word | partly: against 69's "a machine never authors what a frightened person reads" (R24:311-312) |
| 82 | 09-25 | R25:8 | 101: presumption clock | only selected | "24 h, promises never presume" | none | — | n/a | — | no |
| 83 | 09-25 | R25:11 | 102: Monday's nine | only selected | "Rule the four, I take the five" | none | 115–118 | PR-11…PR-15 not examined (4778/4779) | — | no: promise items kept his |
| 84 | 09-25 | R25:14 | 103: sealed-set cadence | only selected; asked twice | "Hybrid: nothing waits + weekly slot" | his act | never | no sealed-pair commit since 09-24; CLAUDE.md:262-268 still says tail-first | pointers in the loaders | partly: 09-28 slot unused |
| 85 | 09-25 | R25:17 | 104: parked packages | only selected | "Read and verdict per package" | none | D25:37-43 | "LAND UNDER 89" items 3 and 4 not landed | — | partly |
| 86 | 09-25 | R25:20 | 105: resources | his words | — | none | — | n/a | — | no |
| 87 | 09-25 | R25:27 | 106: live tail | only selected | "Retire both" | his act | never | CLAUDE.md:262 still names fix_plan.md's tail | — | partly |
| 88 | 09-25 | R25:30 | 107: ledger home | only selected | "exchange/CAPABILITY_LEDGER.md" | none | — | L and test_capability_ledger.py at M | — | no |
| 89 | 09-25 | R25:33 | 108: completion claim | only selected | "Adopt, after the ledger is green" | later | 146, 157 raised the bar | 64 RED | — | no |
| 90 | 09-25 | R25:36 | 109: stranger's clone | only selected; its text: "cheaper, and a day can pass without a transcript" | "On demand before each digest" | none | 157 needs it | scripts/ = land.sh only; no evidence/stranger/; tools/stranger.py:2 "NOT the fresh-clone M5 ceremony"; DOCKET-2026-09-26.md:417 | a nightly transcript (THE_MEASURING_SYSTEM-2026-09-25.md:62) | yes: cheaper cadence; R25:37 "The script and its landed transcript stand" is false at M |
| 91 | 09-25 | R25:39 | 110: doctrine readings | only selected | "Wider set; 'nothing caught' named" | none | — | CHECKER_CHANGES.md:175, :180, :196: 56 removed or folded, 5 "nothing caught"; door disputes 6 (:181) | — | partly: :197's reading of 110 differs from R25:40 |
| 92 | 09-25 | R25:42 | 111: the real world | four selected; others not recorded | the four quoted there | his act; pilot | 138, 139 | L:214, :216 WAITS-FOUNDER; tsa.py:42-43 | — | partly |
| 93 | 09-25 | R25:45 | 112: beauty | only selected | "Neither yet; decide later" | later | 147 | existing tokens only | — | partly |
| 94 | 09-25 | R25:48 | 113: scope | two selected | "Standing surface in scope now"; "Multilingual intake as a Phase 5 row" | Phase 5 | 144 | L:313 RED; no standing page in web/src; L:329; AC-14 "2 of 12 lanes" (L:150) | multilingual intake in Phase 1 | partly |
| 95 | 09-25 | R25:51 | 114: wake-ups | selected; two permission rules declined | "Merge-free wake-ups" | none | — | n/a | — | no |
| 96 | 09-25 | R25:54 | 115: machine `done` | the hand recommended the other; the chosen text reads "Cheaper; the promise is weaker." | "Keep the machine's done" | none | never | workorder/store.py:768; L:156 AMBER | only a named human asserts done | yes |
| 97 | 09-25 | R25:57 | 116: STOP scope | the hand recommended one opt-out for every channel; the chosen text reads "Smaller; a member who said stop by SMS may still be emailed." | "Per-channel opt-out, as today" | none | never | api/app.py:750-752 (SMS only); app.py:1318-1390; L:237 AMBER | one STOP withholds every wire | yes |
| 98 | 09-25 | R25:60 | 117: outsider | rec chosen | "Re-enter triage" | later unit | — | L:238 AMBER; app.py:382-394 | — | no |
| 99 | 09-25 | R25:63 | 118: zero audience | rec chosen | "Rest only when nothing is in flight" | none | — | notify/lifecycle.py:503-566; L:157 AMBER | — | no |
| 100 | 09-24 | R24:1213-1217 | 03:40 campaign queue (relayed) | "Ready + product, lean rules (Recommended)"; "Only what's ready now"; "Stop now"; "Keep the full queue" | "Park the stamp, evidence archive, 13-file cleanup and handoff note." | later unit | D25:37-43 | rows 3, 26, 37 not on M | the full queue | yes |
| 101 | 09-24 | R24:1222-1224 | 04:09 Q1: ceremony amendment | rec | "Park it (Recommended)" | later unit | D25:38 | asleep | — | partly |
| 102 | 09-24 | R24:1224-1225 | 04:09 Q2: P0's two false sentences | rec | "I fix the two, no re-review (Recommended)" | none | never | P0 landed (SA:248-249) | re-review | partly: fixed by its maker without a checker |
| 103 | 09-24 | R24:1226 | 04:09 Q3: owner of item 1 | rec | "Hand it to the build hand (Recommended)" | none | 65 | n/a | — | no |
| 104 | 09-24 | R24:1228-1231 | 05:17 workspace clean-up | four recs | "Delete as planned, keep reports" (and three more) | none | never | outside the repo | — | not established |

## Could not verify
- The options not taken for 19, 21, 23–28, 33, 36 and 100–113. Only the selected option is recorded. I searched C's HEAD for the option labels (dockets, digests, PRESUMED_RULINGS) and found none.
- That he gave rulings 53–99. The records themselves say this is NOT ESTABLISHED (R23:249-251; R24:32-33).
- The stamp's state (rows 13, 26, 43). Measuring it means running `crucible/boot.sh`, which is on my never-line, so I did not run it.
- Row 64: I did not trace the recovery lane (M-6/M-7).
- Row 92: the design-partner search is outside the repository.
- Row 104: the campaign workspace is outside the repository.
- Row 63: my evidence is absence from main's records only. The vault audits are walled and I did not open them.
- Row 7: I did not trace which screen renders `_prose`.
- Row 37: I did not find the two 2026-09-12 protection captures, but they may sit under other names.
- Rows 51 and 73: no record after 2026-09-24 says why G-1 + D10 did not land.
- Row 91: I did not judge whether CHECKER_CHANGES.md:197 misreads R25:40.
- Row 83: PR-11…PR-15 were not examined; they are 4778/4779's scope.
