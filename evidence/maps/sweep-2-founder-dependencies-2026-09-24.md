# SWEEP 2 — the map, the calendar, the vault, the words: every founder-dependency, and the autonomous stretch

*Report-only investigator, worker 4435, Claude Opus 5.5. Nothing edited anywhere; this file is the one write. Every document was treated as a claim and checked against bytes.*

## Header — tips, times, method, walls

- **`origin/main` = `555d21e45d93a373c92f6ebf99b384982c6759fc`** (P0, "shred: a model's paraphrase gets a home a shred can reach", 04:40 IST). Fetched at 05:17 and again at 05:48 IST (`git fetch origin; git rev-parse origin/main`): unchanged. `db/migrations/0124_a_shreddable_home_for_ai_prose.sql` is on main, so every "0124 absent / U0 pending" line in the maps is stale (the build hand's note at the foot of the acceptance map says so too).
- **The orchestrator's worktree moved while I read it:** HEAD `01240847` (05:09) at my start → `a1fb0811` (05:30, "act 10 joins the founder's enacting package") → `7ac47b38` (05:35, the campaign session's rulings relayed). I judged the enacting package at **`7ac47b38`**, clean tree, 05:48 IST.
- **Open PRs** (`git ls-remote origin 'refs/pull/*/head'`, no `gh`): #179 = the records landing `b48e38df` (door 4425: SAFE after one REFUSED). No PR yet for J2, item 1, G-1+D10 or the scanner cure. Landings on main by this build hand today: **0**.
- **Method:** static reading with `git show origin/main:<path>`, `git grep`, `git log`, `sed`, `grep`, and `shasum -a 256` on sha-bound texts. I read the orchestrator's dry-run outputs and the doors' reports in the scratchpad, and I ran no script from the package. Nothing was run: no oracle, container, `land.sh`, `boot.sh`, applier or test.
- **Walls held.** I did not open or list `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` or any `.env`. I was given no vault path and read none. No key, address or person-data is printed here. The no-reply attribution address and session URLs are referred to, not quoted.
- **Vocabulary.** *ACT* means only his hands or accounts can do it. *DECISION* means only his word settles it. *GRANT* means only his money or authorization. *NOT HIS* is followed by the ruling that delegated it, or by "engineering". *Sitting* is one of: NOW (the enacting sitting of today), THIS WEEK, PHASE GATE, or AFTER (real use).

## 0 · The answer, short

1. **Today's one enacting commit is his and is almost ready. Four defects remain at `7ac47b38`, each the hand's to cure before he sits:**
   - (a) The trailer instruction yields a refused commit on today's main (row 8).
   - (b) Three sealed or canon texts keep teaching the old Vision digest (row 9). **After his merge, every agent that verifies pins by `CLAUDE.md`'s INITIATE step 1 or the TRAVELING hook meets "Drift = STOP and report". That threatens the autonomous stretch itself.**
   - (c) `reseat_pins.py` writes before it checks (row 10).
   - (d) The PR's one review is not briefed as the E17.1 arc review that act 10's pin-row and guard-constant move requires (row 12).
2. **The co-keeper's vault steps are incomplete.** The package never tells him to mirror the paragraph into the vault master's `1_Vision.md` or to re-pin the master's §18 covenant pin (row 15).
3. **Three items the map calls his are not his:**
   - The D-02 tripwire stems were ratified as v0 on 2026-09-03, and the docket item is `ready`.
   - The three class phrasings were seated by ruling 90.
   - AC-8 does not need its two waivers lifted: its criterion accepts founder-dated waivers, and both exist.
4. **One collision is unasked:**
   - AC-5's timed runs, AC-12's throughput leg and AC-15's restore leg need production-shaped staging, which is Gate A.
   - Ruling 85 keeps AWS/ECS in Phase 2.
   - Ruling 81 puts Phase 1's sixteen floors first.
   - As ruled, the phase gate cannot be met inside Phase 1. This is a fork for him (row 31).
5. **The autonomous stretch.** Once the NOW sitting is done, **18 landings in plan order** need nothing of his. The first that does is **`U5`**, on the Q6 question.
   - **45 landings in all** are autonomous, counting parallel lanes.
   - If today's commit also carries the two already-ratified canon texts, Q5's amendment and Q6's R6 addendum (both sha-bound on 2026-09-14), the total rises to **51**.
   - **Rate:** about 4–6 days for the 18 and about 10–15 days for the 45, at the measured historical product-landing rate of one build hand on this machine. This assumes one seat's weekly limit is not hit (ruling 80). The derivation is in §5.

---

## 1 · Every founder-dependency, one row each

Columns: # · the item · source (path:line) · why only he, or NOT HIS · what it unblocks · READY? · recurs? · sitting.

### G1 — NOW: his one enacting commit (ruling 66) and the vault acts after its merge

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 1 | Author, push, PR and merge his one enacting commit: acts 1–6 and 10. Acts 7–8 need no step; act 9 is SES. | `exchange/RULINGS_2026-09-24.md:190-232` (66), `:1168-1200` (93); `exchange/enacting-2026-09-24/README.md:9-102` @`7ac47b38` | **ACT.** §AMENDMENT says "Only a commit authored by him enacts it" (`apply_drafts.py:73-74` quotes it). The sealed paths `3_Engineering.md`, `evals/check_pins.py` and `.github/workflows/ai-code-gates.yml` are in `tools/session.py:108-121`, and `evals/check_landing.py` check 1 (`:503-616`, basis vocabulary `:241`) admits a sealed touch only when every commit declares `founder <date>`. | AC-2 `N5` (the lock-1 line); the joint `U-D10+U1` landing (act 10's Node step, rulings 92–93); every standing amendment after it (66, second step) | **NOT READY at `7ac47b38`**; see rows 8–12. The whole sequence (steps 0–3) did run end to end in a disposable overlay of `555d21e4`: `PREPARER-REPORT-4433.md` §B and `scratchpad/dryrun/B.txt` show 11 files, +1,454/−13. | no (66: once) | NOW |
| 2 | Acts 1–2: R1 (the contract's Amendment 2); §AMENDMENT and the authority test; R2 with the door-identity sentence struck; the 09-24 entries | `apply_drafts.py:48-174`; README `:11-16` | ACT (66, 67) | the 66 second step | **READY.** Text drafted. Every anchor counts exactly 1 on `555d21e4` (door 4425 §4 and A.3; the preparer's run). | no | NOW |
| 3 | Act 3: `ARCHITECTURE.md` "Registry seed: 4s" → 6.0 s | `apply_drafts.py:176-179`; `session/STATE.toml` founder_open `architecture-amendment` | ACT (72; ruling 26 item 4 of 09-03; `RULINGS:504`: "ARCHITECTURE.md is edited by no one but him") | canon alignment for AC-5 | **READY.** The claim is backed by `pipeline.py:96` (door 4425 §4). | no | NOW |
| 4 | Act 4: §5.6 lock-1 sentence | `apply_drafts.py:181-202` | ACT (77; closes F-8, `RULINGS:625`) | `N5` (AC-2's type-lock leg) | **READY** | no | NOW |
| 5 | Act 5: `3_Engineering.md:845` "four" → "five" | `apply_drafts.py:204-207`; README `:22-28` | ACT (87; sealed file) | nothing on the path (consistency) | **READY.** Verified: `:845` lies outside the Card (`:33-68`) and outside every §22 block (from `:847`), so neither `CARD_SHA256` nor `CANON_SECTION22_SHA256` moves. | no | NOW |
| 6 | Act 6: the co-keeper paragraph and log line in `1_Vision.md`; `VISION_SHA256` and `VISION_SHA_PREFIX` re-seated from his final bytes | `apply_drafts.py:209-223`; `reseat_pins.py:11-25` | ACT (answer 36; 87; the covenant is his hand) | governance only; nothing in Phase 1 | **Text and the two code pins READY**; the prose pins are not (row 9) | no | NOW |
| 7 | Act 10: the §22 workflow re-seal. The six shards gain Node 22 and `npm ci`; the §22 block and the §18 row change; so do the two seal constants. | `apply_section22.py` and `ACT-10-SECTION22.md` (committed `a1fb0811`); README `:41-48` | ACT (93; sealed; cliff 8) | `U-D10+U1`: without Node in the shards the guard reds every shard (`MAKER-REPORT-4424.md` §1.7) | **Applier READY and dry-run green** (`scratchpad/dryrun/A.txt`): 12 seal tests OK, pin check ✓, drift and Card ✓, seal `ae2e290f…` equal to `derivation.json`. **Not established** (`ACT-10-SECTION22.md:156-167`): a CI run, and E17.1's formal arc review (`section22-preparation/README.md:113-116`). See row 12. | no | NOW |
| 8 | The trailer instruction his commit follows | README `:91-92`; `COMMIT-MESSAGE-DRAFT.txt:31-32` | part of his ACT | his PR's CI. `check_landing.py:246-248` and `:702-705` require a `<hand>-Session` key and `Co-Authored-By`. | **NOT READY.** `git log -1 --format=%B origin/main \| tail -2` on `555d21e4` returns one `Co-Authored-By` line and a blank line (measured: the message ends in a newline). Check 3 would refuse the commit. Door 4425 B2 (`records-2026-09-24-DOOR-4425.md:294-300`); still uncured at `7ac47b38`. | no | NOW |
| 9 | The old Vision digest, still taught in prose after act 6 | `CLAUDE.md:115` and `AGENTS.md:117` ("must begin `19c6fc0a82a088af`"); `3_Engineering.md:2173` (the §18 covenant pin: "Re-pinned here, dated, at each ratified amendment; any drift without a ratified re-pin is a witness P0"); `.claude/hooks/libration-initiate.sh:45` (TRAVELING: "verify it against the covenant file pin in 3_Engineering.md §18"). Also `exchange/THE_HANDOFF.md:1998` and `CAMPAIGN_CONTRACT.md:128`. | **ACT** for `AGENTS.md` and `3_Engineering.md` (sealed) and for `CLAUDE.md`, which `test_door_files.py` mirrors to `AGENTS.md`. **NOT HIS** for THE_HANDOFF (the hand's doctrine, a records landing). The contract row can ride in his commit. | **the autonomous stretch itself.** After the merge, every agent that verifies pins per INITIATE step 1 or TRAVELING mode meets "Drift = STOP and report". | **NOT READY.** No script touches them: `grep -c 'CLAUDE.md\|AGENTS.md\|2173'` over the three scripts gives 0, 0, 0. The dry run's 11-file stat has neither CLAUDE.md nor AGENTS.md. `evals/check_pins.py:12-13` says to re-seat "in the same act that re-seats the constitution's pin (E4.1)". Door 4425 B7 (`:327-332`). | no | NOW |
| 10 | `reseat_pins.py` writes before it checks | `reseat_pins.py:20` then `:23-24` and `:40` | part of his ACT | a clean refusal | **NOT READY.** A refusal can leave `check_pins.py` already re-seated (door 4425 B4, `:302-310`). The file is unchanged since 04:55. | no | NOW |
| 11 | The records file his commit carries, against PR #179 | README step 1 (`:67-71`) | **NOT HIS.** The hand sequences landings (65, 89). | ruling 93's basis retrievable on `main` | **NOT READY.** Step 1 copies `RULINGS_2026-09-24.md` from the evidence branch (at `7ac47b38` that is rulings 63–93 plus the relay) if #179 has not merged. #179 carries the file only through 91 (door 4425 A.2). Whichever lands second meets an add/add conflict. | no | NOW |
| 12 | The one review on his PR | README `:99-100` | **NOT HIS** (the hand dispatches, 89) | his merge | **NOT READY as briefed.** It must also carry two things. (i) The bypass question for the workflow and `tools/session.py` hunks: 64 and 89 treat both as instruments. (ii) E17.1's arc review of a §18 pin-row and guard-constant move, which is "semantic by definition" (`evals/check_pins.py:56-60`). Neither 2026-09-14 review read the enactment wording (`ACT-10-SECTION22.md:135-144`). | no | NOW |
| 13 | Merge his PR on green | README `:101` | ACT (sealed files; 20) | acts take effect | **READY.** The command is given; an agent cannot test it. | no | NOW |
| 14 | Vault: mirror "five" into the master `3_Engineering.md`; run `verify-pins.sh` | README `:22-29` | ACT (the vault is written by him only: 68; E1.4, `3_Engineering.md:88`) | E4.1 parity | **READY.** One word; by rule, no vault command is given. | no | NOW (after merge) |
| 15 | Vault: the co-keeper amendment | README `:30-35`; `VISION-DECLARATION-DRAFT.md:1-34` | ACT | E4.1: copies "byte-identical to the vault master, verifiable against §18's whole-file pin" (`3_Engineering.md:163`) | **NOT READY.** The declaration is drafted, with five placeholders filled after the merge (`:31-34`). The package never says to (i) apply the same paragraph and log line to the master `1_Truth/1_Vision.md`, or (ii) re-pin the master's §18 covenant pin, the twin of `3_Engineering.md:2173`. | no | NOW (after merge) |
| 16 | Vault: act 10's master §18 row; the master's template block ("whether it gains the Node step is your call"); `verify-pins.sh` | `ACT-10-SECTION22.md:124-131` | ACT, plus one small DECISION (the template) | E4.2's "master carries … the seals" | **Text READY:** `apply_section22.py` generates it on his tree. README `:102` still says "the two vault acts (items 5 and 6)"; there are three sets now. | no | NOW (after merge) |
| 17 | Attestation of Vision amendment 4 and act 10 | `1_Vision.md:108` ("every change is attested by a witness"); `RULINGS:765-787` (82) | **Running it: NOT HIS** (the checking lineage runs the offices). **Entering it in the vault's `1_Truth/audits/`: HIS** ("the vault's audit files are his alone to write", `RULINGS:785`). | the covenant's record | The first office run, a consolidation, has not been dispatched. | monthly | AFTER (the next office run) |

### G2 — THIS WEEK

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 18 | SES test-mail domain, verified in SES sandbox | `RULINGS:838-866` (85); `SES-STEPS.md:15-35`; `CAMPAIGN_CONTRACT.md:173` ("SES + test-mail domain wk 9", i.e. 2026-09-25..10-01) | ACT + GRANT (his accounts; the domain's cost) | **only** the real-wire email row: L4's SES adapter, AC-1's email beyond the fake, AC-3's real bounce | **MOSTLY READY.** Steps 1–5 and 7 are exact and name no key, account, domain or region. Gaps: (a) the steps presume an AWS account. The week-2 AWS act is not in the record ("only the mind's Fireworks run … is in the record", `RULINGS:466-468`), and 85 keeps AWS compute in Phase 2. (b) Step 6's `SPINE_EMAIL_*` names do not exist until the adapter's PR, so he needs a second sitting (row 19). (c) The first real send, even to his own verified address, connects a real wire ("no real wire is connected without his word", 20, 71, `RULINGS:417-418`). Step 7 treats "verified" as that word; the steps should say so. | no | THIS WEEK |
| 19 | Put the SES values in `.env` after the adapter lands | `SES-STEPS.md:27-30` | ACT (secrets never reach the hand) | the first real-wire email row `dispatched` in the export | **NOT READY.** The variable names are undefined and the adapter is unbuilt. | no | THIS WEEK, after the adapter PR |
| 20 | Monday's weekly batch: presumed rulings, provisional settings, drafts to seat, forks | `RULINGS:942-987` (88, SR-10); first Monday is 2026-09-28 | DECISION (his selections) | nothing blocks on it: SR-7 presumes after 72 h where reversal is cheap | the hand prepares it | weekly | THIS WEEK |

### G3 — The calendar and the accounts (the contract's "honest dependencies", `CAMPAIGN_CONTRACT.md:173`; the brief located them in GROUNDWORK §7e, which carries only the key ceremony, at `:861`)

Week arithmetic: the build opened 2026-07-31 and today (2026-09-24) is day 56, the end of week 8, as `RULINGS:466` says.

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 21 | AWS org (week 2: 2026-08-07..13) | `CAMPAIGN_CONTRACT.md:173` | ACT + GRANT (answer 27) | Gate A (row 31); SES's account (row 18) | Superseded for compute by answer 40 and 85 ("AWS/ECS stays Phase 2") | no | PHASE GATE (via row 31) |
| 22 | Anthropic org and keys (week 5: 2026-08-28..09-03) | same | **Not needed.** The mind's FOUNDER_RATIFIED route is Fireworks (`db/migrations/0105_…:51-60`: `fireworks`, `accounts/fireworks/routers/kimi-k3-us`). Fire 2 ran on it (`evals/records/the-62-2026-08-25-fire2-airuns.csv`: 17 rows, provider `fireworks`, served `…/kimi-k3`). `ANTHROPIC_API_KEY` is only the fallback constant (`worker.py:1226-1230`). | nothing | n/a | no | — |
| 23 | The funded key in the environment (`FIREWORKS_API_KEY` under the ratified route) | `worker.py:1223-1236` (reads presence only); acceptance `:199` | ACT (a secret) | AC-1's real U-pass: C3-1a already authorizes metered real calls on fictional inputs once the key is present (`worker.py:1343-1348`). Also the real-mind legs of AC-5 and AC-14. | **UNKNOWN.** A key existed on 2026-08-25, since fire 2 ran. `.env` is walled. The worker's own gap line reports whether one is present. | no | PHASE GATE |
| 24 | The monthly ceiling | acceptance `:199` ("Not ruled today") | **DONE.** `ai_spend_ceiling` is $200/month, RATIFIED (card 7, 2026-08-08; `db/migrations/0082_…:19-24`). Paid eval fires are capped at $100/month (ruling 19 of 09-03, `RULINGS_2026-09-03.md:33`). | — | n/a | no | — |
| 25 | Authorization of paid runs | `RULINGS_2026-09-03.md:33` (19) and `:37` (21); `evals/tranche/README.md:16-22` | GRANT | AC-6 `N10c`, the 824 graded runs | **PARTLY GRANTED.** The named fires are granted within $100/month: one honesty-battery fire (≈$67), a weekly golden replay (≈$4), one tranche fire (≈$6). The 824 are not granted by name: "the 824 and any other paid run remain held on his word" (2026-08-22). Arithmetic: 824 × $0.0592 = $48.78, and with the battery fire in the same month 67 + 48.78 = $115.78, which is over $100, and a fire beyond the cap "returns to him". **NOT READY:** no one-line grant is drafted. | no | PHASE GATE |
| 26 | Key ceremony (week 12: 2026-10-16..22), with counsel as the named human | `GROUNDWORK.md:861`; `CAMPAIGN_CONTRACT.md:173`; `GROUNDWORK.md:614-616` | ACT | production signing. The dev-signed chain stays "honestly labeled pre-ceremony" (`CAMPAIGN_CONTRACT.md:173`), so it moves nothing on the Phase-1 map. | The briefs are named "ready" at `GROUNDWORK.md:614-616`. I did not verify them. | no | AFTER (week-12 target) |
| 27 | Twilio account and toll-free verification | `RULINGS:861` (85); `fix_plan.md:9488-9491` | ACT + GRANT | real SMS beyond `gateway_accepted` (AC-1); carrier states (AC-3); real handoff sends (AC-4) | **NOT READY** (no step list), and not needed until the pilot shape exists (78) | no | AFTER |
| 28 | Production TSA pair, CA pin, second authority, institution-held storage, Object-Lock retention | `store/anchor.py:16-20` ("a FOUNDER/config choice"); `gate-a-infrastructure-preparation-2026-09-14/INFRASTRUCTURE-DECISION.md:61` ("selects the two TSA providers"); acceptance `:200` | DECISION + ACT | AC-12's two-TSA and freshness legs on staging; AC-15's retention | **NOT READY.** No selection question exists. Tokens from DigiCert and Sectigo are recorded (`evals/records/tsa/{digicert,sectigo}.tsr`). | no | PHASE GATE |

### G4 — Decisions that gate a landing

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 29 | **Q6:** is `U5` an ordinary landing, and who places the R6 design addendum? | answer 35 (`decision-enactment-2026-09-14/public-selections-preview.md:222-236`: "coupled reserved design/wording/safeguard enactment … remain owed"); acceptance `:153-155`, `:207` | DECISION, plus an ACT if R6 goes into canon | `U5` → `N11a` → AC-7. This is **the first founder-gated landing of the stretch** (§5). | **Texts READY and sha-bound:** `design-addendum-candidate.md` `1b6823a4…` and `control-copy-candidate.md` `be3b4529…`, both recomputed and equal to answer 35. **NOT READY:** no applier step and no question. | no | NOW (as act 11) or THIS WEEK |
| 30 | **Q5:** the twelve-clause "append-only architecture amendment" | answer 34 (`:209-220`); `qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md:4-6`; acceptance `:172-173`, `:207` | ACT (`RULINGS:504`: ARCHITECTURE is edited by him), unless he rules that 66's second step covers it | `U10` → `N9a` → `N9b` (AC-5) | **Text READY** (`9968ea75…`, recomputed, equal to answer 34), but it is not in the package | no | NOW (as act 12) or THIS WEEK |
| 31 | **Gate A against "Phase 1's sixteen floors first".** Nobody has asked this. | floors law 4 ("production-shaped staging", `MERGED_FLOORS_PROPOSAL.md:38-40`); acceptance `:91`, `:98`, `:101`, `:201`; 85 (`RULINGS:838-866`); 81 (`:726-752`) | **DECISION.** A fork with three options: (a) bring Gate A's acts into Phase 1; (b) amend law 4 by a recorded amendment (law 7); (c) let the phase gate follow Gate A. After that come Gate A's **ACTs** (answer 27; `INFRASTRUCTURE-DECISION.md:61-63`): account and billing, region and domains, secret values, WORM duration and budget, two TSA providers, the outside reader, the activation packet, the go word. | AC-5's 200 timed runs; AC-12's throughput leg; AC-15's restore leg | **NOT READY.** I found the collision written as a fork nowhere. | no | THIS WEEK to ask; PHASE GATE to act |
| 32 | AC-5's two clocks: intake landing against pass landing | acceptance `:232-234` | DECISION (a reading of the floor) | `N9b`'s pass criterion | **NOT READY** (never put to him) | no | THIS WEEK |
| 33 | TCR-1's predicate: whether §7b item 16 was ruled at D-058 is undetermined | `ARCHITECTURE.md:120-125`; skeleton `:1136` (F-15) | DECISION | `N20a`, AC-16's elevation producer | **NOT READY.** SR-7 can presume it after 72 h (fictional, revertible, no anchor moves). | no | THIS WEEK |
| 34 | The shield-officer seat and the work-order cadence | `RULINGS:569` (the hand's Amends line on 75: "both his to create"); skeleton §4.2 AC-16 "(d) seats (fictional for the floor)"; 72 (SR-4) | **Ambiguous.** The cadence is a numeric clock, and 72 makes such a clock the hand's PROVISIONAL setting. On a fictional campus the seat is seed data. "His to create" is the Amends line's reading, not his selected words. | `N20b` and `N20d` (AC-16); AC-1's elevated work-order leg | **NOT READY:** one line for Monday | no | THIS WEEK |
| 35 | Member authentication beyond `unverified` (Q-36's tier word); SSO is Phase 2 | `0078:10-15`; acceptance `:205`; 78/81 | DECISION | `U7` → `N17b` (AC-13's proofing legs) | **NOT READY** (no question drafted) | no | THIS WEEK, before U7 |
| 36 | Q11 hidden-evaluation custody, and where the held-out twin is kept | 84 (`RULINGS:815-836`); ruling 24 of 09-03 (`RULINGS_2026-09-03.md:43`) | DECISION, deferred to the phase-gate digest | AC-6's held-out set | deferred by him | no | PHASE GATE |
| 37 | Q12: people, access, review windows, procurement | 84 | DECISION (deferred) | the auditor and native speakers (rows 54, 56). Deferring it puts their lead time **after** the last landing. | deferred by him | no | PHASE GATE |
| 38 | Answer 11's confidence, candidate-gap and lone-candidate thresholds | `public-selections-preview.md:82-84` | DECISION after calibration; SR-4 (72) lets the hand run PROVISIONAL values meanwhile | inference-lane gating | the hand sets PROVISIONAL values | weekly | AFTER U10 |
| 39 | Q3/D11: "the grading/pin amendment and safeguard merge remain reserved" | answer 32 (`:185-196`) | The safeguard merge is **NOT HIS** (64/89). A pin in `evals/check_pins.py`, or `CASES` in `evals/run_evals.py` (both sealed), is **HIS**. | AC-6 `N10b` | **CONDITIONAL.** Autonomous if the grading law lands as a `packages/spine/tests/test*.py` module, which the shard glob runs (`evals/statespec_shards.py:140`). His re-seal if it edits `run_evals.py:192-194`. | no | when N10b is built |
| 40 | Q4: the "sealed-source enactment" of source-minimization | answer 33 (`:198-207`) | ACT (`understand/prompts.py` is sealed, `tools/session.py:115`) | M-series prompt/output recording, which is not on the map's path | text bound (`66e8a974…`); not packaged | no | AFTER |
| 41 | Q8: the "reserved enactment" of bounded legacy reclassification | answer 37 (`:250-263`); workstreams `:853` | ACT / DECISION | C-5, not on the map's path | the containing draft is bound (`9990b0da…`) | no | AFTER |
| 42 | The residue of ruling 6 of 09-03: CI on Python 3.14 plus the fail-closed rule. The node half is now act 10's. | `RULINGS_2026-09-03.md:11`; `session/STATE.toml:174-178` (docket 8, `ready`); `MAKER-REPORT-4424.md` §1.7 ("that reconciliation is his too") | **NOT HIS on the record.** Ruling 6 delegated "this one change" to the loop, and docket 8 is ready. It becomes **his** only if the hand doubts the delegation survives act 10's re-seal; SR-7 cannot presume that, because an anchor moves. | closes "a local green is not a CI green" (3.14 against 3.12) | off the path | no | THIS WEEK (one line, if doubted) |
| 43 | The six presence forks; the letter forks (F-H2–F-H11, F-C4-2–F-C4-12, the 14 `needs_his_ruling` cases, C1's four, D3's shadow period) | `RULINGS_2026-09-03.md:25`, `:31`, `:37`; `STATE.toml` founder_open `letter-forks`; docket 15 ("NOTHING LANDS BEFORE THEY ARE RULED") | DECISIONS, each at its arc | presence organs; the honesty battery; 14 of AC-6's cases at the margin | drafts return at their arcs | per arc | AFTER (none is on the map's path) |
| 44 | The VOID word; the console dispatcher's sealed-versus-typed `ack_deadline` | J2 design §5 items 1 and 5 (`DESIGN-INVESTIGATION.md:328`, `:332`); `assign/store.py:207-213`; `console/dispatch_read.py:71-75` | DECISIONS (on his walled sheet) | an orphaned assignment's honest end. Off the path: 74 already ran the arm. | **NOT READY** (on his sheet) | no | weekly batch |
| 45 | How aggressive the tripwire is across Unicode tables | personas fork 4; `intake/tripwire.py:271-281` | DECISION | AC-14 precision at the margin | NOT READY | no | AFTER |
| 46 | Whether his own lane's ride-back question for a leaf (e.g. `access.entrance`) supersedes the seated row | `SEATED_SENTENCES_2026-09-24.md:3`; `RULINGS:1057` | DECISION; only he can read his lane | the question text `N3` uses | **READY** as a yes/no. Not blocking: the seated row governs until he strikes it. | no | THIS WEEK |

### G5 — The words

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 47 | Striking or amending any seated sentence | 69, 90 | DECISION; his prerogative, never a gate | — | n/a | weekly (SR-5) | AFTER |
| 48 | The D-02 tripwire stems | `RULINGS:1057-1058` ("remain his", the hand's Amends line); acceptance `:100`, `:206` | **NOT HIS as a gate**; see (A)1 | AC-14 `N18b`; the six-class release (STATE docket 6) | The draft is on main (`exchange/D02_STEMS_DRAFT_2026-09-02.md`), ratified as v0 | — | — |
| 49 | The three class phrasings | acceptance `:206`; `SEATED_SENTENCES_2026-09-24.md:66` | **NOT HIS:** seated by 90; see (A)2 | the `{class}` in the ledger headline | seated | — | — |
| 50 | `{leaf phrase}` values. "a leaf→noun map is 37 more of his sentences" | `notify/templates.py:42`; the seated §2 sample SMS uses the slot (`SEATED_SENTENCES_2026-09-24.md:40`) | DECISION (member-facing; D-086; 69) | the α scenario (Aspen elevator, `affected_sample`), one of AC-1's eight (`N4b`); **not** the β skeleton | **NOT READY** (no drafts). Under SR-5 the hand drafts and builds run on `DRAFT — not seated`. | weekly | THIS WEEK → PHASE GATE |
| 51 | The guidance on `/n/{token}`, and its translations, in his words | personas map `:563-600`, `:1102` (D-086); not in acceptance §3, and I did not re-verify it | DECISION (member-facing) | AC-7's "CDC ≥ 90 on every outbound template"; AC-6's language strata | **NOT READY** (the hand owes drafts; SR-5) | weekly | PHASE GATE |
| 52 | Words for the new member doors: own record, departed door, `record-expired`, appeal answered | acceptance AC-13 row `:99` | DECISION (member-facing) | AC-13 `N17a`–`N17c`, buildable on DRAFT | **NOT READY** (not drafted) | weekly | PHASE GATE |
| 53 | Console copy in classes W1–W6: the buttons for `N11a`, item 1's "machine case", the 89 ledger words that map to `null` | 70 (`RULINGS:380-383`); `web/src/console/lexicon.ts` (89 `: null` entries, `grep -c`) | **NOT HIS:** the classifier's doors (70); see (A)8 | AC-7 | — | — | — |

### G6 — Bodies and money

| # | Item | Source | Why only he / NOT HIS | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 54 | Professional accessibility auditor: 72 runs across 4 AT pairs | `GROUNDWORK.md:845-851` (D-061; the ≈$3–8k envelope is already ratified at `:851`) | ACT (procurement is Q12's) | AC-7's manual floor | **NOT READY.** Q12 is deferred, and three of the eight scripted tasks have no console control yet (acceptance `:93`). | no | PHASE GATE |
| 55 | His own smoke passes, keyboard-only and with VoiceOver | `GROUNDWORK.md:847-848` | ACT | informs AC-7; not a gate | possible once `U5` and `N11a` exist | during build | after U5 |
| 56 | Native speakers for the twelve lanes | `GROUNDWORK.md:849-851` (≈$1–2k) | ACT (Q12) | AC-14's language floors; AC-6's strata | **NOT READY** (Q12) | no | PHASE GATE |
| 57 | Outside governance reader, seated before fictional Gate A | answer 25 (`public-selections-preview.md:140-142`); `INFRASTRUCTURE-DECISION.md:61`; the co-keeper text (`apply_drafts.py:215`) | ACT (a person) | Gate A (row 31) | **NOT READY.** No person is named, and the access scope exists only as one sentence in the packet. | no | before Gate A |
| 58 | Appointing a co-keeper | answer 36; `apply_drafts.py:215` ("No person is appointed") | ACT | amending the Vision at all once real data is authorized | n/a | no | AFTER |
| 59 | The pilot conversation | 78 (`RULINGS:648-673`) | his | Twilio (85); the Phase-2 items: SSO, a CMMS adapter, HECVAT/VPAT (answer 39, pilot-first) | n/a | no | AFTER |
| 60 | A second seat or plan | 80 (`RULINGS:696-724`) | ACT (procurement) | two-seat parallelism; the contract's ⚠ OPEN field | **READY.** 80 fixes the field's words; the hand fills them on that day under 66. | no | when it exists |
| 61 | Hires | 79 | none within ninety days | nothing | n/a | no | — |

### G7 — What today's sub-agents called his

| # | Claim | Source | Verdict |
|---|---|---|---|
| 62 | "A BEFORE DELETE/TRUNCATE guard … That is a migration and his to decide" | door 4426 A2 (`j2-organ-arm-DOOR-4426.md:127`); addendum `:320` | **NOT HIS**; see (A)9 |
| 63 | "The orchestrator may want the founder to know which number his ruling now reads" (the 5-minute ungoverned clock) | door 4426 addendum N2 (`:329`) | Not a dependency. It is an FYI for the digest; the fictional graph can carry `governed_by` nodes. |
| 64 | "the container … is the user's to remove" | `MAKER-REPORT-4422.md:58` | **NOT HIS.** Door 4426 did not observe the container; it is harness hygiene. |
| 65 | "THE REMEDY IS THE FOUNDER'S" (pre-arc cards with no leaf) | `verification.py:280-296` via door 4428 §1.5; `FORKS.md:530-536` | His DECISION, but moot on the path: fresh fictional tenants carry no pre-arc cards. AFTER, and only if a pre-arc card must ever attest. |
| 66 | Item 1's "two open founder points" | `MAKER-REPORT-4427.md:31`, `:236-238` | **NOT HIS**; see (A)10. Cured as engineering at `87488c8b` (05:37). |
| 67 | "The headline's machine case needs the founder's own words" | door 4428 §2(b) | **NOT HIS**; see (A)8 |
| 68 | 4424 §1.6: the fork over the catalog bound to G-1's bytes | `MAKER-REPORT-4424.md` §1.6 | **CLOSED** by 92 (joint landing) |
| 69 | 4424 §1.7: the §22 change "the founder must make" | same | **HIS**: row 7 (act 10) |
| 70 | 4424 §2.5: "Doctrine is not mine to edit" (THE_HANDOFF §4.9's stale "scans the working tree") | same | **NOT HIS**; see (A)11 |
| 71 | "A check-5 carve-out for the register module is the founder's call" | `scanner-cure-DOOR-4430.md:155` | His only if chosen, since a weakening fails 64's bypass test. Cures 1–2 need no ruling. Off the path. |

### G8 — Contingent, recurring, and the far end

| # | Item | Source | Why only he | Unblocks | READY? | Recurs | Sitting |
|---|---|---|---|---|---|---|---|
| 72 | Lifting a HOLD after two refusals of the same banner | `exchange/THE_HANDOFF.md:1208-1222` (§4.8b) | ACT, contingent. Whether banners survive 89's "short commit body and a one-line log entry" is the hand's reading. | the held landing | n/a | on failure | — |
| 73 | Pages for a P0 or a never-line collision | 88 (SR-10) | ACT, contingent | — | n/a | on event | — |
| 74 | Reading his after-the-fact digest of each instrument landing | 64(d), 89 | reading, never a gate | — | the hand writes it | per instrument landing | AFTER |
| 75 | The vault's owed rows (master §18 seal row, E4.1's MX-03, E4.4's traveler budget) and his released desk items (the RIDER's tenant id and on-call name, Sitting ③'s date, the vault amendment, the master-mirror re-mirror, Book IV's ⌁ marks, the D-078 row) | `RULINGS:920-923` (87); `RULINGS_2026-09-03.md:19` (12); `STATE.toml` founder_open `his-facts` | ACT | "nothing is built on them". E4.4's budget is ≤1,500 lines; `3_Engineering.md` is 2,284 (`git show origin/main:3_Engineering.md \| wc -l`). | **NOT READY** (described by path only) | no | AFTER |
| 76 | Freeze, stamp, branch protection, the sealed set; the re-freeze before the adversarial pass | 20; ruling 1 of 09-03 | ACT | SR-11 stage 2 | n/a | no | AFTER |
| 77 | The tenant-exit ceremony, which touches the KEK | F-16 (skeleton `:1137`); acceptance `:101` | ACT | AC-15 `N19d` | NOT READY | no | PHASE GATE |
| 78 | The phase-gate judgment | SR-11; acceptance `:180-181` | DECISION | Phase 1 done | needs the map at all sixteen floors | no | PHASE GATE |
| 79 | Real use: shadow with zero sends, then activation | answer 28; acceptance `:211` | ACT (his and the campus's) | Phase 3 | n/a | no | AFTER |
| 80 | Any narrowing of a floor | 73; floors law 7 | DECISION | — | none asked | no | only if he chooses |

---

## 2 · (A) Called his, and not

1. **The D-02 tripwire stems** (acceptance `:206`, `:100`; `RULINGS:1057-1058`). The record delegates them:
   - Ruling 5 of 2026-09-03: "THE SEATING DRAFTS AND THE D-02 STEMS — RULED: RATIFIED AS v0 NOW; HE EDITS LATER BY STRIKE-AND-AMEND. The lane seats them (… the D-02 taxonomy release with the stems) … Unblocks … D-02" (`RULINGS_2026-09-03.md:10`).
   - Ruling 23: "the hand drafts the stems and the seats as v0, returning for his strike-and-amend" (`:41`).
   - `session/STATE.toml:160-164`: docket 6, `tripwire-release`, `status = "ready"`, citing ruling 5 ("the D-02 stems ratified as v0 now").
   - Ruling 10 of 2026-09-12 (`RULINGS_2026-09-12.md:199-205`) held **only item 14**, the sentences, on his seating act.
   - The "remain his" in ruling 90 is the hand's Amends line, which the file itself says was "not put to him" (`RULINGS:18-20`).
   - The stems are detection input, not words a person reads.
   - Conservative option: put one line to him on Monday; SR-7 would presume it in any case (fictional, and nothing sends).
2. **The three class phrasings** (acceptance `:206`). He selected "Seat both headlines and the three class phrasings as drafted" (`RULINGS:1051`). `SEATED_SENTENCES_2026-09-24.md:66` still reads "his phrasing of the three classes is owed", a byte copy of the pre-seating draft note. The hand should append a dated note there.
3. **Lifting AC-8's two waivers** (acceptance `:94`, `:203`; F-12). The AC-8 criterion reads "actually EXECUTED … **or carry a founder-dated waiver per unwired check**" (`GROUNDWORK.md:288-294`). Both waivers are founder-dated: "WAIVED (founder, 2026-08-19 …)", `evals/run_evals.py:153-184`. The floor itself (24 meta-tests, 1,440 injection cases) needs no lifting either. The lifting events (Gate A; the Judge-Agent charter) are his, but they do not gate AC-8.
4. **The monthly ceiling in F-5** (acceptance `:199`). It was ratified on 2026-08-08, card 7 (`0082:19-24`); paid fires are capped by ruling 19 of 09-03.
5. **"Anthropic org/keys, week 5."** It is superseded by D-094's ratified Fireworks route (`0105:51-60`), row 22.
6. **Unratified numbers as gates.** These are the F-9 cadences and SEC-5 limit, F-13's timeouts, F-6's "fallback window value", answer 11's thresholds and the work-order cadence. SR-4 (72) makes each the hand's PROVISIONAL setting, ratified in his weekly batch.
7. **"Any schema/verifier/checker change is his merge"; "E-1's reserved safeguard enactment"** (F-14; workstreams `:861`). Narrowed by 64 and 89: instruments land by the hand with the bypass door. The sealed files stay his (20).
8. **Console and button words**, including personas "D · operator … button words founder-gated" (`personas-2026-09-24.md:1103`) and door 4428's "machine case". Ruling 70 routes W1–W6 routine console copy to the classifier's doors. The seated headline stays true of what it names (door 4428 §2(b)).
9. **Door 4426 A2's delete guard "his to decide".** A guard that forbids DELETE or TRUNCATE on `spine.event_staging` strengthens a safeguard. It lands under 89, or under 64+89 as a guard with the bypass door. Migration numbers are the landing hand's (SR-3, 88).
10. **Item 1's open points.** An `IS NOT NULL` filter and a `class_selected` pointer implement the ruled F-010 (A) (`FORKS.md:525-536`: "a ratification always wins"). Door 4428 recommends `if found is None:`; commit `87488c8b` did it.
11. **THE_HANDOFF's stale §4.9 sentence and its stale Vision prefix (`:1998`).** These are the build hand's doctrine, landed by records landings under 89 (65).
12. **Removing the test container.** This is harness hygiene.
13. **Ruling 6 of 09-03's residue.** It is delegated, and docket 8 is `ready` (row 42, with its caveat).
14. **Personas fork 2, the quiet hours.** The ratified 22:00–07:00 governs ("founder re-affirmed 22:00-07:00 (card 7, 2026-08-08)", `0082:13`), and 72 says "a provisional row never replaces a ratified value". This is engineering, not a fork.
15. **Personas fork 1, the whole-chain against the shielded export.** The hand reads AC-16 as already requiring the shielded export (acceptance `:102`). It becomes a fork only if he disagrees.
16. **The `verification.negative` literal and the ask token for `N3`.** F-009 (A) (`FORKS.md:453-456`) already rules "confirmed or negative". The migration is SR-3's.
17. **The E17.1 arc review and a same-breath review of the Vision diff.** These are agents' work: the hand dispatches, and he does not review. Neither is in the package (row 12).
18. **Running the witness offices** (82). The checking lineage runs them; only the vault entry is his (row 17).

## 3 · (B) His, and not ready — the one thing each needs

| Row | The one thing that makes it ready | Who |
|---|---|---|
| 8 | Replace README `:91-92` and `COMMIT-MESSAGE-DRAFT.txt:31-32` with the two exact trailer lines, a `Claude-Session:` URL line and a `Co-Authored-By:` line with the no-reply address (door 4425 B2's own cure) | the hand |
| 9 | Extend `reseat_pins.py` to rewrite `CLAUDE.md:115` and `AGENTS.md:117` identically, and `3_Engineering.md:2173` (the full digest plus a dated prior-pin note), from the final Vision bytes; add the three paths to README's `expect:` list | the hand, then his commit |
| 10 | Make `reseat_pins.py` check every anchor before its first write | the hand |
| 7, 12 | Brief the PR's one review to cover two things: E17.1's arc review (the whole-change diff by hash, the pre-change text of the pinned sections, the live guards, the latest witness evidence) and the bypass question for the workflow and `tools/session.py` hunks | the hand |
| 15 | Add the two master steps to README item 6: apply the paragraph and log line to `1_Truth/1_Vision.md`, and re-pin the master's §18 covenant pin | the hand |
| 16 | README `:102`: "two vault acts (items 5 and 6)" should read "items 5, 6 and 10" | the hand |
| 18–19 | Add step 0 (an AWS account, with billing, if he has none); name the `SPINE_EMAIL_*` variables now so steps 1–7 fit one sitting; state that "verified" is his word to connect SES for fictional sends to his own verified recipient | the hand |
| 29, 30 | Package R6 (`1b6823a4…`) and Q5 (`9968ea75…`) as acts 11 and 12, appending the ratified texts; or put one line each to him on Monday | the hand, then him |
| 25 | Draft the one-line paid-run grant for the 824, with the arithmetic in row 25 | the hand |
| 31 | Write the Gate A fork (three options, first and second recommendations) for Monday | the hand |
| 32–35 | Write four one-line questions: the two clocks, TCR-1, the seat and cadence, Q-36. SR-7 covers those it can presume. | the hand |
| 37, 54, 56 | Ask whether Q12 can be answered this quarter so the auditor and native speakers start before the last landing; otherwise record the tail | the hand, then him |
| 57 | Draft the outside reader's bounded access scope from the Gate A packet | the hand, then him |
| 50–52 | Draft `{leaf phrase}`, the `/n/{token}` guidance and the member-door words for the weekly batch (SR-5) | the hand, then him |
| 28 | Draft the TSA-pair question, naming the two authorities already exercised | the hand, then him |
| 23 | Read the worker's gap line (presence only; nobody opens `.env`) | the hand |
| 44, 46 | One line each, for items on his sheet or in his lane | the hand, then him |

## 4 · (C) Duplicates merged

Each set below appears once in the table:

- **Act 4 (row 4):** F-8 = ruling 77 = the acceptance map's §3 row-1 "§5.6 lock-1 line".
- **Closed:** F-4 = ruling 90 = STATE `seating-act` and docket 14 = the Journey-2 design §5 item 8, all closed by 90.
- **Closed:** F-2 = 71. F-3 = F-17 = 76. F-1 = Q13, closed by 63; the PARK, superseded by 65 and today's sitting; P0, landed `555d21e4`.
- **Row 3:** STATE `architecture-amendment` = ruling 26 item 4 of 09-03 = 72.
- **Row 5:** STATE `section22-count` = `FORK_SECTION22_2026-09-05` = 87.
- **Standing:** STATE `pii-report-gap` = act 7 = 87.
- **Rows 6 and 57:** STATE `d1-forks` = ruling 26 items 1–2 of 09-03 = answers 25, 26 and 36.
- **Workstreams §(b) (`workstreams-2026-09-24.md:843-862`):**
  - rows 3 and 10 → rows 2 and 6;
  - row 4 → row 7 (with 70 and 92);
  - rows 5, 6, 7, 8, 11, 12 → rows 39, 40, 30, 29, 41, 38;
  - row 9 → closed by 83;
  - row 13 → rows 21, 28 and 31;
  - row 14 → row 57;
  - rows 16 and 17 → rows 36 and 37;
  - row 18 → P0 (closed) and the 04:09 parking (relay, `RULINGS:1204-1246`);
  - row 19 → (A)7;
  - row 20 → row 79;
  - row 15 → rows 27 and 59.
- **Rows 22–25:** F-5 = the pivot's ④ ("the Anthropic key + monthly ceiling", `fix_plan.md:9473-9476`, `:9488-9491`) = calendared "Anthropic org/keys week 5" = acceptance §3 "the funded provider key and the monthly ceiling".
- **Rows 18 and 27, and (A)6 for the window:** F-6 = 85 = calendared "SES week 9" = L9 = the pivot's still-needed list (Twilio, the SES domain, the fallback window).
- **Rows 21, 28 and 31:** F-7 = F-10 = Gate A = acceptance §3 rows 6–7 = answer 27 = the calendared "AWS org week 2" for infrastructure.
- **Rows 54–56:** F-11 = §7e's hybrid = Q12 = L9's audit and native review.
- **(A)3:** F-12. **Rows 33–35:** F-15. **Row 77:** F-16.
- **Journey-2 design §5:**
  - items 1 and 3 → closed by 74 for the arm, with the residue in row 44;
  - item 4 → 75, then row 34;
  - item 2 (F-008) and item 6 (F-010) → engineering (`U11c`, item 1);
  - item 7 → (A)16;
  - item 9 → SR-3 and P0.
- **Row 16:** ruling 87's owed "master §18 seal row one hop behind the traveler" ⊂ act 10's after-merge mirror of the master §18 row. Doing row 16 discharges it. Ruling 12 of 09-03's "master-mirror re-mirror" ≈ rows 14–16.
- **Door 4425:** B2 → row 8; B4 → row 10; B7 → row 9; B11 and A5 → rows 7 and 11.

---

## 5 · The autonomous stretch — with its arithmetic

**Premise.** The NOW sitting is done. That means the enacting commit with acts 1–10 is merged, including act 10's Node step and act 4's lock-1 line, and row 9's prose pins are fixed in it; otherwise fresh agents stop on drift. The SES domain gates only the real-wire email row, which is a side branch (L4's SES adapter) and not a unit on the map's path. The order is the acceptance map's §2 path (`acceptance-2026-09-24.md:117-181`), with item 1 placed where the execution plan puts it (`EXECUTION-PLAN-2026-09-24.md:40`, `:53-55`). Each unit is one landing under 89. Rows moved are the map's own words.

| # | Landing | Moves | State at 05:48 |
|---|---|---|---|
| 1 | #179, the records landing | nothing (it makes rulings 63–91 citable) | door SAFE; PR open |
| 2 | `U-D10`+`U1`: G-1, the product cure and the D10 guard, jointly (92) | AC-2 (approval bound to a reviewed artifact); AC-7 (console copy unblocked) | built `0c304ea0`; door pending; needs act 10 on main |
| 3 | `U11a`+`U11b`: organ 9 and the fourth stale arm, on one branch | AC-1 (step ④ reachable; the clock law witnessed) | `4275fdfd`, door SAFE (re-check 05:36) |
| 4 | `N12b`, the scanner cure (an instrument) | AC-8 (the local oracle measures the tracked tree) | door REFUSED, bypass door YES (weakened); cure in flight |
| 5 | item 1, F-010 (A) | AC-1 (attestation reads the routed leaf) | door SAFE on `ec9fb011`; follow-up `87488c8b` awaiting re-door |
| 6 | `U11c`: F-008 (A)'s typed close cause and the console close | AC-1 (the resolve track reaches `work_done`) | to build |
| 7 | `U11d`: protect-track movers and the real `protect_complete` | AC-1 (protect completes; the FX-1 leg red) | to build |
| 8–10 | `U2`, `U2b`, `U2c`: the landing floor (`infra/migrate*`, `api/app.py`, `api/oidc.py`; no sealed path) | nothing | preserved packets |
| 11 | `N2`, both fake wires in the worker | AC-1 (both channels in the export); AC-3 | to build |
| 12 | `N5`, the type check on the send path (after act 4) | AC-2 (the type-lock leg) | to build |
| 13 | `N3`, the ride-back ask on the seated §1 words | AC-1 (reporter verification); AC-2 | to build |
| 14 | `N1`, a local TSA signer in `main()` | AC-1 (anchors); AC-12 (cadence) | to build |
| 15 | `U11e`, the terminal organ | AC-1 | to build |
| 16 | `N4`, the one story test, GREEN from the standalone verifier | AC-1 (the walking skeleton's definition) | to build |
| 17 | `U3`, the console server composition | AC-7; AC-4/AC-16 (holds, quarantine, terminal-hold guard) | preserved packet |
| 18 | `U4`, the tenant transaction units | AC-7; AC-4/AC-16 | preserved packets |
| **→ 19** | **`U5`, the web console tip: the first landing that needs him** | AC-7 | **Q6** (row 29). The plan of record says "Q6 to him before U5" (acceptance `:153-155`); answer 35's "coupled reserved design/wording/safeguard enactment" is owed. |

**Count A, in plan order: 18 landings** before the first that needs him (the rows above; 1 through 18). Five are already built: rows 1–5. Thirteen are still to build.

**Parallel autonomous units after the NOW sitting.** These depend on neither `U5` nor any act of his, and they are listed in the map's order:

- `N6` and `N7` (AC-2, AC-3)
- `U12` and `N14a`–`N14c` (AC-10)
- `N8a`–`N8d` (AC-4, on PROVISIONAL numbers under 72)
- `N13a`–`N13c` (AC-9)
- `N16a` and `N16b` (AC-12's verifier half, an instrument landing)
- `N15a` and `N15b` (AC-11)
- `N18a`–`N18c` (AC-14, on the v0 stems, (A)1)
- `N10b` (AC-6, as a test module, row 39) and `N10a` (AC-6 authoring)
- `N12a` and `N12c` (AC-8)
- `N19a` and `N19b` (AC-15's performers)
- `N4b` (AC-1's floor, on DRAFT `{leaf phrase}` words)

That is 2 + 4 + 4 + 3 + 2 + 2 + 3 + 2 + 2 + 2 + 1 = **27**. **Count C, all autonomous landings: 18 + 27 = 45.**

**The founder-gated remainder is 21 landings:**

- behind Q6: `U5`, `N11a`, `N11b`, `N11c` (4);
- behind Q5: `U10`, `N9a` (2);
- `N9b`, which needs Gate A, the key and the two-clock reading (1);
- `N10c`, which needs the key and the paid grant (1);
- `N16c`, which needs Gate A (1);
- `U7` and `N17a`–`N17d`, behind Q-36 (5);
- `N19c` (Gate A's restore target), `N19d` (the KEK ceremony) and `N19e` (1 + 1 + 1);
- `N20a`–`N20d`, behind TCR-1 and the seat (4).

Check: 45 + 21 = 66. The map names 69 landing units; `U0` has landed, and two merge pairs cut the count (`U-D10`+`U1` under 92, `U11a`+`U11b` on one branch), leaving 66.

**Count B.** If his NOW commit also carries the two sha-bound texts (Q6's R6 as act 11 and Q5's amendment as act 12), then `U5`, `N11a`, `N11b`, `N11c`, `U10` and `N9a` become autonomous. The in-order stretch then runs to `N20a` (TCR-1 or the seat, both one-line and presumable under SR-7). That is 18 + 22 = **40 in order** (`U5`, `N11a`, `N6`, `N7`, `U12`, `N14a`–`c`, `N8a`–`d`, `N13a`–`c`, `N16a`, `N16b`, `N15a`, `N15b`, `N18a`–`c`), and **51 autonomous in all**.

**The evidence for a rate:**

1. **Today, measured.** The window runs from the first dispatch at about 04:10 (`RULINGS:1101-1102`) to my last reading at 05:48, 98 minutes.
   - Three units reached a SAFE door: records #179 at about 05:13, J2 at 04:53 (re-checked SAFE at 05:36), item 1 at 05:10. That is 3 ÷ 98 min, **one per ≈ 33 minutes**, with four to six agents in parallel.
   - Two refusals: records `1862dc93`, and the scanner cure (05:27, bypass YES at 05:31).
   - Five cure rounds: records ×2, J2 ×1, item 1 ×1, scanner (in flight).
   - One unit built and awaiting its door: G-1+D10 at 05:21.
   - **Zero merged by this hand.**
   - Maker times ran 5.2–27.0 min and door times 12.6–31.7 min. The source is the cost ledger, `scratchpad/cost-ledger-2026-09-24.md`: 15 rows, 4,111,760 sub-agent tokens, 287.4 agent-minutes. That is about **2.6 M sub-agent tokens per hour**.
2. **The serial step is landing, not making.** Each landing is re-cut from the current `main`, cherry-picked, and taken through a CI gate that the record itself calls "a ten-minute gate" (`exchange/THE_HANDOFF.md:1953`; `tools/session.py:154`), then merged. Act 10 adds `npm ci` to all six shards, and the extra minutes are unmeasured (`ACT-10-SECTION22.md:158-160`). Eighteen landings cost at least 18 × 10 = 180 minutes of serial gate time, before any red or cure.
3. **The historical sustained rate: one build hand, this machine.** Product-touching PR landings (subjects ending `(#N)` whose diffs touch `packages/`, `db/migrations/` or `web/src/`) numbered **21 in ISO week 34 and 32 in ISO week 35** (2026-08-17..30). That is **3.0 and 4.6 per day**. The command is the week loop over `git log --first-parent … origin/main` with `git diff --name-only $c^ $c`, run above. The Codex lineage landed nothing (65's question), so these were one hand's. The rate already carries reds, cures and re-cuts, which today's record shows are common: two of the five units took a refusal.

**The estimate:**

- **18 landings, about 4–6 days, assuming one seat's weekly limit is not hit (ruling 80).** 18 ÷ 4.6 = 3.9 days; 18 ÷ 3.0 = 6.0 days.
- For the whole autonomous set: 45 ÷ 4.6 = 9.8 and 45 ÷ 3.0 = 15.0, so **45 landings, about 10–15 days**, under the same assumption.
- For B: 51 ÷ 4.6 = 11.1 and 51 ÷ 3.0 = 17.0, about 11–17 days.
- A faster lower bound exists. If today's door cadence (one per 33 minutes) carried straight through CI, 18 landings would take about 10 hours, but no landing has yet passed CI today, so I do not use it.
- **The weekly limit is the unknown.** The contract's token-budget field is ⚠ OPEN and no number is recorded (80). At today's ≈ 2.6 M sub-agent tokens per hour, whether 4–6 days fit inside one seat's week cannot be computed from the record. 80's interim default applies: park with a record at the limit and resume at the reset.

**The first landing that needs him, and why:** **`U5`**. It waits on Q6: whether landing the web tip's ratified labels is answer 35's "coupled reserved design/wording/safeguard enactment" (acceptance `:153-155`, `:207`; integration-order `:854-855`). The cheapest cure is to add R6's sha-bound text to today's commit (row 29). The first landings that need an **act**, not just a word, come later:

- `N9b`, `N16c` and `N19c`, which need Gate A (row 31);
- `N10c`, which needs the key and a paid grant (rows 23 and 25);
- `N19d`, which needs the KEK ceremony (row 77);
- AC-7's 72 audited runs (row 54).

**The NOW sitting, sized.** His hands-on part is the README's "about twenty minutes at a terminal", plus reading and wording **187 changed lines**. The dry run's `git diff --stat HEAD` showed +1,454/−13 across 11 files, and the two copied record files account for 1,200 + 67 = 1,267 of the insertions, which leaves 187 inserted and 13 deleted. His merge waits at least one CI run and one door; today's doors took 12.6–31.7 min. Three sets of vault acts follow (rows 14–16).

---

## 6 · Accounting

**Could not verify:**

- That any founder act above has or has not happened outside the repository. The vault and `.env` are walled, and the rulings file itself says its record of his rulings is "NOT ESTABLISHED by anything in this repository" (`RULINGS:29-33`).
- Whether the funded key is present now (row 23).
- What `verify-pins.sh` checks. I rely on the platform's own words only: "six pins" (`CAMPAIGN_CONTRACT.md:100`), and the machinery pin (`3_Engineering.md:2174`).
- Whether TCR-1 (§7b item 16) was ruled at D-058.
- The briefs named "ready" at `GROUNDWORK.md:614-616`.
- The personas map's claim that the `/n/{token}` guidance is owed (row 51). I took it from that map without re-deriving it.
- CI duration. Nothing was run. The historical rate is drawn from commit subjects and diffs, not from CI logs.

**Counts, each with its command:**

- Rulings 63–93: 31 (`grep -c -E '^## [0-9]{2} · ' exchange/RULINGS_2026-09-24.md`).
- F-rows: 17 (`sed -n 1112,1143p evidence/maps/skeleton-critical-path-2026-09-24.md | grep -c '^| F-'`).
- Acceptance §3 rows: 17 (`sed -n 193,211p evidence/maps/acceptance-2026-09-24.md | grep -c '^| \*\*'`).
- Workstreams founder-gated rows: 20 (`sed -n 843,862p evidence/maps/workstreams-2026-09-24.md | grep -c -E '^\| [0-9]+ \|'`).
- Lexicon `null` words: 89 (`git show origin/main:web/src/console/lexicon.ts | grep -c -E ':\s*null'`).
- Fire-2 rows: 17 (`git show origin/main:evals/records/the-62-2026-08-25-fire2-airuns.csv | wc -l` gives 18, one of them the header).
- `3_Engineering.md` lines: 2,284 (`git show origin/main:3_Engineering.md | wc -l`).
- Sha-bound texts recomputed with `shasum -a 256`:
  - `AMENDMENT-CANDIDATE.md` = `9968ea75…`;
  - `design-addendum-candidate.md` = `1b6823a4…`;
  - `control-copy-candidate.md` = `be3b4529…`.
- Cost ledger: 15 rows, 4,111,760 tokens, 287.4 minutes, by a Python sum over the ledger's table.
- This report's table: 80 rows (G1 17, G2 3, G3 8, G4 18, G5 7, G6 8, G7 10, G8 9).

**Walls held throughout.** No sealed, never-open or vault path was opened. I ran no script, test, oracle, container, `land.sh`, `boot.sh` or applier. I edited nothing in any worktree. The only write is this file.
