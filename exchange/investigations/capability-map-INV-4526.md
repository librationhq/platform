*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

*Restored from the investigator's transcript on 2026-09-25 after the session scratchpad was lost; no section after any line N was re-emitted — the heredoc text (720 lines) was whole through the cost line, and the investigator re-applied from context the 37 in-place edits the heredocs did not carry (§1.6, the §3.1 capacity note, the citation corrections, the cost figure and the closing note), returning the body to its original 768 lines; no figure was changed or added.*

# The capability-to-acceptance map — first draft, at `origin/main` `2a52b6a9` (INV-4526)

*Investigator 4526, report-only (Claude Opus 5.5). I made nothing and changed nothing in any
repository. I read the sources the brief names. I ran one test module in my own worktree
(§0.4). This is the only file I wrote outside my scratch directory. Every state below is read
from the bytes at `2a52b6a9`, or it is marked NOT ESTABLISHED. A state is never an opinion.
Every number carries its definition and the command or line that produced it.*

## 0. The tree and the sources

### 0.1 The tree
- **Tip:** `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`. Its commit is "exchange: docket — door 4522's
  account (R-1 SAFE); U11i dispatched (4523)", 2026-09-24T22:26:07+05:30. I read it with
  `git -C "~/Work/Libration AI Platform" fetch origin` and then `git rev-parse` at 17:59 UTC on 2026-09-24.
  After the session-limit pause I fetched again at 19:16 UTC (00:46 IST on 2026-09-25). `origin/main` was
  still `2a52b6a9`: `git log 2a52b6a9..origin/main` printed nothing.
- **Worktree:** `~/Work/.libration-platform-worktrees/inv-4526`, detached at that sha. It was clean
  throughout. It is removed at the end (see the last line of this file).
- **Pins, verified against the bytes:** `shasum -a 256` of `exchange/MERGED_FLOORS_PROPOSAL.md` gives `a8212374…3024`,
  which equals `evals/check_pins.py:29` `FLOORS_SHA256`. `CAMPAIGN_CONTRACT.md` gives `58bcff0f…6e37`, equal to `:23`.
  `1_Vision.md` gives `512407f8…fd21`, equal to `:14`. So the floors quoted here are the pinned floors, and the
  contract is the enacted one.
- **What moved since the last maps:** the existing acceptance map was written at `50e5fd61`. The journeys map was
  written at `187deac9`. Since `50e5fd61`, `git log --first-parent 50e5fd61..2a52b6a9` lists **93** commits. Of those,
  **51** are neither `evidence:` nor `record(s):` nor `exchange:` commits (`git log --format=%s --first-parent 50e5fd61..HEAD | grep -v -E "^(evidence|record|records|exchange):" | wc -l`). They carry **39 product or instrument
  units**:
  - **12 planned.** P0; Journey 2 (organ 9 plus the routed-unassigned arm); item 1; the scanner cure; U2; U2b; U2c;
    U11c; U11d; N2; N1; U11e.
  - **27 unplanned follow-ups** named from doors' findings. U2e, N2b, N1b, N2c, U11f, N1c, U2f, U11g, U2g, W-1,
    U2h, T-1, U11h, U11e-b, U11e-c, U2i, U11f-b, U11j, P-1, P-2, P-2b, P-1b, P-2c, P-2d, N1d, W-1b, R-1.
  - **The method.** I sorted the unit labels in the commit subjects by hand against the acceptance map's §2 and the
    digest's "Next, in order" (`exchange/digests/2026-09-24.md:31`). The founder's enactment `bd1f50a9` is his act
    and is not counted.

### 0.2 The premise, checked against the tree (a correction to the brief)
The brief says no such map exists in the tree as one document. That holds only in part.
- **`evidence/maps/acceptance-2026-09-24.md` exists on `main`.** It landed in `c5b19cf3`, "evidence: the
  capability-to-acceptance map of 2026-09-24, the plan of record under ruling 73". It maps the sixteen ACs only.
  It was written at `50e5fd61`, and its roll-up was MET 0 · PARTIAL 8 · NOT MET 8 (`:104-105`).
- Two sibling maps carry the other classes:
  - `evidence/maps/journeys-2026-09-24.md` has the five essential journeys, at `187deac9`.
  - `evidence/maps/skeleton-critical-path-2026-09-24.md` has the eight steps and the F-items.
- No integration map exists in the sense used here. `evidence/maps/integration-gap-2026-09-24.md` is about
  landing throughput, not external systems (its headings, `grep -n "^## "`).
- **No single document covers loop steps, ACs, journeys and integrations together.** Each of these maps also
  predates the 39 units above.
- This draft re-derives every row at `2a52b6a9`. It cites the older maps only where I re-verified the claim against
  the bytes. Where they differ from the bytes, §0.6 says so.

### 0.3 The sources read
- **`CAMPAIGN_CONTRACT.md:196-228`.** This is Amendment 2. The completion claim is `:210`, and field acceptance is
  separate at `:212`. The READ WITH note on the parked packages is `:221-225`.
- **`GROUNDWORK.md`:**
  - §6 is `:200-406`. Phase 1's scope is `:206-222`. The AC index is `:232-249` and the normative ACs are `:255-350`.
  - Phase 2 is `:352-377`, Phases 3–5 are `:379-398`, and the cross-phase items are `:400-406`.
  - §7e is `:805-888`.
- **`exchange/MERGED_FLOORS_PROPOSAL.md`.** The laws are `:23-47`, the table is `:53-68`, and the law-4 amendment
  (ruling 96) is `:99-125`.
- **`ARCHITECTURE.md`.** The loop line is `:23-24`. The sections are §5.0 `:93`, §5.1 `:231`, §5.1a `:276`, §5.2
  `:280`, §5.3 `:291`, §5.4 `:348`, §5.5 `:391` and §5.6 `:515`. The three locks are `:532-575`, the dispatch
  lifecycle is `:791` and §5.6a is `:831`. §5.7 is `:884` (store physics `:886`, appeals `:1039`, corrections
  `:1105`, exports `:1191`, ceremonies `:1242`). §5.8 is `:1314` and §5.9 is `:1419`.
- **`1_Vision.md:36`.** "Report, understand, route, fix, guide, prove."
- **`fix_plan.md`.** The `## Now` GOAL blocks are G-18 `:10846`, G-22 `:11292`, G-21 `:11417`, G-20 `:11451` and
  G-19 `:12337`. I read each block's header and its status paragraphs. Their states are stale against `main` (§0.6).
- **`session/HANDOFF_LOG.md`**, today's block (`:1436-1444` and the late lines above it).
- **`exchange/DOCKET-2026-09-24.md`**, all 177 lines.
- **`exchange/RULINGS_2026-09-24.md`**, rulings 71 `:390`, 73 `:462`, 75 `:546`, 76 `:573`, 77 `:601`, 85 `:838`,
  96 `:1319`, 97 `:1352` and 99 `:1471`/`:1493`.
- **`exchange/digests/2026-09-24.md`** and **`exchange/digests/cost-ledger-2026-09-24.md`.**
- **The test inventory** `…/scratchpad/investigations/testing-inventory-INV-4507.md` §3 (E\*), §4c (the floor→witness
  map) and §5 (CI baselines). It was taken at `cc207fd5`. Since then there is a new module (`test_terminal_organ.py`)
  and one new E\* test in `test_living_loop.py` (`git diff --name-status cc207fd5..HEAD -- packages/spine/tests`
  lists 21 files).
- **The door reports under `evidence/doors/*-2026-09-24/`.** I read the could-not-verify section of every product
  unit's door: 36 reports. The extraction script and its output are at
  `scratchpad/4526/cnv.txt` (213 lines).
- **`packages/spine/walk.py:1-10` and `packages/spine/tests/test_walk_join.py:1-43`.** These are the docstrings
  START_HERE says to quote.

### 0.4 What I ran
- **One module, one process.** The command was `SPINE_TEST_WORKER=4526 python3 -m unittest
  packages.spine.tests.test_living_loop` at `2a52b6a9`, on local Python 3.14.3, not CI's 3.12.
  - Result: **"Ran 19 tests in 37.580s / OK"**, exit 0. The output is `scratchpad/4526/run-living-loop.txt`.
  - Container `spine-intake-test-pg-4526` was removed afterwards; `docker ps -a | grep -c 4526` gives 0.
  - This is the one module that carries the only E\* test in which the worker's beat drives a card to `resolved`
    and the published verifier judges the route's export.
- **I did not run** the full oracle, `scripts/land.sh`, `crucible/boot.sh`, CI, `gh`, or any other test module.
  Whether any other named test passes at `2a52b6a9` is therefore taken from the landings' CI record as the docket
  states it, not from a run of mine.

### 0.5 The vocabulary (the definitions every row uses)
- **BUILT.** A production performer exists: a route in `api/`, a worker organ in `worker.beat`, or `main()`. It is
  named `path:line`.
  - "Production caller" means a call site outside `packages/spine/tests/` and outside `def`, comment and
    backtick-docstring lines.
  - The command was `grep -rn --include='*.py' -E "(^|[^a-zA-Z_])<name>\(" packages/spine | grep -v /tests/` with
    def, comment and backtick lines removed. Every count I cite was also read line by line.
- **WITNESSED (E\*).** A test drives the capability from a public entry (the API, the worker's beat, or the
  stranger's CLI) to a verifiable, repeatable artifact. That is inventory §3's rule, from doctrine §2.
  - **WITNESSED (isolated)** means only a library-level test exists.
  - **WITNESSED ON A STAND-IN** means the E\* test substitutes a fake, a stub or a direct call for part of the path.
    The stand-in is named each time.
- **FLOOR HELD.** The ratified number was measured under laws 2–4 and met. **NOT MEASURED** means no run of that
  number exists in the tree. No AC row reaches FLOOR HELD at `2a52b6a9`.
- **MISSING.** No production performer exists, by the search named in the row.
- **The AC roll-up words** are kept from the existing maps so that the baseline is comparable
  (`evidence/maps/acceptance-2026-09-24.md:50-54`):
  - **MET** means the floor is satisfied by production code plus a named test.
  - **PARTIAL** means the mechanism is in production code with at least one witness, but the floor is not reached.
  - **NOT MET** means the core property has no production performer or no witness.
- **Integration classes** use the code's own words:
  - **SEAM ONLY:** a Protocol with no product implementation.
  - **FAKE (tests):** fake implementations exist only under `packages/spine/tests/`.
  - **SIMULATOR / TEST AUTHORITY:** a local stand-in the product can run.
  - **STUB:** a product class that refuses by design.
  - **UNQUALIFIED ADAPTER:** real code for a vendor, never driven against the vendor at this tip.
  - **QUALIFIED ADAPTER:** driven against the real vendor, with evidence that postdates the code it covers.
  - Amendment 2 bars the first five from earning a vendor-integration claim (`CAMPAIGN_CONTRACT.md:210`).

### 0.6 Where the record differs from the bytes (found while building the map; each is a fact, stated)
1. **`test_walk_join.py:18-24` is stale.** It says the assignment hop is NOT WALKED because the `assign.*` seals
   "are NOT in the ratified vocabulary — that ratification is founder-parked Q-18".
   - `db/migrations/0084_the_assignment_learns_its_words.sql:1` reads "Q-18 ratified: the assignment vocabulary
     lands", seating `assign.assigned` and `assign.acknowledged` (`:19-25`).
   - `test_living_loop.py:2573-2574` asserts both literals in a verified chain.
   - START_HERE tells readers to quote this docstring. Its assignment exclusion is true of that one test's walk and
     false of the tree.
2. **The `fix_plan.md` GOAL headers are stale against `main`.**
   - G-18 (`:10846`) still reads as open and "blocked on Q-18" (G-19's block, `:12391-12392`), but Q-18 was
     ratified by 0084.
   - G-21 (`:11417`) says "⚠ NOT STARTED", but both fake wires, the SMS and ESP webhooks and honest per-channel
     states are on `main` (§2.1 S7).
   - G-19 (`:12337`) says "NOTHING CALLS ANY OF §5.5's SIX STEPS", but `assess_and_draft` is called at
     `worker.py:638` and `:1002`.
   - No banner supersedes them for today's landings. The dated banners in `## Now` run newest-first, and the newest
     is 2026-09-24's P0 (`fix_plan.md:19`; `grep -n "^> \*\*⟢ 2026-09"`). The file's tail ends with the 2026-08-30
     guard-layer section (`:21946` onward). The live record of today's 39 units is the docket and
     `session/HANDOFF_LOG.md`, not `fix_plan.md`.
3. **`notify/dispatch.py:40-46` contradicts `:230-236` in the same file.** The header says the kill switch and the
   blast-radius caps have "no storage". The code note says 0067 stores both ("the founder ratified E9.2's cap =
   150 … `current_epoch` refuses outright on a live freeze or an over-cap signed audience").
4. **The E\* loop test hand-writes the protect axis.**
   `test_living_loop.py:2490` runs `UPDATE spine.cards SET protect = 'protect_complete' … AND protect <>
   'protect_complete'` before the terminal beat. Its own docstring (`:2405-2410`) says the write "changes nothing"
   where U11d's movers are present.
   - Consequence, by reading and not driven: a sabotage of `complete_protect` (`notify/lifecycle.py:377`,
     `protect.py:258`) would not turn this test red. The UPDATE would supply the value.
   - The protect mover's end-to-end witness is therefore `test_console_holds::Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`
     (`test_console_holds.py:892`, E\* READBACK), not the loop test.
5. **The same E\* test closes the work order by a direct library call.** It calls `record_poll(self.conn, …)` at
   `test_living_loop.py:2464`, and `record_poll` has 0 production callers. The console close route
   `POST /api/console/work-orders/{wo_id}/close` (`console_api.py:3323`) exists and is not used by the story.
6. **The existing acceptance map's AC-5 row cites a path that is not on `main`.** It cites
   `exchange/inference-whole-pass-2026-09-23/monitoring-wait-source11-v1/OUTCOME-run01.md`.
   `git ls-tree -r --name-only HEAD | grep -c source11` gives 0. The same figures (21.677 s, FAIL) are on `main`
   in `evidence/maps/worker-latency-analysis-2026-09-24.md:306`.
7. **The existing acceptance map's AC-6 row names N10b: "wire the golden set into `CASES` (or a corpus row)"**
   (`evidence/maps/acceptance-2026-09-24.md:92`). The first option edits a sealed file: `CASES` lives in
   `evals/run_evals.py:192`, which is in `tools/session.py`'s `SEALED` list, so a hand cannot edit it. The lawful
   route is a test module under `packages/spine/tests/`, which the sealed `evals/statespec_shards.py` sweeps by glob
   (§3, gap A6-a).

## 1. The scope, enumerated

### 1.1 Phase 1's loop — the steps and the mechanism ARCHITECTURE names for each
- **The two loop statements.** GROUNDWORK §6 walks "one ADA/access-outage report through all eight steps"
  (`GROUNDWORK.md:206-207`). The eight are ARCHITECTURE's loop line: "report/perceive → understand → route → work
  order → assign → assess impact → notify → prove" (`ARCHITECTURE.md:23-24`). The Vision's six verbs map onto them
  as the right-hand column shows (`1_Vision.md:36`).
- **Ruling 76 fixes the one report** (`exchange/RULINGS_2026-09-24.md:573-597`). It is the accessible-entrance opener:
  leaf `access.entrance`, verification class `reporter_ride_back`.
- **Ruling 71 fixes the two channels** (`:390-420`) as SMS and email, on the ruled fake wires. The in-app inbox is
  demand-driven.

| # | Step (ARCHITECTURE §) | Mechanism ARCHITECTURE names | Vision verb |
|---|---|---|---|
| S1 | Intake (§5.0 `:93`) | every path lands in one typed `Report`; the damper; the standing 911 line; the tripwire floor (§5.1a `:276`) | report |
| S2 | Understand (§5.1 `:231`) | the U1–U8 pipeline on pinned models; breaker; `triage_review` for "I don't know" | understand |
| S3 | Route (§5.2 `:280`) | deterministic routing from the ratified graph release; `routing_exception`; human override | route |
| S4 | Work order (§5.3 `:291`) | a CMMS projection of the card; push-to-create, poll-to-track; stub at the wire in Phase 1 | fix |
| S5 | Assign / coordinate (§5.4 `:348`) | manual assignment; ack and stale clocks; the verification floor (ride-back · sample · attestation) | fix |
| S6 | Assess impact (§5.5 `:391`) | the deterministic criteria engine, six steps; a sealed `impact_snapshot` | guide |
| S7 | Notify (§5.6 `:515`, §5.6a `:831`) | composition; the three locks (`:532-575`); dispatch and provider boundary (`:791`); per-channel honest states | guide |
| S7b | The protect track (§5.9 `:1419`) | `guiding → protect_complete` over served or discharged audiences (FX-1/D-057) | guide |
| S8 | Prove (§5.7 `:884`) | the per-tenant hash chain, the per-card Merkle, RFC-3161 anchoring, the verifier, the sealed export (`:886`, `:1191`) | prove |

S7b is the protect half of "guide". ARCHITECTURE's eight-step line does not list it. AC-1 requires it
(`GROUNDWORK.md:256`), so it gets its own row.

### 1.2 The sixteen acceptance criteria and their floors
The committed set of record is AC-1..16 (`GROUNDWORK.md:224-230`). Each floor is the MERGED FLOOR cell at
`exchange/MERGED_FLOORS_PROPOSAL.md:53-68`, line = 52 + n for AC-n. Laws 1–7 are `:25-47`, and law 4 for Phase 1
is `:108-113`.

| AC | Property (GROUNDWORK line) | The floor's number(s), from its cell |
|---|---|---|
| AC-1 | whole loop to `resolved` + `protect_complete`, shipped verifier (`:255-268`) | 8 distinct scenarios × clean-seed repetition to ≥30 runs, zero flakes, fresh tenant, verifier as a separate process + D-057 and D-059 negative legs (`:53`) |
| AC-2 | no dispatch without approval at three locks (`:269-270`) | 54 (9 mutations × 3 locks × 2 channels) + 18 (6 send classes × 3 locks) + 200 × 2 race trials on the epoch; zero provider calls (`:54`) |
| AC-3 | delivery states never coerce upward (`:271`) | the exhaustive ordered pair matrix + 1,000 sequences per channel, with 12 named conditions (`:55`) |
| AC-4 | emergency redirect, sealed deflection, hold until handoff (`:272-273`) | 32 traces + 5 sealed obligations + the FX-2 leg, ≈40 (`:56`) |
| AC-5 | model-down landing ≤ 5 s (`:274`) | 200 runs, two modes × five shapes, ≤5.0 s max, p95, zero loss, zero inversion (`:57`) — **timed** |
| AC-6 | eval harness golden set in CI (`:275`) | 824 cases + grading law (100% hard classes, ≥95% macro, no stratum <90%) (`:58`) |
| AC-7 | accessibility by task completion (`:276-287`) | 50-row matrix, scans, 24 journeys × 3 modalities = 72 runs, 4 AT pairs, 6 profiles, CDC ≥90, one-bar profile (`:59`) |
| AC-8 | full oracle incl. six GATE_CHECKS executed (`:288-294`) | 24 meta-tests + empty-list mutation + 1,440-case injection corpus (`:60`) |
| AC-9 | "what did the system know about card X at time T" (`:295-297`) | 1,000 histories, 5,024 matches vs an independent model + 24 probes + the 23P01 leg (`:61`) |
| AC-10 | mid-fan-out crash replay (`:298-300`) | 3,000 kills (12 × 250) + 100 CMMS create races + a 15-minute ambiguity window (`:62`) |
| AC-11 | property suites, routing and recipients (`:301-302`) | 20 classes × 2,000 per property in CI and 20,000 at signoff, 24 axes, ≥20 edges per property (`:63`) |
| AC-12 | sequencer throughput; verifier detects withholding and substitution (`:303-306`) | 2,000 ev/s × 60 min on the pinned small box + a contention leg + anchor freshness ≤5 min; 342 verifier fixtures (`:64`) — **load** |
| AC-13 | un-anchored appeal; departed door; post-shred honesty (`:307-314`) | 120-case matrix + throttle, proofing and response-size legs (`:65`) |
| AC-14 | emergency floor without the model (`:315-319`) | 12 lanes × 200 utterances = 2,400 + 30/30 affirmative, 30/30 refusal, ≤10% false-redirect per lane (`:66`) |
| AC-15 | worst-night composition trace (`:320-338`) | 3 deterministic runs × 48 assertions + 120 randomized replays (40/40/40); the H-5 co-gate (`:67`) — **restore leg timed** |
| AC-16 | reporter shield end to end (`:339-350`) | registry-generated matrix + 8×2×2 + 100+100 + 100/100 + backup 30 + static schema proof + log scan (`:68`) |

### 1.3 The operational journeys
- **The five roles** are in the contract: "the member, operator, recipient, maintainer and verifier can complete
  their operational journeys within the declared scope" (`CAMPAIGN_CONTRACT.md:210`).
- **The founder's five essential journeys** are the journeys map's headings (`evidence/maps/journeys-2026-09-24.md:26,
  226, 399, 597, 779`):
  - J1 reporting a problem
  - J2 accepting responsibility
  - J3 receiving protective guidance
  - J4 recovering a failed system
  - J5 establishing what happened
- **Ruling 99's completion sentence** asks that "the essential journeys [be] walked end to end with their failure
  paths" (`exchange/RULINGS_2026-09-24.md:1493`).
- **The failure paths:** distress, ambiguity, inaccessible interfaces, interrupted sessions, unavailable staff,
  stale approvals, delivery failures, privacy boundaries and appeals. These nine are the brief's list.
  `git grep -i -E "interrupted session|unavailable staff|stale approvals"` over the unwalled tree finds none of
  them, so their written source is **not established** in the repository.
- **How the roles map to the journeys:**
  - member → J1
  - operator → J2 (and J1's triage half)
  - recipient → J3
  - maintainer → J4
  - verifier → J5

### 1.4 Every integration the tree claims — and what the code calls it
| I | Integration | The code's own words (path:line) | Class |
|---|---|---|---|
| I-1 | SMS outbound (Twilio) | "The REAL Twilio adapter lands at the wire gate … Until then NOTHING in this repo can reach a phone" (`notify/sms.py:3-8`); `main()` prints "wires unconfigured — sms (no provider)" (`worker.py:2124`) | SEAM ONLY; FAKE (tests) — `wire = "fake"` is declared in 15 test files and in no product file (`git grep -l -F 'wire = "fake"' -- packages/spine`) |
| I-2 | SMS inbound webhook | "fake-Twilio shape … UNAUTHENTICATED IN THE SANDBOX, AND SAID PLAINLY: the real endpoint validates Twilio's request signature at the wire gate" (`api/app.py:263-270`); door 4455: "this JSON route refuses form bodies" (`evidence/doors/u2e-sms-webhook-2026-09-24/DOOR-4455.md:201`) | route BUILT; **not Twilio-shaped** (JSON, not form-encoded); unauthenticated (WIRE_GATE 2b) |
| I-3 | Email outbound (SES) | "The real SES adapter lands at the wire gate (founder credentials + a verified domain)" (`notify/email.py:4-6`); `wire`: `"ses"` "when it lands" (`:49-51`) | SEAM ONLY; FAKE (tests) |
| I-4 | ESP delivery-event webhook | "SES-shaped … UNAUTHENTICATED IN THE SANDBOX … the SES/SNS signature check is WIRE_GATE_CHECKLIST **2c**" (`api/app.py:305-320`, `:747-751`) | route BUILT; unauthenticated; not driven by SES |
| I-5 | Local TSA | "a LOCAL test-TSA … For tests and a local-TSA deployment; **PRODUCTION** passes a signer that POSTs the query to a trusted third-party TSA" (`store/anchor.py:135-141`); `main()` assembles it only when `SPINE_LOCAL_TSA_DIR` is set (`worker.py:2075-2077`) | SIMULATOR / TEST AUTHORITY |
| I-6 | Public TSAs (DigiCert, Sectigo) | "exactly TWO authorities … the chartered act" (`proof/tsa.py:3-12`); tokens `Time stamp: Aug 25 18:35:50/51 2026 GMT`, "Status: Granted." (`evals/records/tsa/digicert.txt:14`, `sectigo.txt:14`); door 4510: "Nothing calls `tsa.verify`/`_anchor()` in product code" (docket `:158`, quoting it; the report's own items are `DOOR-4510.md:70-74`) | UNQUALIFIED as an anchoring adapter; no production signer POSTs to either; the recorded tokens (2026-08-25) are re-verified offline in CI by `test_tsa_charter.py` |
| I-7 | Model providers | `router.PROVIDERS` = `anthropic`, `moonshot`, `fireworks` (`understand/router.py:50-69`); "The mind stays unconfigured, by name, until both rows are his" (`:24-25`); my run printed "understanding: unconfigured — missing ANTHROPIC_API_KEY" | UNQUALIFIED ADAPTER at this tip. Real calls last recorded 2026-08-26 (`evals/records/the-62-final.json`: `ran_at 2026-08-26T20:23:54Z`, `cases_run 59`, `passed 12`); the socket test runs against a local `FakeProvider` (`test_living_loop.py:2028`, `:2080`) |
| I-8 | CMMS | "The VENDOR adapter with the wire STUBBED … THE STUB CAN NEVER RETURN `Created`" (`workorder/stub.py:1-12`); "Built to the contract; the wire does not exist" (`:21`) | STUB (Phase 1 scope, `GROUNDWORK.md:210-211`); our own store `OwnStore` is the production port |
| I-9 | Operator SSO (OIDC) | "**UNCONFIGURED — which is this whole tree today** … No real IdP is reachable from any test" (`api/session.py:148-155`); `_FakeIdP` (`test_session_oidc.py:146`) | UNQUALIFIED ADAPTER; Phase 1 is "no SSO (local auth)" (`GROUNDWORK.md:222`); SSO is Phase 2 (`:352`) |
| I-10 | On-call pager | "THE CHANNEL IS THE SEAM … no provider, credential, or network call exists behind this module … A page row therefore claims only that the LAW ran" (`paging.py:34-40`) | SEAM ONLY |
| I-11 | The published verifier and its public mirror | in-tree CLI `verifier/verify_libration_export.py`; the mirror `librationhq/libration-export-verifier` "needs the CLI/README/EXPORT_FORMAT change synced" (`exchange/DOCKET-2026-09-24.md:79` item 4) | in-tree: BUILT and E\*-witnessed (§2.1 S8); the mirror's sync is **NOT ESTABLISHED** (network walled; doors 4483 `:126` and 4504 `:326` did not check it) |
| I-12 | Cloud (AWS/ECS, Gate A) | "REVIEWED TEXT, NOT AN ACT … STRUCTURALLY UN-APPLIABLE" (`infra/README.md:1-6`); `deploy-gate-a.yml:14-22` "MANUAL DISPATCH ONLY" | NOT AN INTEGRATION in Phase 1 (ruling 85: Phase 2) |
| I-13 | SIS, push | Phase 2, demand-pulled (`GROUNDWORK.md:354-358`) | ABSENT (not Phase 1) |

### 1.5 Phase-1 scope items outside the four classes (listed so the map is finite)
- **Tenant-scoped schema + FORCE RLS from the first migration** (`GROUNDWORK.md:219-221`).
- **The eval harness in CI.** This is AC-6's mechanism.
- **The dependency register "live from Phase 1 (E5.7)"** (`GROUNDWORK.md:400`). `git ls-files | grep -i -E
  "depend|register"` finds no such file. Only the two founder-dependency sweeps under `evidence/maps/` and the
  person-data register test match. Whether the register lives under another name is **not established**.
- **The Judge-Agent charter** before any judging feature (`:402-404`). Its absence is a named waiver
  (`evals/run_evals.py:158`).

### 1.6 The committed scope is wider than Phase 1 — the rows this draft does not map
Amendment 2's software sequence covers "The functional software capabilities committed in GROUNDWORK §6, Phases 1–5"
(`CAMPAIGN_CONTRACT.md:208`). The completion claim is measured against "the committed scope" (`:210`). The question put
for ruling 81 states that "Answer 1 chose the full functional build before the adversarial pass" (`exchange/RULINGS_2026-09-24.md:728`).
His selection orders the skeleton first (`:733-735`).

The brief scoped this draft to Phase 1 plus every integration the tree claims. So the following §6 software
capabilities are **UNMAPPED** rows of the committed scope. They are named here so the map stays finite, and they are
not assessed.
- **Phase 2** (`GROUNDWORK.md:352-377`):
  - SSO (SAML2 + MDQ + bilateral Entra)
  - the first CMMS adapter live against a vendor sandbox
  - SIS membership adapters (demand-pulled)
  - SMS + push reach (CSP selection, 10DLC, the Capacitor member app)
  - the D-015 pre-model-redaction fidelity eval
  - criteria engine v2 (freshness stamps, ratified doubt-expansion rules)
  - the graph-compilation pipeline v1 (its real-document runs are T2, not fictional)
  - HECVAT 4 + VPAT ACR
  - threat-model tests and drills
- **Phase 4's software legs** (`:386-392`): the kill switch and serious-event transition drilled; live
  delivery-state measurement (field).
- **Phase 5** (`:394-398`): the adjacent wedges and Perception (on his judgment).
- **Field acceptance is separate and not in scope** (`CAMPAIGN_CONTRACT.md:212`): shadow, limited live and expansion.

Whether the completion claim is to be made for Phase 1 alone or for all of this software is §5 item 26.

## 2. The map

Columns: **row · built · witnessed · floor · state · evidence.**
- "E\*" names a test that meets inventory §3's rule. Tests written after `cc207fd5` are classified by me, by reading,
  under the same rule.
- "cnv" cites a door's could-not-verify item that covers the row (the path is under `evidence/doors/`).
- A caller count is always the production-caller count of §0.5.

### 2.1 Loop steps

| row | built | witnessed | floor | state | evidence |
|---|---|---|---|---|---|
| **S1 Intake** | `POST /api/reports` `api/app.py:537` → `submit_report` (`:545`) → `intake/damper.py` `intake_report` (`:858`, `:943`). SMS: `POST /webhooks/sms/inbound` `app.py:619` → `submit_report` `:695`. Deflection seal: `POST /api/reports/{id}/deflection-rendered` `app.py:378`. Tripwire: English + Spanish seed (`intake/tripwire.py:37`) | **E\*:** `test_living_loop::LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (`test_living_loop.py:2390`). The report enters by the route (`:2441`), and `report.received` is in the verified chain (`:2570`). Also `test_api` (10 E\* refusals, inventory §3b). `test_sms_inbound` has 11 driven tests with no §2 artifact | AC-4 and AC-14 legs (§2.2) | **WITNESSED (E\*)** | My run: 19 OK. SEC-5 "REMAINS OPEN" (`damper.py:34`) |
| **S2 Understand** | organ `understanding` `worker.py:1449` → `_understand` `:554` → `understand_and_route` `walk.py:19` → `run_pipeline`. Durable breaker. Human lane: `POST /cards/{id}/ratify` `console_api.py:1052` → `ratify` `:1131`; organ `ratified` `worker.py:1490` | **E\* on a stand-in.** The mind is STUBBED: "② rides a STUBBED model — the eight `ai_run` rows this story seals are honest seals OF A STUB" (`test_living_loop.py:58-59`). `understand.pipeline_completed` is in the verified chain (`:2570`) | AC-5 NOT MEASURED; AC-6 179 of 824 | **WITNESSED ON A STAND-IN.** No real U-pass at this tip | My run printed "understanding: unconfigured — missing ANTHROPIC_API_KEY". Last real-provider record: `evals/records/the-62-final.json` `ran_at 2026-08-26` |
| **S3 Route** | `route_card` (`route/apply.py`) via `walk.py`. Human override: `POST /cards/{id}/route` `console_api.py:1142` → `override` `:1179`; `not-campus` `:1189` | **E\*:** the loop-ends test (`route.resolved` in the verified chain, `:2571`). `test_triage_exits` has 8 E\* refusals | AC-11: 24 examples/property vs 2,000 (`test_route_properties.py:47`, `:50`) | **WITNESSED (E\*).** The human lane is API-only | 0 web references to `/ratify`, `/route`, `/not-campus` (grep over `web/src` non-test files, §2.3 J2) |
| **S4 Work order** | organ `workorder` `worker.py:1500` → `_draft_work_orders` `:1018` → `draft_work_order` `:1105` (`OwnStore`). CMMS: `StubbedVendor` refuses (`workorder/stub.py:1-12`). Close: `POST /work-orders/{wo_id}/close` `console_api.py:3323` → `close_work_order` `:3367`. `record_poll`: **0** production callers | **Drafting: E\*** (`workorder.linked` in the verified chain, `:2571`). **Closing: E\* on a stand-in.** `workorder.closed` is in the chain, but the story closes by a direct `record_poll` call (`:2464`). The close route has E\* refusals only (`test_console_dispatch::Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings`) | AC-10 race leg: 100 concurrent creates → 1 row, **held in isolation** (`test_workorder.py:214`, "AC-10, founder lane, verbatim floor") | **WITNESSED** (draft) · **ON A STAND-IN** (close) | cnv: 4482 `:262` and 4495 `:312` — "the resolve road to `work_done` … written, not walked" |
| **S5 Assign · verify** | assign `console_api.py:2859`, acknowledge `:2921`, reassign `:3040`, on-behalf `:3133`, page-ack `:2775`, stale-resolve `:1270`. Organs: `stale` `worker.py:1511`, `page` `:1520`. Verification: `POST /cards/{id}/attest-verification` `:3232` → `attest_verification`, `FLOOR_CLASS = "operator_attestation"` (`verification.py:170`). **Ride-back and sample sends: MISSING.** `verification.ride_back_sent` has 0 producers outside statespec; the module names what attestation cannot yet read: "the ride-back and sample SENDS (arcs 4b/4c …)" (`verification.py:36-38`) | **E\*:** the loop-ends test drives assign, ack, stale-resolve and attest through the routes. `assign.assigned`, `assign.acknowledged`, `verification.class_selected` and `verification.confirmed` are in the verified chain (`:2573-2576`). `test_console_dispatch` has 18 E\* | AC-1's "reporter-ride-back verification (not operator attestation)" (`GROUNDWORK.md:261-262`): **not met.** The story attests with `override_reason: "no sample send exists yet"` (`test_living_loop.py:2478`) | **WITNESSED (E\*)** for assignment; **MISSING** for ride-back | Ruling 76: the skeleton's report is class `reporter_ride_back` (`exchange/RULINGS_2026-09-24.md:592-597`) |
| **S6 Assess impact** | `assess_and_draft` at `worker.py:638` (after understand) and `:1002` (ratified lane). "It runs FIVE of the six: step 2 (doubt-margin expansion) is not invoked" (`notify/draft.py:6-10`). Freshness threshold "SUPPLIED VISIBLY — see Q-23" (`draft.py:50`) | **E\*:** the loop-ends test (a notice is drafted for the card; `notice.approved` is in the chain, `:2572`). `test_criteria_*` are isolated | AC-11: no recipient-resolution property suite | **PARTIAL** (5 of 6 steps). Whether step 2 is Phase-1 scope: §5 | — |
| **S7 Notify** | approve `POST /notices/{id}/approve` `console_api.py:1691` → `record_approval` `:1759`. Arm: `_arm_approved` `worker.py:818`. Organ `dispatch` `:1462` → `run_send` `:822` → `claim_for_send`/`proceed_to_wire` (`notify/send.py:540-542`). Moves under `spine.delivery_moves_are_lawful()` (0089). `/n/{token}` `app.py:887`. ESP webhook `app.py:733` → `record_dlr` `:792`. Organs `last_inch` `:1466` and `lifecycle` `:1457`. Freeze `:2326` / lift `:2383`. **`main()` passes no wire:** "wires unconfigured — sms (no provider), email (no provider)" (`worker.py:2124`); the organ is `unconfigured` without the SMS seam (`:1462-1465`) | **E\* on a stand-in: fake wires** (lawful for Phase-1 demonstration, ruling 71). Every move out of `sending` seals `wire = "fake"` (`test_living_loop.py:1133-1137`); `notice.dispatched` is in the verified chain (`:2572`). `test_notice_page` has 15 E\* | AC-2 and AC-3 (§2.2) | **WITNESSED ON A STAND-IN.** No real wire exists | cnv: 4448 `:193` "Any real provider's behaviour. None exists."; 4471 `:414`, 4482 `:264`, 4495 `:314` (no real wire) |
| **S7b Protect track** | `complete_protect` is called at `notify/lifecycle.py:377`, `protect.py:258` and `notify/reassess.py:216`. Discharge: `console_api.py:1350` → `discharge_audience` `:1407`. Reopen: `:2683` → `commit_action(… "reopen_for_correction")` (`notify/correction.py:147`). R-1: the engine reads the real axes (`1ff71846`) | **E\*:** `test_console_holds::Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete` (`test_console_holds.py:892`). The loop-ends test does **not** witness it: its `UPDATE … protect_complete` stand-in (`test_living_loop.py:2490`; §0.6 item 4) | D-057 leg at the store: `test_lifecycle.py:629` (isolated). D-059 leg: no performer for `late_not_campus` (§2.2 AC-1) | **WITNESSED (E\*)**, with the loop test's stand-in noted | The store enforces neither I1 nor I5 by constraint (`test_console_holds.py:800-819`, pinned) |
| **S8 Prove** | organ `chain` `worker.py:1468` → `_seal` `:1157` (fold + `checkpoint_card` `:1182`). Organ `terminal` `:1474` → `_terminal` `:1245` (`export_card` `:1326` → `verify_export` `:1330` → `seal_proof` `:1346` → `resolved`). `main()` anchors only when `SPINE_LOCAL_TSA_DIR` is set and pins `SPINE_TSA_CA` (`:2075-2097`). Route `GET /cards/{id}/export` `console_api.py:1422` (operator-gated). CLI `verifier/verify_libration_export.py` | **E\*:** the loop-ends test (beat → `resolved`; route export → file → the published CLI as a subprocess with `--ca` and `--head` → `GREEN:` and "head pinned and reached", `:2546-2563`). Tamper tests: `test_third_party_verifier.py` 21 methods, `test_proof_verify.py` 14, `test_terminal_organ.py` 10 (`grep -c "    def test_"`) | AC-12 (§2.2) | **WITNESSED (E\*)** under the local test authority (I-5). The production authority is **MISSING** (founder, F-7) | My run: OK. cnv: "any real, non-local TSA" (4454 `:120`, 4460 `:281`, 4465 `:183`, 4470 `:247`, 4481 `:348`, 4493 `:309`); CI's OpenSSL 3.0.x / Python 3.12 not driven (4501 `:418`, 4506 `:456`, 4504 `:323`) |

**The loop at this tip, in one sentence the bytes support:**
- A report entered by the member's route is carried by the worker's own beats and by named humans' routes to
  `resolved`, over an export the published verifier judges GREEN in its own process (the loop-ends test, run
  green by me).
- It gets there on four stand-ins:
  - a stubbed mind
  - two fake wires
  - operator attestation in place of the ride-back
  - a local test authority
- Three steps inside the test are also hand-performed:
  - the CMMS close (`record_poll`)
  - the protect write (`UPDATE`)
  - a campus re-anchor (`checkpoint_card` per card, `:2520`, needed because this class's earlier legs anchored with
    a fake signer)
- The report is not ruling 76's accessible-entrance opener. The story is "The east corridor of Loop Hall lost
  power and the exit signs are dark." (`:2441-2442`).

### 2.2 The sixteen acceptance criteria

| row | built | witnessed | floor (measured vs ratified) | state | evidence |
|---|---|---|---|---|---|
| **AC-1** | S1–S8 above. The loop reaches `resolved` in a running beat (new since `50e5fd61`: U11a, U11c–U11j, N1–N1d, N2–N2c, R-1). `late_not_campus`: no product-code string names this model action (a python scan of non-test, non-statespec `.py` files for each of the 45 action names in quotes) | **E\*:** the loop-ends test (one scenario; separate-process verifier). D-057 at the store: `test_lifecycle.py:629` (isolated); model level: `test_statespec.py:108`. D-059: model level only (`test_statespec.py:193`) | 1 scenario × 1 run, in a test and not a law-2 record, **vs 8 × ≥30 runs, zero flakes, fresh tenant.** β (entrance opener, ride-back) not walked. Real U-pass and real wires absent | **PARTIAL** (was NOT MET at `50e5fd61`, acceptance map `:87`) | §2.1. The store lets a card past I1/I5 (`test_console_holds.py:800`) |
| **AC-2** | Epoch fence on the send path (`send.py:540-542`). Schema lock (0006). Freeze and cap in the epoch (`dispatch.py:230-236`; cap 150). Lock 1 is now worded as the epoch fence + `load_token` (`ARCHITECTURE.md:535-542`, `bd1f50a9`). `load_token` and `issue_token` have **0** production callers. **G-1** (approval bound to an authenticated reviewed artifact) is **not on `main`**: no G-1/D10 commit in `git log 50e5fd61..HEAD`; "lands after your act 10" (`exchange/digests/2026-09-24.md:14`). Policy floors "NEITHER BUILT" (`dispatch.py:36-39`) | Isolated: `test_notify_dispatch`, `test_epoch_hold`, `test_revoked_during_hold`, `test_stop_during_hold`, `test_q34_q35`, `test_send_policy`. E\*: 3 refusals in `test_console_approve` | 54 + 18 matrices: **NOT MEASURED** (no harness). 200 × 2 race: **NOT MEASURED** — "the 200×2 worker-race leg has no witness" (inventory §4c) | **PARTIAL** | cnv: no door drove a real wire (S7) |
| **AC-3** | 0089 trigger + the honesty-ceiling CHECK. `_move`, `record_dlr`. Wire sealed on every move (N2b/N2c) | `test_send_worker`, `test_cascade_wire`, `test_cascade_cancel` (3 E\* refusals), `test_notice_page` (15 E\*) | Pair matrix + 1,000 sequences/channel: **NOT MEASURED**. `grep -rlE "itertools.product\|product\(" packages/spine/tests` finds nothing | **PARTIAL** | cnv: 4448 `:192` (the per-channel conditions not opened). Docket `:27` A3: the schema admits an email row at `gateway_accepted` |
| **AC-4** | Web deflection seal (`app.py:378`; `redirect.deflection_sealed` `:426`; `redirect.contact_attempted` `:469`). Handoff: `console_api.py:1021` → `confirm_handoff` (`triage/release.py:71`). Retry ladder "OWED" (`app.py:446-453`). SEC-5 open (`damper.py:34`). `emergency_handoff` artifact: 0 mentions in `packages/` non-test or `db/migrations` | `test_overlay_release` (8), `test_api` deflection tests (driven), `test_statespec` overlay classes, `test_console_holds::Holds.test_THE_LOOP_CLOSES` (E\*) | ≈40 traces: **NOT MEASURED** | **PARTIAL** | — |
| **AC-5** | `card_landing_seconds = 4.5` (`understand/pipeline.py:107`); `first_progress_seconds = 6.0` (`:96`); durable breaker | Isolated: `test_pipeline.py:2585` (the only test that times 5.0 s; stub call), `:452` | 200 runs on the pinned box: **NOT MEASURED** (§4) | **PARTIAL** | Component evidence only: `evidence/maps/worker-latency-analysis-2026-09-24.md:304-306` (a different harness; not the AC-5 protocol) |
| **AC-6** | 13 corpus files, **179** cases (sum of `len(cases)` per file; python over `packages/spine/tests/corpus/*.json`) + 1 golden. `CASES = []` (`evals/run_evals.py:192-194`, a SEALED file) | `test_corpus` (shape), `test_replay` (n = 1) | 179 / 824 authored; grading law **NOT BUILT**; no graded run since 2026-08-26 | **NOT MET** | §0.6 item 7 |
| **AC-7** | Automated layer: `web/src/a11y.test.tsx` (14 `it(`/`test(`) + per-surface axe. Readability: `test_readability_floor`. **10 console acts have an API route and no web reference:** ratify, route, not-campus, attest-verification, corrections, confessions, reopen, work-order close, withdraw, instruction (`grep -rn -F "<path>" web/src` over non-test `.ts`/`.tsx`: 0 each) | vitest 281 (door 4480, docket `:81`; W-1b hand-back, `:160`). No task script | 72 manual runs, 4 AT pairs, 6 profiles: **NOT MEASURED**. CDC ≥90 on templates: measured in isolation (`test_readability_floor`) | **NOT MET** | cnv: no browser run (4480 `:326`, 4472 `:388`, 4514 `:457`) |
| **AC-8** | Six GATE_CHECKS: 4 wired, 2 "WAIVED (founder, 2026-08-19 …) — NOT REMOVED" (`run_evals.py:155`, `:176`). Meta: `test_section22_seal` T7/T8/T8b, `test_gate_shards` | — | 24 meta-tests + 1,440 injection cases: **NOT MEASURED** | **PARTIAL** | Whether the full oracle is green at `2a52b6a9`: **NOT ESTABLISHED** by me (not run) |
| **AC-9** | **MISSING.** `grep -rniE "as_of_query\|as-of\|bitemporal\|known_at"` over non-test `packages/spine` finds two prose lines (`notify/token.py:390`, `criteria/people.py:954`) | none. `23P01` appears in no test (`grep -rl 23P01 packages/spine/tests`) | 5,024 matches: **NOT MEASURED** | **NOT MET** | inventory §4c: "no witness found" |
| **AC-10** | Create lease (race leg). `resume_send` and `mark_ambiguous`: **0** production callers. "NO REAPER … NO DEAD-LETTER" (`dispatch.py:52-65`). `delivery.resent_on_ambiguity`: 0 producers | `test_workorder.py:214` (isolated, 100/100) | 3,000 kills + 15-minute window: **NOT MEASURED**; race leg **HELD** (isolated) | **NOT MET** | cnv: deadlock freedom "rests on reading" (4450 `:354`, 4463 `:401`, 4471 `:415`) |
| **AC-11** | Routing property suite | `test_route_properties` (a tripwire pins the shortfall, `:1115`) | 24 vs 2,000 per property (`:47`, `:50`); recipient-resolution suite: **MISSING** | **PARTIAL** | — |
| **AC-12** | Verifier hardened today: P-1, P-1b, P-2, P-2b, P-2c, P-2d (§0.1). Salted-commitment check: `grep -rniE "salt\|commitment" packages/spine/proof verifier` finds nothing. `tsa2_ref` / `institution_push_ref`: 0 writers | 45 tamper/verify test methods (21 + 14 + 10) | 342 fixtures: **NOT MEASURED**. 2,000 ev/s × 60 min and freshness ≤5 min: **NOT MEASURED** — no load harness in the tree (`git grep -i "load generator\|throughput"` over code finds one unrelated comment, `evals/statespec_shards.py:14`) | **PARTIAL** | cnv: real TSA (S8) |
| **AC-13** | **MISSING.** `appeal.*` appears only in `statespec/model.py:733`. No member own-record route (the 9 `app.py` routes, §2.3 J1). No `record-expired` | `test_appeal_permanence` (schema only) | 120 cases: **NOT MEASURED** | **NOT MET** | inventory §4c: "no witness found" |
| **AC-14** | Tripwire without the model (English + Spanish). 28 lane cases (18 + 10). `reassess_notice`: **0** production callers (the magnitude-guard leg) | `test_intake` tripwire tests, `test_sms_inbound` tripwire reply, `test_corpus` lanes | 2 of 12 lanes; 28 of 2,400 utterances: **NOT MEASURED** at floor | **PARTIAL** | — |
| **AC-15** | Reopen performer (U11g, `notify/correction.py:147`). `reterminalize`: 0 (unit U11i with maker 4523, docket `:176`). `card.merged`, `retention.*`, `anchor.superseded`: 0 producers (grep of the literals outside statespec and the fold registry). No restore; no exit ceremony | H-5 co-gate: `test_statespec::TestExhaustiveModelCheck` (`:48`; the explorer gives "7144 · 29492 · 45 (0 never fired)" per door 4522, docket `:176`) | 48 + 120 replays: **NOT MEASURED** | **NOT MET** | — |
| **AC-16** | Read half: `route/apply.py:434`, `console/queue.py:147`, `console/quarantine_read.py:40`, organ 9's withholding `worker.py:1068-1071`. **Nothing sets `shield_level = 'elevated'`**: grep of non-test `packages/spine` and `db/migrations` finds reads only. The export is the whole chain from seq 1 (`proof/export.py:13`), carrying "`member_ref` and the harmed roster" (`api/session.py:37`, `:70`) | `test_access_matrix` (6), `test_console` shield tests, `test_api` evidence shield | 100 + 100 + 100/100 + backup 30: **NOT MEASURED** | **NOT MET** | — |

**Roll-up, same definitions as the existing map:** MET **0** · PARTIAL **9** (AC-1, 2, 3, 4, 5, 8, 11, 12, 14) · NOT
MET **7** (AC-6, 7, 9, 10, 13, 15, 16) — 16 in all.
- The one change from `50e5fd61`'s 0 · 8 · 8 is AC-1, NOT MET → PARTIAL. The terminal organ and the published
  verifier's GREEN over a beat-carried card made the core property performed and E\*-witnessed.
- **No row is FLOOR HELD.** The only floor numbers held anywhere are two single legs in isolation:
  - AC-10's 100-race leg
  - AC-7's CDC readability leg

### 2.3 The operational journeys

| row | built (the path a person takes) | witnessed | state | evidence and failure paths |
|---|---|---|---|---|
| **J1 · member — reporting a problem** | `web/src/ReportPage.tsx:36` → `POST /api/reports`. SMS inbound. The standing 911 line (`SafetyLine.tsx`, `EmergencyHelp.tsx`). The receipt returns `card_id` and `report_id` (`app.py:350-362`). **No member route reads a report back**: the 9 `app.py` routes are the deflection seal, queue, evidence, reports, SMS inbound, email events, `/n/{token}`, safety-posture and healthz (`grep -n "@app\." api/app.py`). STOP/START by SMS. **No email opt-out door** (docket `:20`, `:27` A2) | E\*: the loop-ends test's entry. `test_api` refusals. `test_member_surface_floor` (isolated) | **PARTIAL** — can report, cannot follow up | *Distress:* tripwire + redirect + hold (AC-4, AC-14; PARTIAL). *Ambiguity:* `triage_review` (walk.py). *Inaccessible interfaces:* AC-7 (NOT MET). *Interrupted session:* the member has no session and no status door, so an interrupted member cannot resume except by reporting again — **MISSING**. *Appeals:* **MISSING** (AC-13) |
| **J2 · operator — accepting responsibility** | Sign-in: `ConsoleShell.tsx:140` → `POST /api/console/session/login` (`session.py:620`), sandbox password; OIDC unconfigured (`session.py:148`). Queue and evidence (open reads). Organ 9 drafts the work order. Web lanes: Dispatch (assign/ack, 7 + 6 references), Escalations, Holds, Quarantine, Ledger, Storm, freeze. **API-only:** ratify, route, not-campus, attest, close, corrections, confessions, reopen, withdraw, instruction (§2.2 AC-7) | E\*: the loop-ends test drives assign, ack, stale-resolve and attest through the routes. `test_console_dispatch` 18 E\*. `test_triage_exits` 8 E\* | **PARTIAL** — walkable by API; 10 acts have no screen | *Unavailable staff:* the stale organ + page lane (a seam, I-10; no pager wire); the shield officer's backup seat is **MISSING** (AC-16; ruling 75). *Stale approvals:* the approval clock `notice.stale_escalated` (`escalation.py:188`); epoch fence. *Interrupted session:* a 12 h stateless cookie (`SESSION_TTL_SECONDS = 12 * 3600`, `api/session.py:199`); "Server-side revocation … is the T1 seam" (`:857-858`) |
| **J3 · recipient — receiving protective guidance** | assess → draft → approve (web `CaseRoom` `/approve`) → arm → dispatch **over fake wires only in tests; in a running process `main()` wires nothing** (`worker.py:2124`) → the notice page `/n/{token}` (`app.py:887`) seals a fetch, never a read (`test_notice_page`). No reply path; no ride-back | E\*: 15 in `test_notice_page`. The loop-ends test's `notice.dispatched` (fake) | **PARTIAL on a stand-in** — no recipient can receive anything from a running process | *Delivery failures:* refused → `failed` → a last-inch task (living loop WREN leg); ambiguous → `outcome_ambiguous`, terminal, no reconcile (AC-10). *Stale approvals:* the epoch refuses a revoked or frozen approval at the wire (`test_revoked_during_hold`, `test_stop_during_hold`). *Privacy:* `NoticePage.test_the_page_carries_NO_OTHER_PERSONS_ANYTHING` (E\*). *Language:* tripwire English + Spanish only (AC-14) |
| **J4 · maintainer — recovering a failed system** | `python3 -m packages.spine.worker` (`main` `worker.py:2034`) names every unconfigured seam at boot. The migration release runner is `infra/migrate.py` (U2), but the image copies `packages/` only (`Dockerfile:89`); door 4447 A2 → unit U2d is not on `main` (no U2d commit). `/healthz`; `GET /api/console/health` (`console_api.py:512`). `last_beat_at` — "nothing anywhere WATCHES this column" (`worker.py:220`). Send-crash recovery unwired (AC-10). Restore drill waived (`run_evals.py:176`) | Driven, no §2 artifact: `test_living_loop::LivingLoop.test_the_PROCESS_ENTRY_runs_a_beat_and_says_what_is_UNCONFIGURED` (`:1650`). Read-only: `test_health_seam` (inventory §3b) | **PARTIAL** — model outage and restarts handled; a send crash and a restore are not | cnv: no door ran a uvicorn process (4466 `:203`, 4472 `:389`, 4479 `:363`, 4489 `:267`). The migration runner was never run under the production posture (4447 `:212`). Two workers on one tenant not established (4522 `:382`, 4481 `:349`, 4493 `:310`) |
| **J5 · verifier — establishing what happened** | An operator fetches `GET /cards/{id}/export` (gated). The stranger runs `verifier/verify_libration_export.py --ca … --head …` (OpenSSL 3.x only, P-2d: `520c95e4`). The ledger read is `GET /cards/{id}/ledger` (`console_api.py:864`). **"What did the system know at time T": MISSING** (AC-9) | E\*: the loop-ends test (CLI over the route's bytes, GREEN). `test_third_party_verifier` 9+ CLI E\* (inventory §3b, at `cc207fd5`) | **PARTIAL** — can verify integrity, cannot ask the as-of question | *Privacy boundaries:* the export is the whole tenant chain with `member_ref` and the harmed roster (`session.py:37`); a shielded export view is **MISSING** (AC-16). The public mirror's sync is NOT ESTABLISHED (I-11) |

**The nine failure paths, each to its mechanism.** The state word is the one used above.

| failure path | journeys | mechanism at `2a52b6a9` | witnessed | state |
|---|---|---|---|---|
| distress | J1 | tripwire (EN + ES), standing 911 line, deflection seal, handoff hold | `test_intake`, `test_sms_inbound` tripwire reply, `test_overlay_release`, `Holds.test_THE_LOOP_CLOSES` (E\*) | **PARTIAL** (retry ladder, SMS deflection seal, 10 lanes, SEC-5 missing) |
| ambiguity | J1 · J2 | U3 ambiguity or abstention → `triage_review`; human ratify/route (API only) | `test_walk_front`, `test_triage_exits` (8 E\* refusals) | **PARTIAL** (no screen for ratify/route) |
| inaccessible interfaces | all | automated axe + readability; 10 acts without a screen; no AT run | `a11y.test.tsx`, `test_readability_floor` | **NOT MET** (AC-7) |
| interrupted sessions | J1 · J2 | operator: 12 h cookie, re-sign-in; member: no session, no status door | `test_session` E\* | **PARTIAL** (operator) · **MISSING** (member) |
| unavailable staff | J2 · J3 | stale clocks → escalation tasks; after-hours page (seam); backup owner in the stale seal | `test_stale_clock`, `test_paging`, `test_console_escalations` (3 E\*) | **PARTIAL** (no pager wire; no shield-officer backup) |
| stale approvals | J3 | the epoch fence re-derives at the wire; notice expiry organ; approval clock | `test_epoch_hold`, `test_revoked_during_hold`, `LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES…` (E\*) | **WITNESSED (E\*)** for expiry; the fence is isolated; G-1 not landed |
| delivery failures | J3 · J4 | refused → `failed` → last-inch task; ambiguous → terminal; no reaper, no dead-letter, no reconcile | the living loop's WREN leg (E\*), `test_send_worker` | **PARTIAL** (crash recovery MISSING, AC-10) |
| privacy boundaries | all | RLS + tenancy guard; reporter shield read half; no-echo refusals (U2e–U2i); shred home (0124) | `test_access_matrix`, `test_tenancy_guard`, `test_console_text_boundary` E\*, `test_notice_page` E\* | **PARTIAL** (no elevation producer; whole-tenant export) |
| appeals | J1 · J5 | a table that cannot be removed (0004, 0112); no producer | `test_appeal_permanence` (schema) | **MISSING** (AC-13) |

### 2.4 Integrations
The rows are §1.4's I-1 … I-13.
- **Amendment 2 rule.** No row earns a vendor-integration claim at this tip. None is a QUALIFIED ADAPTER by §0.5's
  definition.

| row | built | witnessed | current evidence | state (class) | evidence / cnv |
|---|---|---|---|---|---|
| I-1 SMS out | Protocol `notify/sms.py:36` | E\* over `FakeWire` (15 test files declare `wire = "fake"`) | none against Twilio | **SEAM ONLY / FAKE** | cnv 4448 `:193` |
| I-2 SMS in | `app.py:619`, JSON body | `test_sms_inbound` (driven) | none; "a real Twilio webhook: form-encoded `From`/`Body` … this JSON route refuses form bodies" (DOOR-4455 `:201`) | **BUILT, NOT VENDOR-SHAPED, UNAUTHENTICATED** | WIRE_GATE 2b (`WIRE_GATE_CHECKLIST.md:119-126`) |
| I-3 Email out | Protocol `notify/email.py:48` | E\* over the fake email seam | none; ruling 97's grant waits on his domain (ruling 85) | **SEAM ONLY / FAKE** | — |
| I-4 ESP webhook | `app.py:733` | `test_cascade_cancel` (3 E\* refusals, 5 driven) | none from SES | **BUILT, UNAUTHENTICATED** | WIRE_GATE 2c (`:128-133`) |
| I-5 Local TSA | `store/anchor.py:135`, assembled by `main()` from env | E\* (loop-ends test) | the tip's own run (mine) | **SIMULATOR / TEST AUTHORITY** | — |
| I-6 Public TSAs | `proof/tsa.py` (the chartered act, by hand) | `test_tsa_charter` (9; offline re-verification of two recorded tokens) | tokens of 2026-08-25 (`digicert.txt:14`, `sectigo.txt:14`) | **UNQUALIFIED as a production signer** — none exists (`anchor.py:16-20`); nothing in product calls `tsa` (DOOR-4510 `:70-74`) | cnv: every P-door, no network |
| I-7 Model providers | `understand/router.py:50-69`, `client.py` | a real socket to a local `FakeProvider` (`test_living_loop.py:2080`); "NO WITNESS CAN EVER REACH THE REAL PROVIDER" (`:2028`) | `the-62-final.json` (2026-08-26, 59 run, 12 passed); `dag-probe-2026-08-26…json` | **UNQUALIFIED ADAPTER** at this tip (not current; unconfigured) | F-5, the funded key |
| I-8 CMMS | `workorder/stub.py`; `OwnStore` | the loop's drafted order; `test_workorder` | n/a — stub by scope | **STUB (Phase-1 scope)** | live vendor is Phase 2 (`GROUNDWORK.md:352-353`) |
| I-9 OIDC | `api/session.py` OIDC crossing | 29 E\* against `_FakeIdP` (inventory §3b) | none | **UNQUALIFIED ADAPTER**; Phase 1 is local auth | — |
| I-10 Pager | `paging.py` (seam, 0120 CHECK `channel = 'seam'`) | `test_paging` | none | **SEAM ONLY** | — |
| I-11 Verifier mirror | in-tree CLI | E\* | mirror sync **NOT ESTABLISHED** | in-tree **WITNESSED**; mirror unknown | cnv 4483 `:126`, 4504 `:326` |
| I-12 Cloud | `infra/*.tf` (inert) | `test_migration_release` (runner only) | none | **NOT PHASE 1** | ruling 85 |
| I-13 SIS / push | — | — | — | **ABSENT, NOT PHASE 1** | `GROUNDWORK.md:354-358` |

## 3. The gaps, sized

### 3.1 The units of size (definitions, and where each number comes from)
- **Tokens per agent, measured today.** Source: `exchange/digests/cost-ledger-2026-09-24.md`. I took the rows whose
  model is "Opus 5.5 xhigh" and dropped the rows marked cumulative. The parse is a python split of the ledger's
  table rows.
  - **Makers:** 33 rows. Minimum 148,834 · median 284,781 · maximum 456,925 tokens.
  - **Ordinary doors** (records doors and bypass doors excluded): 47 rows. Minimum 121,821 · median 289,569 ·
    maximum 487,494.
  - **Bypass doors:** 246,188 – 512,183 (rows 4431, 4431b, 4431c, 4437, 4502).
  - The brief's calibration, "U11e ≈ one maker at 0.5 M + one door at 0.25 M", reads on the ledger as maker 4467
    at 456,925 and door 4470 at 361,544.
- **CI per landing.** Six shards run in parallel, so a green landing's CI wall is its slowest shard. Over the ten
  runs INV-4507 measured, the job means are 538.5–678.3 s and the maximum is 758 s (inventory §5a, `:746-753`). That
  is about 11–13 min, against the brief's ≈15 min.
  - In the same window 4 of 10 runs had a red shard (inventory §5b). Three carried the session-template-race
    signature that T-1 (`0433c112`) addressed; the fourth was a database "not yet accepting connections" on
    shard 2. Whether any was a flake is not established there.
- **The follow-up tail, observed today.** The 12 planned units that landed brought 27 unplanned follow-up units
  (§0.1). That is 27 / 12 = 2.25 follow-ups per planned unit. Two examples:
  - The terminal organ landed as four units together (#211): U11h, U11e, U11e-b, U11e-c.
  - The proof chain grew from door 4470's §7/A2 finding into six units: P-1, P-2, P-2b, P-1b, P-2c, P-2d.
  - This is an observation about today. I do not apply it to the figures below.
- **Why landings and tokens, not weeks.** §7e's capacity model planned Phase 1 as "a 16-WEEK PLAN with THE GATES
  SOVEREIGN … and an honest re-forecast checkpoint at week 8" (`GROUNDWORK.md:835-844`). Ruling 73 exercised that
  checkpoint: "the 16-week shape's dates (D-061) are superseded by a plan sized in landings along the critical path;
  … the capability-to-acceptance map, once published by the hand, is the plan of record"
  (`exchange/RULINGS_2026-09-24.md:485-491`).
- **§7e's human-hands items are the F-sized gaps below.** It names:
  - "ONE hired professional accessibility auditor [who] certifies the 72 journey runs across the four AT pairs"
    (A7-d)
  - "hired native speakers [who] review the 12 corpus lanes" (A14-b)
  - a one-time "≈$5–12k" envelope (`GROUNDWORK.md:845-855`)
  - "the 824 golden cases · the 2,400 tripwire utterances · every template" as "everything authorable", which is the
    hand's (A6-b, A14-b)
- **The size classes.** They are my reading by analogy with today's measured units. They are not a measurement of
  the gap.

| class | definition | analogue measured today (maker + door tokens) |
|---|---|---|
| **S** | one maker near the median + one door near the median + 1 landing | N1 175,426 + 169,978; N1d 183,895 + 158,709 |
| **M** | one maker near the maximum + one door ≈0.35–0.45 M + 1 landing | U11e 456,925 + 361,544; U11f 451,309 + 417,936; U11g 451,597 + 471,441 |
| **L** | 2–4 units in sequence, each with its own door; 1–2 landings | the terminal chain U11h + U11e + U11e-b + U11e-c (4 makers, 4 doors, landed together as #211) |
| **XL** | ≥5 units, or an authoring program counted in cases or utterances | the proof chain P-1 … P-2d (6 units, 7 door reports, 2 landings) |
| **+B** | the unit is an instrument (checker) change: add one bypass door and a `exchange/CHECKER_CHANGES.md` entry (rulings 64/89) | bypass doors 246,188 – 512,183 |
| **F** | the gap waits on an act of the founder's or of an outside body. Not sized; listed in §5 | — |

### 3.2 The gaps
- Each gap has one primary class and names every row it closes. Sizes are per gap. They are deliberately not summed.
- "After" names a prerequisite gap or act.
- A gap already in flight at `2a52b6a9` is marked **in flight**. Its maker and door are already spent or dispatched.

**Loop-step gaps (LS)**

| gap | what a unit would build (one line) | closes rows | size | after |
|---|---|---|---|---|
| LS-1 | The ride-back ask: a governed send class on `/n/{token}` with the seated sentences (ruling 90); attestation refused where the reporter can be asked (F-009 A) | S5 ride-back · AC-1 ride-back leg · AC-2 (one more send class) · J3 reply | M (0–1 migration) | — |
| LS-2 | Ruling 76's story as one E\* test: the accessible-entrance opener (`access.entrance`) from `POST /api/reports` to `resolved` by beats and routes only — close through the console route, no protect `UPDATE`, fresh tenant so no re-anchor — judged GREEN by the published CLI | S4 close stand-in · S7b stand-in · AC-1's β · the walking skeleton's own definition | S | LS-1 |
| LS-3 | §5.5 step 2, the doubt-margin expansion, if it is Phase-1 scope (§5 item 14) | S6 | M (+F if the doubt rules need ratified values) | §5 |

**AC gaps (A)**

| gap | what a unit would build (one line) | closes rows | size | after |
|---|---|---|---|---|
| A1-a | Scenario generator over 8 fictional scenarios + a fresh-tenant runner + a law-2 run record; ≥30 clean runs, zero flakes, CLI verifier | AC-1 floor | L | LS-2 |
| A1-b | A performer for `late_not_campus`, and the D-059 leg driven at the store | AC-1 D-059 leg | S–M | (the I1/I5 CHECK is §5 item 7) |
| A2-a | Land G-1 + D10 jointly (door 4436 SAFE, bypass door 4437 NO: cost ledger rows `:19-20`; "lands after your act 10", digest `:14`) | AC-2 approval integrity · AC-7 copy | landing only (+B already doored) | — |
| A2-b | The type check on the send path: `load_token` on the wire path (ruling 77, now on `main` since `bd1f50a9`) | AC-2 lock 1 | S | A2-a |
| A2-c | The 54 + 18 lock matrices and a two-thread race harness at `claim_for_send`/`proceed_to_wire`, 200 × 2 channels, asserting zero adapter calls | AC-2 floor | L | A2-b |
| A2-d | Policy floors in the epoch ("NEITHER BUILT", `dispatch.py:36-39`) | AC-2 lock 3 | M | — |
| A3 | Per channel, a generator over the 0089 edge list: every ordered pair + 1,000 seeded sequences, with the 12 named conditions as members | AC-3 floor | M | — |
| A4-a | The SMS deflection seal and the queued-web `contact_attempted` writer | AC-4 · J1 distress | S–M | — |
| A4-b | The retry ladder on a provisional cadence (ruling 72) + SEC-5's handoff-issuance limit | AC-4 · J1 distress | M | A4-a |
| A4-c | The `emergency_handoff` standing-artifact class (a migration) | AC-4 FX-2 leg | M | — |
| A4-d | The ≈40-trace matrix | AC-4 floor | M | A4-b, A4-c |
| A6-a | The grading law as a test module under `packages/spine/tests/` (not the sealed `CASES`): Wilson intervals, confusion matrices, per-stratum floors | AC-6 mechanism | M (+B if read as an instrument change) | — |
| A6-b | Author the remaining 645 cases (824 − 179) under the sealed allocation, fictional register | AC-6 corpus | XL | — |
| A6-c | The graded runs on the real provider | AC-6 floor | S | F (key + ceiling) |
| A7-a | Screens for the 10 API-only acts, with focus-to-result and async announcements, copy under D10 | AC-7 · J2 | L | A2-a; Q6 (§5) |
| A7-b | The 24 task scripts, the one-bar network profile and the 6 degraded profiles, as browser-driven runs | AC-7 | L | A7-a |
| A7-c | The 50-row WCAG matrix document | AC-7 | S | — |
| A7-d | The 72 manual runs by the professional auditor, 4 AT pairs | AC-7 floor | F (hire; §7e D-061) | A7-b |
| A8-a | The oracle meta-suite: 24 = 6 × {passes · absent · nonzero · falsely-reported} + the empty-list mutation, as a test module | AC-8 | M +B | — |
| A8-b | The 1,440-case injection corpus (9 surfaces × 8 families × 16 + 288 controls) | AC-8 floor | XL | — |
| A9-a | An as-of query layer over `spine.events` (system time) and the graph/memberships (valid time) | AC-9 · J5 | M | — |
| A9-b | The generative harness: 1,000 histories, 5 queries each, an independent reference model, 8 × 4 strata, 24 fixed probes | AC-9 floor | L | A9-a |
| A9-c | The 23P01 exclusion-constraint leg | AC-9 | S | — |
| A10-a | `resume_send` and `mark_ambiguous` wired into the beat, a claim reaper and a visible dead-letter, provisional thresholds | AC-10 · J4 · delivery failures | M | — |
| A10-b | Reopen `outcome_ambiguous` for `delivery.resent_on_ambiguity` (a migration) + the 15-minute reconcile-or-escalate window | AC-10 | M | A10-a |
| A10-c | The coordinated wire/event candidate (U12; a different lineage's maker, per the plan) | AC-10 · AC-2 strict race | L | A10-a |
| A10-d | The kill harness: 12 durable boundaries × 250, ≥1,000 per channel, seeds kept | AC-10 floor | L | A10-c |
| A11-a | Depth 24 → 2,000 per property in CI and 20,000 at signoff; ≥20 edges per property; 24 axes; covering arrays | AC-11 | M | — |
| A11-b | A recipient-resolution property suite over `criteria/*` | AC-11 · S6 | M–L | — |
| A12-a | The salted-commitment (blob-substitution) check in both verifiers + the `tsa2_ref` second-signer writer | AC-12 verifier | M (+B: verifier) | — |
| A12-b | The 342-fixture tamper corpus (30 families × 5; families 11 and 17 at 100) | AC-12 floor | L | A12-a |
| A13-a | Member session + own record/status door (U7) | AC-13 · J1 interrupted session | L | F (member auth beyond `unverified`, Q-36) |
| A13-b | The appeal producer and route: `appeal.opened` → the named human → `appeal.answered` sealed | AC-13 · J1/J5 appeals | M | A13-a |
| A13-c | The departed-member door with proofing (a recycled handle alone fails) | AC-13 | M | A13-a |
| A13-d | The post-shred `record-expired` answer (a first `shred_envelope` caller) | AC-13 | S–M | A13-a |
| A13-e | The 120-case identity × record × coverage matrix, with a uniform failure shape | AC-13 floor | M | A13-b..d |
| A14-a | A caller for `reassess_notice`, so the magnitude guard parks for ratification | AC-14 | S | — |
| A14-b | The ten missing script lanes (2,372 utterances) + the affirmative-control and forced-refusal legs as a lane runner | AC-14 floor | XL (+F native review) | — |
| A14-c | The ≤10 % benign false-redirect ceiling, measured per lane | AC-14 | S | A14-b |
| A15-a | A merge performer (`card.merged`) with hold transfer | AC-15 | M | — |
| A15-b | The reterminalize performer (U11i) | AC-15 · S7b | S–M — **in flight** (maker 4523, docket `:176`) | — |
| A15-c | Retention performers: in-gap shred and hold (`retention.*`) | AC-15 | L | — |
| A15-d | A restore inside the anchor cadence (a restore target and the re-execution legs) | AC-15 · J4 restore | L | §5 item 9 |
| A15-e | The tenant-exit ceremony with the held/discovery carve-out (W8-1) | AC-15 | L (+F: the KEK act) | A15-c |
| A15-f | The worst-night harness: 3 boundary runs × 11 perturbations × 16 assertions + 120 randomized replays (40/40/40) | AC-15 floor | XL | A15-a..e |
| A16-a | The elevation producer at route time (own-chain AND person-implicating) + retro-elevation + TCR-1's negative direction | AC-16 | M | — |
| A16-b | Shield-officer and named-backup seats | AC-16 · J2 unavailable staff | S | F (his migration, ruling 75) |
| A16-c | A shielded export view + the static schema proof (no reporter field in any foreign projection) | AC-16 · J5 privacy | M | A16-a |
| A16-d | The 100 + 100, 100/100 and backup-30 legs over the registry matrix + the zero-leak log scan | AC-16 floor | M | A16-a..c |

**Journey gaps (J)** — only gaps not already listed above; the journeys table in §2.3 names the others.

| gap | what a unit would build (one line) | closes rows | size | after |
|---|---|---|---|---|
| J1-b | An email opt-out door for a member before any first email (docket `:20`, `:27` A2) | J1 · J3 privacy | S (+F: whether STOP withholds email, §5 item 4) | — |
| J4-a | U2d: ship `infra/migrate.py` in the image, or state the host prerequisite (door 4447 A2, docket `:28`) | J4 | S | — |
| J4-b | A process-level E\*: uvicorn and the worker as real processes (not `TestClient`), ending in the CLI verdict | J4 · J5 · every "no uvicorn run" cnv | M | — |
| J4-c | A watcher on `last_beat_at` that pages on a stopped beat | J4 | S | — |
| J5-c | Sync the public verifier mirror with P-1 … P-2d (docket `:79` item 4) | J5 · I-11 | S (a network act; the orchestrator's) | — |

**Integration gaps (I)**

| gap | what a unit would build (one line) | closes rows | size | after |
|---|---|---|---|---|
| I-1g | The Twilio adapter behind `SmsAdapter`, witnessed against a local fake that stalls, refuses and dies | I-1 · S7 · AC-1 real reach | M | F (Twilio account + toll-free verification; ruling 85: "when the pilot shape needs it") |
| I-2g | The inbound webhook accepts Twilio's form-encoded body and validates the signature (WIRE_GATE 2b) | I-2 · J1 | S | I-1g |
| I-3g | The SES adapter, fictional mail to his verified recipient only (ruling 97) | I-3 · S7 · AC-1 email on a real wire | S–M | F (his domain verified, ruling 85) |
| I-4g | SNS signature validation on `/webhooks/email/events` (WIRE_GATE 2c) | I-4 | S | I-3g |
| I-6g | A production signer: RFC-3161 over HTTP to the authority he names, with the CA pin | I-6 · S8 · AC-12 two-TSA leg | M | F (the TSA pair; Monday's batch, digest `:20`) |
| I-7g | The real mind in a running process: one rehearsal recorded under law 2 | I-7 · S2 · AC-1 real U-pass | S | F (funded key + monthly ceiling) |

**Floor-measurement gaps (FM)** — runs whose number must be recorded under laws 2 and 4 on the pinned box (§4).

| gap | what a unit would build (one line) | closes rows | size | after |
|---|---|---|---|---|
| FM-1 | The AC-5 campaign: a separate load generator, a fault-injecting provider (five shapes, two modes), 200 timed reports × 3 runs, worst graded | AC-5 floor | M–L | F (the box's pins); §5 items 10–11 |
| FM-2 | The AC-12 throughput and contention run: 2,000 ev/s × 60 min on a hot tenant while 3 others hold their rate, preload, 3 runs | AC-12 throughput | L | F (pins); §5 item 12 |
| FM-3 | AC-12's anchor freshness ≤5 min, measured throughout FM-2 | AC-12 freshness | S (rides FM-2) | FM-2, I-6g or the local authority (§5 item 13) |
| FM-4 | AC-15's restore leg, timed on the pinned box | AC-15 restore | S (rides A15-d) | A15-d |

### 3.3 The count of gaps, by class
The counts are of the rows in §3.2's tables, counted by hand from the tables above.
- **Loop step:** 3 (LS-1 … LS-3; LS-3 conditional on §5 item 14).
- **AC:** 49. By criterion:
  - AC-1: 2 · AC-2: 4 · AC-3: 1 · AC-4: 4 · AC-5: 0 (its gap is FM-1)
  - AC-6: 3 · AC-7: 4 · AC-8: 2 · AC-9: 3 · AC-10: 4 · AC-11: 2 · AC-12: 2
  - AC-13: 5 · AC-14: 3 · AC-15: 6 · AC-16: 4
- **Journey:** 5 (J1-b, J4-a, J4-b, J4-c, J5-c).
- **Integration:** 6 (I-1g, I-2g, I-3g, I-4g, I-6g, I-7g).
- **Floor measurement:** 4 (FM-1 … FM-4).
- **Of these, waiting on an F act:**
  - LS: 0, or 1 if LS-3 needs his values
  - AC: 6 (A6-c, A7-d, A13-a, A14-b's review, A15-e's KEK act, A16-b)
  - J: 1, conditionally (J1-b)
  - I: 4 (I-1g, I-3g, I-6g, I-7g)
  - FM: 2 (FM-1, FM-2)
- **In flight:** 1 (A15-b).
- **Landing only:** 1 (A2-a).
- **Not sized, and not a gap in Phase-1 scope:** I-9 SSO, I-12 cloud, I-13 SIS/push (§5).

## 4. The floors that need Phase 1's pinned box (law 4 for Phase 1, ruling 96)

**The law, as enacted.**
- "For Phase 1, the timed and load floors — AC-5, AC-12's throughput and freshness legs, and AC-15's restore leg —
  run on the pinned small box: one container on the build machine with pinned CPU and memory, the pins recorded in
  every run's record. The separate load generator, warm-up, preloaded data at scale and three runs with the worst
  complete run graded are kept as law 4 says." (`exchange/MERGED_FLOORS_PROPOSAL.md:108-113`)
- "The same floors are run again on production-shaped staging at Phase 2's exit" (`:115-116`).
- "No floor number changes" (`:118-120`).

| floor leg | the number | measured on any box? | what exists in the tree | what blocks the first run |
|---|---|---|---|---|
| AC-5 | 200 reports, onset-from-breaker-CLOSED and open-breaker modes × five failure shapes; ≤5.0 s maximum per report; p95 reported; zero silent loss; zero tripwire/LEP ordering inversion (`:57`) | **No.** No law-4-shaped run exists | One in-test timing on a stubbed call: `test_pipeline::DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (`test_pipeline.py:2585`). The code budgets `card_landing_seconds = 4.5` (`pipeline.py:107`). A different harness's pipeline walls on this machine (2026-09-23): 4.406 s PASS and 21.677 s FAIL within 100 minutes, with per-round-trip measures rising 9–15× (`evidence/maps/worker-latency-analysis-2026-09-24.md:304-310`). That is component evidence and not AC-5 | No load generator or fault-injecting provider harness in the tree (FM-1). The box's pins are unnamed (§5 item 9). The clock is unsettled (§5 item 10) |
| AC-12 throughput + contention | 2,000 ev/s × 60 min on a hot tenant; the burst while 3 other tenants hold their target rate (`:64`) | **No** | No load harness: `git grep -i -e "load generator" -e "throughput"` over code finds one unrelated comment (`evals/statespec_shards.py:14`). No pinned-container flags: `git grep -E -e "--cpus\|--cpuset\|--memory"` over `scripts infra db_util.py Dockerfile` finds none | FM-2. Which sub-numbers the merged "bar" carries (§5 item 12). Pins (§5 item 9) |
| AC-12 freshness | anchor freshness ≤5 min throughout (`:64`) | **No** | The chain organ anchors unanchored cards on every beat; `BEAT_SECONDS = 30` (`worker.py:331`) is the cadence, under the local test authority only | FM-3. Whether the local authority counts (§5 item 13) |
| AC-15 restore | the restore inside the anchor cadence re-executes the in-gap shred and re-performs the hold before any clock resumes (`GROUNDWORK.md:329-331`), timed on the box | **No** — no restore performer exists (§2.2 AC-15) | nothing | A15-d, then FM-4 |

**Clock-bearing legs that ruling 96 does not name.** The record does not say whether law 4 governs these:
- AC-4's "fires within seed clock" (`:56`)
- AC-10's 15-minute `outcome_ambiguous` window (`:62`)
- AC-1's "zero flakes" across ≥30 runs (`:53`)

Listed at §5 item 29.

**What the first run's record must carry.** Each item is from the laws' own words:
1. **Law 2** (`:29-33`): the code SHA, schema and release IDs, model and serving metadata, dependency versions,
   seeds, UTC bounds, environment, raw counts, failures, retries, the latency histogram and artifact hashes. "A
   summary without raw denominators is not evidence."
2. **Law 4 as amended** (`:38-40`, `:108-113`):
   - the box's pinned CPU and memory values, recorded in that run's record
   - the separate load generator's own identity and placement
   - the warm-up
   - the preloaded data and its size
   - all three runs, with the worst complete run named as the graded one
3. **Law 1** (`:25-28`): each structural-harm count as an integer that must be zero. For AC-5 that is silent loss and
   ordering inversion.
4. **Law 3** (`:34-37`): the case definitions, where each case is a semantically independent fixture.
5. **Law 5** (`:41-43`): if a sample size is derived with `3/n`, the derivation, and no safety-guarantee wording.
6. **Law 6** (`:44`): fictional institutions and people only.
7. **Per floor.**
   - AC-5: each report's latency (maximum ≤5.0 s), p95, its mode and its failure shape, and which clock was timed.
   - AC-12: events/s per interval over 60 minutes, the burst, the three contention tenants' rates, the anchor-age
     series (maximum ≤5 min) and the preload count.
8. **Not required by any law, but my recommendation, labelled as mine.** Record the host's concurrent load at run
   time. The one recorded pair of runs on this machine moved 9–15× within 100 minutes (row AC-5 above). Other agents
   share the machine (the brief).

## 5. What the map cannot settle from the record — listed, never estimated

Monday's batch (09-28), as the digest names it (`exchange/digests/2026-09-24.md:20`), holds:
- provisional numbers
- presumed rulings
- drafts to seat
- "the four unasked one-liners"
- the paid-run ceiling with measured arithmetic
- the TSA pair

The items the docket routes there, and the other reservations, follow. Each one bears on a row above.

1. **The provisional numbers** (ruling 72). These are the retry cadence (A4-b) and the send-recovery thresholds
   (A10-a).
2. **PR-10's word.** Does the reopen edge carry `impact.expanded` or `impact.assessed`? The conservative reading
   landed as U11f-b (docket `:83`, `:90`). Bears on AC-15 and S7b.
3. **Machine `done`.** Must `work_done` only ever be asserted by a named human? (Docket `:22`; door 4449 A7, docket
   `:29`.) Bears on S4 and S5.
4. **Whether an SMS STOP also withholds email** (per-channel consent, Q-37/Q-38; docket `:27` A2). Bears on J1-b.
5. **G-4's outsiders in the reopened state** (docket `:62`). Bears on AC-15 and S7b.
6. **Which ref the authorizing seat may learn in a confession refusal** (docket `:82`).
7. **Store constraints.**
   - The `stale_blocks_terminals` CHECK extended to `resolved_pending_proof` (docket `:68`, door 4470 A7).
   - The I1/I5 terminal CHECKs, "a migration with a ruling attached" (`test_console_holds.py:821-826`).
   - These bear on AC-1 and S7b.
8. **The seating batch.** `impact.expanded`, `workorder.closed` and `card.reopened` in the lexicon; W-1 A1's two
   sentences (docket `:70`, `:75`, `:81`). Bears on AC-7.
9. **The pinned box's pins.**
   - "The pinned box's size is not named … Naming the pins is his" (`exchange/enacting-2026-09-24/PREPARER-REPORT-4441.md:32`).
   - Door 4492 A8, "name the pinned box" (`evidence/doors/founder-enactment-2026-09-24/DOOR-4492.md:449`).
   - "the pinned box is his Monday decision" (docket `:110`).
   - Also open: whether a restore target on the build machine serves AC-15's restore leg.
10. **AC-5's two clocks.** Intake landing versus pipeline-pass landing. This was not put to him (acceptance map
    `:233-234`), and my search found no later ruling.
11. **Whether a fault-injecting fake provider satisfies AC-5's onset leg** on the pinned box. Law 4 as amended names
    the box and not the model's reality.
12. **Whether AC-12's merged "sealed's hot-tenant bar" includes the sealed lane's sub-numbers.** These are p99
    append ≤250 ms, visibility ≤2 s, backlog-zero ≤10 min, a 10 M-event preload and 7 background tenants. They appear
    in the sealed column (`:64`); the merged column names only the rate, duration, contention and freshness.
13. **Whether AC-12's freshness and AC-1's anchoring may use the local test authority** (I-5), or need the TSA pair
    (F-7).
14. **Whether §5.5 step 2 (the doubt-margin) is Phase-1 scope.**
    - Phase 1 names "criteria engine v1 (deterministic, synthetic memberships incl. declared dependencies)"
      (`GROUNDWORK.md:212-213`).
    - Phase 2 names "criteria engine v2 (freshness stamps, ratified doubt-expansion rules)" (`:371-372`).
    - `draft.py` calls step 2's absence "a disclosed narrowing" (`notify/draft.py:8-10`).
15. **Whether Phase 1 ever runs two worker processes on one campus** (door 4522 A1, docket `:176`: "the hand's reading of the plan: one container, one worker … for him to confirm"). Door 4522
    "did not establish" it (`DOOR-4522.md:382`).
16. **The parked packages.** The ceremony amendment, the stamp, the evidence landing, the thirteen-file cure and the
    handoff note: "their status is his" (`CAMPAIGN_CONTRACT.md:221-225`).
17. **The SES test-mail domain.** His act "this week" (ruling 85, `:838-866`), and ruling 97's bounded grant after it
    (`:1352-1375`). Gates I-3g.
18. **Twilio.** "when the pilot shape needs it" (ruling 85). Gates I-1g.
19. **The funded provider key and monthly ceiling** (F-5). Gates I-7g and A6-c.
20. **The production TSA authority and the CA pin** (F-7, "the TSA pair"). Gates I-6g.
21. **Member authentication beyond `unverified`** (Q-36). Gates A13-a.
22. **The shield-officer and backup seats** ("both his to create", ruling 75, `:546-571`). Gates A16-b.
23. **The hired checks.** The professional accessibility auditor, native speakers for the twelve lanes (Q12 deferred,
    ruling 84) and Q11 hidden-evaluation custody (84). Gates A7-d and A14-b.
24. **Q6** (whether landing U5's labels is the reserved enactment) and **Q5** (the inference lane's authority)
    (acceptance map `:207`).
25. **Phase 2's SSO, the live CMMS, SIS and push.** They are not Phase 1 (`GROUNDWORK.md:352-358`). Ruling 78's title
    moves "Phase-2 items … up behind the skeleton" (`:648`). Whether any enters the "declared scope" of Amendment 2's
    journeys is his.
26. **The scope of the completion claim.** Is it Phase 1 alone, or all of §6's functional software (Phases 1–5,
    `CAMPAIGN_CONTRACT.md:208`)? See §1.6.
27. **The written source of the nine failure paths** (§1.3). They are not found in the tree.
28. **Which verifier "our published verifier" names.** It is either the in-tree CLI or the public mirror (I-11).
29. **Whether law 4 governs the clock-bearing legs ruling 96 does not name** (§4).

## 6. The living form — a proposal (one page)

**The instrument.** A capability ledger, `evidence/capability-ledger.json` or an equivalent tracked data file with
one row per capability. Every row of §2 and every unmapped row of §1.6 is a capability. Each row carries:
- `id`, `class` (loop step · AC · journey · integration · floor measurement) and `journeys`.
- `floor` — the floors file line and the number.
- `performer` — `module::function` and its production call site.
- `witness` — a test id, and whether it is E\*.
- `failure_paths[]` — each with its own witness id or `MISSING`.
- `measurement` — the run-record path, or `NOT MEASURED`.
- `integration_class` — the six words of §0.5, plus an anchor: `path` and an exact quote that must still be present.
- `gate` — the ruling or F-item, if any.
- `claimed_state`.

**The check.** `packages/spine/tests/test_capability_ledger.py` reads the ledger and goes red when any of these holds:
1. A row claims a witness whose test id does not resolve by AST.
2. A row claims a performer that has 0 production callers (§0.5's search, as AST).
3. A row claims FLOOR HELD with no run record at the named path. The record must carry law 2's fields and the pins,
   and its commit must be an ancestor of HEAD.
4. A row claims a qualified adapter while its anchor quote says seam, fake, stub or test authority. Amendment 2's bar
   becomes mechanical here.
5. A vendor-integration claim sits on a row whose export evidence seals `wire = "fake"`.
6. An AC-1 … AC-16 row is missing, counted from the floors file's own `| **AC-n` rows, so the scope cannot silently
   shrink.

It never goes red because a row is honestly MISSING. The oracle must stay green through the buildout. It prints the
roll-up, and a `--require-complete` mode (the phase gate's) exits non-zero until every in-scope row is FLOOR HELD or
WITNESSED at its floor. **"Complete" is then a state the tree demonstrates:** the gate mode goes green, and no hand
writes the word.

**What it cannot do, said plainly.**
- It checks the mechanical half of each claim: existence, callers, a record present, a quote present.
- Whether a named test actually witnesses the floor's property stays a door's judgment. The ledger links each row to
  the door report that judged it, and to that report's could-not-verify items.

**The laws it keeps.**
- **The sealed set.** It touches no sealed file. The test module is swept automatically by the sealed
  `evals/statespec_shards.py` glob `test*.py` (CLAUDE.md, the mirror-check precedent), and `evals/run_evals.py`'s
  `GATE_CHECKS` are not edited.
- **The never-line.** It runs no wire, freeze, stamp or oracle-from-a-hand. It reads files and the AST only.
- **Fictional data only.** The ledger holds paths, ids and numbers, never person data. The tracked-tree person-data
  register (ruling 88) scans it like any file.
- **The testing doctrine.** It is a guard, one of the §5 carve-outs, and it lands red-first: a planted row with a
  missing test id, and another with a fake-anchored "qualified" claim.
- **Maker ≠ checker.** One hand builds it; a different door judges it.

**What it would cost**, in §3.1's units:
- **Build:** one M maker (the AST resolver, the record schema, six red conditions and their sabotage witnesses), one
  ordinary door and one bypass door, because it is a checker (+B, rulings 64/89), plus one landing. That is M +B.
- **Seed:** one S unit to transcribe this draft's rows into the ledger. A door checks the transcription against the
  bytes, not against this file.
- **Upkeep:** each landing that moves a row edits its ledger line in the same commit. The acceptance map's weekly
  regeneration (`evidence/maps/acceptance-2026-09-24.md:7-8`) becomes a diff of the ledger.

## Could not measure
1. **Whether any test other than `test_living_loop`'s 19 passes at `2a52b6a9`,** and whether the full oracle is green
   there. I ran one module. I did not run the oracle, CI or `gh`: `gh` is network, which the brief walls. Every other
   "witnessed" is existence plus the landings' CI as the docket reports it.
2. **That a sabotage of `complete_protect` leaves the loop-ends test green** (§0.6 item 4). This is by reading only.
   Driving it needs an edit, and I edit nothing.
3. **The E\* classification of tests added after `cc207fd5`,** other than the loop-ends test. `test_terminal_organ.py`
   (10 methods) is not classified.
4. **The G-18 … G-22 blocks, whole.** I read their headers, status paragraphs and checkbox lines, the dated head
   banners' titles, and the last 40 lines of the file. I did not read every line of G-20's ~890-line block or
   G-19's. The blocks predate today's landings (§0.6 item 2).
5. **Whether the E5.7 dependency register exists under another name** (§1.5).
6. **The source of the nine failure paths and of the five roles' journey definitions** beyond `CAMPAIGN_CONTRACT.md:210`.
   No in-tree text defines the "maintainer" journey. J4's content is my reading of §8 (`ARCHITECTURE.md:1929`) and of
   the journeys map's Journey 4.
7. **Every integration's real-vendor behaviour** (none exists), and the public verifier mirror's state (network).
8. **CI's Python 3.12 and OpenSSL 3.0.x behaviour for the verifier.** Neither was run by me, and the P-doors did not
   run them either (their could-not-verify items).
9. **Whether the founder gave rulings 63–99.** `exchange/RULINGS_2026-09-24.md:31-33` says so of itself: "That he gave
   these rulings is NOT ESTABLISHED by anything in this repository". This map cites them as the record.
10. **The sizes.** They are analogies to today's measured units (§3.1), not measurements of the gaps.
11. **The production-caller counts see no dynamic dispatch.** A function reached through `getattr`, a registry or a
    string would read as 0. Where a count is load-bearing, I read the lines as well.

Cost: this worker only, about 0.5 M tokens. The harness's remaining-token counter read 14,986,018 at my first tool
result and 14,488,786 when this line was written: a difference of 497,232. No agents were spawned. One test module was run in one process,
taking 38 s (`/usr/bin/time -p`: real 38.15).

*Worktree removed at 01:15 IST on 2026-09-25 with `git worktree remove …/inv-4526`. After that,
`git worktree list | grep -c inv-4526` gives 0 and `docker ps -a | grep -c 4526` gives 0. The scratch files are
under `…/scratchpad/4526/`: `cnv.txt` and `run-living-loop.txt`.*

*Note, 2026-09-25 (restoration): the two scratch files named above and in §0.3–§0.4 (`cnv.txt`, `run-living-loop.txt`) were lost when the machine rebooted at about 07:30 IST and are NOT restored. The run's result is quoted in §0.4; every could-not-verify item is cited by its door report's path and line, which the tree still carries.*
