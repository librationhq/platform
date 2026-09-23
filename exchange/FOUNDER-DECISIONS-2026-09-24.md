# What waits on the founder — 2026-09-24

*Written by the accountable hand, Claude Code (Opus 5.5), in the session of 2026-09-24. It is a routing document and decides nothing. It lists the decisions that block the most work first. The complete founder-gated list, with the record's own wording for each act (20 rows), is `evidence/maps/workstreams-2026-09-24.md` §(b); this file does not repeat it.*

## Where the platform stands, kept in four kinds

- **Platform completion: not reached.** An investigator read the 16 committed acceptance items against `main` (`187deac9`) from source; nothing was run. Result: 0 met, 8 partially met, 8 not met (`evidence/maps/journeys-2026-09-24.md`, roll-up).
- **Integrated behaviour on `main`:**
  - a report is taken, sealed and shown to an operator;
  - it is understood only with the funded model key;
  - it is routed to a duty seat, and a notice is drafted that a named human can sign.
  - **Nothing is sent. No work order is drafted. The proof chain never anchors. No card reaches `resolved`.**
- **Component evidence (fictional rehearsals, not on `main`):**
  - The inference lane's qualifications, most recently one source12 dispatch11 rehearsal (`exchange/inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v2/run01/`): 11 of 11 methods, PASS CONFIRMED by an independent outcome audit (`INDEPENDENT-OUTCOME-run01.md` beside it).
  - That PASS covers these exact bytes on one machine. It establishes no worker behaviour, AC-5 timing, integration or provider qualification.
  - Earlier component passes are listed in `exchange/checkpoint-2026-09-23/HANDOFF.md`.
- **Preserved code:** 39 workstreams under `exchange/` on work branches, none on `main`. Many are independently approved.
  - The only one integrated on a tree is the approval-integrity cure (G-1).
  - That cure lives on this work branch, not on `main`, and its last full oracle is RED.

## The decisions, most-blocking first

### 1. Q13 — may the oracle's person-data scan read the never-open files?

- **What it gates:** every landing, under the conservative reading, and every complete-oracle claim.
- **The fork:** `exchange/FORK_Q13_2026-09-24.md`, which carries the evidence, options A/B/C and the dated correction.
- **Recommendation:** A, the narrow automated exception. Your CI already does this on every pull request.
- **The judgment needed:** choose A, B or C, recorded in `exchange/RULINGS_<date>.md` so that rule 36 can cite it.

### 2. P0's migration 0124 has to reach `main`

- **Ruling 44** ("P0 keeps 0124; Codex renames to 0125"), together with `test_migrations.py`'s gapless rule, means every migration after 0123 waits on P0.
- That includes G-1's `0125_the_review_opening_stays_private.sql`, and the later packets' migrations, such as the 0128 that the retention work names.
- `main`'s migrations end at `0123` (`git ls-tree origin/main db/migrations/`).
- Restraint is landed (`187deac9`), so ruling 42's condition is met.
- P0 is parked for this hand, which neither opens nor moves it.
- **The judgment needed:** have P0's owner land it, or say when. No alternative is lawful without a new ruling.

### 3. D10 — G-1's oracle is RED on the console-wording guard

- **What is RED:** the approval-integrity cure binds a notice approval to an authenticated reviewed artifact. Its last full oracle is RED (`evidence/captures/approval-review-oracle-cure-2026-09-14.txt`) because the console sentence guard refuses `Audience evidence for this approval` (the workstream map, G-1).
- **The mechanism:** the D10 authority and guard mechanism (v3, `exchange/wording-enactment-2026-09-14/`) has two readers saying SAFE TO LAND within its bounded scope. Its initial enactment and merge are yours (answer 31), and a guard change is a checker change (answer 29).
- **Options:**
  - (a) Enact D10 v3, then G-1 goes to a fresh full oracle. This is the recommendation, because six other packets' new console copy waits on the same boundary.
  - (b) Reword the one refused sentence to text the current guard accepts. That needs a re-reviewed G-1 successor, and it leaves the other packets blocked.
- **The judgment needed:** (a) or (b).

### 4. Run records against the person-data guard

- **The conflict:**
  - Your Q-39 ruling makes `pii.py`'s `PHONE` over-refuse any bare run of ten digits that starts 2–9.
  - The docker inspect output that every rehearsal saves carries such values: the container's `NanoCpus` and `MemorySwap` limits are ten-digit numbers starting with 2. This file does not repeat them, because it would trip the same guard.
  - Such values are in 95 of the 112 run records committed on the work branches (disclosed in commit `c99b29a5`).
  - `evals/check_landing.py` (landed with restraint) applies the same guard to added lines.
- **The consequence:** any landing that adds one of these records unedited goes RED. Evidence is never edited to satisfy a guard.
- **Options:**
  - (a) Raw run records stay on pushed evidence branches. `main` receives the product change with its reviews and outcome reports, which bind the raw records by sha256. This is the recommendation: no checker change and no edited evidence.
  - (b) A digest-pinned exemption table, in the form of `_VERBATIM_RECORD`. That is a checker change, your merge, and about a hundred rows.
  - (c) A structural exemption for docker-inspect keys. That is also a checker change, and wider.
- **The judgment needed:** (a), (b) or (c). It matters as soon as item 1 is answered.

### 5. The pending ratification-recovery question (asked 2026-09-19, unanswered)

- **The question:** "whether to approve bounded current replacement or retain individual founder dispositions" for a quarantined human ratification. It is recorded in `exchange/BUILDOUT-CONTINUATION-2026-09-15.md` under "recovery question pending".
- **The proposal:** `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/worker-ratified-owner/RATIFICATION-RECOVERY-DECISION.md` (`26b290b6…`), with its advisory review beside it.
- **Recommendation:** the proposal's own first recommendation is bounded current replacement. This hand has not independently re-derived it.
- **What it gates:** recovery discharge in the ratification and retention work (M-6/M-7). Nothing on today's critical path depends on it.

### 6. Information, not yet a decision: the understanding pass is hostage to database round-trip time

- **The finding:** an independent latency analysis (`evidence/maps/worker-latency-analysis-2026-09-24.md`) recomputed the source11 worker run from its saved records.
  - One pipeline pass makes about 3,000 database round trips.
  - They are sequential, because the tenant security fence serializes the three parallel dispatchers into one first-in, first-out chain.
  - Almost half of each unit's round trips are fence and transaction protocol, not domain reads.
- **The host state:** within 100 minutes on 2026-09-23 this host's loopback round trip to the Docker database rose from 0.7 ms to 7.8 ms. Measured by the same instrument, the pass went from 4.4 s (PASS) to 21.7 s (FAIL).
- **What source12 changes:** it removes about 12 % of those round trips. At the slow state it is predicted to land at about 22 s against the test's 10 s barrier; at the fast state, at about 3.5 s.
- **The consequence:** a local speed result means nothing unless the host's latency state is recorded with it. This hand will measure and record that state before the one worker run, and will run only in a disclosed fast state.
- **The two structural cures** each touch a boundary that reviews deliberately kept:
  - folding the fence's tenant assertions into the lock statement on the server;
  - narrowing the fence's hold.
  
  Neither is proposed yet. If either becomes necessary for the committed latency floor, it comes to you as a fork with measurements.

### 7. Everything else

The workstream map's §(b) lists the rest, each with the exact act the record names:
- R1/R2 enactment;
- Q3–Q8;
- the answer-11 thresholds;
- Q9 infrastructure and accounts;
- the outside reader before Gate A;
- Q10 pilot access;
- Q11/Q12, which are deferred;
- sealed and checker changes;
- real use.

None of these blocks the work this hand is doing now.

## What this hand does meanwhile, needing nothing from you

- **Inference lane, one run at a time:**
  - the dispatch11 PASS is confirmed, which allows a reviewed enabling successor for the source12 worker adapter;
  - then one fictional worker run and its independent audit.
  - A failed run gets a diagnosis, not a retry.
- **Journey 2 ("accepting responsibility"):** an independent investigation of production work-order drafting and of accountability for a routed card nobody assigns. No preserved packet covers either gap. A maker and two non-maker doors follow, and the result stays preserved until landings open.
- **What this hand does not do:** no landing, no pull request and no scan of the full tree until item 1 is ruled. Nothing parked, sealed or walled is touched.
