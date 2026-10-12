*Saved verbatim by the orchestrating hand from worker 4963's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# AC-9 to AC-12 against ruling 242: measurement report, INVESTIGATOR 4963

**What I measured on.** main `a2eed0dfb`, checked with `git rev-parse main`. I worked in a scratch `git archive` copy with the walled paths excluded when it was extracted, and checked afterwards that they were absent. Clock read from `date`: 14:54 IST. I ran 4 test modules, one per call. Worker 4963 now has 0 containers (`docker ps -a | grep -c 4963` → 0). The scratch copy is deleted, and both checkouts show the same status as at the start.

**Where the ratified text is.** It is the MERGED FLOOR column in `exchange/MERGED_FLOORS_PROPOSAL.md`, lines 61–64. Ruling 96's amendment (:99–125) adds law 4 for Phase 1: "the pinned small box: one container on the build machine… The separate load generator, warm-up, preloaded data at scale and three runs with the worst complete run graded are kept". It also says "No floor number changes" (:118).

## AC-9
**Ratified text (:61):** "Founder-lane generative harness (1,000 histories, 5,024 matches, independent reference model — the strongest oracle shape) with the sealed lane's 8 shapes × 4 domains as MANDATORY generation strata + the fixed 24 boundary probes + the 23P01 exclusion-constraint leg."

| clause | grade | evidence |
|---|---|---|
| A query that answers "what did the system know about card X at time T" | RED | The code says so itself: `test_journey_5_verifier_establishes.py:39` "no query, function or route answers…" |
| 1,000 histories with ≥20 events each (the ≥20 is read from the founder-lane harness the text names) | RED | No harness. The only seeded generators in the tests are `test_route_properties` and `test_delivery_receipt_matrix` (grep `random.Random(` / `SEED_BASE`). |
| 5,024 matches against an independent reference model | RED | None exists. |
| 8 shapes × 4 domains | RED, OPEN LIST | The list is not in any permitted file. |
| 24 boundary probes | RED, OPEN LIST | Same. |
| 23P01 leg | RED | None of the 128 migrations has an `EXCLUDE` constraint, and nothing in `packages` handles `23P01` (grep). |

There was nothing to run. All of it can be measured on this machine once it is built; no hardware is pinned. The ledger agrees: `CAPABILITY_LEDGER.md:145` RED, and :178–180 (G-A9-a/b/c) RED.

## AC-10
**Ratified text (:62):** "Sealed's 12-boundary × 250 = 3,000 matrix (the 5 founder kill points are a subset of the 12) + the founder lane's 100 CMMS-race leg (lane-unique; proves the per-card create LEASE) + the 15-minute `outcome_ambiguous` reconcile-or-escalate assertion."

| clause | grade | evidence |
|---|---|---|
| 12 × 250 = 3,000 kill iterations | RED, OPEN LIST (the 12 boundaries) | No kill harness. Ledger G-A10-d :184 RED. |
| ≥1,000 per channel, failpoints plus random kills, seeds kept | RED | These are the sealed column's qualifiers. I take them as carried by reference, as G-A10-d does; law 2 (:29) also requires the seeds. |
| Workers killed mid-dispatch recover with no drops (GROUNDWORK:243) | RED | `worker.py:196` "`resume_send` and `mark_ambiguous` are not run"; :201 "No dead-letter, no reaper". |
| 100 concurrent create races on one correlation key | AMBER | `test_workorder.py:229–272`. Module run: `Ran 76 tests in 21.066s` / `OK`. Witness run alone: `Ran 1 test in 18.177s` / `OK`. The race goes through `OwnStore`, the platform's own store, not a vendor's search-then-create. Whether that is the "CMMS search/create" the floor means is a reading. |
| 15-minute reconcile-or-escalate | RED | `send.py:102` "THE RECONCILE WORKER'S MOVE IS CURRENTLY FORBIDDEN BY THE SCHEMA". No migration lists `outcome_ambiguous` as a state it can leave (grep → 0 files). |

The ledger agrees: `:146` AMBER.

## AC-11 ★
**Ratified text (:63):** "Sealed's 20 property classes (a superset — all 12 founder properties map into them) + sealed's split depth (2,000/property CI · 20,000/property signoff) + sealed's 24-axis breadth and covering arrays + the founder lane's ≥20 explicit edge examples per property."

**What the ★ ratified.** The two-tier split, at the first recommendation (:5, :77–79; `DECISIONS.md:3014–3015`). The table itself (:63) flagged the trade: CI is fast and the deep run is at signoff.

| clause | grade | evidence |
|---|---|---|
| 20 classes | AMBER, OPEN LIST | The suite has 22 property tests, p1–p22 with p5b and with p8/p9 sharing one test (`grep -cE '^    def test_p'` = 22), among 26 tests. Its "20 classes" are the hand's own naming (`fix_plan.md:14996–14999`), not shown to be the sealed lane's twenty. |
| Routing and recipient resolution | Routing AMBER; recipient resolution RED | `test_route_properties.py:22–27`; G-A11-b :186. |
| 2,000 per property in CI | RED | `EXAMPLES_PER_PROPERTY = 24` (:47) against 2,000 (:50); the tripwire test at :1115 pins the gap. Run: `Ran 26 tests in 18.830s` / `OK`. |
| 20,000 per property at signoff | RED | No signoff run record exists. |
| 24 axes | RED, OPEN LIST | |
| Covering arrays on the harm-critical 8 | RED, OPEN LIST | Docstring :1119–1121: "no covering arrays at all". `fix_plan.md:14996–14998` marks six classes (4–7, 19–20) as harm-critical and calls them "the harm-critical eight". |
| ≥20 edge examples per property | RED | No edge-example sets in the file. |

The ledger agrees: `:147` AMBER.

## AC-12 ★
**Ratified text (:64):** "Sealed's hot-tenant bar (2,000/s × 60 min on the pinned small box — derived from the platform's own crisis math: 100k recipients × 2 channels × 3 transitions inside the 5-minute anchor horizon) + the founder lane's multi-tenant contention leg (the burst runs while 3 other tenants hold their target rate) + anchor freshness ≤5 min throughout. Verifier: the 30-family × (4+1) corpus WITH families 11 (whole-card withholding) and 17 (blob substitution) deepened to 100 negatives each per the founder lane — the two expressly-named attacks get the deepest coverage (342 fixtures total)."

**What the ★ ratified.** "crisis bar + contention" (:5–6, :80–84). The D-058 record reads "hot tenant 2,000 ev/s × 60 min on pinned 2vCPU/8GiB + burst while three tenants hold rate + tamper families 11/17 at 100 fixtures each" (`DECISIONS.md:3016–3018`).

| clause | grade | evidence |
|---|---|---|
| 2,000/s × 60 min | RED | No load harness. `store/fold.py:1` calls it "The sequencer's first honest increment". There is no `evidence/floors/`. G-FM-2 :219 says WAITS-FOUNDER. |
| Burst while 3 tenants hold rate | RED, OPEN (the burst rate and the holding rate) | |
| Anchor ≤5 min | RED | G-FM-3 :220. |
| Law 4 legs: generator, warm-up, preload, 3 runs | RED | "At scale" is never given a number. |
| Withheld card detected | AMBER | `test_proof_verify.py:543` and `:625`: refused when the head is pinned. `:641`: a trailing card dropped with no head pinned passes with "HEAD NOT PINNED", which is the founder's ruled honest limit. Runs: `Ran 19 tests in 26.181s` / `OK`; `test_third_party_verifier`: `Ran 26 tests in 40.888s` / `OK`. These ran on this machine's OpenSSL. Doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x. |
| Salted commitment | RED | No salt or commitment in `verifier/` or `packages/spine/proof` (grep). `test_journey_5…:52–53` says the same. |
| 342 fixtures | RED, OPEN (28 families unnamed) | 28×5 + 2×101 = 342. |

**Is the box available here?** No. `docker info` gives NCPU=10 and MemTotal=8,319,504,384 B (7.75 GiB), which is below the 8 GiB pin (8,589,934,592 B). PR-15's 2 vCPU / 8 GiB box cannot be honoured without raising Docker Desktop's allocation, and that is a setting on his machine.

**Ledger.** `:148` AMBER agrees. Two things in the ledger go beyond or against the record:
- It adds "the second signer" (G-A12-a :187), which the floor text does not name.
- G-FM-2 says "pins are his", while `PRESUMED_RULINGS.md:402–414` (PR-15) has the hand naming the box. The two disagree on whose the pins are.

## Open lists for the founder
His **ruling 200** (`RULINGS_2026-09-30.md:468`) already chose "I publish the originals once"; `SETTLEMENT-2026-10-01.md:197` names the file `exchange/FLOOR-ENUMERATIONS.md`. That file is on no local ref and not in the worktree, checked by `ls-tree` over every ref. So these lists are owed under ruling 200; they are not new questions:
1. **AC-9:** the 8 shapes, the 4 domains, the 24 probes, and what the 23P01 leg asserts.
2. **AC-10:** the 12 boundaries, and how the 5 founder kill points map into them.
3. **AC-11:** the 20 classes, the 24 axes and the harm-critical 8. Also: may the suite's own 20 stand in for them?
4. **AC-12:** the 28 unnamed tamper families.
5. **AC-12 text questions:** does "Sealed's hot-tenant bar" carry the whole sealed load spec, or only 2,000/s × 60 min? The parts in doubt are:
   - the p99 bound and which latency (append ≤250 ms / visibility ≤2 s, or ≤500 ms);
   - the burst rate (5,000/s or 2,000/s) and the holding tenants' rate;
   - the 10M-event preload;
   - 7 background tenants or 3;
   - backlog-zero ≤10 min;
   - the 600 store/restore crash runs.
6. **AC-10:** are the sealed qualifiers carried? The ledger reads them as carried.
7. **AC-12 box:** whose are the pins: PR-15 (the hand's) or G-FM-2 (his)?

## What an unlanded branch closes
Nothing. I ran `git diff --name-only main...` on 21 of today's branches:
- J4 touches `route/apply.py` and `workorder/store.py` (the route override).
- QG-1r touches a route-guard test.
- STORE adds the activation store.

None touches the as-of query, crash recovery, property depth, load or the verifier. Branch `claude/checkpoint-continuation-20260923` (`e884b36e9`) holds the as-of plan v4 (PR-153), with door 4701's rechecks. It is a plan, with no code.

## What needs hardware or a signoff run
- **AC-12 throughput, contention and freshness:** the pinned box and 3 runs. This Docker VM is under 8 GiB. The staging re-run is at Phase 2's exit (ruling 96).
- **AC-11 at 20,000 per property:** a signoff run; no record exists.
- **Everything else can run on this machine:** AC-9, AC-10, AC-11's CI depth and AC-12's verifier corpus need no hardware. What blocks them is building, and the lists.

## Could not establish
- Whether the suite's 20 classes match the sealed lane's 20. That lane is walled.
- Whether the `OwnStore` race counts as "CMMS search/create".
- How the verifier witnesses behave on CI's OpenSSL 3.0.x.
- Whether PR-15 was superseded later. I read PR-15 only.
- What `PROGRAM-PHASE-1.md` Part F and `SETTLE-4834` say. Neither is on main; I checked their "not found" claims with my own greps instead.

REPORT-ONLY
