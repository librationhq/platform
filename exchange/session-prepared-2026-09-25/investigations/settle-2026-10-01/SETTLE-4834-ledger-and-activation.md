*Saved by the orchestrator from investigator 4834's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4834: the ledger's unbuilt rows, the promises with no row, everything deferred past the build, and the founder's own acts

## Basis

**Who ran this.** Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort; the founder asked for high. I ran as defined. The harness does not show me my effort level, so I cannot confirm it.

**Clock** (`date`): start Thu Oct 1 15:56:28 IST 2026, end Thu Oct 1 16:16:52 IST 2026.

**Mode.** Report-only. I edited no tracked file, spawned no agent, used no network and no `gh`, started no container and ran no test suite. I wrote only scratch files under `<S>/4834/`.

**Trees.**
- C = `claude/checkpoint-continuation-20260923`. It was `26fadf2db` at start and `91ac05133` at end. The move adds only records: the founder's instruction file, this sweep's briefs, and two docket lines (`git diff --stat 26fadf2db HEAD`, 11 files).
- `origin/main` = `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`, read through C with `git show` and `git grep`. It did not move.

**Read whole:**
- COMMON.md and SCOPE-4834;
- THE_HANDOFF §8, lines 1932–2112;
- `origin/main:exchange/CAPABILITY_LEDGER.md`: lines 1–128 read as text; all 212 rows parsed; every non-GREEN row's capability read, long rows to 420 characters;
- `origin/main:exchange/ACTIVATION_SHEET.md` (389 lines);
- `origin/main:1_Vision.md` (140 lines);
- `PROGRAM-PHASE-1.md` (1,041 lines);
- C `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`, all three stops;
- C `RULINGS_2026-09-30.md` (rulings 122–197);
- C `QUESTIONS-RESERVED-2026-10-01.md`;
- C `PROVISIONAL_SETTINGS.md`;
- C `AUDIT-OF-FORKS-2026-10-01.md`;
- table `AUDIT-4781-…`.

**Read in part:**
- RULINGS_2026-09-24: rulings 71, 82–85, 96, 97;
- RULINGS_2026-09-25: rulings 100, 102, 103, 111–118;
- GROUNDWORK §6 (lines 200–407);
- ARCHITECTURE §5 (lines 93–130, 210–230, 460–480 and 1436–1458, plus targeted greps);
- `capability-map-INV-4526.md` §1.5, §1.6 and §5;
- `CAMPAIGN_CONTRACT.md:200-226`;
- `evals/run_evals.py:148-192`;
- `intake/damper.py:55-70` and `:210-245`;
- `understand/runs.py:150-185`;
- `window.py:15-45`;
- `infra/README.md:115-145`;
- the founder-acts report INV-4707 (the two scopes and "For the founder");
- the adapters plan v2 ("WHAT GOES TO THE FOUNDER");
- PRESUMED_RULINGS, the docket, T-4779 and T-4780 by grep only.

**Abbreviations used below:**
- `L:n` = line n of the ledger on `origin/main`.
- `PROG:n` = PROGRAM-PHASE-1.md.
- `TS` = the THIRD STOP section of the handoff note (lines 131–205). `TS§D` is its landing order (:179-181).
- `R30:n`, `R24:n`, `R25:n` = the rulings files.
- `QR:n` = the reserved-questions file.
- `AS:n` = the activation sheet.
- `RC` = the unlanded ledger re-cut `origin/claude/ledger-after-r16-4726-r2` @ `81b8ccaa6` (221 rows).
- **"unplanned"** = no plan folder for the unit under `P/investigations/` (checked by `ls`).
- **"planned"** = a plan with a SAFE plan door, but not built and not placed in TS§D.
- **"§D"** = placed in TS§D's order.
- **"§D-prereq"** = named in TS§D only as a prerequisite, never placed.

**Counts and how I got them:**
- **Ledger rows** = table lines with exactly 8 cells, header excluded (`<S>/4834/parse.py`). Result: rows 212 · GREEN 59 · AMBER 60 · RED 63 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 1.
  - This equals the ledger's own block (L:104-120) and the scope brief.
  - Non-GREEN = **153**.
- **GREEN by class:** refusal 53, loop 5, integration 1.
  - **0 of 72 `ac` rows and 0 of 25 journey rows are GREEN.**
  - All 72 `ac` floors read `UNMEASURED`.
  - `git ls-tree -r --name-only origin/main -- evidence/floors | wc -l` → 0.
- **Who owns each of the 153 rows today** (`<S>/4834/map.py`; each row assigned exactly once; missing `[]`, duplicates `[]`):

| Owner state | Rows |
|---|---|
| placed in §D | 13 |
| §D-prereq | 9 |
| planned, not on §D | 18 |
| capability landed on main, row not moved | 9 |
| landed (G-LS-1) | 1 |
| his act only | 5 |
| **NO OWNER** (17 SCOPE rows + the Judge charter) | 18 |
| **unplanned** (program unit only, no plan) | 80 |
| **Total** | **153** |

  - The assignments start from PROG Part A. The program's "his act" rows were then moved by rulings 160, 166 and 167.
- **RC against main** (same parser, both files):
  - RC has 221 rows: 9 added, 9 moved WAITS-FOUNDER→RED, 8 moved RED→AMBER.
  - G-LS-1 is AMBER on main but RED on RC, so RC is now stale.

**Facts of the briefs that the bytes contradict:**
1. COMMON says `exchange/ACTIVATION_SHEET.md` exists only on `origin/main`. C's HEAD carries the same bytes (`git diff --quiet HEAD origin/main -- exchange/ACTIVATION_SHEET.md` rc 0). The ledger is indeed absent from C.
2. C's tip moved during my run, as stated above.
3. The scope brief says the audit's A-rows run "A1…A36". T-4781 has A1…A37 (its own count at line 41, "37 canon-promise rows").
4. The scope brief says the program maps rows to units. It maps 136 rows, at a ledger of AMBER 59 / RED 64 (PROG:18). It maps no SCOPE-PHASE-n row (PROG:37). Main now reads AMBER 60 / RED 63 because G-LS-1 moved at #318.
5. The scope brief says to take each unit's state from TS§C/§D. TS§C/§D cover about 20 units. **Most program units appear nowhere in TS**, so I took their state from the plan and door folders.
6. COMMON's list of unlanded branches omits `origin/claude/ledger-after-r16-4726-r2`. That branch carries the ledger's next state, and TS§D does not place it.

## The table

### (a) Every ledger row that is not GREEN, with its owner

Two added columns: **state** and **depends on**. "Smaller road" is coded as: hand = the hand's recommendation · ruling-framed = his ruling as framed to him · plan = a plan's default · silent = nobody decided.

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is | state | depends on |
|---|---|---|---|---|---|---|---|---|---|
| L-S2 | L:127; PROG:68 | Understand runs only on a stubbed mind in tests; last real-provider record 2026-08-29 | Every report understood by the real model in a running process, graded | silent | his paid fire (143), after MD-1/U2 (adapters plan SAFE, door 4743; not on §D) | F2 — his key and money | cheap | AMBER | MD-1 → fire (AS:172-212) |
| L-S4.close | L:130; PROG:85 | Close route exists; the loop test closes by a `record_poll` stand-in; "written, not walked" | Ruling 76's report closed through the console route, beats only | silent | LS-2 · unplanned · not on §D | H — engineering; a bound-file re-binding | cheap | AMBER | IF-3 (landed); ruling 194's rule |
| L-S5.verify | L:132; PROG:378 | Attestation and texted ride-back built; sample sends missing | Wide-impact cards ask a sample of recipients whether the fix held (ARCH:364-366) | silent (T-4781 A10) | VR-1 · unplanned | H | costly (migration) | AMBER | IF-3 |
| L-S6 | L:133 | Five of §5.5's six steps run; step 2 (the doubt margin) is not invoked | Every margin person told or parked for a named human, under ruled rules for all classes | hand recommended "Step 2 for the wedge"; he took "All of step 2 now" (R30:333-336) | AU-2 · errata re-check SAFE (door 4791) · §D after LK-1, LK-2, IF-2, RA-1 | F5 — Batch E's E-6, who is left untold when the cap binds (QR:95); F1 for E-8 canon texts | costly to reverse | AMBER | LK-1, LK-2, IF-2, RA-1, Batch E |
| L-S7 | L:134 | Notify runs over fake wires only; no provider is wired | One real SES-accepted row before the claim (167); real reach at activation | ruling-framed: 71 option A, "nothing is re-built" | AD-3/U3 + U5 (adapters plan SAFE) + his SES act · not on §D | F2 — his domain and account | cheap | AMBER | U3, U5, AS §1 |
| L-S8 | L:136 | Chain and anchoring under the local test authority only | Checkpoints stamped by DigiCert then Sectigo under the ceiling, verifiable by a stranger | silent; 191 raised the ceiling to 1,200/day | PF-1/U4 · planned | H build; F2 activation (138) | cheap | AMBER | U4; his roots file; adapters F-5 |
| AC-1 | L:137 | One scenario once; β not walked; no real understanding pass, no real wire | Eight scenarios, ≥30 clean runs, a real SES row, the ride-back walked, a floor record | ruling-framed (71); partly reversed by 167 | A1-1 · unplanned | F1 — only α and β of the eight are named (PROG:966); ratification his (156) | cheap | AMBER | LS-2, the eight, U3, MD-1 fire |
| AC-2 | L:138 | Lock 1's type check is off the send path; G-1 not on main; policy floors unbuilt | No dispatch without approval at type, schema and worker; 54+18 matrices; 200×2 race | silent: G-1+D10 doored SAFE 09-24, never landed (T-4776 #51) | LK-3 · unplanned | F1 — the 9 authorization mutations are not in permitted sources (PROG:968) | cheap | AMBER | LK-1, LK-2 |
| AC-3 | L:139 | Lawful-move trigger present; an SMS gets `gateway_accepted` at provider accept (`send.py:153`) | Every pair, 1,000 sequences, his 12 conditions; SMS "reached" only on the carrier receipt (161) | silent: "No door or ruling ever decided this" (R30:301) | DL-1 · ready to land as L11 (TS§C2, §D1); SMS-1 witnesses built (TS§C10) | F? — the 12 conditions are his to publish (149; AS:101-128) | cheap | AMBER | his 12; SMS-1; ruling 194 |
| AC-4 | L:140 | Web redirect, deflection seal and hold built; retry ladder owed; SEC-5 open (`damper.py:34`) | Texted and web emergencies end lawfully; desk contacted at ratified cadence; ≈40-trace floor | plan: PR-81's 60 s values over ratified Registry row 15 (T-4781 B2) | EM-5 · unplanned | F1 — "the 4 handoff outcomes" not found (PROG:972) | cheap | AMBER | EM-1…4, RX-1, IF-2 |
| AC-5 | L:141 | 4.5 s budget and breaker timed only in isolation, on a stubbed call | 200×3 timed runs, fault-injecting provider, on the pinned box | ruling-framed: 96 B ("no money") over A ("on your accounts and money") | FM-1 · unplanned | H — the box is the hand's (102; PR-15) | cheap | AMBER | a quiet box (PROG:1003) |
| AC-6 | L:142 | 179 of 824 cases authored | 824 cases graded on the real provider, in tranches | he kept 824 (73, the larger road) | CP-2 · unplanned; his fires (143) | F2 — paid fires | cheap | AMBER | CP-1, CP-2 |
| AC-7 | L:143 | axe + readability only; ten acts have no screen; no assistive-technology run | Professional certifies 72 runs; every act on a screen, by keyboard and screen reader | ruling-framed: Q12 deferred (84); 141 started the searches | his contract (141; scope at `exchange/procurement/`) + SC-1…4 | F2 contract; F1 — the 24 journeys and 6 profiles are not in permitted sources | cheap | AMBER | SC-1…4 |
| AC-8 | L:144 | Four of six gate checks run; judgment-invariants and exit-drill waived (`run_evals.py:152-182`) | All six executed; meta-suite; 1,440-case injection corpus | his waiver of 2026-08-19 | OR-2 · unplanned; OR-1 plan v3 after door 4742 refused v2, no re-check recorded | F1 — un-waiving is his sealed-file act | cheap | AMBER | OR-1 |
| AC-9 | L:145 | Bounded as-recorded read landed (L2/L6) with five exclusions, including graph/membership history | "What did the system know about card X at T", across events, graph and memberships | plan: the as-of plan v3 dropped FF-2/FF-3 "not raised" (T-4780 #36) | AO-1 · unplanned | F1 — 8 shapes × 4 domains and 24 probes are not named (PROG:982) | cheap | RED | IF-6, IF-6b |
| AC-10 | L:146 | Create lease holds; resume, reaper and dead-letter not wired | A worker killed mid-fan-out drops nobody; ambiguity reconciled | silent: ruling 7 of 09-03 settings never built (T-4781 B6) | DL-4 · unplanned | F1 — the 12 durable boundaries are not found | cheap | AMBER | IF-2, DL-2, DL-3 |
| AC-11 | L:147 | 24 examples per property against a floor of 2,000; recipient suite missing | 2,000 per property in CI, 20,000 at signoff; recipient suite | silent ("the suite pins the shortfall") | RT-1/RT-2 · unplanned | F1 — 20 classes, 24 axes, harm-critical 8 not found | cheap | AMBER | RT-0 |
| AC-12 | L:148 | Tamper refusals built; salted commitment, second signer and load legs missing | Throughput on the box; freshness ≤5 min on the real authorities (191) | ruling-framed: 168 put real authorities third; 191 took the ambitious road | PF-4 · unplanned (+PF-2, PF-3) | H; F2 for the real runs (quotas and fees his) | cheap | AMBER | PF-1, PF-2, TH-1 |
| AC-13 | L:149 | No appeal producer, no member record route | Unwarned person's appeal answered by a named human; departed door; record-expired honesty | none: 144/158/165 first options, unbuilt | MB-7 · unplanned (via MB-2, MB-4…6) | H; F1 — the §18 row (165) is his keystrokes | cheap | RED | MB-2, MB-4…6, TH-1 |
| AC-14 | L:150 | 2 of 12 lanes; 28 of 2,400 utterances; `reassess_notice` has no caller | Twelve natively reviewed lanes; the grave classes; over-magnitude parks | ruling-framed: Q12 deferred (84) | TW-1 · unplanned; GS-1 §D; RA-1 §D | F2 — native contract (141); F1 — 5 of 12 lanes unnamed | cheap | AMBER | GS-1, RA-1 |
| AC-15 | L:151 | Reopen and H-5 exist; merge, retention, restore and exit do not | The worst-night trace with every cure armed | silent | RX-6 · unplanned | F1 — 11 perturbations and 16 assertions not found | cheap | AMBER | RX-1…5 |
| AC-16 | L:152 | Nothing sets `elevated`; the export carries the whole tenant chain | Reporter shielded at every surface; retro-elevation; backup resolves | silent (a ceiling disclosed: T-4781 A15) | SH-4 · unplanned | F1 — the 8 surfaces are not found | cheap | AMBER | SH-1…3 |
| G-LS-1 | L:153 | Texted ride-back landed in #318; a named operator approves each ask | Plus the earned standing rung and the web reporter's ask at her door | none (134–137 first options) | IF-3 · landed `e1273607` | H — GREEN needs an E* admission and a door (159) | cheap | AMBER | 159 |
| G-LS-2 | L:154 | No E* test of ruling 76's story through routes only | The entrance opener from POST to `resolved`, judged GREEN by the CLI | silent | LS-2 · unplanned | H | cheap | RED | IF-3; 194 |
| G-LS-3 | L:155 | AMBER with mechanism "—": "unsettled: whether step 2 is Phase-1 scope" — answered by 166 | Step 2 built | — | AU-2 · §D | H — the row is stale and should read RED; F3 if its words count as metadata (175) | cheap | AMBER | AU-2 |
| L-S4.machine-done | L:156 | A `system_job` may assert `work_done`; the proof records that no human did | A named human asserts every completion | **his ruling: "Keep the machine's done" — "Cheaper; the promise is weaker" — against the hand's recommendation (R25:54)** | EV-1 · unplanned | F5 — he chose the smaller road; reopening it is his | cheap | AMBER | 159 |
| L-S7.zero-audience | L:157 | Built as ruling 118 says | as built, admitted to E* | — | EV-1 · unplanned | H | cheap | AMBER | 159 |
| G-A1-a | L:158 | — | 8 scenarios, a fresh-tenant runner, ≥30 clean runs | silent | A1-1 · unplanned | F1 (the eight) | cheap | RED | LS-2 |
| G-A1-b | L:159 | `late_not_campus` held at model level only | A named human's late disposition performed at the store | plan: PR-126(7), "not started", never re-planned (T-4779 #22) | A1-2 · unplanned | H | cheap | RED | PR-30's two items |
| G-A2-a | L:160 | G-1 not on main; "lands after the founder's act 10" — act 10 is done (PROG:212) | Approval bound to an authenticated, reviewed artifact | silent (T-4776 #51) | LK-1 · plan SAFE (door 4771, 17 advisories); errata never extracted → a fresh plan door (TS§B3) · §D-prereq | H | costly (migration) | RED | fresh door |
| G-A2-b | L:161 | `load_token` not on the wire path | Token checked at the wire; legacy approvals refused (163) | none (163 first option) | LK-2 · as LK-1 | H | costly | RED | LK-1 |
| G-A2-c | L:162 | — | 54+18 matrices; 200×2 race | silent | LK-3 · unplanned | F1 (the 9 mutations) | cheap | RED | LK-2 |
| G-A2-d | L:163 | AMBER with mechanism "—"; whether `test_policy_floors` is lock 3 is unsettled | Lock-3 policy floors in the epoch | — | LK-4 · unplanned ("an investigation first") | H | cheap | AMBER | — |
| G-A3 | L:164 | — on main | All ordered pairs, 1,000 sequences, the 12 named conditions | ruling-framed: 149, then 156 | DL-1 · ready (L11) | F? (his 12) | cheap | RED | his 12 |
| G-A4-a | L:165 | An SMS tripwire card can reach no terminal | Texted emergency ends by a human's recorded attempt (126), then the automatic ladder (182) | hand: the interim first; "the destination is equal protection" (R30:41) | EM-1 · built `df4ffa79`, doors 4801 SAFE and 4802 SAFE/NO · §D after EM-2, MB-1, the 194 rule, a design door | H; F3 the operator word | costly (migration) | RED | 194, EM-2, MB-1 |
| G-A4-b | L:166 | Main says RED; RC says built in part on the fake desk at 0127's provisional 60 s; SEC-5 limit unmeasured | Desk contacted "2 min per contact, 3 attempts before next rung" (189); SEC-5's issuance limit | plan: PR-81's values, never brought (T-4781 B2) | EM-4 · unplanned; **the 0127 amendment 3 (189) appears in no plan, handoff or docket line** | H (189 ruled) | costly (CHECKed row needs a migration) | RED | — |
| G-A4-c | L:167 | Built and landed for the fictional enclosure (0127, L8); row not moved | as built, row moved | — | RC (door 4737 SAFE), not on §D | H (125) | cheap | RED (stale) | an RC re-cut |
| G-A4-d | L:168 | — | ≈40-trace matrix | silent | EM-5 · unplanned | F1 (the 4 outcomes) | cheap | RED | EM-1…4 |
| G-A6-a | L:169 | `grade()` partly built; no confusion matrix; may apply the language floor to the alphabetical top 3 (PROG:1005, not run) | The grading law as the floor states it | silent | CP-1 · plan B errata SAFE (4742) · not on §D | H (instrument change, 64) | cheap | AMBER | — |
| G-A6-b | L:170 | 645 cases unauthored | 824 cases | — | CP-2 · unplanned | H | cheap | RED | CP-1 |
| G-A6-c | L:171 | WAITS-FOUNDER | Graded runs on the real provider | ledger v1 from the map's F-gated item 19; 143: "I prepare, you fire, in tranches (Recommended)" over "One fire, at the end" and "Keep them held" | his (143) | F2 | cheap | WF | MD-1, CP-2 |
| G-A7-a | L:172 | Ten acts are API-only | Screens with focus-to-result and announcements | none (147 first option) | SC-3 · screens plan SAFE (4739) · not on §D | H; F3 his weekly lock (147) | cheap | RED | LK-1 (D10) |
| G-A7-b | L:173 | — | 24 browser-driven task scripts, one-bar and 6 degraded profiles | silent | SC-4 · unplanned | F1 — the browser CI job is his sealed-workflow act (PROG:713) | cheap | RED | SC-1…3 |
| G-A7-c | L:174 | The document is on main and says "All 50 criteria are NOT VERIFIED here"; RED by vocabulary | Each WCAG criterion verified | plan: PR-23 kept it RED | **NO OWNER able to move it — a document can never satisfy GREEN's mechanism rule** | F3 — ledger vocabulary (175) | cheap | RED | — |
| G-A7-d | L:175 | WAITS-FOUNDER | 72 manual runs by a professional over 4 AT pairs | map item 23; 141: "Start both searches now (Recommended)" over "Auditor now, speakers later" and "Both at the phase gate" | his contract | F2 | cheap | WF | SC-1…4 |
| G-A8-a | L:176 | — | Oracle meta-suite (6×4 + empty-list mutation) | — | OR-1 · plan v3, re-check not recorded | H (+bypass door) | cheap | RED | — |
| G-A8-b | L:177 | — | 1,440-case injection corpus | — | OR-2 · unplanned | F1 (9 surfaces × 8 families not found) | cheap | RED | OR-1 |
| G-A9-a | L:178 | Bounded read only; no valid-time layer | Belief time on the database's clock (132) | — | IF-6 · plan v5, door 4701 RECHECK-4 SAFE · not on §D (it was in the first stop's step 7) | H | costly (migration + trigger) | RED | — |
| G-A9-b | L:179 | — | 1,000 histories against a reference model | — | AO-1 · unplanned | F1 | cheap | RED | IF-6, IF-6b |
| G-A9-c | L:180 | — | The 23P01 exclusion leg | — | IF-6b · in the as-of plan · not on §D | H; his runbook line gates deploy (133) | costly | RED | IF-6 |
| G-A10-a | L:181 | `mark_ambiguous` has no beat caller; no reaper, no dead-letter | Reaper, resume, a visible dead-letter that pages (130), an unknown-outcome task (131) | silent (T-4781 B6) | IF-2 · plan v5 SAFE (4688); self-contained errata owed (handoff :64) · §D-prereq | H; F3 the new words (SR-5) | costly | RED | planner errata |
| G-A10-b | L:182 | `outcome_ambiguous` is terminal | Reopen for resend; 15-minute reconcile-or-escalate | — | DL-2 · unplanned | H | costly | RED | IF-2 |
| G-A10-c | L:183 | — | Coordinated wire/event candidate (another lineage's maker) | — | DL-3 · unplanned | H | cheap | RED | DL-2 |
| G-A10-d | L:184 | — | Kill harness, 12×250 | — | DL-4 · unplanned | F1 | cheap | RED | DL-3 |
| G-A11-a | L:185 | — | Depth 2,000/20,000, axes, covering arrays | — | RT-1 · unplanned | F1 | cheap | RED | RT-0 |
| G-A11-b | L:186 | — | Recipient-resolution properties | — | RT-2 · unplanned | H | cheap | RED | — |
| G-A12-a | L:187 | — | Salted commitment in both verifiers; `tsa2_ref` writer | — | PF-2 · unplanned (a bound verifier file) | H (+bypass door; 194) | cheap | RED | held fix; 194 |
| G-A12-b | L:188 | — | 342-fixture tamper corpus | — | PF-3 · unplanned | F1 (only families 11 and 17 named) | cheap | RED | PF-2 |
| G-A13-a | L:189 | WAITS-FOUNDER: "Member authentication beyond `unverified` (Q-36) is his" — overtaken by 144/145 | Receipt door + one-time-code door to record and standing, every view sealed | map item 21; 144: "Receipt for one report; a code for the record (Recommended)" over "A code, every time" and "Receipt only until sign-on" | MB-2 · unplanned (MB-1, the receipt half, is §D) | H; F3 the words; F1 the §18 row | cheap | WF (stale) | MB-1; PS-9 |
| G-A13-b | L:190 | No appeal producer | `appeal.opened` answered by a named human, sealed | — | MB-4 · unplanned | H; F1 — the judgment-invariants waiver goes false when this lands (R30:349) | cheap | RED | MB-2 |
| G-A13-c | L:191 | — | Departed-member door with proofing | — | MB-5 · unplanned | H | cheap | RED | — |
| G-A13-d | L:192 | — | `record-expired` after shred | — | MB-6 · unplanned | H | cheap | RED | MB-2, RX-2 |
| G-A13-e | L:193 | — | The 120-case matrix | — | MB-7 · unplanned | F1 | cheap | RED | MB-4…6 |
| G-A14-a | L:194 | No caller parks an over-magnitude change | A named human ratifies a parked change | none (164; 178 first option) | RA-1 · built `767a9d41`; ordinary door owed (TS§C8) · §D | H | cheap | RED | the door |
| G-A14-b | L:195 | WAITS-FOUNDER on the whole row; 2,372 utterances unauthored | Twelve lanes authored by the hand, reviewed by native speakers | map: the whole row parked, though D-061 gives authoring to the hand (PROG:186) | TW-1 · unplanned + his contract | H for authoring; F2 for review | cheap | WF | the twelve lanes |
| G-A14-c | L:196 | — | ≤10% benign false-redirect per lane | — | TW-2 · unplanned | H | cheap | RED | TW-1 |
| G-A15-a | L:197 | — | `card.merged` with hold transfer | — | RX-1 · unplanned | H | costly | RED | — |
| G-A15-b | L:198 | Landed (#233); one door, no re-run | admitted to E* | — | EV-1 · unplanned | H | cheap | AMBER | 159 |
| G-A15-c | L:199 | — | `retention.*` performers | — | RX-2 · unplanned | H; his retention values (72) | **irreversible for a person** (shred) | RED | PS values |
| G-A15-d | L:200 | — | A restore inside the anchor cadence | — | RX-5 · unplanned | H | cheap | RED | RX-2 |
| G-A15-e | L:201 | WAITS-FOUNDER: "The KEK act is his" — overtaken by 148 | Ceremony end to end on a key named a simulator; the real one his, with counsel | map F-gated; 148: "End to end, on a local key named a simulator (Recommended)" over "The ceremony's record only" and "Wait for the key service" | RX-4 · unplanned (RX-3 key wrap unplanned) | H on the simulator; F4 the real KEK | irreversible (real) | WF (stale) | RX-2, RX-3 |
| G-A15-f | L:202 | — | Worst-night harness | — | RX-6 · unplanned | F1 | cheap | RED | RX-1…5 |
| G-A16-a | L:203 | Nothing sets `shield_level='elevated'` | Elevation at route time; TCR-1's negative direction | silent | SH-2 · unplanned | H; work-order cadence (72) | cheap | RED | SH-1 |
| G-A16-b | L:204 | WAITS-FOUNDER: "Both are his to create (ruling 75)" — overtaken by 140 | A fictional officer and backup seeded; the seed refused outside the fictional enclosure | map item 22; 140: "Fictional holders now; real seats yours (Recommended)" over "You create them first" | SH-1 · unplanned | H fictional; F2 real seats | cheap | WF (stale) | — |
| G-A16-c | L:205 | Export carries the reporter's contact, `endpoint_matched` and `tripwire.hit` (L:235, door 4550) | A shielded export; static proof that no foreign projection names a reporter | silent (T-4781 A15) | SH-3 · unplanned (bound files) | H | cheap | RED | SH-2 |
| G-A16-d | L:206 | — | 100+100 legs, zero-leak scan | — | SH-4 · unplanned | F1 | cheap | RED | SH-3 |
| G-J1-b | L:207 | SUPERSEDED→G-J1-b2 | — | — | — | — | — | SUPERSEDED | — |
| G-J4-a | L:208 | The second option is met (`infra/README.md` states the host prerequisites); RED by vocabulary (PR-23) | met | plan: PR-23 | **NO OWNER able to move it** (a document) | F3 — vocabulary | cheap | RED | — |
| G-J4-b | L:209 | Built and landed (L1): real processes to the CLI's GREEN; row not moved | as built | — | RC, not on §D | H | cheap | RED (stale) | an RC re-cut |
| G-J4-c | L:210 | Built in part (L1): the observer alerts a local fictional socket and pages nobody | A stopped beat pages a named human | — | OP-3 · unplanned; RC moves it to AMBER | H | cheap | RED (stale) | — |
| G-J5-c | L:211 | Public verifier mirror not synced | A stranger verifies with the published tool | — | PF-5 · unplanned; "Whether ruling 122's push authority covers the public mirror is not established" (PROG:543) | F2 — a public network act | cheap | RED | his word |
| G-I-1g | L:212 | WAITS-FOUNDER "on his Twilio account" — overtaken by 138 | Adapter to its seam against a fake that stalls, refuses and dies | map item 18; 138: "All four to the seam now (Recommended)" over "SES and the signer now" and "Wait for each account" | AD-1/U1 · planned | H build; F2 activation | cheap | WF (stale) | — |
| G-I-2g | L:213 | — | Form-encoded body, signature checked | — | AD-2 within U5 · §D names U5 only as an ordering point | H | cheap | RED | U1 |
| G-I-3g | L:214 | WAITS-FOUNDER "on his domain" | SES adapter; one real row (167) | map item 17; 138 | AD-3/U3 · planned | H; F2 the domain | cheap | WF (stale) | — |
| G-I-4g | L:215 | — | SNS signature check | — | AD-4 within U5 | H | cheap | RED | U3 |
| G-I-6g | L:216 | WAITS-FOUNDER on the TSA pair and the ceiling — both since ruled (139, 191) | Production signer, pinned and capped in code | map item 20 | PF-1/U4 · planned | H; F2 activation and quotas | cheap | WF (stale) | AN-1 cap |
| G-I-7g | L:217 | WAITS-FOUNDER | Real mind wired; one rehearsal he fires | map item 19; 143 | MD-1/U2 · planned + his fire | F2 | cheap | WF | IF-2 owns `worker.py` |
| G-FM-1 | L:218 | WAITS-FOUNDER "on the pinned box whose pins are his" — against 102 and PR-15 | The AC-5 campaign on 2 vCPU / 8 GiB | map item 9 | FM-1 · unplanned | H (102) | cheap | WF (stale) | — |
| G-FM-2 | L:219 | same | 2,000 ev/s × 60 min | same | PF-4 · unplanned | H | cheap | WF (stale) | — |
| G-FM-3 | L:220 | — | Freshness ≤5 min throughout | ruling-framed: 168, then 191 | PF-4 · unplanned | H; F2 real authorities | cheap | RED | PF-1, TH-1 |
| G-FM-4 | L:221 | — | Restore leg timed on the box | — | RX-5 · unplanned | H | cheap | RED | RX-5 |
| J-1 | L:222 | Reports by web or SMS with a receipt; follow-up is one narrow read | Reports, follows, sees standing, appeals, is asked at her door | — | MB-1 · §D: REFUSED twice (4818 B1, 4819 B1), cure owed | H; F3 door words | cheap | AMBER | MB-1 cure; 194 |
| J-2 | L:223 | Walkable by API; ten acts have no screen | Every act completed on a screen, by keyboard and screen reader | — | SC-3 · planned | H; F3 lock (147) | cheap | AMBER | LK-1 |
| J-3 | L:224 | Fake wires only; no recipient can receive; no reply; the link shows no guidance (`app.py:1307`) | Guidance received on a real wire; the link shows it; a reply path | ruling-framed (71); a ceiling disclosed (T-4781 A33) | NP-1 · plan SAFE (4740), not built, not on §D | H; F2 wires | cheap | AMBER | NP-1, adapters |
| J-4 | L:225 | Model outage and a DB restart are handled; send crash and restore are not | The maintainer recovers from a crash, a restore and a stopped beat | — | RX-5 · unplanned | H | cheap | AMBER | IF-2, RX-5, OP-3 |
| J-5 | L:226 | A stranger verifies a fetched export; the as-of clause is missing | Plus as-of answers and the public mirror | — | IF-6 · planned | H | cheap | AMBER | IF-6, PF-5 |
| J-1.distress | L:227 | SMS card stuck in `engaged`; 2 lanes; grave classes absent | Texter held, paged, attempted by a human, then on the automatic ladder; grave classes fire | hand put the interim first (126); ladder ruled later (182) | EM-1 §D; EM-2 §D; GS-1 §D; **TL-1 plan REFUSED (4824), build blocked on F-8** | F1 — F-8's road (1) amends contract 4650, which he makes himself (QR:116) | costly | AMBER | 194; Batch H |
| J-1.ambiguity | L:228 | Ratified by API; U3 abstention not walked | Screens, and abstention walked | — | SC-1 · planned | H | cheap | AMBER | — |
| J-all.inaccessible | L:229 | Automated checks only | Certified assistive-technology runs | ruling-framed (84) | SC-4 · unplanned + the auditor | F2/F1 | cheap | AMBER | SC-1…3 |
| J-1.interrupted | L:230 | No member session; one narrow read | The receipt and code doors let her resume | — | MB-1 · §D | H | cheap | RED | MB-1 |
| J-2.interrupted | L:231 | 12-hour stateless cookie; revocation is a seam | Server-side revocation | — | OP-1 · unplanned | H | costly | AMBER | — |
| J-2.unavailable | L:232 | Pager is a seam; any witnessed seat may answer; no backup seat | A named human actually woken; the addressed seat answers | ruling-framed: the 08-28 seam ruling (T-4781 A32) | OP-2 · unplanned; **no activation item for a pager anywhere** | H; F2 pager provider | cheap | AMBER | SH-1 |
| J-3.stale-approval | L:233 | Fence witnessed in isolation; G-1 not on main | The token checked at the wire, end to end | — | LK-2 · §D-prereq | H | cheap | AMBER | LK-1 |
| J-3.delivery | L:234 | An ambiguous-only person gets no task ("NOT ruled") | A human reaches every unknown-outcome and unreached harmed person (131, 183) | — | DL-5 · unplanned; IF-2 §D-prereq; **HR-1 (183) in no plan, handoff or docket line** | H; F3 reason words | costly | AMBER | IF-2 |
| J-all.privacy | L:235 | Runtime connects as superuser, so RLS binds no runtime read (L:309); the export is the whole chain | Database-enforced tenancy at runtime; shielded export; elevation | silent; the Gate A swap (T-4781 C2) | SH-3 · unplanned; the role swap is inside I-12 (no owner) | H; F2 Gate A | cheap | AMBER | SH-2; Gate A |
| J-1.appeals | L:236 | Nothing produces an appeal | Appeal answered by a named human | — | MB-4 · unplanned | H | cheap | RED | MB-2 |
| G-J1-b2 | L:237 | Opt-out per channel; email opt-out from the first email's link | As ruled, plus opt-outs visible to her (116's own reading) | **his ruling: "Smaller; a member who said stop by SMS may still be emailed" — against the hand's recommendation (R25:57)** | EV-1 · unplanned; the opt-out view has no row | F5 — his ruled smaller road | cheap | AMBER | 159 |
| J-1.outsider | L:238 | Built; MB-1's status page shows `REENTERED_TRIAGE` on the fictional campus only (4818 B1) | An outside reporter told so on any campus | none (117) | MB-1 · §D | F3 — 4818 A6, "ruling 117's telling is now fictional-only", goes to his digest | cheap | AMBER | MB-1 cure |
| I-1 | L:239 | "NOTHING in this repo can reach a phone" | Adapter to its seam; activation his | ruling-framed (85; 138) | AD-1 · planned | H/F2 | cheap | AMBER | — |
| I-2 | L:240 | Fake-Twilio JSON, "UNAUTHENTICATED IN THE SANDBOX" | Signed, form-encoded inbound | — | AD-2/U5 | H | cheap | AMBER | U1 |
| I-3 | L:241 | Seam; "lands at the wire gate" (against 138) | SES adapter | — | AD-3/U3 | H/F2 | cheap | AMBER | — |
| I-4 | L:242 | ESP webhook unauthenticated | SNS-signed | — | AD-4/U5 | H | cheap | AMBER | U3 |
| I-6 | L:244 | Public authorities reached by hand only | Production signer under the ceiling | — | PF-1/U4 | H/F2 | cheap | AMBER | — |
| I-7 | L:245 | Mind unconfigured; last real calls 2026-08-29 | Wired and fired | — | MD-1/U2 + fire | F2 | cheap | AMBER | — |
| I-8 | L:246 | CMMS stub (Phase-1 canon); witness isolated | Stub admitted; live at Phase 2 | GROUNDWORK §6 | EV-1 · unplanned | H | cheap | AMBER | 159 |
| I-10 | L:248 | "THE CHANNEL IS THE SEAM … claims only that the LAW ran" | A pager that wakes a human | ruling-framed (A32) | EV-1; **no activation line** | F2 | cheap | AMBER | — |
| I-11 | L:249 | Published CLI; OpenSSL path witnessed only under emulation | A native CI run that prints `openssl version`; mirror synced | — | PF-5 · unplanned + his workflow edit | F1 | cheap | AMBER | — |
| R-S1.handoff-state | L:257 | Isolated witnesses | An E* or door-recorded witness | — | EV-1 · unplanned | H | cheap | AMBER | 159 |
| R-S1.sms-body | L:259 | Isolated | same | — | EV-1 | H | cheap | AMBER | 159 |
| R-S2.pin | L:263 | Isolated | same | — | EV-1 | H | cheap | AMBER | 159 |
| R-S7.ceiling | L:290 | Isolated; the exhaustive matrix is G-A3 | DL-1 lands it | — | DL-1 · §D (L11) | H | cheap | AMBER | his 12 |
| R-S7b.store | L:296 | Built and landed (0126, L1); row not moved | as built | — | RC | H | costly | RED (stale) | an RC re-cut |
| R-S8.tamper | L:297 | Every witness drives OpenSSL; emulation residue | A native run | — | EV-1 | H; F1 the print line | cheap | AMBER | — |
| R-S8.truncation | L:298 | same | same | — | EV-1 | H | cheap | AMBER | — |
| R-S8.immutable | L:300 | No tracked record shows the module green by name | A door run recorded by module | — | EV-1 | H | cheap | AMBER | — |
| SC-standing | L:313 | — | Her standing: held, warned, appeal — and opt-outs per channel (116 reading) | none (113 put it in Phase 1) | MB-2 · unplanned | H; F3 words | cheap | RED | MB-1 |
| SC-P1.dependency-register | L:314 | "⚠ Stub" at `3_Engineering.md:2156` | A live register from Phase 1 (E5.7) | silent | DR-1 · unplanned; its home is a sealed file | F1 | cheap | RED | — |
| SC-P1.judge-charter | L:315 | AMBER with "—": "no judging feature exists in Phases 1–4" — throttles (165) and declines (179) now judge persons (QR:98) | The charter written before any feature that judges a person | — | **NO OWNER**: asked in PROG:72, absent from the reserved file (grep "charter" → 0) | F1 — constitutional | cheap | AMBER (unsettled) | — |
| G-J4-d | L:330 | Built | admitted | — | EV-1 | H | cheap | AMBER | 159 |
| G-J3-e | L:331 | Next sweep opens a new task for a person already walked; a high-need person may be paged again | A walked last inch stays walked | "may be canon's" (row's own words) | landed stack per PROG:65, yet RC keeps it RED; owner unclear | F? — the row says canon may decide it | cheap | RED | — |
| G-A14-d | L:332 | Six classes absent; "i want to die" fires nothing; `TRIPWIRE_VERSION = "v1.6"` | Grave classes fire end to end; stems seated as v0 (181) | **the ledger filed his ratified stems back on him** (T-4781 A6) | GS-1 · §D, witnesses built, builder next; four classes to TW-3 (QR:28 A-2) | H; F3 strike (Batch A); F2 native review | cheap | RED | EM-2; Batch A |
| R-S1.sms-help | L:333 | Built (L1): HELP files a card | as built | — | RC | H | cheap | RED (stale) | — |
| G-A14-e | L:334 | Built (L1) for `_EXACT` | as built | — | RC | H | cheap | RED (stale) | — |
| R-S1.overflow-delete | L:335 | The Gate A role swap loses reports (no DELETE) | Never delete: mark and scrub (160); maintenance role (172) | none (160 first option; 172 his second, the ambitious one) | OV-1 · built `985fec62`; REFUSED on a flaky W1 (4806 B1); witness cure owed · first in §D's stack | H | costly | RED | OV-1 cure |
| G-A14-f | L:336 | Built: the web reads safety-posture (`ReportPage.tsx:41`); row not moved | as built | — | RC | H | cheap | RED (stale) | — |
| G-J3-f | L:337 | "Owed: a witness that refuses both" | A door-recorded witness | closed by the root's own measurement with no door (T-4777 #82) | EV-1 · unplanned | H | cheap | RED | — |
| I-9 | L:247 | OIDC crossing built; SSO in Phase 2 | SAML2 + MDQ + Entra behind a simulator now (146) | canon: §6 non-goal "no SSO (local auth)"; 144 "Campus sign-on replaces the code in Phase 2" | **NO OWNER** — the program excludes SCOPE rows (PROG:37) | H for the simulator; F2 a real IdP | cheap | SP2 | — |
| I-12 | L:250 | Gate A infra is "REVIEWED TEXT, NOT AN ACT" | Staging; floors re-run "before any real use" (96); runtime role swap | **ruling-framed: 85; 96 offered B ("no money") first over A ("on your accounts and money")** | NO OWNER | F2 | costly | SP2 | his accounts |
| I-13 | L:251 | Absent | SIS adapters, demand-pulled | canon (D-023.4) | NO OWNER | H/F2 | cheap | SP2 | — |
| SC-P2.sso | L:316 | — | as I-9 | canon | NO OWNER | H/F2 | cheap | SP2 | — |
| SC-P2.cmms-live | L:317 | — | First CMMS adapter live against a vendor sandbox | canon | NO OWNER | F2 — a vendor sandbox needs his specific authorization (CAMPAIGN_CONTRACT :208) | cheap | SP2 | — |
| SC-P2.sis | L:318 | — | SIS membership adapters | canon | NO OWNER | H/F2 | cheap | SP2 | — |
| SC-P2.reach | L:319 | — | CSP chosen against six criteria; 10DLC; member app | canon; rulings 71/85/138 name Twilio, but no ruling settles the bake-off (INV-4707 item 7) | NO OWNER | F2/F5 | cheap | SP2 | — |
| SC-P2.redaction-eval | L:320 | — | D-015 eval, adopted or declined | canon | NO OWNER | H | cheap | SP2 | — |
| SC-P2.criteria-v2 | L:321 | — | Freshness stamps + doubt rules — the doubt half pulled into Phase 1 by 166 | he took "All of step 2 now" (the ambitious road) | AU-2 (§D) for doubt; PS-15 for freshness | F3 — the row's words are stale (175) | cheap | SP2 | — |
| SC-P2.graph-pipeline | L:322 | — | Graph compilation v1; real-document runs are T2 | canon | NO OWNER | H software; F2/F4 real documents | cheap | SP2 | — |
| SC-P2.hecvat-vpat | L:323 | — | HECVAT 4 + VPAT produced | canon | NO OWNER | F2 (the VPAT rests on the audit) | cheap | SP2 | — |
| SC-P2.threat-model | L:324 | — | Threat-model tests and drills wired | canon | NO OWNER | H | cheap | SP2 | — |
| SC-P4.kill-drill | L:325 | — | Kill switch and serious-event transition drilled | canon | NO OWNER | H software; F2 field | cheap | SP4 | — |
| SC-P4.live-delivery | L:326 | — | Per-carrier receipt fidelity measured in the field | canon | NO OWNER | F2 | cheap | SP4 | — |
| SC-P5.wedges | L:327 | — | Adjacent wedges on the four objects | canon | NO OWNER | H/F5 | cheap | SP5 | — |
| SC-P5.perception | L:328 | — | "begun only on the founder's wedge-proof judgment" | canon + Vision :94 (restraint, not a smaller road) | his | F5 | cheap | SP5 | — |
| SC-P5.multilingual | L:329 | — | Reports in any language understood; "not built before the completion claim" | **his ruling 113 as framed**; the record keeps only the selected text (R25:48) | NO OWNER | F5 — a person writing in another language is understood only at Phase 5 | cheap | SP5 | — |
| E-14, E-15 | PR-122 (PRESUMED_RULINGS.md:1376) | "un-nominated, paged, visible" class; never planned (T-4779:204) | Cured or witnessed | plan: "recorded as residuals" | NO OWNER | H | cheap | no row | — |
| E-16 | PR-123 (:1389-1394); PROG:729 (RS-1) | Mirror arm keyed off `recovery_pending` on the clock-regression path | Cured in a reviewed 0127 amendment | plan: amendment 2 left it out (T-4780 #30) | RS-1 · owns no row · unplanned | H | costly | no row | — |
| E-18 | PROG:729 (RS-5) | `verifier/EXPORT_FORMAT.md:203` gloss | Gloss corrected | — | RS-5 · unplanned | H | cheap | no row | — |
| E-21 | PR-127 (:1424); RS-1 | `sweep_pages`' stale arm reads no enclosure | The enclosure enforced at the store | plan: "Cure now; residual (chosen)" (T-4779 #23) | RS-1 · unplanned | H | cheap | no row | — |
| E-22, E-23, E-24 | PR-127 (:1424) | No IDLE check after a rollback; `statement_timeout` does not bound COMMIT; an escaped nomination skips pass 5 | Cured or bounded | plan: "Residuals, recorded, none built" | E-24 → RS-1; **E-22 and E-23 in no unit** | H | cheap | no row | — |
| E-26 | DOCKET :946; RS-2 | A frozen peer can stall a healthy worker's beat | A bound on the worker's lock waits | plan (T-4780 #22: "yes") | RS-2 · unplanned | H; the idle-in-transaction limit "is the founder's" (audit §2.1), never brought | cheap | no row | — |
| E-29 | PR-(:1536); RS-3; audit §2.1 | `reviewed_base` read by no code; the binding instrument cannot tell reviewed bytes from unreviewed | A guard inside the gate | plan (a ceiling disclosed) | RS-3 · unplanned | H (instrument change, 64) | cheap | no row | — |
| E-30 | PR-145; RS-4 | `recorded_at` may not follow `seq` (a reading, not a measurement) | Measured before IF-6 builds on it | plan | RS-4 · unplanned | H | cheap | no row | — |
| E-31 | PR-150(4) | A card a human confirms mid-discovery may get a live paged episode | Measured, then cured | plan: "An agent that builds nothing measures it" — never done | **in no program line** | H | cheap | no row | — |
| E-32 | PR-155(3) | A human claim stamped before a foreign-key wait (14.5–16.8 ms stale) | Cured | plan: "its own unit, after this one" | **in no program line** | H | cheap | no row | — |

### (b) Promises to a person with no ledger row: the audit's A-rows today, and promises it did not reach

Added column: **ledger row today, or NO ROW → the row a unit should add.** Every new row's metadata is his word (ruling 175; R30:386-388).

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is | ledger row today / proposed |
|---|---|---|---|---|---|---|---|---|
| A1 | FORKS.md:48-77; R30:420 (187) | No language column; every notice is English and unmarked | Her language on the record; reviewed template in it, English honestly marked otherwise | the build never did the "now" half he chose (T-4781 A1) | LA-1 · plan SAFE (4821), errata owed; Batch F · §D | F3 (Batch F; row metadata) | costly (migration) | **NO ROW** — 187 promised one → G-J3-lang "member's language + marked fallback" |
| A2 | FORKS.md:169-210 | F-005 "provisional-pending-counsel" since 2026-07-20 | Counsel answers; the vow unconditioned if its theory holds | he took the hand's second option before the first was tested | NO OWNER (no counsel act recorded; docket "counsel" → 0) | F1/F2 | cheap | NO ROW (governance; an activation-sheet line, not a capability row) |
| A3 | R24:390-424 (71) | No in-app path | The in-app inbox, where a read is measurable | hand: "nothing is re-built" option first | NO OWNER | F5 | cheap | **NO ROW** → SC-P2.in-app (GROUNDWORK §6 named it Phase 1) |
| A4 | R30:418, :450 (186, 196) | No `tel:` line; a queued report has no reference (`ReportPage.tsx:175`); claim orders priority then age | No-script line; a reference; inbound idempotency; an age bound | none (186, 196 first options) | FD-1 · errata line REFUSED (4803 B1); FD-2 and FD-3 placed in §D | F3 (four new rows; B-2…B-5) | cheap | **NO ROW** — four rows promised "at FD-1's landing" (TS§C12) |
| A5 | ARCH:278(ii); `EmergencyHelp.tsx` | Static "Call 911 now"; no handoff | "routes to the safety-desk handoff regardless of keywords or model state" | silent | inside G-A14-b only | H | cheap | partial → G-A4-e "the emergency screen hands off" |
| A6 | R30:408 (181) | v1.6; grave classes absent | Seated stems that fire end to end | the ledger's filing, corrected by 181 | GS-1 · §D | F3 (Batch A) | cheap | G-A14-d (split asked at QR:32 A-6) |
| A7 | 0127; R30:426 (189) | Fake desk on provisional 60 s | Ratified 2 min / 3 attempts; a real desk at activation | plan: PR-81 | **0127 amendment 3: in no plan or TS line** | H | costly | G-A4-b / G-A4-c (stale) |
| A8 | R30:37-41, :410 (126, 182) | SMS card engaged, no lawful end | Human attempt, then the same automatic ladder | hand: the interim first | EM-1 §D; TL-1 REFUSED, F-8 blocks | F1 (contract 4650) | costly | G-A4-a covers EM-1 only → **NO ROW** for TL-1: G-A4-texter-ladder |
| A9 | R30:89-111 | Texted ask landed | Web ask at her door; standing rung | none | VR-2/VR-3 · unplanned | H; F3 | cheap | G-LS-1; web/standing rows exist only on RC (G-LS-ask-web-door, G-LS-ask-standing) |
| A10 | ARCH:364-366 | No sample ask | A sample of recipients asked whether the fix held | silent | VR-1 · unplanned | H | cheap | no own row → G-LS-sample |
| A11 | ARCH:258 | One state read | Every outcome told at the receipt door | — | MB-1 · §D | F3 words | cheap | J-1.interrupted / SC-standing |
| A12 | 1_Vision.md:78, :80 | No appeal route | Answered by a named human | none | MB-4 · unplanned | H | cheap | G-A13-b…e |
| A13 | 1_Vision.md:100 | No record or standing route | Code door to record and standing | none | MB-2 · unplanned | H/F3 | cheap | G-A13-a (stale WF), SC-standing |
| A14 | ARCH:103-191 | Nothing elevates; no seats | Fictional seats; elevation | none | SH-1/SH-2 · unplanned | H | cheap | G-A16-a/b |
| A15 | ARCH:1224-1228 | Export carries reporter data | "never who reported" | silent | SH-3 · unplanned, no plan | H | cheap | G-A16-c |
| A16 | R30:333-336 | Step 2 unbuilt | All of step 2 | he took the ambitious road | AU-2 · §D | F5 (E-6) | costly | L-S6, G-LS-3 |
| A17 | R30:386-388, :416 (175, 185) | Additions recorded, nothing sent | The added person receives the current notice under the AdditionPolicyToken | hand: "175 offered you two roads that both fell short" (audit §2.3) | AR-1 · plan REFUSED (4822 B1) | F3 (175) + Batch G | cheap | **NO ROW** — 175's RED row is on neither main nor RC (RC grep "addition": 0, T-4781 A17) |
| A18 | ARCH:398-405 | No declaration route | She places, sees and revokes "I depend on this elevator" | silent | NO OWNER | H; F3 words | cheap | **NO ROW** → G-A13-dep |
| A19 | ARCH:1398-1407 | `impact.danger_flagged` declared, no producer | A late danger declaration opens the emergency overlay | silent | inside G-A4-d only | H | cheap | no own row → G-A4-dep-danger |
| A20 | ARCH:709-727 | `spine.coherence_tasks` exists only in 0007 | Contradicting live notices held for a human | silent | **NO OWNER** | H | cheap | **NO ROW** → G-A2-coherence |
| A21 | ARCH:662-672 | `assertion_ratifications` unused since 0007 | The approver owns each fact before a send | silent | **NO OWNER** | H | cheap | **NO ROW** → G-A2-assertions |
| A22 | ARCH:741-777; R30:414 (184) | Console refuses the correction ("it is unbuilt", `console_api.py:2706`) | Two-person ceremony; floor 1 never deadlocks | — | **FZ-1: in no plan, TS, docket or reserved line** | H | cheap | **NO ROW** → G-A2-freeze-ceremony |
| A23 | ARCH:846-853 | `CASCADE_ORDER = ("sms", "email")` | Voice with a keypress confirm for high-need people | channel pivot | NO OWNER | F2/F5 | cheap | **NO ROW** → SC-P2.voice |
| A24 | ARCH:854-872 | None built | The B-13 damper with its hold | — | DM-1a §D; DM-1b waits on Batch C | F5 (C-1a/b) + F3 (C-5) | costly | **NO ROW** (C-5 recommends an R- row in SCOPE-PHASE-2) |
| A25 | R30:300-303 (161) | `_ACCEPT_STATE` sms → `gateway_accepted` | Only the carrier receipt counts as reached | silent build choice | SMS-1 · §D | H | cheap | inside AC-3 → R-S7.sms-accept |
| A26 | R30:69-73 (131) | No caller | A human reaches the unknown-outcome person | — | IF-2 · §D-prereq | H/F3 | costly | G-J3-unknown-reach on RC only |
| A27 | Book V:593-599; `confession.py:186`, `:27-33` | Harmed flags stay False; a harmed non-member makes the confession refuse | The earliest clock; secondhand harm | **never ruled** | NO OWNER | F3/F5 — his one-line ruling | cheap | **NO ROW** |
| A28 | 1_Vision.md:98 | Confession sends; the ordering is unbuilt | Tell the harmed first, guarded | silent | NO OWNER | H | cheap | no own row → G-A15-confession-order |
| A29 | ARCH:1259-1271 | `access.export_superseded` has no producer | Earlier exports marked superseded; holders told | silent | NO OWNER | H | cheap | **NO ROW** → G-J5-superseded |
| A30 | ARCH:263 | `notice.clarify_sent` has no producer | The reporter asked for the missing fact | silent | inside G-A2-c | H | cheap | no own row → G-LS-clarify |
| A31 | GROUNDWORK.md:791; `damper.py:62-65` | No alarm, while the page says "it will be picked up" | A paged incident at 10 minutes | a ratified number treated as his (Q-6) | OV-4 (QR:41) · lane S after OV-1 · not on §D | H; F? B-6's tighter emergency floor | cheap | **NO ROW** → R-S1.queue-age-alarm |
| A32 | L:248, :232 | A page is a row on the seam | A human actually woken | ruling-framed | **no activation item** | F2 | cheap | I-10 |
| A33 | `app.py:1307` | "not published here yet" | The guidance on the page | silent | NP-1 · planned | H | cheap | J-3 |
| A34 | R30:343-346, :430 | Local authority only | Graded on the real authorities | 168 offered it third; 191 took it | TH-1 / AN-1 / PF-1 | F2 | cheap | AC-12, G-FM-3 |
| A35 | R24:1319-1350 (96) | No timed floor measured | Floors on staging | ruling-framed: B over A | NO OWNER | F2 | costly | **NO ROW** → SC-P2.staging-floors |
| A36 | 1_Vision.md:58 | No member export | She leaves with her own record | silent | **NO OWNER** | H; F? (F-005's interplay) | cheap | **NO ROW** → G-A13-export |
| A37 | 1_Vision.md:110 | Appointment pending | An outside reader examines governance before the first fictional gate | — | his | F2 (a real person) | cheap | NO ROW (governance) |
| B1 | ARCH:1436-1456 | Phase 3 shadow mode — `shadow_hold`, `delivery.suppressed_shadow`, the human-relay protocol — exists only as enum/label mentions; **0 SCOPE-PHASE-3 rows** (parse count) | A shadow tenant relays emergencies and corrections by a human, sealed; it "cannot enter shadow" without the protocol | silent | NO OWNER | H (software, 146) | cheap | **NO ROW** → SC-P3.shadow |
| B2 | R30:412 (183); `correction.py:191-192` | "harmed people unreached whom NOTHING in the machine will ever task" | A task with a true reason for each | — | **HR-1: in no plan or TS line** | H; F3 words | costly | **NO ROW** → G-J3-harmed-reach |
| B3 | R25:57 (116's reading); docket L121 | "nothing shows a member their opt-outs per channel" | She sees her opt-outs per channel | silent | NO OWNER (SC-standing names held, warned, appeal) | H; F3 | cheap | **NO ROW** → SC-standing.optouts |
| B4 | 1_Vision.md:100 ("contest it") | The appeal covers "should I have been covered", not contesting held data | She contests a record and is answered | silent | NO OWNER | H; F3 | cheap | **NO ROW** → G-A13-contest |
| B5 | 1_Vision.md:100 ("Any person about whom our systems hold a record") | The code door is a member's; a non-member texter has only a receipt | Every recorded person, member or not, can see and contest | silent | NO OWNER | F1? (the scope of a covenant right) | cheap | **NO ROW** |
| B6 | audit §2.7 (T-4775 #5, #7; not re-driven by me) | Proxy acknowledgment (F-007 A) and roster withdrawal during a hold (F-011 A): neither built as ruled | As ruled | silent | NO OWNER | H | cheap | **NO ROW** each |
| B7 | QR:29 (A-3) | No crisis line for self-harm; no confidential route for a past disclosure | His seated words with slots filled at activation | — | Batch A | F3 | cheap | **NO ROW** |
| B8 | adapters plan v2 F-8 | Existing SMS replies (STOP, START, HELP, received, 911 redirect, safety line) and email opt-out lines would become real words | Seated before any real wire | silent | NO OWNER; **not on the activation sheet** | F3 | cheap | NO ROW (activation item) |
| B9 | PRESUMED_RULINGS:418 (PR-16) | Two workers on one campus: a window, "owed before Phase 2" | Witnessed closed | plan | NO OWNER | H | cheap | **NO ROW** |
| B10 | audit §2.7 (T-4780 #41) | A row staged under one campus that names another campus's card verifies GREEN | A cross-campus staging guard | plan ("to be scheduled") | NO OWNER | H | cheap | **NO ROW** |
| B11 | TS§C5 (4818 A5) | Receipts never expire; one key per process when `SPINE_SESSION_SECRET` is unset | Named ceilings or cured | silent | MB-1 later units | H | cheap | **NO ROW** |
| B12 | GROUNDWORK §6 Phase 2 and cross-phase | "counsel items 1–5 and 7 closed", "SOC 2 roadmap", the design-partner checklist (DPA, named-humans registry, handoff channel config, exit-path docs), Phase 5's second campus | Each counted | silent | NO OWNER | F2 | cheap | **NO ROW** (only SC-P2.hecvat-vpat exists) |

### (c) Everything deferred to a trigger outside the build

Added columns: **trigger named · activation sheet line · what a real person would meet if activation happened today without it.**

| id | where | what stands today | the complete version for the person | who took the smaller road | owned today by | decider + why | settling it is | trigger · sheet line · person today |
|---|---|---|---|---|---|---|---|---|
| D1 | R24:390-424 (71) | No in-app inbox | A channel where a read is measured | ruling-framed | NO OWNER | F5 | cheap | "when a pilot demands it" · none · her reading of guidance can never be known |
| D2 | R24:838-866 (85); R30:115-119 (138) | No Twilio account | Verified toll-free sending | — | his | F2 | cheap | "when the pilot shape needs it" · AS:289-329 · no texter can report or be texted; inbound is unsigned JSON |
| D3 | handoff :71; R30:321 (161 reading) | SMS-1, U5's carrier route, DM-1, U6, SB-1, FD-2 and ruling 136's question are all owed before real SMS | All landed before his switch | — | SMS-1 §D, DM-1a §D, FD-2 §D; U5, U6, SB-1 not placed | H; F5 (DM-1 Batch C); F2 (136) | cheap | "before any real provider is switched on" · AS:299-303 names only G-I-2g and 136; DM-1's drafted sentences (QR:66 C-6) are not on the sheet · a provider-accepted text counts as reached forever; a brownout buries one human; a replayed START re-subscribes (adapters F-3) |
| D4 | adapters plan v2 F-8 | Real-wire words unseated | Every word a real recipient reads seated | silent | NO OWNER | F3 | cheap | "before activation" · none · a person reads unseated text |
| D5 | R24:838 (85: "this week", 09-24); R30:338-341 (167) | Domain not verified (G-I-3g still WF) | One real SES row before the claim | — | his | F2 | cheap | 85's week has passed · AS:28-97 (the sheet does not say "required before the claim") · no real email reaches anyone |
| D6 | R30:121-125, :430 (139, 191) | Local authority only | Real stamps within 1,200/day/campus | — | his after U4 | F2 | cheap | after the signer lands · **AS:132 and :152 still say 100/day** (stale since 191); Sectigo trust (adapters F-5) absent · proof rests on an authority a stranger cannot independently trust |
| D7 | R30:148-152 (143) | No fire since 08-29 | Real understanding, graded | — | his | F2 | cheap | after MD-1 · AS:172-212 · every report understood by a stub |
| D8 | R30:180-184 (148) | No real key | Ceremony with counsel | — | his | F4 | irreversible | week 12 (AS:262) · AS:245-285 · a campus exit destroys only a simulator key |
| D9 | R30:127-131 (140); AS:347-351 | No real seats; campus timezone nullable "until Gate A's hands-list" (`window.py:20`) | Seats, after-hours approvers, handoff channel, timezone | — | his + the campus | F2 | cheap | a real campus · AS:333-359 · elevated reports withheld; the window reads "unconfigured" |
| D10 | R24:1319-1350 (96); `infra/README.md:1` | "REVIEWED TEXT, NOT AN ACT" | Timed floors re-run on staging "before any real use" | ruling-framed: B first | NO OWNER (I-12 has no unit) | F2 | costly | Phase 2's exit · none (only the region, AS:47) · no production-shaped measurement |
| D11 | 0116:13-24; L:309 | Runtime connects as superuser | RLS binds every runtime read | silent | inside I-12 | F2 | cheap | "the Gate A role swap" · none · the tenant boundary is not enforced by the database at runtime |
| D12 | L:335; R30:282 (160) | The runtime role cannot DELETE overflow rows | Mark and scrub | — | OV-1 · cure owed | H | costly | Gate A · none · after a flood, queued reports never reach an operator |
| D13 | R30:81-85 (133) | No verify line | `btree_gist` checked at deploy | — | his runbook | F1-like (his file) | cheap | before IF-6b deploys · AS:216-241 · the overlap guard is missing in deploy |
| D14 | R30:133-137 (141); `exchange/procurement/NATIVE_SPEAKER_REVIEW_SCOPE.md` | Scope written; no contact | Twelve lanes natively reviewed | ruling-framed: 84 | his | F2 | cheap | none named · **none** · an emergency text in 10 of 12 lanes, or six common Spanish phrasings (QR:31), is missed |
| D15 | R30:133-137; `exchange/procurement/ACCESSIBILITY_AUDIT_SCOPE.md` | Scope written; how the auditor reaches the product is open (INV-4707 item 3) | Certified runs | — | his | F2 | cheap | none · **none** · a screen-reader user may be unable to finish a task |
| D16 | FORKS.md:11; GROUNDWORK §6 Phase 2 | F-005 pending counsel since 07-20; counsel items 1–5 and 7 open | Counsel's answers | — | his | F2 | cheap | Phase 2 · AS:245-285 (ceremony only) · a member's direct-honor right rests on a provisional amendment |
| D17 | GROUNDWORK §6 (CSP six criteria); INV-4707 item 7 | Twilio named; bake-off not settled | A provider chosen on evidence | silent | NO OWNER | F2/F5 | cheap | Phase 2 start · none · — |
| D18 | PS-13, PS-15; R30:335 (166) | Dead-letter numbers, the 48 h freshness and the fictional doubt rules are "replaced/reopened at the pilot" | Re-measured on real shapes | — | NO OWNER named | H/F3 | cheap | "the pilot" · none · thresholds tuned to fakes |
| D19 | L:325-326 | Kill switch undrilled; carrier receipt fidelity unmeasured | Drilled and measured before real sends | canon | NO OWNER | F2 | cheap | Phase 4 · none · — |
| D20 | ARCH:1444-1456 | No shadow protocol | Human relay of emergencies in shadow | silent | NO OWNER | H | cheap | "cannot enter shadow" · none · — |
| D21 | 1_Vision.md:110 | Outside reader not appointed; co-keeper seat empty | Reader seated; plural hands at first authorization | — | his | F2 | cheap | "before the first fictional gate"; "the day … first authorized to hold a real campus's reports" · none · — |
| D22 | `understand/runs.py:150-185` | "THE OPTION IS OPEN AND IS THE FOUNDER'S TO TAKE" (bare-path prompt hash) since 2026-08-19 | Decided before a real `ai_runs` row exists | silent; **in no record** (grep of C/exchange → 0) | NO OWNER | F? | cheap now, costly after (the table "forbids repair") | a real campus · none · — |
| D23 | `infra/README.md:126-140` | Object-Lock retention number, secret values, Gate-4 drill module "OPEN" | Set | — | his | F2 | costly | Gate A · none · — |
| D24 | `run_evals.py:173-181` | exit-drill waived: "Lifts at the first environment"; "an undrilled exit is a lock-in" | Drilled | his waiver | his | F1 | cheap | the first environment · none · leaving cannot be proven |
| D25 | AS:325; INV-4707 item 6 | No ruling grants a first real text, even to his own phone | His word | — | his | F2 | cheap | after Twilio · AS:325 · — |
| D26 | AS:212 | App spending-breaker seed $200/month, "awaiting your ratification" | Ratified | — | his | F2 | cheap | before fires · AS:212 · — |

### (d) The acts only the founder's own hands can perform, in dependency order

1. **Add the permission rule for `tools/stranger_sources.json`** (ruling 194; R30:442-444; TS§B1).
   - It unblocks seven re-bindings: the held verifier fix (then TH-1), EM-2, MB-1, EM-1, the template-DB fixture and SMS-1's four files.
   - **Not present at 16:1x IST:** `grep -c stranger_sources` → 0 in both `~/.claude` settings files and in both projects' `.claude/settings.json`.
2. **Raise `DOOR_HARD_TIMEOUT`** (195; R30:448). The hand suggests 5400. It unblocks the CI door on large landings. The last record says 2800; I could not check it (no `gh`).
3. **Answer the reserved batches in the file's order** (QR:110; TS§B4): re-shaped B-2 → Batch A with A-7 → Batch C re-shaped → Batch E → F → G → H → D → PR-190/191.
   - **Batch H's F-8 blocks TL-1's build.** Its road (1) is his amendment of contract 4650 at lines 55 and 195.
   - Batch E's E-6 blocks AU-2a.
   - Batch C decides the DM-1b hold.
4. **Publish AC-3's twelve conditions** (149; AS:101-128), and every floor list that cannot be derived (156): AC-14's twelve lanes; AC-7's 24 journeys, 3 modalities, AT pairings and 6 profiles. **Ratify the hand's derived drafts** for the rest (PROG:960-991). These unblock DL-1's named leg and every floor unit. **Ruling 156's derivation work appears in no TS line.**
5. **Type the §18 precedent row into `3_Engineering.md`.** The text is drafted at R30:349 (165). It makes the member-door throttles lawful, and the judgment-invariants waiver amendment follows when the appeal door lands.
6. **Verify the SES domain and place the values** (85, 97, 167; AS:28-97). It unblocks U3's activation, L-S7 and AC-1's real row before the claim.
7. **Ratify provisional numbers in the weekly batch** (72; PS register):
   - PS-1 `BEAT_SECONDS`, never brought;
   - PS-4, the ride-back's 900/300/2;
   - PS-9: member code settings, standing-ask threshold, flood-row age, work-order cadence, storm N and hold, adapter timeouts, stamp cadence, `lock_timeout`;
   - PS-11;
   - FD-1's 600 s and 86,400 s (QR:38).

   These unblock MB-2, VR-2, OV-3, SH-2, DM-1 and the adapters.
8. **Seat or strike the DRAFT words** (SR-5; 69, 147):
   - the ride-back page;
   - EM-1's operator word;
   - EM-3's page words;
   - IF-2's dead-letter and unknown-outcome words;
   - the MB-1 and MB-2 door words;
   - SB-1's "not sent — the text reached them first";
   - FD-3's words;
   - AU-2's E-7;
   - the crisis-line sentences (QR:29);
   - every real-wire sentence (adapters F-8);
   - the weekly strike list: design door 4820's A1–A15, and the DRAFTs of EM-1, MB-1, OV-1, RA-1 and TL-1.
9. **Ratify canon cells and contract text by digest** (95):
   - the `phone_matched` tier cell (145) → MB-3 and R-S1.phone-matched;
   - FD-1's §5.0 cell (QR:39);
   - DM-1's §B-13 prose (QR:67);
   - AU-2's E-8 texts;
   - the texter cell (182);
   - **contract 4650's one-page-per-subject line amended for ruling 129.** RC says the landed contract "still reads one page per subject".
10. **Contact and contract the accessibility auditor and the native speakers** (141; scopes at `exchange/procurement/`). Decide how the auditor reaches the product (Q12's rest, 84). This unblocks G-A7-d, AC-7, G-A14-b's review, AC-14, and GS-1's Spanish phrasings.
11. **Paid fires** (143): say "present" for the key, ratify the $200 breaker seed (AS:212), fire the real-mind rehearsal once MD-1/U2 lands, then each corpus tranche. This unblocks G-I-7g, L-S2, I-7, G-A6-c and AC-6.
12. **Timestamp authorities** (138, 139, 191): once U4 lands, place the roots file and the switch, choose Sectigo's trust option (adapters F-5), and arrange quotas and fees. This unblocks G-I-6g, I-6, L-S8, and AC-12's real-authority runs.
13. **Sealed-file edits at the weekly slot** (103):
    - (a) CI's Python from 3.12 to 3.14 (ruling 10 of 09-02; `exchange/SEALED_WORKFLOW_CHANGE_FOR_HIS_HAND_2026-09-02.md`, hunk 1; `ai-code-gates.yml:53` still reads "3.12" while `Dockerfile:58` ships `python:3.14-slim`);
    - (b) print `openssl version` in CI (L:41);
    - (c) un-waive judgment-invariants and exit-drill when their surfaces land;
    - (d) widen the partition 6→8 and correct `HEAVY` (PROG:876-880);
    - (e) a browser CI job for SC-4;
    - (f) the runner's two stale sentences (`statespec_shards.py:49-51`, `:335`);
    - (g) the dependency register's home (`3_Engineering.md:2156`).
14. **Add the runbook's `btree_gist` verify line** (133; AS:216-241) before IF-6b deploys.
15. **Give his word on new ledger-row metadata** (175):
    - RC's nine new rows;
    - FD's four;
    - LA-1's row;
    - 175's addition-ride row;
    - the G-A14-d split (QR:32);
    - DM-1's row (QR:77);
    - rows for HR-1, FZ-1 and TL-1 if he wants them.
16. **Rule on the questions still open:**
    - the Judge charter and the judgment gate in Phase 1 (PROG:72; in no batch);
    - whether ruling 122 covers the public mirror sync (G-J5-c);
    - A27, the harmed person's earliest clock;
    - the bare-path hash option (`runs.py:167`);
    - the CSP bake-off against Twilio;
    - Q11 and Q12 (84);
    - beauty's source of truth (112);
    - the member design round's choice (147).
17. **Twilio account and toll-free verification** (85, 138; AS:289-329), after D3's list. Then a separate word for the first real text (AS:325).
18. **The key ceremony with counsel** (148; AS:245-285), after RX-3, RX-4 and the script.
19. **Counsel on F-005, and Phase 2's counsel items 1–5 and 7.**
20. **Gate A on his accounts** (85, 96; `infra/README.md:126-140`): the Object-Lock number, the secret values, staging. The floors re-run before any real use.
21. **Governance appointments** (1_Vision.md:110): the outside reader "before the first fictional gate"; the co-keeper seat.
22. **The design-partner campus search** (ruling 111, "now"; docket grep → 0), then real campus seats and activation conditions (140; AS:333-359).
23. **The four parked packages** (CAMPAIGN_CONTRACT READ WITH; ruling 62's "not now" re-freeze): their status is his.
24. **Write the witness offices' monthly audit files** (82). The runs are the checking lineage's; "the vault's audit files are his alone to write". **No run is recorded since 2026-08-21** (D24:140-142; D25 and D26 grep → 0).

## The ones that matter most

1. **A student who texts "i want to die" gets routine intake.** No grave-class stem exists on main (`tripwire.py` v1.6; L:332). GS-1 is unlanded.
2. **A texter in danger gets a card that can reach no lawful end** (L:227). EM-1 waits on ruling 194's rule. The equal ladder (TL-1) is blocked on F-8.
3. **A person our guidance harmed, whom the machine cannot reach, is never tasked** (`correction.py:191-192`). Ruling 183's HR-1 is in no plan and no handoff line.
4. **At activation, a text the provider accepted counts as reached for ever** (`send.py:153`). If the carrier never delivers, nobody is sent. SMS-1, U5 and DM-1 come first, and the activation sheet names none of them.
5. **A send refused again and again, or with an unknown outcome, is never dead-lettered, paged or followed by a human** (L:181, L:234). IF-2 is not placed in TS§D.
6. **The institution's export tells it who reported**, and nothing ever elevates a report (L:205, L:203). SH-2 and SH-3 have no plan.
7. **A member has no record to see, no standing, no appeal and no record to take away** (L:189-193, L:313; A36 has NO ROW). MB-2 through MB-6 are unplanned.
8. **A person can be told by one notice to use Ramp X while another notice closes it** (A20). There is no row and no unit.
9. **An operator is refused a life-safety correction during a send-freeze** (`console_api.py:2706`). FZ-1 is orphaned.
10. **A person added to an affected place is recorded and told nothing**, and the RED row ruling 175 promised does not exist (AR-1's plan was refused).
11. **People at the doubt margin of an accessible route are not told** (L:133). AU-2 waits on Batch E.
12. **A recipient who taps the link sees no guidance** (`app.py:1307`). NP-1 is planned but not built.
13. **A queued reporter has no reference; a flood can starve a normal report; the queue ages with no alarm while the page says "it will be picked up"** (A4, A31). FD-1's errata line was refused, and OV-4 is not placed.
14. **A Spanish-speaking reader is told in English, unmarked** (A1). The tripwire covers 2 of 12 lanes, and no native-review contract exists.
15. **At a real campus's activation:** runtime RLS binds nothing (L:309); a flood loses reports (L:335); the safety desk would be contacted at a fake's 60 s cadence because ruling 189's amendment is orphaned; and the pager reaches nobody (I-10, with no activation item).

## What nobody has named

- **Three rulings of 2026-10-01 have no unit placed anywhere:** HR-1 (183), FZ-1 (184), and the 0127 amendment 3 (189). Each appears only in R30. `grep -w` gives 0 in the TS handoff, the docket and the reserved file.
- **TS§D dropped units that the first stop's lane-S queue had ordered** (handoff :64): IF-2, IF-6, IF-6b, EM-3, the placement of LK-1/LK-2, OV-2, OV-3, QR-1, VF-1, SB-1 and U1–U6. TS says it is "the restore point", so a fresh agent following §D would never reach them.
- **The ledger re-cut is unlanded and missing from TS§D.** It moves 9 WAITS-FOUNDER rows, 8 built rows and 15 overtaken wordings, and adds 9 rows (RC, door 4737 SAFE). The docket names its maker as waiting (L1057). It is also stale now: G-LS-1 reads RED on RC but AMBER on main, and #318 built "the NO edge".
- **Main's ledger understates the tree** on 8 rows built and landed (L1, L8) and overstates 9 WAITS-FOUNDER parkings that rulings 102, 138, 140, 144 and 148 gave to the hand. Three AMBER rows have mechanism "—" (UNSETTLED). One of them, G-LS-3, has been answered (166).
- **Two rows can never be GREEN under the ledger's own vocabulary**, though their capabilities exist: G-A7-c and G-J4-a (PR-23). This bears on ruling 157's bar, "every Phase 1 row GREEN".
- **No `ac` row and no journey row is GREEN, and `evidence/floors` holds 0 files.** Ruling 157's claim needs all sixteen floors. 13 of the floor-run units are unplanned. Their list enumerations are owed under ruling 156, which no TS line schedules.
- **Seventeen committed-scope rows have no unit.** Ruling 146 says Phases 2–5 are "built as software behind named simulators … their building never waits", and CAMPAIGN_CONTRACT :208 authorizes it, but the program excludes them by definition (PROG:37). Phase 3 has no row at all.
- **The interpreter split is a person-facing divergence, not only a CI fact.** `damper.py:210-245` shows 744 code points landing a member's report in a different lane under CI's Unicode table. EM-2's reserved-word rule diverges the same way (handoff :81). The cure is ruling 10's one sealed line, owed since 09-02.
- **MB-1 makes ruling 117's promise true on the fictional campus only** (4818 B1/A6). LA-1's A7 says that on a real campus a non-English reader with no variant "is recorded as an English reader".
- **A possible tension, not established either way:** `infra/README.md:121` quotes "Gate A — the fictional-data staging deploy — needs no outside witness" (ruled 2026-08-20). `1_Vision.md:110`, amended 2026-09-24, keeps "the outside reader who examines our governance before the first fictional gate" as "required". They may be different offices. The record I read does not reconcile them.

## Could not verify

- I did not re-drive any behaviour. Several facts come from the ledger or the audit:
  - "i want to die" fires nothing;
  - the export carries reporter data (door 4550);
  - F-007 and F-011 are unbuilt;
  - the cross-campus staging guard is missing;
  - the starvation result.

  I verified only the bytes I name: `tripwire.py` holds no grave stem, and `send.py:153`, `app.py:1307`, `console_api.py:2706`, `correction.py:191-192`, `ReportPage.tsx:41` and `:175`, `cascade.py:55`, `ai-code-gates.yml:53` and `Dockerfile:58` say what I quote.
- I did not check `DOOR_HARD_TIMEOUT`'s current value (no `gh`).
- Whether OR-1's plan v3 was re-doored: no report is under `P/doors/or1-…` after `V2-RECHECK-REPORT.md`.
- VF-1's status.
- Whether NP-1 is built on any unlisted branch. MB-1's build shows no `notice_page` commit.
- PROG's per-unit dependency edges are the planner's, not re-derived.
- Where TS is silent, a unit's state is read from folder listings and verdict lines, not from whole door reports.
- Whether the 13th F-gated gap is G-J1-b. The test's pinned `WAITS_FOUNDER` set lists 13 ids, G-J1-b among them, and the state counts 12, so it is consistent but not argued.
- Whether the witness offices ran outside the dockets I searched.
- My effort level.

## Closure

- **Scratch files left in `<S>/4834/`:** `ledger.md`, `ledger-recut.md`, `activation.md`, `vision.md`, `gw.md`, `arch.md`, `capmap.md`, `r24.md`, `r25.md` (copies of `origin/main` or C records, none walled), plus `parse.py`, `map.py`, `nongreen.tsv`, `nongreen-recut.tsv`, `product-deferrals.txt`, `rec-deferrals.txt`. No report file was written.
- **Harness refusals:** none.
- **Tracked bytes changed:** none. C's status shows two untracked paths that I did not create: `SCOPE-4835-4836…` and `investigations/settle-2026-10-01/`.
- **Slips, said plainly:**
  1. **A wall slip.** One search, `grep -rln -E 'E-16|E-29|E-30' <C>/exchange --include='*.md'`, read files under `exchange/founder-lane/` and `exchange/sealed-lane/` while searching. A `grep -v` on the file names removed those paths before display, so no walled name or line was printed or used. The search still traversed walled directories.
  2. **A counting slip.** This machine's `grep` is ugrep. My first per-unit count with an `-E` alternation returned 0 for ids that occur (IF-2 and others). I re-counted with `grep -w` and with Python and used only the re-count.
  3. **A command error.** One search ended in an ugrep "exceeds complexity limits" error (it was not a refusal). I redid it in Python.
- No `cd` in any chain. No `&`. No network. Walled paths were never opened by name, and vault paths not at all.
