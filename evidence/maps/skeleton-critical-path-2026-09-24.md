# The walking skeleton — floors, eight steps, gaps and the critical path (2026-09-24)

*Report-only investigator map (Claude Fable 5.1, worker id 4417). Nothing in the product
was run. Every product-code claim below is read from `origin/main` with `git show` /
`git grep` / `git ls-tree` and a stdlib `ast` call-site scan over `git show` output —
never from the working tree, which carries an unlanded cure in some `packages/` and
`web/` files. This file is the ONLY file this run writes.*

- **Tip gate (pasted, 2026-09-23T21:01:54Z = 2026-09-24 02:31 IST):**
  `git rev-parse --short HEAD` → `d4cc1e36` (expected `d4cc1e36` — match);
  `git rev-parse --short origin/main` → `187deac9` (expected `187deac9` — match).
  `git status --short` at start: five untracked paths, all under `evidence/maps/` or
  `exchange/`; nothing tracked modified. If HEAD moves during the run it is disclosed in
  the Accounting section at the end.
- **Walls held:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any
  `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs`,
  `~/Work/libration-campaign/build/`, `~/.codex` — not opened, not listed, not hashed. No
  key and no person-data printed. Where code cites a walled sheet, only the citing
  docstring's words are reported.
- **Method:** static only. `git show origin/main:<path>` for product code and tests;
  `git grep <pat> origin/main -- <paths>`; canon (`GROUNDWORK.md`, `ARCHITECTURE.md`,
  `FORKS.md`, `DECISIONS.md`, `exchange/MERGED_FLOORS_PROPOSAL.md`) read from the working
  tree, which `git status` shows unmodified for those paths. No tests, docker, psql,
  network, or product imports. Line numbers are `origin/main` line numbers for product
  code and working-tree line numbers for canon (identical to origin/main for unmodified
  canon files; verified where cited).
- **Journey map relied on:** `evidence/maps/journeys-2026-09-24.md` (untracked in this
  worktree at the time of reading; read whole, 1,138 lines). Its claims are treated as
  claims and re-verified wherever this map leans on them; each re-verification is
  marked *(re-verified)* or *(not re-verified — the map's claim stands as a claim)*.

## Definitions used throughout

- **The eight steps** (GROUNDWORK §6, the walking skeleton as this brief phrases it):
  ① report/perceive · ② understand · ③ route · ④ work order · ⑤ assign · ⑥ assess impact
  · ⑦ notify · ⑧ prove. Where canon numbers the loop differently, the canon's own
  numbering is quoted beside it.
- **Hedge vocabulary** (the journey map's, kept): *integrated* = exercised together by
  one named test on origin/main; *tested in isolation* = a unit test exists for the step
  alone; *stubbed* = a stand-in replaces the real dependency in the only path that runs;
  *absent* = no code on origin/main found by the named searches.
- **Failure-path status:** *handled* = production code on origin/main takes the path
  and a test witnesses it; *declared-absent* = a docstring or header on origin/main
  says the path is not built; *absent* = neither code nor declaration found.
- **Gap classes:** (a) engineering buildable now on fictional data with no founder act;
  (b) covered by a preserved `exchange/` packet (named, with its recorded verdict and
  whether its bytes carry an approving review); (c) founder-gated (the exact act and
  where it is reserved); (d) external dependency (account, provider, vendor, campus).
- **"Demonstrable"** in this map means: one fictional report traverses all eight steps
  under a named test on origin/main whose assertions cover each step's proof event,
  with every stand-in named and permitted by canon for Phase 1. **"Component
  evidence"** means a step is witnessed alone or with a stand-in canon does not
  permit for the demonstration.
- **"0 production call sites"** is the stdlib `ast` scan's result over `.py` files
  under `packages/` outside `packages/spine/tests/` on origin/main: `ast.Call` nodes
  whose callee name (aliases resolved) equals the queried name. It sees neither dynamic
  dispatch nor calls from outside `packages/`.
- **Sizes** are order-of-magnitude estimates in files, functions and lines, never hours.
  They are inference, marked as such.

*(Sections are appended as each is finished; if this file ends before §7 Accounting, the
run was stopped.)*

## 1 · THE FLOORS, EXACTLY

### 1.1 Where the floors of record live, and the chain of authority

- **The Phase-1 definition.** `GROUNDWORK.md:206-222`: *"**Phase 1 · THE WALKING
  SKELETON** — one ADA/access-outage report through all eight steps, honestly, on the
  synthetic campus (T0/T1 throughout). … *Scope:* member web report → typed intake →
  U1–U8 on pinned models → evidence-bearing operator console → routing from a ratified
  synthetic graph release → work order in our own store (CMMS adapter built to the
  contract, stubbed at the wire) → manual assignment + ack/stale clocks → criteria
  engine v1 (deterministic, synthetic memberships incl. declared dependencies) →
  composition + the three-lock approval invariant → delivery on the **member web
  surface's inbox** (the in-app channel, web read semantics — D-019) + real email via
  **SES to a designated test-mail domain we own** (sandboxed mailboxes; fictional
  persons stay fictional; `example.edu` remains fixtures-only) with per-channel honest
  states → per-tenant hash chain + per-card Merkle index + TSA anchoring + verifier v0
  (D-014) → sealed proof-report export."* And `:221-222`: *"*Explicit non-goals:* no
  real campus data, no SMS/push, no live CMMS, no SSO (local auth), no Perception."*
  **The channel half of this scope was superseded by the founder's channel pivot**
  (§3.4 below quotes it): SMS became the primary reporting and receiving channel and
  email the fallback; in-app became demand-driven. GROUNDWORK §6's text is unedited
  (append-only law); the pivot is recorded in `fix_plan.md` and implemented in 0078.
- **The committed AC set.** `GROUNDWORK.md:223-231`: *"D-016 committed AC-1..12 as the
  walking-skeleton set — the crucible and exchange waves added AC-13..16, and **the
  committed set of record is AC-1..16** (successor statement recorded in D-056 …).
  **The quantitative floors for every AC are RATIFIED (item 19, D-058):
  `exchange/MERGED_FLOORS_PROPOSAL.md` is the floor of record** — minima, never
  targets; lowering one requires a founder-recorded amendment with evidence"*.
  `DECISIONS.md:2835-2838` (D-056, FX-11): *"the build path's acceptance set of record
  is AC-1 through AC-16"*. `DECISIONS.md:3007-3008` (D-058 item 19): *"`exchange/
  MERGED_FLOORS_PROPOSAL.md` is the floor of record. All five ★ ruled at first
  recommendation"*. `GROUNDWORK.md:595-600` carries the same ruling in §7b.
- **The floor artifact.** `exchange/MERGED_FLOORS_PROPOSAL.md:3-7`: *"Status: RATIFIED
  BY THE FOUNDER 2026-07-28 (D-058) — the floor of record. All five ★ ruled at first
  recommendation: AC-6 = 824 + the grading law · AC-7 = full manual depth + CDC ≥90 ·
  AC-11 = two-tier 2k/20k · AC-12 = crisis bar + contention · AC-14 = 12 lanes + the
  operational legs."* Its **shared measurement law** (`:23-47`) binds every floor:
  law 1 *"Zero tolerance in the gate for structural harms — an unapproved send, wrong
  recipient, shield leak, false proof, dropped obligation, or fabricated record answer
  is never a percentage"*; law 2 *"Every run records code SHA, schema/release IDs,
  model + serving metadata, dependency versions, seeds, UTC bounds, environment, raw
  counts, failures, retries, latency histogram, artifact hashes. A summary without raw
  denominators is not evidence"*; law 3 *"A 'case' is a semantically independent
  fixture — paraphrases and reseeds of the same semantic condition do not count"*; law 4
  *"Timed/load tests: separate load generator, production-shaped staging, warm-up,
  preloaded data at scale, three runs with the worst complete run graded"*; law 6
  *"Fictional institutions and people only"*; law 7 *"Floors are minima, not targets"*.
  The file is hash-pinned by the oracle: `evals/check_pins.py:28` `FLOORS_SHA256 =
  "7b3892ba…3532"` (row `canon-pins`, `evals/run_evals.py:46`), so an edit to the floors
  reddens the gate.
- **§8b, the done bar** (`GROUNDWORK_VERIFICATION.md:98-167`): the box *"**AC
  quantitative floors — RATIFIED (D-058, §7b item 19):** … every AC now carries a
  founder-ratified floor a dishonest-but-green build cannot pass"* (`:121-126`) and the
  lock box *"TICKED 2026-07-31 by the founder's word, in session, verbatim: 'locked —
  build it.' D-076 is the record"* (`:157-167`). §8b is the pre-build done bar, not a
  Phase-1 exit bar; the Phase-1 exit is the AC set at its floors. **§7e** binds the
  plan, not the floors: `GROUNDWORK.md:829-836` *"a 16-WEEK PLAN with THE GATES
  SOVEREIGN — the date bends to the gate, never the gate to the date — and an honest
  re-forecast checkpoint at week 8"*, and `:836-843` the human-hands hybrid (the hand
  authors *"the 824 golden cases · the 2,400 tripwire utterances · every template"*; the
  founder runs smoke passes; *"ONE hired professional accessibility auditor certifies
  the 72 journey runs across the four AT pairs, and hired native speakers review the
  12 corpus lanes"*).
- **Cliff gate for Phase 1:** `ARCHITECTURE.md:1908` row *"Now → all work on synthetic
  campus | T0/T1 | Oracle green; fictional-data lint law"*.

### 1.2 The sixteen ACs — criterion, floor, and the journey map's verdict

Format per AC: **criterion** (GROUNDWORK normative text, `GROUNDWORK.md:line`) · **floor**
(MERGED FLOOR column, `exchange/MERGED_FLOORS_PROPOSAL.md:line`) · **map verdict**
(`evidence/maps/journeys-2026-09-24.md:line`, its evidence) · **ambiguity** where the text
admits two readings.

**AC-1** · criterion `GROUNDWORK.md:255-267`: *"a synthetic report reaches card
`resolved` (resolve track at `verified_resolved`, protect track at `protect_complete`)
with a sealed export whose chain the **standalone shipped verifier binary** validates
end-to-end — **pinned golden scenario (cures BP-3): the run MUST exercise at least one
U-pipeline pass, at least one approved notice dispatched on both Phase-1 channels with
delivery states present in the export, and reporter-ride-back verification (not
operator attestation)** … **plus the D-057 negative leg: reject or withdraw every draft
on a card with a ratified audience and run completion; a protect track that completes
on draft disposal alone is red (FX-1) — and the D-059 extension leg: a late
`closed_not_campus` disposition that ends a ratified audience with neither the
corrected final update nor the per-audience discharge seal is red**"* · floor `:53`:
*"8 distinct scenarios (variation) × clean-seed repetition to ≥30 total runs, zero
flakes; fresh-tenant seeding; verifier invoked as a separate process over only the
export + public material. PLUS the D-057 negative leg … and the D-059 extension leg"*
(the sealed lane's 8 scenarios vary *"phrasing, location, dependency, shield direction,
verification response"*) · map verdict `:961` **not met** — J2 `:332-342` (no
`resolve_pending_proof`/`seal_proof`/`protect_complete` performer; attestation only),
J3 `:542-548` (no adapters, no `in_app`), J5 `:885-891` (verifier exists; production
cannot anchor) · **ambiguities, both readings:** (i) *"both Phase-1 channels"* — reading
A: GROUNDWORK §6's pair (in-app inbox + SES email, `:214-218`); reading B: the pivot's
pair (SMS primary + email fallback, `fix_plan.md:9289-9293`). The code on main is built
to reading B (`notify/cascade.py:55` `CASCADE_ORDER = ("sms", "email")`); the AC text
is unedited and reads A. (ii) *"reporter-ride-back verification (not operator
attestation)"* against the ratified map: the ADA/access-outage golden case is the Aspen
elevator, leaf `access.vertical_transport`, whose ratified class is **`affected_sample`**
(`db/migrations/0005_releases.sql:215`), not `reporter_ride_back` (which the map gives
`access.entrance` and `access.wayfinding`, `:203-204`). Reading A: AC-1's words are
exact and the traced report must be a `reporter_ride_back` leaf (an accessible-entrance
or wayfinding outage). Reading B: AC-1's phrase means "a person-facing class, not the
attestation floor", and the elevator with an affected-sample ask satisfies it. **Which
reading holds is the founder's; this map does not choose** (§3.6, §6).

**AC-2** · criterion `:269-270`: *"dispatch without approval is impossible at all three
locks (negative tests at type, schema, and worker layers)"* · floor `:54`: *"the
9-mutation × 3-lock × 2-channel matrix (54) AND the 6-send-class × 3-lock matrix (18,
deduped where cells coincide) + 200×2 race trials binding to the AUTHORIZATION EPOCH
(D-057). Zero provider calls, zero dispatch records, on every one"* · map `:962`
**partially met** — J3 `:518-529` (type lock not on the production send path; no
matrix suite) · ambiguity: *"type lock"* as built binds the `ApprovalToken` constructor,
not a `dispatch()` signature (`ARCHITECTURE.md:537-553` AS BUILT note; `notify/
token.py:11-17` states the bypass ceiling) — reconciling is the founder's, per the note.

**AC-3** · criterion `:271`: *"delivery states never coerce upward (bite tests per
channel)"* · floor `:55`: *"exhaustive pair matrix + 1,000 sequences/channel … with the
sealed lane's 12 named per-channel conditions asserted as mandatory members"* · map
`:963` **partially met** — J3 `:530-538` (schema trigger `spine.delivery_moves_are_
lawful()` last redefined in 0089 plus the 0006 honesty ceiling; *"no test … uses
`product(` or any pair enumeration"*).

**AC-4** · criterion `:272-273`: *"the emergency-like path redirects, seals the
deflection, and holds the card open until confirmed handoff (synthetic)"* · floor `:56`:
*"The product matrix (32) PLUS the sealed obligations that fall outside it (merge hold
transfer · duplicate handoff receipt · manual-path exhaustion · premature
terminalization · safety-desk failure) PLUS the D-057 paired leg: fires within seed
clock AND seals a valid standing-artifact reference (FX-2). ≈40 traces, all mandatory"*
· map `:964` **partially met** — J1 `:154-163` (built for web-admitted reports; SMS and
queued-web dead ends; no retry ladder; SEC-5 open; no suite at the floor).

**AC-5** · criterion `:274`: *"model-down degradation lands raw reports with the
operator ≤ 5s"* · floor `:57`: *"200 runs in the founder lane's two modes (onset begins
breaker-CLOSED per D-055 canon) with the sealed lane's five failure shapes distributed
across both modes; ≤5.0s maximum per report (the promise is to the individual), p95
reported, zero silent loss, zero ordering inversion of tripwire/LEP priority"* · map
`:965` **partially met** — J4 `:706-714` (4.5 s landing budget witnessed from the start
of the pipeline pass; the floor not run) · ambiguity (the map's own item 3, `:1015-
1019`): *"lands … with the operator"* — the raw row is in `console.queue` from intake
(clock A), the `triage_review` landing is ≤5 s from the pass start after up to a
30 s beat wait (clock B).

**AC-6** · criterion `:275`: *"the eval harness runs a first golden set in CI (D-005)"*
· floor `:58`: *"824 (sealed allocation) AS THE CORPUS + the founder lane's GRADING LAW
(100% on hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro on
adjudicated outputs; no stratum below 90%; Wilson intervals + raw confusion matrices;
≥25% adversarial; language floors)"* — 824 = 728 U-step + 96 composer · map `:966` **not
met** — J2 `:343-351` (179 corpus cases + 1 golden; `CASES` empty in `run_evals.py`;
mind-runs held).

**AC-7** · criterion `:276-287`: *"accessibility floor green on both surfaces: axe suite +
the E15.3 budgets … **and task completion, not conformance alone … named critical-task
scripts (report · emergency redirect · own-record/appeal · triage · route/assign ·
compose/approve · delivery inspection · correction) completed keyboard-only AND by
screen reader, with explicit focus-order, focus-recovery, and async-status-announcement
assertions, plus zoom/reflow legs**"* · floor `:59`: *"the 50-row matrix, exhaustive
automated scans, 24 journeys × 3 modalities (72 runs), all 4 AT pairs, 6 degraded
profiles — PLUS the CDC Clear Communication Index ≥90 on every outbound template and
the one-bar network profile"* · map `:967` **not met** — J1 `:180-183`, J3 `:555-556`
(`web/src/a11y.test.tsx` says of itself *"THIS FILE DOES NOT CLAIM AC-7 IS MET"*).

**AC-8** · criterion `:288-294`: *"full oracle green including floors and PII-lint
(fictional-only) — **and the oracle must assert that all six GATE_CHECKS
(`notice-invariants` · `policy-floors` · `pii-lint` · `action-plane-typed` ·
`judgment-invariants` · `exit-drill`) actually EXECUTED** (a not-found command is a
FAILURE at this gate, never a warning) or carry a founder-dated waiver per unwired
check"* · floor `:60`: *"Sealed's 24 per-gate meta-tests … + the founder lane's
empty-command-list harness mutation + the full 1,440-case injection corpus"* · map
`:968` **partially met** — J4 `:728-731` (4 wired, 2 founder-waived; green status at
`187deac` *not determined*). Re-verified: `evals/run_evals.py:120-147` lists the six;
`:153-184` waives `judgment-invariants` and `exit-drill`, each founder-dated
2026-08-19.

**AC-9** · criterion `:295-297`: *"an oracle case asks 'what did the system know about
card X at time T?' and gets the as-recorded truth (D-002/§6.6)"* · floor `:61`:
*"1,000 histories, 5,024 matches, independent reference model … + the fixed 24 boundary
probes + the 23P01 exclusion-constraint leg"* · map `:969` **not met** — J5 `:892-894`.

**AC-10** · criterion `:298-300`: *"mid-fan-out crash replay: workers killed during
dispatch recover with no drops and duplicates-over-drops semantics; `outcome_ambiguous`
projections reconcile"* · floor `:62`: *"12-boundary × 250 = 3,000 matrix … + the
founder lane's 100 CMMS-race leg (lane-unique; proves the per-card create LEASE) + the
15-minute `outcome_ambiguous` reconcile-or-escalate assertion"* · map `:970` **not
met** — J4 `:715-721`; **but the map's CMMS-race sub-verdict is wrong** (`:357-359`
*"no race suite at the floor"*): `packages/spine/tests/test_workorder.py:212`
`test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` runs 100 threads on one
card (`:237-238`) and asserts one winner, 99 typed `in_flight` refusals, one row and one
`workorder.drafted` seal (`:240-255`) — the founder leg at its floor number, as
`draft_work_order`'s docstring says (`workorder/store.py:177-179`). The kill-matrix and
reconcile legs remain not met (§7 records the correction).

**AC-11** · criterion `:301-302`: *"property-based suites over routing and recipient
resolution (E11.3) — the wrong-recipient harm class is not left to example tests"* ·
floor `:63`: *"20 property classes … 2,000/property CI · 20,000/property signoff …
24-axis breadth and covering arrays + … ≥20 explicit edge examples per property"* · map
`:971` **partially met** — J2 `:352-356` (12 routing properties at 24 examples each),
J3 `:549-550` (no recipient-resolution properties).

**AC-12** · criterion `:303-306`: *"the sequencer sustains the D-014 events/sec budget
and the verifier detects a withheld card in a tampered export — **and** (per D-022)
detects a substituted content blob behind an intact chain (the salted-commitment
check)"* · floor `:64`: *"hot tenant 2,000 ev/s × 60 min on the pinned small box … + the
founder lane's multi-tenant contention leg … + anchor freshness ≤5 min throughout.
Verifier: the 30-family × (4+1) corpus WITH families 11 (whole-card withholding) and 17
(blob substitution) deepened to 100 negatives each … (342 fixtures total)"* · map `:972`
**partially met** — J5 `:895-902` (tamper detection built; no blob check; no throughput
run).

**AC-13** · criterion `:307-314`: appeal routes to the named human and closes with a
sealed answer; departed-member door with proofing; post-shred `record-expired` · floor
`:65`: *"Founder-lane 120-case matrix … with the sealed lane's honest-answer-class,
throttle, and proofing legs asserted as mandatory strata, + the uniform-shape assertion
extended to response-size buckets"* · map `:973` **not met** — J5 `:903` (schema only).

**AC-14** · criterion `:315-319`: *"with the breaker forced open, a tripwire-matching
synthetic report fires the §5.8 redirect and seals the deflection; a forced `refusal` on
a non-tripwire report routes toward the emergency screen; and a recompute delta beyond
the magnitude guard parks for ratification instead of applying (B-2)"* · floor `:66`:
*"12-lane × 200 corpus … + … 30/30 affirmative-control with the model UNAVAILABLE, 30/30
forced-refusal routing toward emergency review, and the ≤10% benign-false-redirect
ceiling PER LANE"* · map `:974` **partially met** — J1 `:164-172` (English + Spanish
seed; 28 committed tripwire-lane cases), J4 `:722-724` (magnitude leg has no caller).

**AC-15** · criterion `:320-338`: the worst-night composition trace, every cure armed,
with the W4-2, W7-P3a and W8-1 legs · floor `:67`: *"the founder lane's 3 deterministic
boundary runs (48/48 assertions …) as the named core, + the sealed lane's 120
randomized-schedule replays in the three kill-window strata … The H-5 executable-spec
co-gate (D-055) binds both"* · map `:975` **not met** — J3 `:553-554`, J4 `:725-727`,
J5 `:904`.

**AC-16** · criterion `:339-347`: an elevated synthetic report invisible to
implicated-chain operators at every surface; retro-elevation fires on own-chain AND
person-implicating; TCR-1 negative; the shield officer's named backup can resolve;
no reporter-identifying field reachable from any foreign projection; content side
channels sealed · floor `:68`: *"the founder lane's registry-generated full matrix …
with the sealed 8×2×2 as mandatory members + the 100+100 elevation/non-elevation legs +
retro-elevation 100/100 + the static schema proof … + the zero-leak log scan"* · map
`:976` **not met** — J1 `:173-179` (no elevation producer; no officer or backup), J2
`:360-361`, J5 `:905-907`.

**Totals as the map states them** (`:979-980`): met 0 · partially met 8 (AC-2, 3, 4, 5,
8, 11, 12, 14) · not met 8 (AC-1, 6, 7, 9, 10, 13, 15, 16) · sum 16. This map keeps those
verdicts; the one sub-verdict corrected above (AC-10's CMMS-race leg) does not move
AC-10's headline, whose kill matrix and ambiguity reconcile are still absent.

### 1.3 What the floors do NOT say

- No floor names the **number of end-to-end runs a demonstration must show**: AC-1's
  *"≥30 total runs, zero flakes"* is the exit floor; a single traced report is the
  walking skeleton's *definition* (`GROUNDWORK.md:206-207`), not its exit.
- No floor fixes the **report's issue class**; the §6 phrase is *"one ADA/access-outage
  report"*. The verification-map reading (AC-1 ambiguity ii) is the one place the class
  changes which floor applies.
- The floors are silent on **which TSA signs in Phase 1**; that is `store/anchor.py:13-20`'s
  domain (§3.5).

## 2 · THE EIGHT STEPS ON origin/main (`187deac9`)

Every symbol and line below was read from `git show origin/main:<path>`. "Ratified" means
the literal is a row of `spine.event_literals` (`db/migrations/0002_sealed_store.sql:23-
112`, INSERT-only from 0006:198-201) or added by a later migration named here; the
per-literal first-migration map is §7's count. "Production caller" is the grep-based
call-line scan (§7) agreeing with the journey map's AST scan.

### ① Report / perceive

- **Performer:** `packages/spine/api/app.py:463` `create_report` (`ReportIn`,
  `extra="forbid"`; the tier is always `unverified`) → `packages/spine/intake/damper.py:736`
  `submit_report` (admission control keyed tenant × channel × tier × window; overflow
  becomes `queued`, never refused) → `packages/spine/intake/intake.py:36` `intake_report`
  (card + report + staged `report.received` in one transaction, `intake.py:1-3`; tripwire
  hit → overlay `engaged`). SMS: `app.py:544` `sms_inbound` → the same `submit_report`.
  Queued overflow is drained by the sibling process `intake/worker.py` (`drain_tick` /
  `run_forever`).
- **Entry in a running system:** `POST /api/reports` (web `web/src/ReportPage.tsx`,
  `reporter_ref` constant `member-demo@example.edu`); `POST /webhooks/sms/inbound`
  (sandbox, unauthenticated; signature validation is wire-gate 2b per the map, `:126-127`,
  *not re-verified*). Emergency deflection: `POST /api/reports/{id}/deflection-rendered`
  (`app.py:304`). Human release: `POST /api/console/cards/{id}/handoff-confirmed`
  (`console_api.py:994` → `triage/release.py:30` `confirm_handoff`).
- **Proof events sealed:** `report.received` (0002) — a HUMAN-act literal
  (`store/fold.py:104`); `redirect.deflection_sealed`, `redirect.contact_attempted`
  (0002; writers `app.py:352`/`:395` per the map, *not re-verified*),
  `redirect.handoff_confirmed` (0002). `report.media_stored` (0002) — no producer found
  (no media path on main; *inference from the absence of a media store module in the
  §7 inventory*).
- **Witnesses:** integrated through the route — `test_living_loop.py`
  (`POST /api/reports`, then beats only) and `test_full_loop_rehearsal.py` (⓪ STOP, ①
  report); `test_walk_join.py` enters via the library `submit_report`. Route-level alone:
  `test_api.py` (20), `test_sms_inbound.py` (10), `test_intake_interstitial.py` (4).
  Isolation: `test_intake.py`, `test_damper.py` (60), `test_drain_worker.py`,
  `test_overlay_release.py`. **No loop witness drives a tripwire report** (map `:73-74`).
- **Failure paths canon names (ARCHITECTURE §5.0 `:225-231`, §5.1a `:278`, §5.8
  `:1303-1360`):** intake adapter down → provider queues / client-side queued banner —
  *handled by honesty* (web banner says not saved; no durable client queue: map `:80-82`);
  *"no report is ever silently lost — a dropped intake is a P1"* — damper queues, never
  drops: **handled**; flood on unverified intake → structural rate limit — **handled**;
  SEC-5 rate limit on safety-desk handoff issuance — **declared-absent** (`damper.py`
  header per map `:78-79`); emergency redirect + hold — **handled for web-admitted**,
  **absent** for SMS and queued-web (only writer of `overlay='contact_attempted'` is the
  web-only route; map `:91-101`, *re-verified by the route list: no SMS deflection
  route exists*); retry cadence at `contact_attempted` — **declared-absent** (`app.py`
  comment quoted by the map `:107-109`); safety-desk escalation ladder (§5.8 `:1332-
  1340`) — **absent**; the §5.8 standing-approval artifact (class `emergency_handoff`,
  `:1309-1331`) — **absent** (no approval class column writer found; *inference*).

### ② Understand

- **Performer:** `packages/spine/worker.py:508` `_understand` (organ 1; `CARDS_PER_BEAT
  = 10`, `:281`; `BEAT_SECONDS = 30`, `:285`) → `packages/spine/walk.py:19`
  `understand_and_route` → `packages/spine/understand/pipeline.py:1379` `run_pipeline`
  (U1–U8 under D-137's two-phase landing, `_land_for_a_human` `:1423`,
  `BUDGETS["card_landing_seconds"] = 4.5` per the map `:601`). The mind is assembled once
  at boot by `worker.py:1341` `assemble_understanding`; missing ingredients are named by
  `understanding_gaps` (`:1216`) and organ 1 reports `unconfigured` (`:1050-1054`).
  Human lane: `packages/spine/triage/ratify.py:72` `ratify` (moves
  `triage_review|triaged → triaged`, seals `claim.ratified` first and `claim.reratified`
  after).
- **Entry:** the worker's own beat (`python3 -m packages.spine.worker`; no HTTP route by
  design, `worker.py:52-65`); the human act `POST /api/console/cards/{id}/ratify`
  (`console_api.py:1025`) — **no web control** (`web/src/console/Storm.tsx:24` *"READ-
  ONLY, deliberately: the acts a row invites (ratify, not-campus, …) have their API
  doors"*; §7's web scan: 0 `/ratify` callers).
- **Proof events:** `understand.step_completed`, `understand.abstained`
  (`understand/runs.py:57-58`), `understand.pipeline_completed`,
  `understand.pipeline_degraded` (`pipeline.py:1849-1850`, `:1480`) — all 0002;
  `understand.card_landed` (0114; `pipeline.py:1504`); `claim.ratified` (0002),
  `claim.reratified` (0123) — HUMAN-act literals (`fold.py:83-92`). Not produced:
  `report.dispositioned` is produced only by `dispose_not_campus` (a HUMAN act,
  `fold.py:103`); `notice.clarify_sent` (0002) — no producer (U6 clarify sends unbuilt;
  *inference from the §7 call scan finding no `clarify` sender*).
- **Witnesses:** integrated — the two loop witnesses and `test_walk_join.py`, all on a
  **stubbed confident `call`** (`test_living_loop.py:58-60`,
  `test_full_loop_rehearsal.py:108-117`); `test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_
  REAL_WIRE` talks TCP to a **local `FakeProvider`** (map `:635-637`). Isolation:
  `test_pipeline.py` (AC-5 shapes), `test_understand.py` (GATE_CHECK
  `action-plane-typed`), `test_corpus.py` (53), `test_replay.py` (the golden Aspen
  elevator transcript), `test_triage_exits.py` (36), `test_provider_health.py`,
  `test_spend.py`, `test_client.py`, `test_openai_adapter.py`. Real-provider runs exist
  only as records (`evals/records/the-62-*`); *"MIND-RUNS ARE HELD on the founder's
  §5.1 fork (D-104)"* (`evals/tranche/README.md:16-18`).
- **Failure paths (§5.1 `:233-250`, §5.1a `:278`, §5.8 degraded table `:1365-1372`):**
  timeout / refusal → `abstained` → `triage_review` — **handled**; first-progress budget
  + breaker — **handled** (durable `DbProviderHealth`); breaker open ⇒ steps skipped —
  **handled**; refusal routes TOWARD the emergency screen — **partial** (triage rank
  floored; no reporter-facing redirect since understanding runs after the reply, map
  `:120-124`); U6 clarify send — **absent**; U5 duplicate candidates / merge — **absent**
  (*"no pgvector recall, no episodic store"*, map `:129-132`); spend ceiling —
  **handled**; mind unconfigured — **handled honestly**; crash between seal and
  advance — **handled** (`worker._recover_sealed_strand`, `:410`; `walk.py:151-178`);
  crash between routing and drafting — **declared-absent** (`worker.py:172-177`).
  **D-137 consequence for the skeleton:** a card that *landed* is never auto-routed
  even if the mind is confident (`walk.py:69-85`: *"landing is sticky; operators are
  never yanked"*), so at production latency a human ratification is on the path.

### ③ Route

- **Performer:** `packages/spine/route/apply.py:287` `route_card` (card must be
  `triaged`; atomically `commit_action` `routing_success`/`routing_exception`, `:80`)
  → `packages/spine/route/resolve.py:146` `resolve` (the ratified graph release in force,
  `route_to`/`backup_to`/`escalates_to`/`governed_by` only; the seat that answers now via
  `window.py:33` `assemble_window` reading 0119's `campus_window`). Callers: organ 1
  through `walk.py:113` (confident path) and organ 6 `worker.py:833` `_route_ratified`
  (`:904`). Human override: `route/apply.py:389` `override`; not-campus:
  `triage/ratify.py` `dispose_not_campus` (map `:248`, *not re-verified*).
- **Entry:** worker beat (organs 1 and 6); `POST /api/console/cards/{id}/route`
  (`console_api.py:1115`) and `…/not-campus` (`:1162`) — **no web callers** (§7 scan).
  Organ 6's seam is the calendar window; `main()` assembles it (`worker.py:1567-1575`).
- **Proof events:** `route.resolved` / `route.exception` (0002) — machine-actor seals
  (`_actor("route.resolve")`). **The leaf routed on is NOT sealed** into `route.resolved`
  — F-010's ruling (A) (`FORKS.md:525-536`) is unbuilt on main: `route/apply.py` has no
  `leaf` field (§7 grep: 0 hits) and `verification.py:192-207` still reads the leaf
  only from `claim.ratified`/`claim.reratified`.
- **Witnesses:** integrated — the three loop witnesses route a card (walk-join on
  `utility.electric_power` to `seat-join-owner`, `test_walk_join.py:147,222`); organ 6's
  routing half in `test_triage_exits.py`; human override in `test_triage_exits.py` /
  `test_console_*` (map `:270-272`, *not re-verified*). Isolation: `test_route.py`,
  `test_route_properties.py` (12 properties at `EXAMPLES_PER_PROPERTY = 24` against
  `RATIFIED_EXAMPLES_PER_PROPERTY = 2000`, `:47-50`; *"The 20 classes"* docstring `:493`),
  `test_campus_window.py`, `test_graph_release.py`.
- **Failure paths (§5.2 `:282-289`):** no owner resolvable → `routing_exception` with the
  partial path — **handled**; human override with reason — **handled** (route, no UI);
  elevated card → refuse the presumed implicated chain — **handled**
  (`route/apply.py:304-332`); routed card nobody assigns — **absent** (`active` is not
  in `escalation.py:110-111` `_CARD_WAITING_BASES`; nothing reads the sealed
  `ack_deadline`, map `:288-295`); 0119's own header records that as of R-3 *"no
  ratified card has ever been ROUTED by the production worker"* (`db/migrations/
  0119_the_campus_window.sql:9-10`).

### ④ Work order

- **Performer (built, unreachable):** `packages/spine/workorder/store.py:168`
  `draft_work_order` (per-card create LEASE, 0040; `compose_packet` `:25` is
  shield-safe by construction), `:281` `record_poll` (their status → projection and the
  resolve track: `in_progress` fires `resolve_start`, `closed` fires `resolve_work_done`,
  `:294-321`), `:654` `close_work_order` (moves the projection only; *"the build takes
  neither"* `:684-685`), `:519` `record_manual_entry`, `:589` `abandon_draft`, `:705`
  `OwnStore` (*"Phase 1's system of record … the projection interface is identical to a
  vendor's so proof never forks"*, `:706-709`), `packages/spine/workorder/stub.py:20`
  `StubbedVendor` (*"§6 Phase 1, verbatim: 'CMMS adapter built to the contract, stubbed
  at the wire'"*, `:1-2`; *"THE STUB CAN NEVER RETURN `Created`"*, `:4`).
- **Entry:** **none.** `draft_work_order`, `record_poll`, `close_work_order`,
  `record_manual_entry`, `abandon_draft`: 0 production call lines each (§7; agrees with
  the map `:253`). Organ 1 calls only `assess_and_draft` after routing
  (`worker.py:592-597`); organ 6 likewise (`:936-941`).
- **Proof events:** `workorder.drafted`, `.pushed`, `.linked`, `.status_changed`,
  `.closed`, `.sync_degraded`, `.conflict_detected` — all 0002 — sealed straight into
  `event_staging` by the store (`store.py:135` `_seal`); `resolve_start`/
  `resolve_work_done` are INTERNAL actions with no literal (`statespec/model.py:730-734`).
- **Witnesses:** library-level only — `test_workorder.py` (incl. the 100-thread lease
  race, `:212`), `test_walk_join.py:229-239` (drafts via `OwnStore`, leaves it open),
  `test_verification.py:351` (`draft_work_order(OwnStore)` then two **test-constructed**
  `PollResult`s, `:383-390`). No loop witness assigns, polls or closes a work order.
- **Failure paths (§5.3 `:293-346`):** stub refusal → `workorder.sync_degraded` —
  **handled (unreachable)**; `push_failed` → manual-entry packet — **handled
  (unreachable)**; poll gap → `sync_degraded` — **declared-absent** (*"THE FEED IS ABSENT
  AND THAT IS DECLARED"*, `store.py:285-292`); create race → lease — **handled**;
  two-sided conflicts → `workorder.conflict_detected` — **handled in isolation**;
  bulk-change damper, unlinked-WO reverse scan — **declared-absent** (`:286-288`);
  elevated packet minimality — **handled** (`compose_packet:36-44`); timing
  decorrelation — **declared-absent** (`:39-41`). **Phase-1 dead end named by the
  code:** on a no-CMMS campus `record_poll` refuses a closed row (*"`closed` IS
  TERMINAL"*, `:381-388`) and `close_work_order` moves no track, so the resolve track
  cannot reach `work_done` through the own store until F-008 (A) lands
  (`FORKS.md:396-400`, ruled 2026-09-02: *"`close_work_order` takes a typed cause; when
  the cause says the work is done it walks `resolve_work_done`"*).

### ⑤ Assign

- **Performer:** `packages/spine/assign/store.py:197` `assign_card` (VALIDATE-AT-ASSIGN
  against `spine.operators`; seals `assign.assigned`), `:332` `acknowledge` (fires
  `resolve_ack`, `:443`; seals `assign.acknowledged`), `:493` `reassign`
  (`assign.reassigned`), `:592` `acknowledge_on_behalf` (`assign.acknowledged_on_behalf`;
  **does not fire `resolve_ack`** — F-007 (A), `FORKS.md:330-334`, is unbuilt).
  Staleness: `packages/spine/escalation.py:129` `sweep_stale` third arm
  (`assign.stale_escalated`; `stale_pending` blocks terminals, 0115). Paging:
  `packages/spine/paging.py:83` `sweep_pages` (channel `seam`).
- **Entry:** `POST /api/console/cards/{id}/assign` (`console_api.py:2743`; web
  `web/src/console/Dispatch.tsx:557`), `POST …/assignments/{id}/acknowledge` (`:2805`,
  assignee only), `…/reassign` (`:2924`), `…/acknowledge-on-behalf` (`:3017`); worker
  organs 7 (stale) and 8 (page).
- **Proof events:** `assign.assigned`, `assign.acknowledged` (0084), `assign.reassigned`,
  `assign.acknowledged_on_behalf` (0122), `assign.stale_escalated` (0002),
  `page.sent`/`page.acknowledged`/`page.stale_escalated` (0120) — the human ones are in
  `HUMAN_ACT_LITERALS` (`fold.py:106-107`).
- **Witnesses:** route-level — `test_console_dispatch.py` (20 tests incl. assign, ack,
  reassign, on-behalf, 401/403/404/409/422); library — `test_verification.py:351`
  (ratify → route → assign → acknowledge → draft → poll ×2 → attest, the only test
  joining ④ ⑤ and verification); isolation — `test_assignment.py`,
  `test_assignment_words.py`, `test_stale_clock.py`, `test_paging.py`. **No loop witness
  assigns** (map `:265-268`; `test_walk_join.py:18-24` still cites the pre-0084 reason).
- **Failure paths (§5.4 `:350-357`):** assigned-without-ack past deadline → visible
  escalation — **handled** (task + page seam; backups sealed in `route.resolved` but
  never auto-assigned or auto-paged, map `:296-300`); departed/unknown seat — **handled
  at assign**; assignment on a card that later closes — **partial** (map `:303-305`).

### ⑥ Assess impact

- **Performer:** `packages/spine/notify/draft.py:56` `assess_and_draft` — *"It runs FIVE
  of the six: step 2 (doubt-margin expansion) is not invoked — its decision machinery is
  unbuilt … the draft says so (`margin_expanded=False`)"* (`:6-10`) — via
  `criteria/expand.py:239` `expand` (`DEPTH_BOUND = 4`, §7d row 10, `draft.py:41-43`),
  `criteria/people.py:337` `resolve_people`, `:950` `seal_assessment` (stages
  `impact.assessed`, `:1229-1230`), then `compose.compose_notice`. Living-audience
  recompute: `notify/reassess.py:74` `reassess_notice` — **0 production callers**.
  Discharge: `packages/spine/protect.py:92` `discharge_audience`.
- **Entry:** organs 1 and 6 only (no route by design, `worker.py:52-65`);
  `POST …/cards/{id}/audiences/{idx}/discharge` (`console_api.py:1315`; web `Holds.tsx`).
- **Proof events:** `impact.assessed` (0002) — staged directly, **not through the
  statespec** (`draft.py` has no `commit_action`; §7 grep), so the protect track column
  is never moved from `impact_assessing` in production; `impact.reassessed`,
  `impact.expanded`, `impact.danger_flagged` (0002) — no producers (reassess uncalled;
  *"`impact.expanded` has no producer; no narrowing act exists"*, `verification.py:62-
  63`); `protect.obligation_discharged` (0002) — produced by `protect.py`.
- **Witnesses:** integrated — `test_walk_join.py:243-247` (3 residents →
  `recipient_count == 3`), the loop witnesses, `test_walking_skeleton.py` (the back seam,
  five steps disclosed); isolation — `test_criteria_expand.py`, `test_criteria_people.py`,
  `test_criteria_declared.py`, `test_criteria_dedupe.py`, `test_criteria_seal.py` (all
  example tests; no property suite), `test_reassess.py` (4), `test_console_holds.py`.
- **Failure paths (§5.5 `:393-513`):** depth bound → `truncated_at_depth` — *not
  re-verified*; doubt expansion (step 2) — **declared-absent**; staleness as a doubt
  axis — **partial** (freshness stamp only, `draft.py:48-53`, Q-23); living audience
  additions/removals, magnitude guard — **built, uncalled** (`reassess_notice`);
  `coverage_gap` warning — *not re-verified*; endpoint invalidation
  (`delivery.endpoint_suppressed`) — **handled** at drive (per map `:463-466`, *not
  re-verified*); `no_impact_beyond_repair` — **handled** as a sealed determination
  (`draft.py:68-69`) but the statespec action `no_impact_determination` is never
  driven, so the protect column does not move (see ⑧).

### ⑦ Notify

- **Performer:** compose `packages/spine/notify/compose.py:380` `compose_notice`
  (ratified template bodies, D-086, `notify/templates.py:3`); approve `:558`
  `record_approval` (shown = bound through `NEWEST_SNAPSHOT`); arm `worker.py:646`
  `_arm_approved` (mints the `notice.dispatch` rail item; 0097 UNIQUE); fence
  `notify/dispatch.py:700` `claim_for_send`, `:734` `proceed_to_wire` (the authorization
  epoch: approval row + tokens, state, freeze, snapshot identity, graph release,
  expiry); drive `notify/send.py:469` `run_send` (signed snapshot's audience;
  `cascade.plan_channels`, `CASCADE_ORDER = ("sms","email")` `cascade.py:55`; per-(person,
  channel) rows; `_move` `:158` seals `delivery.state_changed`); email rows are minted
  **only when an `email_adapter` is supplied** (`send.py:475-478`) and the worker never
  passes one (`worker.py:748-778`); lifecycle `notify/lifecycle.py:343` `resolve_notice`,
  `:397` `expire_due_notices` (organ 2; marks audiences `served`, `:306-312`); the
  unreached `notify/restore_reach.py:394` `derive_unreached`, `:665`
  `open_restore_reach_tasks` (organ 4); the recipient's page `app.py:794` `notice_page`
  (proxy fact only; never `confirmed_read`, `:799-809`); email events `app.py:641` →
  `send.py:1336` `record_dlr`. Adapters: `notify/sms.py:36` `SmsAdapter` and
  `notify/email.py:48` `EmailAdapter` are **Protocols only** — *"NOTHING in this repo can
  reach a phone"* (`sms.py:6-8`), *"NOTHING in this repo can reach a mailbox"*
  (`email.py:4`).
- **Entry:** organ 3 (`worker.py:1059-1062`: seam name *"adapter (the SMS seam — no
  provider exists at T0)"*; `main()` passes no adapter, `:1581-1583`, so organ 3 reports
  `unconfigured`); `POST /api/console/notices/{id}/approve` (`console_api.py:1656`;
  web `CaseRoom.tsx` hold-to-sign), `…/reject` (`:1748`), `…/withdraw` (`:1498`, no web),
  `…/resolve` (`:1568`), `…/instruction` (`:1880`, no web); `GET /n/{token}`;
  `POST /webhooks/email/events`; freeze `…/send-posture/freeze` + `/lift`.
- **Proof events:** `notice.drafted/approved/rejected/withdrawn/dispatched/resolved/
  expired/stale_escalated/corrected/updated/clarify_sent/addition_dispatched`,
  `delivery.state_changed/endpoint_suppressed/suppressed_shadow/resent_on_ambiguity/
  reconciled_send/post_gap_attested` (0002), `delivery.page_fetched` (0076),
  `delivery.release_refused` (0079), `restore_reach.opened/resolved` (0094/0095).
  Produced on the walked path: drafted, approved (HUMAN), dispatched, state_changed,
  page_fetched, resolved/expired, restore_reach.*; **not produced anywhere:**
  `resent_on_ambiguity` (forbidden by 0089's terminal `outcome_ambiguous`, map `:479-
  482`), `addition_dispatched`, `clarify_sent`, `suppressed_shadow`.
- **Witnesses:** integrated — `test_living_loop.py` (approve via route + session; beat 2
  arms, fences, drives `run_send` over `FakeWire` `:130-142`, sweeps, folds; freeze
  refusal; correction and confession), `test_full_loop_rehearsal.py` (approve route;
  `run_send` as a library call with a carrier refusal, a suppressed resident, a
  high-need mark; **does not cross `/webhooks/email/events` or `/n/{token}`**,
  `:100-106`); `test_walk_join.py` and `test_walking_skeleton.py` stop
  authorized-but-unsent. Isolation: `test_notify_dispatch.py` (17), `test_send_worker.py`
  (17), `test_cascade_wire.py` (12), `test_cascade_cancel.py` (crosses the email-events
  webhook), `test_send_deferral.py`, `test_restore_reach.py` (16), `test_lifecycle.py`
  (17), `test_notice_page.py`, `test_console_approve.py` (the three locks beside a route
  approval), `test_notify_token.py`, `test_epoch_hold.py`, `test_notice_templates.py`,
  `test_console_notices.py` (GATE_CHECK `notice-invariants`).
- **Failure paths (§5.6 `:778-817`, §5.6a `:850-862`, §5.8 table `:1365-1372`):**
  approver asleep → `notice.stale_escalated` — **handled**; freeze / expiry /
  withdrawal at the fence — **handled**; audience drift after signature — **absent in
  production** (reassess uncalled; sends go to the signed snapshot only, map `:433-
  441`); token revocation — **inert** (`issue_token` 0 production callers; §7); carrier
  refuses → `failed` + restore-reach task — **handled**; transport death →
  `outcome_ambiguous` — **handled at the moment**; reconciliation of
  `outcome_ambiguous` in the 15-minute window (`:801-816`) — **absent and schema-
  forbidden** (0089; `delivery.resent_on_ambiguity` has no producer); crash with rows in
  `sending` — **absent** (`mark_ambiguous` 0 callers; *"an unratified number"*,
  `worker.py:160-164`); expired claims reaper / dead-letter — **declared-absent**
  (`:165-171`); per-recipient channel failover — **partial** (cascade plans email only
  with an email adapter); a reach channel down → high-need human task — **handled**
  (seam-paged); unreached high-need → last-inch task — **handled**; SMS
  `carrier_delivered` — **absent** (no status-callback route; §7 route list); email
  bounce/complaint → demote/suppress — **handled** via the sandbox webhook; quiet hours
  and the Q-38 carve-out — **handled**; blast-radius cap — *not re-verified*.

### ⑧ Prove (and the card's own ending)

- **Performer:** stage — every act's `INSERT INTO spine.event_staging` in its own
  transaction (§5.7's atomicity law; `intake.py:1-3`, `route/apply.py:80`
  `commit_action`, `assign/store.py`, `send.py`); fold — `packages/spine/store/fold.py:179`
  `fold_staging` (organ 5 `worker.py:973` `_seal`, every beat; a human-act literal with
  no human is quarantined, `fold.py:82-107`); anchor — `packages/spine/store/anchor.py:122`
  `checkpoint_card` (Merkle leaves + one checkpoint carrying the root and the RFC-3161
  token; `sign(tsq_bytes) -> tsr_bytes` injected, `:129-133,159`; **only when `sign` is
  configured, and `main()` passes none**, `worker.py:979-985`, `:1581-1583`);
  `packages/spine/proof/tsa.py:35-41` names the two ruled authorities (DigiCert HTTP,
  Sectigo HTTPS; D-128 ruling 10) and its egress is *"the chartered act, run by a hand,
  never a gate"* (`:140`); export — `packages/spine/proof/export.py:59` `export_card`
  (refuses a tenant with no checkpoint at all, `:117-118`; a `card_id=NULL` system event
  fails COVERAGE, `:19-22`); verify — `packages/spine/proof/verify.py:143`
  `verify_export` (0 production callers; tests and the route round-trip only) and the
  standalone `verifier/verify_libration_export.py` (stdlib + openssl; layers canonical
  → chain → merkle → timestamp → coverage → head-with-`--head`, `verifier/README.md:30-
  36`). **The card's ending:** `packages/spine/verification.py:128` `attest_verification`
  (the ONLY producer of `verification.class_selected` → `verification.confirmed`;
  `resolve_verified`, `:259`); `resolve_pending_proof` and `seal_proof` (→
  `card.proof_finalized`) and `protect_complete` — **no production performer** (§7 grep:
  0 callers of any of `"guide"`, `"protect_complete"`, `"resolve_pending_proof"`,
  `"seal_proof"`, `"no_impact_determination"`, `impact_estimated_`).
- **Entry:** organ 5 every beat; `GET /api/console/cards/{id}/export`
  (`console_api.py:1387`; web `Ledger.tsx`); `GET …/ledger` (`:846`);
  `POST …/attest-verification` (`:3115`, **no web caller**); `POST …/corrections`
  (`:2411`), `…/confessions` (`:2515`) — **no web callers**.
- **Proof events:** `card.proof_finalized`, `card.merged`, `card.reopened`,
  `card.reterminalized`, `anchor.superseded`, `access.export_generated`,
  `access.export_superseded`, `access.holder_registered`, `retention.*` (all 0002) —
  **none produced** on main (§7 grep: `access.export_generated` appears only in the
  statespec, so the export route seals no event of its own; `checkpoint_card` writes
  rows to `spine.checkpoints`/`spine.card_merkle` (0002:241-251, 0007) and seals no
  event — anchoring is a row, not a chain event, on main). `verification.class_selected`,
  `verification.confirmed` (0002) — produced by attestation; `verification.ride_back_
  sent`, `verification.sample_sent`, `verification.unobtainable` (0002) — **no producer**
  (`verification.py:36-40`: the person-facing sends are *"arcs 4b/4c … whose words need
  the founder's seating act"*). Schema carries `tsa2_ref` and `institution_push_ref`
  (0002:248-250) — **no writer** (§5.7's two-TSA + institution-push law is
  schema-ready, code-absent).
- **Witnesses:** integrated — `test_walk_join.py:318-353` (fold → `checkpoint_card` with
  a **local test-TSA** built by `openssl` `:86-106` → `export_card` → file →
  `verify_export` against a pinned CA; a tampered `row_hash` fails at `chain`; asserts
  `notice.approved` by a human and a `workorder.*` literal in the verified chain);
  `test_full_loop_rehearsal.py` ⑩ (the export route then `verify_export`);
  `test_console_ledger.py` (route round-trip); `test_living_loop.py:961-975` (anchor
  cadence with `sign=lambda q: b"fake-token"`; *"never the token"*, `:61-64`);
  `test_third_party_verifier.py` (subprocess over a library-built export; five tamper
  families; AST proves no Libration import) — **never over a route-fetched export**
  (map `:850-853`). Isolation: `test_proof_chain.py`, `test_proof_merkle.py`,
  `test_proof_verify.py`, `test_proof_export.py`, `test_tsa_charter.py` (the real
  egress record: `evals/records/tsa/{digicert,sectigo}.tsr` are two GRANTED tokens over
  `sha256(fix_plan.md)`, 2026-08-25 — an egress witness, **not** a card checkpoint),
  `test_verification.py` (10), `test_human_act_actor.py`, `test_schema_immutability.py`.
- **Failure paths (§5.7 `:875-931`, §5.9 `:1495-1502`):** tamper (canonical, chain,
  merkle, timestamp, coverage) — **handled**; trailing-card deletion — handled only with
  `--head` pinned out of band — **handled/declared**; substituted blob behind an intact
  chain (salted commitment) — **absent** in both verifiers (map `:836-839`); poison
  staging row → quarantine + page — **handled**; a human act with no human — **refused
  at the fold**; nothing anchored → export refuses 404 — **handled by refusal**;
  terminal proof-finalization gate (*"EVERY terminal … requires the sealed per-card
  proof export generated and verifier-valid before the terminal commits"*, `:1495-
  1502`) — **absent** (`seal_proof` has no performer; no terminal is reachable);
  `resolved_pending_proof` guard — modelled (`model.py:296-308`) but its
  `obligations_met` clause is *"evaluated against a fiction and passes vacuously"* in
  every production write (`route/apply.py:94-95`; `lifecycle.py:52-64`); the two-TSA and
  institution-push legs — **absent**; witnessed checkpoint log — a Phase-3 activation
  constraint by ruling (18c, D-058; `ARCHITECTURE.md:1200-1208`), not a Phase-1 gap.

### 2.9 The step-by-step verdict, in one line each

① built and witnessed through the route (emergency arc split, SMS/queued dead ends) ·
② built; witnessed on a stub; the funded key is the founder's; at production latency a
human ratifies · ③ built and witnessed; F-010 (A) unbuilt; no clock on an unassigned
routed card · ④ **built and unreachable** (0 callers; the own-store close cannot reach
`work_done`, F-008 (A) unbuilt) · ⑤ built, witnessed through the route, never joined to
a loop witness · ⑥ built (five of six steps), protect track never advanced ·
⑦ built to the seam; **no adapter in the production worker**; email rows never minted ·
⑧ chain folds every beat; **never anchors in production**; attestation is the only
ending; `resolved` is unreachable.

## 3 · THE GAP LIST — origin/main against "one report through all eight steps, honestly, on a fictional campus"

### 3.1 The stand-in law — what an honest Phase-1 stand-in is allowed to be

The brief asks what canon permits as a stand-in at each seam. The record answers per
seam, in its own words:

- **CMMS.** `GROUNDWORK.md:210-211`: *"work order in our own store (CMMS adapter built to
  the contract, stubbed at the wire)"*. `workorder/stub.py:1-2` quotes that as its law
  and `:4` binds the stub's honesty: *"THE STUB CAN NEVER RETURN `Created`"*.
  `workorder/store.py:3-5`: *"For a Phase-1 campus there is no CMMS: this store IS the
  system of record"*. So `OwnStore` is the Phase-1 record and `StubbedVendor` the
  Phase-1 wire; neither is a fake — both are the ruled shape. **Class of stand-in:
  demonstrable** (it is the design, not a substitute).
- **SMS / email adapters.** The channel pivot, ruled 2026-08-07 (`fix_plan.md:9284-
  9330`, cited in code as *"the founder's channel pivot, 2026-08-05"*, `intake/
  intake.py:17-19`, 0078:3-5): ① *"SMS/MMS IS THE PRIMARY CHANNEL, BOTH DIRECTIONS …
  EMAIL IS THE FALLBACK (SES adapter still ships in slice 1); IN-APP is demand-driven"*;
  and its closing law `:9328-9330`: *"Everything to the SEAM is buildable now against
  local fake providers (the understand-client pattern), real wires landing as his items
  arrive."* Ruling 9 of 2026-09-03 (`exchange/RULINGS_2026-09-03.md:16`): *"THE WIRE —
  RULED: NO PROVIDER YET; THE PRE-PROVIDER REHEARSAL HARNESS MOVES TO RIGHT AFTER F-010
  (A) … every later arc lands on a rehearsed notices lane."* Ruling 5 (`:10`): *"nothing
  sends before a provider"*. The seam files say the same (`notify/sms.py:3-8`: the real
  adapter *"will be witnessed the understand-client way, against a local fake HTTP
  server"*). **Class of stand-in: a fake adapter behind the Protocol is the RULED
  Phase-1 path to the seam; it is "component evidence" of delivery-state honesty and
  never "demonstrable delivery"** — the founder's own routing document draws exactly
  that line (`exchange/FOUNDER-DECISIONS-2026-09-24.md:8-16`: *"Integrated behaviour on
  `main`"* versus *"Component evidence (fictional rehearsals, not on `main`)"*). What
  a fake wire CAN demonstrate under the floors: AC-2's *"Zero provider calls, zero
  dispatch records"* and AC-3's state law; what it cannot: AC-1's *"delivery states
  present in the export"* beyond `gateway_accepted` (an SMS row cannot reach
  `carrier_delivered` without a status callback route — §2 ⑦; email cannot exceed
  `dispatched` without a bounce/DLR event, `notify/email.py:9-18`).
- **The model.** The witnesses disclose the stub as a stub (`test_living_loop.py:58-60`:
  *"honest seals OF A STUB"*). The real provider needs the funded key: `worker.py:1522-
  1527` (*"when the founder's funded key lands beside them, THE ROUTED PROVIDER'S key env
  (`FIREWORKS_API_KEY` …)"*); paid runs are held (`evals/tranche/README.md:16-22`). The
  pivot's ④ ruled *"LIVE MODEL: YES, NOW, BUDGETED — … he sets the monthly ceiling +
  provides the key"* (`fix_plan.md:9306-9310`). **Class of stand-in: a stub pass is
  component evidence of the pipeline's sealing and gating; AC-1's *"at least one
  U-pipeline pass"* is ambiguous between a stub pass (letter) and a real-provider pass
  (spirit: *"cannot route around the AI"*, `GROUNDWORK.md:262-264`) — both readings
  recorded, the founder's to pick.**
- **The TSA.** `store/anchor.py:13-20`: *"REAL, not simulated (the founder's ruling). …
  In tests and a local-TSA deployment the signer is a LOCAL test-TSA (`openssl ts
  -reply`, a CA we control). PRODUCTION injects a signer that sends the query to a
  TRUSTED THIRD-PARTY / institutional TSA … which TSA is trusted is a FOUNDER/config
  choice, named here and never invented."* The authorities ARE ruled
  (`proof/tsa.py:3-9`, D-128 ruling 10: DigiCert and Sectigo) and one egress was
  chartered and performed by a hand (`:140`; the records under `evals/records/tsa/`).
  **Class of stand-in: a local test-TSA signer wired as the worker's `sign` is canon
  for a test and for "a local-TSA deployment"; it is demonstrable for the walk
  (`test_walk_join.py` already does it) and component evidence for AC-1's floor
  (*"verifier invoked as a separate process over only the export + public material"*
  holds with a local CA the skeptic pins). A production egress to the ruled pair on
  every beat is a founder/config act (§6).** Note the fake signer in the living loop
  (`sign=lambda q: b"fake-token"`, `:967`) witnesses cadence only and would fail
  `verify_export`'s timestamp layer — it is not a stand-in for the walk.
- **The campus.** `GROUNDWORK.md:206-207` *"on the synthetic campus"*; the seeded
  `meridian-ridge-graph/v0` (0032) carries the Aspen elevator routed to
  `seat-vertical-transport`; memberships are fixture-inserted (no migration seeds
  them, §7). **Fictional throughout is the law (floors law 6); no campus act is
  needed for the demonstration.**
- **The humans.** Every human act is a route behind `require_operator` with a seeded
  seat (0092; `dean-rivera`, `ops-lead`). **A fixture operator signing through the
  real route is the ruled shape** (`notify/draft.py:20-22`: *"A skeleton test drives
  the human half with a fixture human; the code keeps the gate real"*).

### 3.2 The gaps, classified

Classes: **(a)** buildable now on fictional data with no founder act · **(b)** covered
by a preserved `exchange/` packet (named, verdict, whether its bytes carry an approving
review) · **(c)** founder-gated (the exact act and where it is reserved) · **(d)**
external dependency. A gap can carry two classes (the mechanism vs a value or a merge).
"Landing" is a separate, uniform gate for every row: see G-0.

| # | Step · AC | The gap on `origin/main` | Canon that requires it | Class · the honest Phase-1 stand-in · packet |
|---|---|---|---|---|
| **G-0** | all · AC-8 | **No landing is lawful today.** Every landing waits on Q13 (`exchange/FORK_Q13_2026-09-24.md:17-20`: *"under the conservative reading, no hand can land anything until he rules"*); every migration after 0123 waits on P0's 0124 (ruling 44; `FOUNDER-DECISIONS-2026-09-24.md:29-36`); the campaign is PARKED (`exchange/checkpoint-2026-09-23/HANDOFF.md:3,104`: *"Resume only on the founder's continuation instruction"*). | `START_HERE.md` law 3; `exchange/THE_HANDOFF.md` §4 | **(c)** — three founder acts: the continuation instruction; the Q13 ruling (A/B/C); P0's owner landing 0124 (or a new ruling). Everything below can be BUILT and rehearsed under `exchange/` without them (workstreams map §(a) precondition); nothing below can reach `main` without them. |
| **G-1** | ④ · AC-1 | Nothing in a running process drafts a work order (`draft_work_order` 0 callers; organs 1 and 6 call only `assess_and_draft`). | `GROUNDWORK.md:210-211` (own store, stubbed wire); `ARCHITECTURE.md:293-296` (the projection lifecycle), `:307-309` (own store, same interface) | **(a)**. Stand-in: `OwnStore` — the Phase-1 record by law, not a fake. Packet: **none** (`FOUNDER-DECISIONS-2026-09-24.md:105`: *"No preserved packet covers either gap"*); the untracked `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` is a sibling's report-only design study (no bytes, no verdict). |
| **G-2** | ④ · AC-1 | The own-store close cannot reach `work_done`: `close_work_order` moves the projection only (`store.py:667-685`, *"the build takes neither"*); `record_poll` refuses a closed row (`:381-388`). | `ARCHITECTURE.md:361-364` (`work_done` before verification); **F-008 ruled (A) 2026-09-02** (`FORKS.md:396-400`; `RULINGS_2026-09-02.md:15`) | **(a) with the ruling in hand** — the program named it as its step 5 (`PROGRAM_2026-09-02.md:8,27`); it did not land. Stand-in: none needed (a typed cause is the ruled shape). Packet: none. |
| **G-3** | ③⑧ · AC-1 | The machine-routed card cannot be attested: the leaf is sealed nowhere on the chain (`verification.py:192-207`); F-010 (A) unbuilt (`route/apply.py`: no leaf). | **F-010 ruled (A) 2026-09-02** (`FORKS.md:525-536`) | **(a) with the ruling in hand**. Packet **(b)**: `exchange/verification-retained-ratification-2026-09-19/` — *"The machine-path policy is already ruled. No new founder choice is needed to implement it"* (`INVESTIGATION.md:5`); rehearsal 14/14 (`OUTCOME-run02.md`, workstreams M-7), *"qualifies fourteen fictional database contracts, not HTTP authority or activation"*; a `SOURCE-REVIEW.md` exists; its bytes are preserved, not landed. On the D-137 path a human ratification also cures it for one card (`triage/ratify.py:72`), so G-3 is off the minimal path if the demonstration ratifies. |
| **G-4** | ⑤ · AC-1 | No loop witness assigns or acknowledges; the acts exist (`assign_card`, `acknowledge`, routes, `Dispatch.tsx:557`). | `GROUNDWORK.md:211-212` *"manual assignment + ack/stale clocks"*; `ARCHITECTURE.md:350-357` | **(a)** — test wiring only: drive `POST …/assign` and `…/acknowledge` inside one loop witness. Stand-in: the seeded seats. Packet: `dispatch-tenant-unit-2026-09-15` etc. (workstreams C-3) — not needed for the demonstration. |
| **G-5** | ③⑤ · AC-1 (spirit) | A routed card nobody assigns has no clock (`escalation.py:110-111`; nothing reads the sealed `ack_deadline`). | `ARCHITECTURE.md:355-356` *"delay never becomes a quiet veto"*; §5.9 *"each transition clocked"* | **(a) for the arm; (c) for its NUMBER** — no policy row names a clock for `owner_assigned` (journey2-wiring §1.3, §2.8: *"its number is ratified nowhere"*). Not on the one-report minimal path (the demonstration assigns promptly); on the floors' path. Packet: none. |
| **G-6** | ⑥⑧ · AC-1 | The protect track never advances: `impact.assessed` is staged outside the statespec, `guide`/`impact_estimated_N`/`protect_complete` have no performer, and `obligations_met` is vacuous at every real write (`route/apply.py:91-100`; `lifecycle.py:52-64`). | `ARCHITECTURE.md:1462-1490` (the protect track and THE PROTECT-DISCHARGE LAW); `GROUNDWORK.md:255-257` (`protect_complete`) | **(a)** for the movers (`commit_action` reuse, §4); **(b)** partial: `exchange/terminal-hold-invariants-2026-09-15/` — guard v2 *"All 80 methods passed"*, both reviewers approve *"Bounded approval"* / *"SAFE TO LAND … not approval to deploy the guard by itself"*; state candidate 20/20; the record still calls the defect *"an explicit full-platform dependency"* (workstreams G-4). A DB guard is a **(c)** merge (*"Checker/safeguard changes remain his merge"*, workstreams §(b) row 19). Stand-in: none — the served/discharged predicate must be real. |
| **G-7** | ⑧ · AC-1 | `resolve_pending_proof` and `seal_proof` (→ `card.proof_finalized`) have no performer; the terminal proof-finalization gate (§5.9 `:1495-1502`) is unbuilt. | `ARCHITECTURE.md:1449-1451`, `:1495-1502`; `GROUNDWORK.md:255-259` | **(a)** — the actions and the literal are ratified (`model.py:296-308`, `REFINEMENT:776`); the export+verify already exist. Stand-in: the in-tree `verify_export` for the gate; the standalone verifier as the floor's separate process. Packet: the terminal-hold state candidate (G-6) touches the guard, not the performer. |
| **G-8** | ⑧ · AC-1 | The ride-back / sample sends (arcs 4b/4c) and the 72 h window → `closed_unverified` (4d) are unbuilt; `verification.ride_back_sent`/`sample_sent`/`unobtainable` have no producer; attestation records a weakening for the 30 person-facing leaves. | `ARCHITECTURE.md:361-376`; `GROUNDWORK.md:255-258` *"reporter-ride-back verification (not operator attestation)"*; **F-009 ruled (A)** (`FORKS.md:453-459`: the token link on `/n/{token}`) | **(a) for the mechanism**; **(c) for the words' status** — ruling 5 of 2026-09-03 (`RULINGS_2026-09-03.md:10`): *"THE SEATING DRAFTS … RATIFIED AS v0 NOW … Unblocks 4b, 4c, 4d"*, versus `THE_HANDOFF.md:392-395`: *"his ruling 5 … reads as having released it and this document's older text read as still waiting on it. **Ask; do not choose.**"* The v0 sentences (`exchange/SEATING_DRAFTS_2026-09-02.md`) reach no code on `main` (§7 grep). Stand-in: the fake adapter carries the ask; the `/n/{token}` page pattern is landed. Packet: none builds 4b/4c. **AC-1 ambiguity (ii) decides which class the demonstration's leaf needs** (elevator = `affected_sample`). |
| **G-9** | ⑦ · AC-1, AC-2 | `main()` passes no adapter (`worker.py:1581-1583`); organ 3 reports `unconfigured`; email rows are never minted (`send.py:475-478`). | Pivot ① (`fix_plan.md:9289-9293`); `ARCHITECTURE.md:780-783` | **(a)** for the ruled fake-adapter rehearsal (ruling 9; the seam Protocols exist; `FakeWire` exists in tests); **(c)+(d)** for the real wires: *"STILL NEEDED FROM HIS HAND … Twilio account + business details (TF verification) · … the SES fallback DOMAIN · the fallback WINDOW value"* (`fix_plan.md:9321-9327`; workstreams §(b) row 13 *"account/billing, privileged setup, secret seating"*). Packet: `dispatch-wire-boundary-2026-09-15` is a design only; C-1 full dispatch *"REFUSED"*. |
| **G-10** | ⑦ · AC-1 (both channels) | No `in_app` delivery path; `CASCADE_ORDER = ("sms","email")`. | `GROUNDWORK.md:214-218` (in-app inbox + SES) vs the pivot (in-app *"demand-driven"*) | **(c)** — a reading of AC-1's *"both Phase-1 channels"* against the pivot (§1.2 AC-1 ambiguity i). Not a build gap under reading B. |
| **G-11** | ⑦ · AC-2 | The type lock is not on the production send path; `issue_token` has 0 production callers. | `ARCHITECTURE.md:534-553` (AS BUILT: *"Reconciling this sentence's words with the symbols the tree carries is the founder's"*) | **(c)** — a canon-vs-tree reconciliation the AS BUILT note reserves. Engineering to mint and check a token at the fence is (a) once read; not on the minimal path. |
| **G-12** | ⑧ · AC-1 (anchor) | `main()` passes no `sign` (`worker.py:1581-1583`); production never anchors; the export refuses 404 (`export.py:117-118`). | `GROUNDWORK.md:218-220` (TSA anchoring + verifier); `ARCHITECTURE.md:905-908` (two TSAs, LTV, institution push) | **(a)** for a configured signer seam (a `--tsa-dir`/env-driven `local_tsa_signer`, `anchor.py:96`, or a `proof/tsa.py` adapter of the `sign(tsq)->tsr` shape); **(c)** for the production authority and CA pin (`anchor.py:19-20`; `tsa.py:140` *"the chartered act, run by a hand, never a gate"*; workstreams row 13 *"real TSA"*). Packet **(b)**: `exchange/member-system-proof-worker-2026-09-15/` — 24/24 with local fictional tokens; *"The CLI still supplies neither a production signer nor trust material"* (`README.md:20`); its schema/verifier change is *"a reserved safeguard enactment"* (workstreams E-1) — its bytes are approved for the bounded verifier recovery, not landed. |
| **G-13** | ② · AC-1 (*"≥1 U-pass"*), AC-6 | The mind is stubbed in every witness; the real provider needs the funded key; paid runs are held. | `GROUNDWORK.md:262-264`; pivot ④ (`fix_plan.md:9306-9310`) | **(c)+(d)** for a real pass (the key, the ceiling); **(a)** for the stubbed pass (component evidence). Packet **(b)**: `exchange/inference-whole-pass-2026-09-23/` — dispatch11 *"PASS CONFIRMED"* by an independent outcome audit (`candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md:149`); *"has not been imported, executed, applied to a database, tested, landed, or activated"* as a packet (`README.md:3-5`); establishes *"no worker behaviour, AC-5 timing, integration or provider qualification"* (`FOUNDER-DECISIONS:12-13`). |
| **G-14** | ② · — | At production latency the card lands (D-137) and a human ratifies through a route with **no web control** (`Storm.tsx:24`). | `ARCHITECTURE.md:1431-1432` (operator ratifies); the ratify route exists | **(a)** — the route suffices for the demonstration; a console control is AC-7 debt (the *triage* task). Packet: `ratification-*-2026-09-19` (workstreams M-7; fictional DB contracts). |
| **G-15** | ① · AC-4 | Emergency arc: SMS and queued-web dead ends; no retry ladder; SEC-5; no standing-approval artifact. | `ARCHITECTURE.md:1303-1345` | **(a)** — not on the one-report minimal path (a non-emergency ADA report); on AC-4's floor. Packet **(b)**: `r3-intake-engagement-2026-09-15` — workstreams A-4 marks the lane *"STOPPED"*. |
| **G-16** | ⑦ · AC-10 | Send-crash recovery unwired (`resume_send`, `mark_ambiguous` 0 callers; no reaper; `outcome_ambiguous` terminal in 0089; no reconcile). | `ARCHITECTURE.md:794-817`; `GROUNDWORK.md:298-300` | **(a)** for the wiring — ruling 7 of 2026-09-03 makes the threshold a **PROVISIONAL setting** (`RULINGS_2026-09-03.md:12`), so `worker.py:160-164`'s *"an unratified number"* is stale on `main`; **(c)** for the 0089 schema change (a migration → G-0) and the reconcile *"L6 widening"*. Packet **(b)**: `dispatch-recovery-implementation-2026-09-15` — *"Full dispatch remains REFUSED on the separate strict wire/event P0"* (v4 README; workstreams C-1). Not on the minimal path. |
| **G-17** | ⑧ · AC-12 | No blob-substitution check; `tsa2_ref`/`institution_push_ref` unwritten; no throughput run. | `ARCHITECTURE.md:899-908`; `GROUNDWORK.md:303-306` | **(a)** for the verifier check and the second signer; **(c)** merge (*"the E-1 schema/verifier is 'a reserved safeguard enactment'"*, workstreams row 19); **(c)+(d)** staging for throughput (law 4). Not on the minimal path. |
| **G-18** | ⑥ · AC-11, AC-14 | No recipient-resolution property suite; `reassess_notice` uncalled (magnitude guard leg). | `GROUNDWORK.md:301-302`, `:315-319` | **(a)**. Not on the minimal path. |
| **G-19** | ① · AC-16 | No elevation producer; no shield officer or backup seat; existence-scoping never engages. | `ARCHITECTURE.md:104-117`; `GROUNDWORK.md:339-347` | **(a)** for the producer (TRV-1 reconciler exists, 0 callers); **(d)** the officer and backup are the campus's registry entries (fictional seats can be seeded for the floor). Not on the minimal path. |
| **G-20** | all · AC-6, AC-7, AC-14 | The authored corpora: 824 cases (179 + 1 committed), 2,400 tripwire utterances (28 committed), the 72 AT-journey runs. | `GROUNDWORK.md:836-843` (§7e: *"the hand authors everything authorable … ONE hired professional accessibility auditor … hired native speakers"*) | **(a)** authoring (the hand's, by ruling); **(c)+(d)** the graded mind-runs (the key, the ceiling; `tranche/README.md:16-22`), the hired auditor and native speakers (workstreams row 17, *"Q12 (deferred) — People, access, review windows, procurement"*). |
| **G-21** | all · AC-5, AC-12, AC-15 | The timed/load floors need *"production-shaped staging"* (law 4) and a restore target; no deployment exists (Gate A *"STRUCTURALLY UN-APPLIABLE"*, `infra/README.md:3-6`). | `MERGED_FLOORS_PROPOSAL.md:38-40`; `GROUNDWORK.md:274`, `:303-306`, `:320-338` | **(c)+(d)** — Gate A's *"§II items + his go word"* (`infra/fargate.tf:2-4`; workstreams row 13). |
| **G-22** | ⑧ · AC-9, AC-13 | No as-of query; appeals are a table; no departed-member door; no shred producer. | `ARCHITECTURE.md:1730-1739`; `GROUNDWORK.md:295-297`, `:307-314` | **(a)** for AC-9 and the appeal producer (packets `member-appeal-workflow-2026-09-15` etc., workstreams A-7: *"no sealed-answer path yet"*); **(d)** member authentication for the doors. Not on the minimal path. |

### 3.3 What the demonstration does NOT need, said so it is not built by reflex

- A CMMS vendor, a Twilio number, an SES domain, a real TSA egress, a real campus, or an
  IdP — every one is a Phase-2 or founder/config item by canon (§3.1), and the Phase-1
  shapes (`OwnStore`, a fake adapter behind the Protocol, a local test-TSA, the seeded
  campus, local session login) are the ruled ones.
- New literals: every proof event the walk needs is already ratified (§2; journey2-wiring
  §2.3 reaches the same conclusion for the work-order and stale literals).
- New migrations for the minimal path: none is required by the mechanisms named in §4
  Tier D *(inference — each reuses existing tables; a migration would immediately meet
  G-0's 0124 block)*. The floors' path (G-16's 0089 change, G-6's DB guard, G-17's
  second-signer columns are already there) does touch schema.

## 4 · THE CRITICAL PATH

Two tiers, kept apart as the brief asks. **Tier D** is the dependency-ordered minimal
set that lets ONE fictional ADA/access-outage report traverse all eight steps under
honest fakes, with every stand-in one canon permits (§3.1). **Tier F** is what the
ratified floors additionally require for Phase 1's exit. Every size is an
order-of-magnitude estimate in files, functions and lines — *inference, marked once
here for the whole section* — never hours. Every mechanism named is one that exists on
`origin/main`; no new literal and, on Tier D, no new migration is proposed *(inference
at D-5: the ask-token, see there)*. Where a step sits on a founder ruling, the ruling is
named and not designed around.

### 4.1 Tier D — demonstrable end to end with honest fakes

**D-0 · The gate before any landing (class c).** G-0: the continuation instruction, the
Q13 ruling, P0's 0124. Nothing in D-1…D-10 needs them to be BUILT and rehearsed under
`exchange/` (that is how every 2026-09 packet was made); all of them need them to reach
`main`. Named first so the order below is not read as a landing order.

**D-1 · Pick the report and seat the fixture (class c for the pick; a for the fixture).**
Two lawful scenarios on the seeded campus, and AC-1's ambiguity (ii) chooses between
them:
- **(α) the Aspen elevator** — the golden case (`tests/golden/aspen_elevator.json`),
  leaf `access.vertical_transport`, `asset-elev-aspen-3 → seat-vertical-transport`
  (0032:133-134), verification class **`affected_sample`** (0005:215).
- **(β) the accessible-entrance opener** — `asset-opener-aspen-w → seat-doors-access`
  (0032:137), leaf `access.entrance`, class **`reporter_ride_back`** (0005:203) — the
  only shape that meets AC-1's words *"reporter-ride-back verification"* literally.

Fixture (no product change): three fictional residents in `spine.memberships` on the
affected space (the `test_walk_join.py:149-157` pattern), optionally one declared
dependency (`blocks_member`) so a `high_need` recipient exists; the seeded seats
`dean-rivera` (approver) and `ops-lead` (dispatcher/assignee). Files: the witness only.
**Collision named, not resolved:** the §6 phrase is *"one ADA/access-outage report"*;
the golden ADA case is (α); AC-1's class words fit only (β). His pick.

**D-2 · Draft the work order from the worker (G-1; class a).** In `worker.py` organs 1
and 6, immediately after a successful `route_card` returns an `Assignment`
(`worker.py:575-580`, `:911-930`), call `draft_work_order(conn, tenant_id=…,
card_id=…, port=OwnStore(conn, tenant_id))` (`workorder/store.py:168`, `:705`). Reuse:
the 0040 lease makes the call idempotent across beats (`store.py:175-179`) — the
asymmetry journey2-wiring §2.7 names — so a per-beat "draft what has no live work
order" organ is the safer shape than an inline call *(design choice for the maker; the
inline call is the smaller diff)*. Elevated cards never reach `Assignment` on the machine
path (`route/apply.py:304-332`), so the §5.0(iii) timing rule is not entered. Size: 1
file, 1 function or 2 call sites, ~30 LOC. Witness:
`test_living_loop.py::LivingLoop::test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`
gains: after beat 1, one `spine.work_orders` row at `linked` whose `their_ref` is its
own `wo_id`; `workorder.drafted`, `workorder.pushed`, `workorder.linked` folded on the
card in that order; beat 2 drafts nothing more (`in_flight` never surfaces as an
error). Add `test_workorder.py::test_the_BEAT_drafts_ONCE_per_routed_card_and_never_
twice` (two beats, one row, one `workorder.drafted`).

**D-3 · The own close finishes the work — F-008 (A) (G-2; class a, ruling in hand).**
`close_work_order` gains a typed `cause` from a closed set (the maker proposes; the
program's scrub note names `done / released / cancelled`, `PROGRAM_2026-09-02.md:27`);
a done-cause walks `resolve_start` (if at `acknowledged`) then `resolve_work_done`
through `commit_action` exactly as `record_poll` does (`store.py:463-477`); a release
walks nothing. Plus the human's door: `POST /api/console/work-orders/{wo_id}/close` on
`console_api.py` behind `require_operator`, sealing the SESSION's human as the actor
(the assign route's shape, `:2743-2775`) — the *"console close, AC-7 debt"*
`store.py:681` names. Size: 1 store function amended (~40 LOC), 1 route (~50 LOC), a
`CloseIn` model. Witness: `test_workorder.py::test_an_OWN_close_with_a_DONE_cause_walks_
resolve_work_done_and_a_RELEASE_walks_nothing` (tuple `('active','work_done')` after
done; unchanged after release; `workorder.closed{cause}` sealed; no `verification.*`
seal — witness 3's law) and `test_console_dispatch.py::test_the_CLOSE_route_seals_the_
SESSIONS_human_and_refuses_like_its_siblings` (401/404/409/422 legs). **Ruling
boundary:** F-008 (A) says *"our own `close_work_order` finishes the work with a TYPED
CAUSE"*; whether the closing actor must be a named human is not in the ruling's text —
the store today seals `system_job` (`store.py:701-702`); the route makes it a human. Say
so in the arc's banner rather than choose silently.

**D-4 · Assignment inside the witness (G-4; class a, test-only).** The loop witness
drives `POST /api/console/cards/{id}/assign` (assignee `ops-lead`, `ack_minutes` at
the ratified seed 30) and `POST …/assignments/{id}/acknowledge` as that seat, between
beat 1 and D-3's close. Assert: `assign.assigned` and `assign.acknowledged` fold as
HUMAN acts naming the two seats; resolve axis `acknowledged`; `ack_deadline` sealed.
Size: ~25 lines of test. No product change.

**D-5 · The verification ask and its answer — F-009 (A) (G-8; class a for the
mechanism, c for the words' status and for the migration).** Under (β): a
`verification_send` act mints the ride-back ask as a governed send class — its own lock
(`ARCHITECTURE.md:366-370`), template-bound to the v0 sentence for `access.entrance`
(`exchange/SEATING_DRAFTS_2026-09-02.md`, the `access.entrance` row), reporter-only
audience, sealed `verification.ride_back_sent` (0002) — and drives it through the
existing fence and `run_send` over the fake adapter; the page `GET /n/{token}` gains the
ask variant (F-009 (A): *"a page keyed by the token asks the leaf's ratified success
question with Yes / No"*) and a `POST` that seals `verification.confirmed` through
`commit_action("resolve_verified")` (the same edge `attest_verification` takes,
`verification.py:259`) — or the negative, which the ruling routes to the correction
machinery. Under (α): the same with the sample question and `verification.sample_sent`,
to a k-sample of the signed audience (`ARCHITECTURE.md:364-365`). **The ask-token
storage is the one place Tier D may need a migration** (F-009 (A)'s own cost line:
*"an additive ask-token table or column"*, `FORKS.md:435-436`); a maker who can carry
the ask on an existing token row avoids G-0's 0124 block, and a maker who cannot meets
it. Size: 1 new module (~150 LOC), 2 routes (~100 LOC), 1 template row, 0–1 migration.
Witnesses: `test_verification.py::test_a_RIDE_BACK_YES_on_the_token_link_seals_
confirmed_and_the_card_reaches_verified_resolved`; `…::test_a_ride_back_ask_is_a_
GOVERNED_send_and_is_REFUSED_without_its_lock` (AC-2's class extension: zero adapter
calls); `…::test_a_NO_answer_seals_the_negative_and_never_verified_resolved`.
**Founder items on this step, exactly:** (1) confirm ruling 5's v0 seating stands
(`THE_HANDOFF.md:392-395` *"Ask; do not choose"*); (2) AC-1 ambiguity (ii); (3) F-009
(A)'s page sentences are *"member-facing — your seating act"* (`FORKS.md:436-437`) —
covered by ruling 5 if it stands.

**D-6 · The protect track moves, and completion is real (G-6; class a; the DB guard is
c).** Two movers and one predicate: (i) after `assess_and_draft` stages
`impact.assessed`, advance `impact_assessing → impact_estimated → guiding` by the
statespec's own effects (`impact_estimated_{k}aud`, `guide`; `model.py:466-488`) — as
a compare-and-swap that seals nothing more, `walk.py:134-149`'s precedent (*"IT RIDES
THE PIPELINE'S ALREADY-SEALED EVENT; IT DOES NOT RE-SEAL"*); (ii) when
`lifecycle._end_notice` marks the audience `served` (`lifecycle.py:306-312`), or when
`discharge_audience` seals a discharge, evaluate THE PROTECT-DISCHARGE LAW against the
REAL `spine.audiences` rows and commit `protect_complete` when every ratified audience
is served or discharged — never on draft disposal (the FX-1 leg). This requires
`commit_action`'s guard to read real rows for these actions — `route/apply.py:91-100`
names the vacuity — so either hydrate `audiences`/`notices` into `CardState` for the
protect actions or evaluate the predicate in SQL beside a base-only CAS. Size: 2
functions (~80 LOC) in `notify/draft.py`/`lifecycle.py` or one `protect` organ; the
hydration ~30 LOC. Witnesses: `test_lifecycle.py::test_a_RESOLVED_notice_marks_its_
audience_SERVED_and_the_card_reaches_protect_complete`;
`test_lifecycle.py::test_REJECTING_every_draft_NEVER_completes_the_protect_track` (AC-1's
D-057 negative leg, red on any FX-1 re-mint); `test_console_holds.py` reads the moved
axis. The `terminal-hold-invariants-2026-09-15` guard candidate (approved bounded) is
the schema belt for the same law — its landing is *"his merge"* (workstreams §(b) row
19); Tier D does not need the belt to demonstrate, only to be safe at the floor.

**D-7 · The ending: `resolved_pending_proof` → `resolved` with the export verified
(G-7; class a).** A `terminal` organ after the chain organ (`worker.py:1065`): for each
card at `(active, verified_resolved, protect_complete)` with no in-flight notice and
`stale_pending = false` (read from rows, not the vacuous axis), commit
`resolve_pending_proof`; then `fold_staging` → `checkpoint_card` (D-8) → `export_card` →
`verify_export` (in-tree, `proof/verify.py:143`) against the configured CA; on GREEN
commit `seal_proof`, sealing `card.proof_finalized{checkpoint_id, export_sha256}`
(0002; `REFINEMENT:776`); on anything else hold visibly (§5.9 `:1499-1502`) and report
in the beat. Reuse: every function named exists; the route export already serves the
same bytes. Size: 1 organ (~90 LOC). Witnesses: a new
`test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_
THE_ROUTE_EXPORT` — asserts base `resolved`; `card.proof_finalized` folded and covered
by a checkpoint; `GET /api/console/cards/{id}/export` → file → `verifier/verify_
libration_export.py` as a **subprocess** with `--ca` the local CA and `--head` pinned
→ `GREEN` (closing the map's *"never over a route-fetched export"* gap, `:850-853`);
and the story-in-order check over the whole folded chain (the rehearsal's own device,
`test_full_loop_rehearsal.py:129-131`). Negative: a tampered checkpoint → the terminal
holds and `resolved` is never written.

**D-8 · Anchoring in the process entry (G-12; class a; the production authority c).**
`main()` assembles `sign` the way it assembles the mind: `SPINE_TSA_DIR` set →
`local_tsa_signer(dir)` (`store/anchor.py:96`) and `SPINE_TSA_CA` for D-7's verify;
unset → `unconfigured`, named in the boot line beside the other gaps (`worker.py:1532-
1535`). The ruled production pair (`proof/tsa.py:35-41`) is NOT wired here: its egress
is *"the chartered act, run by a hand, never a gate"* (`:140`) and *"which TSA is
trusted is a FOUNDER/config choice"* (`anchor.py:19-20`). Size: ~20 LOC in `main()`.
Witness: `test_living_loop.py::test_the_PROCESS_ENTRY_anchors_when_a_LOCAL_TSA_is_
configured` (a real token from the local test-TSA; `anchoring == "on"`; the export
verifies at the timestamp layer — the fake `b"fake-token"` signer must FAIL that layer,
proving the witness reads the token). Packet to reuse if landed: `member-system-proof-
worker-2026-09-15` (tenant-head checkpointer, 24/24) — not required for D-7's
per-card checkpoint.

**D-9 · Both channels through the fake wires (G-9; class a for the fakes).** Thread
`email_adapter` through `beat` → `_dispatch` → `run_send`/`release_deferred`
(`worker.py:748-778` passes only `adapter`); the witness passes `FakeWire()` and a
`FakeMail()` of `EmailAdapter`'s shape. `main()` stays `unconfigured` for both (honest;
ruling 5: *"nothing sends before a provider"*). Size: ~12 LOC product, ~20 lines of
test. Witness assertions in the story test: one `sms` row per person `gateway_accepted`
(the adapter's accept), one `email` row per person `dispatched` and never higher
(`email.py:9-18`), both channels' `delivery.state_changed` in the export; the
suppressed member (`NADIA`) withheld on both. Under AC-1 reading A this step is
`in_app` + email instead — G-10.

**D-10 · The one story, written as one test (class a).** Either extend
`test_living_loop.py`'s main incident or add `test_walking_skeleton_complete.py`
(discovered by `evals/statespec_shards.py`'s `test*.py` glob, `:140`, so it joins the
`spine-statespec` oracle row with no oracle edit). The eight steps, each on its side
of the line: ① `POST /api/reports` (member) → ② beat 1 (stubbed mind; if landed,
`POST …/ratify` by `dean-rivera` then beat 2 routes) → ③ routed to
`seat-doors-access`/`seat-vertical-transport` → ④ the beat drafts the work order
(D-2) → ⑤ assign + acknowledge (D-4) → the human closes with a done-cause (D-3) →
⑥ the beat's draft seals `impact.assessed` with 3 recipients → ⑦ `POST …/approve`
(hold-to-sign, `dean-rivera`) → beat arms, fences, drives both fake wires (D-9),
sweeps, folds → the ask (D-5) → the member answers Yes on the token page → ⑧ the
notice resolves (`POST …/notices/{id}/resolve`) → the audience is served, protect
completes (D-6) → the terminal organ finalizes and anchors (D-7, D-8) → the route
export → the standalone verifier. Assert every proof literal in §2's per-step list in
story order, every human act attributed to its seat, `resolved` reached, GREEN from a
separate process. Size: ~250 lines of test.

**Order of magnitude, Tier D:** product — 4 files touched (`worker.py`,
`workorder/store.py`, `notify/lifecycle.py` or `notify/draft.py`, `api/console_api.py`
+ `api/app.py` for the ask page) plus 1 new module (`verification_send.py`), ~8
functions, ~600 LOC; tests — 5 modules touched, ~10 new tests, ~500 lines; migrations —
0 or 1 (D-5). Dependency order: D-1 → D-2 → D-3 → D-4 → D-6 → D-9 → D-5 → D-8 → D-7 →
D-10 (D-4, D-6 and D-9 are independent of each other; D-5 needs D-9's wire; D-7 needs
D-6 and D-8). Nothing in Tier D touches a founder ruling except where named: F-008's
actor, F-009's words, AC-1's two readings, and G-0.

### 4.2 Tier F — what the floors additionally require (sizes in files and tests)

| Floor | What Tier D leaves unmet | Minimal additional set | Class · size |
|---|---|---|---|
| **AC-1** | 8 scenarios × ≥30 clean-seed runs, zero flakes, fresh tenant each; the D-057 and D-059 negative legs; the verifier as a separate process over *only* the export | A scenario generator over `reports[]` (ruling 22 of 2026-09-03 names the shape, `RULINGS_2026-09-03.md:39`) varying *"phrasing, location, dependency, shield direction, verification response"*; a runner that seeds a fresh tenant per run (`db_util` pattern) and records law-2's fields; the D-059 leg needs a `late_not_campus` performer (none on `main`, `fold.py:98-99`) | (a) + (c) for the run record's model metadata if a real pass is required · 1 harness module, 8 fixtures, 1 runner, ~3 tests · 30+ runs per gate |
| **AC-2** | 54 + 18 negatives; 200 × 2 race trials at the epoch; the type lock's place (G-11) | A parametrised matrix over the 9 mutations × 3 locks × 2 channels and the 6 classes × 3 locks; a two-thread race harness at `claim_for_send`/`proceed_to_wire` with a mid-claim revocation; the ride-back class joins the matrix | (a) for the matrices; (c) for G-11's reading · 2 test modules, ~90 generated cases + 400 trials |
| **AC-3** | the exhaustive ordered pair matrix per channel + 1,000 randomized sequences with 12 named conditions | A generator over the 0089 edge list per channel driving `_move` and `record_dlr`; the 12 sealed-lane conditions as mandatory members | (a) · 1 test module, ~4 tests, 3,000+ generated sequences |
| **AC-4** | ≈40 traces incl. merge-hold transfer, duplicate receipt, manual exhaustion, premature terminalization, desk failure; the FX-2 artifact leg; the SMS/queued dead ends | The SMS deflection path and the queued-web seal (G-15); the standing-approval artifact class (§5.8 `:1309-1331`) — a migration-bearing change; the retry ladder; a trace matrix | (a) engineering, (c) migration via G-0 and the ladder's Registry cadence values · 3 product files, 1 migration, 1 test module ~40 traces |
| **AC-5** | 200 timed runs in two modes on production-shaped staging | Gate A | (c)+(d) · no code beyond a load generator |
| **AC-6** | 824 cases + the grading law in CI | Author 645 more cases (824 − 179) per the sealed allocation; wire `run_evals.py`'s empty `CASES` (`:192-194`) or a corpus row; grade on a real provider | (a) authoring; (c)+(d) the graded runs (key, ceiling; *"held on his word"*) · 13→~40 corpus files, 1 oracle row |
| **AC-7** | 50-row matrix, 72 journey runs, 4 AT pairs, 6 profiles, CDC ≥ 90, one-bar profile; the missing console controls (ratify/route/attest/corrections/confessions) | The controls (5 web files); the task scripts; the audit | (a) controls; (c)+(d) the hired auditor and the founder's smoke passes (§7e) · ~5 web files, 24 scripts |
| **AC-8** | 24 meta-tests, the empty-list mutation, 1,440 injection cases; two waivers stand | An oracle meta-suite over `run_evals.py`; the injection corpus | (a) meta-tests; (c) lifting the two waivers (a deployment; a judgment surface) · 1 module, ~24 tests + corpus |
| **AC-9** | 1,000 histories, 5,024 matches, 24 probes, 23P01 leg | An as-of query layer over `spine.events`/mirrors and an independent reference model | (a) · 1 module, 1 generator, ~5 tests |
| **AC-10** | 3,000 kill iterations; reconcile-or-escalate in 15 min; the 100-race leg is met | Wire `resume_send`/`mark_ambiguous` (threshold as a PROVISIONAL setting per ruling 7), a claim reaper, a dead-letter; a migration reopening `outcome_ambiguous` (0089); a kill harness | (a) code; (c) the migration (G-0) and the reconcile widening · 3 product files, 1 migration, 1 harness, 12 boundaries × 250 |
| **AC-11** | 20 classes at 2,000 (24 today); a recipient-resolution suite | Raise `EXAMPLES_PER_PROPERTY` to the ratified 2,000 (`test_route_properties.py:47-50`; CI time is the cost); a property suite over `criteria/*` | (a) · 1 constant, 1 new module ~20 properties |
| **AC-12** | 2,000 ev/s × 60 min + contention; 342 tamper fixtures incl. blob substitution; two TSAs | The salted-commitment check in both verifiers; `tsa2_ref` writer; the fixture corpus; staging for throughput | (a) checks; (c) merge (*"reserved safeguard enactment"*); (c)+(d) staging · 2 verifier files, 1 anchor change, ~342 fixtures |
| **AC-13** | 120-case matrix; appeal producer; departed door; post-shred | A-7's appeal producer and route; member authentication; a shred producer | (a) producer; (d) member auth · several modules |
| **AC-14** | 12 lanes × 200; 30/30 model-down; 30/30 refusal routing; ≤10 % benign per lane; magnitude leg | Author 2,372 more utterances; a lane runner; a caller for `reassess_notice` | (a) authoring/code; (c)+(d) native review · corpus files, 1 runner, 1 caller |
| **AC-15** | 3 boundary interleavings × 11 perturbations × 16 assertions + 120 replays | Performers for merge, restore, shred, hold, tenant-exit (none on `main`); the harness | (a) very large; (c) merges/migrations · many modules |
| **AC-16** | registry-generated matrix; 100+100 elevation legs; retro-elevation; named backup; log scan | An elevation producer at route time (TRV-1 reconciler exists); shield-officer and backup seats; existence-scoping engaged (`app.reader_seat`) | (a) producer; (d) seats (fictional for the floor) · 3 product files, 1 test module |

**Order of magnitude, Tier F, in the record's own currency:** the two authored corpora
are the long pole the founder already sized (§7e: *"U-pipeline + the 824-case corpus
≈4 wk"*; the 2,400 utterances alongside); the crash matrix, the worst-night trace and
the timed floors are the three that cannot be finished without a migration landing
(G-0), a provider key, or staging (Gate A) respectively.

## 5 · WHAT "DEMONSTRABLE AGAINST ACCEPTANCE CRITERIA" WOULD CONSIST OF

The artefacts, exactly, for the Tier D demonstration — and the claims that would still
be unestablished after every one of them exists and is green.

### 5.1 The artefacts

1. **The story test, green under the `spine-statespec` oracle row.** The module of D-10
   is picked up by `evals/statespec_shards.py`'s `GLOB = "test*.py"` (`:140`) — it joins
   the row `("spine-statespec", "python3 evals/statespec_shards.py")`
   (`evals/run_evals.py:65`) with no oracle edit, runs in one of the six CI shards
   (`.github/workflows/ai-code-gates.yml:40-46`) against its own Docker PostgreSQL
   (`db_util.py:10-27`), and is what `scripts/land.sh:537` runs locally. Its
   assertions are §4 D-10's list: every §2 proof literal in story order, every human act
   attributed to its seeded seat, base `resolved`, and the standalone verifier's
   `GREEN` from a subprocess over the ROUTE-fetched export with `--ca` the local CA and
   `--head` pinned. The new unit witnesses of D-2, D-3, D-5, D-6, D-7, D-8 sit in the
   modules named there and join the same row.
2. **The unchanged rows still green:** `canon-pins` (`run_evals.py:46`; the floors pin
   `check_pins.py:28` untouched), `db-apply` (`:71`; unchanged unless D-5 lands a
   migration — then the harness must witness it), and the four wired GATE_CHECKS
   (`:124`, `:129`, `:140`, `:145`) — the new tests must keep `pii-lint` green, i.e.
   fictional register only (`example.edu`, `555-01xx`), which also means no
   ten-digit run beginning 2–9 in any committed record (`FOUNDER-DECISIONS-2026-09-24.md`
   item 4). The `web-tests` CI job is unaffected by Tier D (no web file changes).
3. **The oracle capture** at the landing commit: the full `python3 evals/run_evals.py`
   output, under `evidence/captures/` as the record files them (the convention the
   routing document cites, `evidence/captures/approval-review-oracle-cure-2026-09-14.txt`),
   naming every row and every GATE_CHECK executed or founder-waived.
4. **The run record**, law 2 of the floors (`MERGED_FLOORS_PROPOSAL.md:29-33`): code SHA,
   schema head (0123 or the D-5 migration), the release ids in force
   (`issue-taxonomy/v0`, `verification-map/v0`, `meridian-ridge-graph/v0`), the model
   metadata — **which is "stub" and must say so**, the seeds, UTC bounds, environment,
   raw counts, artifact hashes (the export file's sha256 and the checkpoint id).
5. **The maker's report** under `evidence/makers/` and **the door's report** under
   `evidence/doors/` (`START_HERE.md` "Where the evidence is": *"A door is a check, a
   maker's report is a claim"*), by different agents (law 1); for any unattended
   landing, the approving review of the door identity `libration-door` (ruling 4 of
   2026-09-08; `START_HERE.md` "Which role you hold").
6. **The landing itself** through `scripts/land.sh` (`exchange/THE_HANDOFF.md` §4), which
   G-0 blocks today.

### 5.2 What would still be an unestablished claim after all of that

- **That anything was delivered.** Both wires are fakes by the ruled Phase-1 shape; the
  export's delivery states stop at `gateway_accepted` (SMS) and `dispatched` (email).
  Real reach, DLR fidelity and the branded short domain are Phase-2/pilot facts
  (`GROUNDWORK.md:352-374`; `ARCHITECTURE.md:822-828`).
- **That the mind judged anything.** The U1–U8 seals are *"honest seals OF A STUB"*; a
  real-provider pass is held on the founder's key and ceiling (G-13). AC-6's grading
  law is untouched.
- **That the anchor binds against the company.** A local test-TSA proves the mechanism
  and the verifier; the ruled public authorities, the second TSA, LTV re-stamping and
  the institution push are unwired (G-12, G-17); the witnessed checkpoint log is a
  Phase-3 constraint by ruling (18c).
- **That the ending generalizes.** One path, one leaf, one campus — the rehearsal's own
  caveat (`test_full_loop_rehearsal.py:61-66`: *"would go green against a system that
  was correct on this path and wrong on every other"*). AC-1's 8 × ≥30 floor, its
  variation axes and both negative legs remain (Tier F).
- **That "where a person can be asked" is enforced.** The ask exists on a fake wire; the
  window (4d) and `closed_unverified` are unbuilt; attestation's weakening record
  remains the only enforcement of §5.4's second sentence (`verification.py:29-48`).
- **Every timed, load, crash, property, accessibility, appeal, shield and worst-night
  floor** (Tier F): unmet as before.
- **That the platform runs anywhere.** No deployment; the exit-drill waiver stands
  (`run_evals.py:175-183`); AC-8 is green by waiver, not by drill.
- **That the demonstration was run under the complete oracle** — until Q13 is ruled,
  every local oracle claim carries the conservative reading (`FORK_Q13_2026-09-24.md:
  17-20`).

## 6 · FOUNDER-GATED FLOORS — what cannot be met without a founder act or an external account

Each row names the AC (or part), the exact act, and where the record reserves it. The
twenty-row list in `evidence/maps/workstreams-2026-09-24.md` §(b) is the record's own
complete founder-gated table; the rows below are the subset that binds THIS map's
floors, with the AC-level specifics the table does not carry. **Nothing here is designed
around; each is named as the collision it is.**

| # | AC · part | The act | Where it is reserved |
|---|---|---|---|
| F-1 | all | The continuation instruction (PARK), the Q13 ruling, and P0's 0124 — the three gates on any landing | `exchange/checkpoint-2026-09-23/HANDOFF.md:3,104`; `exchange/FORK_Q13_2026-09-24.md:17-20`; `exchange/FOUNDER-DECISIONS-2026-09-24.md:29-36`; workstreams §(b) rows 1, 2, 18 |
| F-2 | AC-1 · *"both Phase-1 channels"* | Which pair AC-1 names after the pivot (in-app + SES per `GROUNDWORK.md:214-218`, or SMS + email per `fix_plan.md:9289-9293`) | The AC text is unedited (append-only); the pivot is his ruling; only he can say which the floor reads |
| F-3 | AC-1 · *"reporter-ride-back verification"* | Whether the traced ADA report must be a `reporter_ride_back` leaf (β) or an `affected_sample` leaf satisfies it (α) | `GROUNDWORK.md:255-258` vs `db/migrations/0005_releases.sql:203-218` (his D-058 map) |
| F-4 | AC-1 · the ask's words | Confirm that ruling 5 of 2026-09-03 (*"RATIFIED AS v0 NOW"*) stands for the ride-back and sample sentences | `exchange/RULINGS_2026-09-03.md:10`; `exchange/THE_HANDOFF.md:392-395` *"Ask; do not choose"*; `FORKS.md:436-437` (*"your seating act"*) |
| F-5 | AC-1 · *"≥ 1 U-pipeline pass"* · AC-6 · AC-14 (magnitude via reassess) | The funded provider key and the monthly ceiling (a real pass; the 824 graded runs) | `worker.py:1522-1527`; `evals/tranche/README.md:16-22` (*"held on his word"*); pivot ④ `fix_plan.md:9306-9310`; workstreams row 12/13 |
| F-6 | AC-1 · delivery states beyond accept · AC-3 (real DLR) · AC-4 (handoff sends) | Twilio account + toll-free verification; the SES fallback domain; the fallback window value | `fix_plan.md:9321-9327` (*"STILL NEEDED FROM HIS HAND … Twilio account + business details … the SES fallback DOMAIN · the fallback WINDOW value"*); `notify/sms.py:3-5`; `notify/email.py:4-6` |
| F-7 | AC-1 · the anchor · AC-12 · AC-15 (restore) | The production TSA choice and CA pin; the second authority; institution-held storage and the Object-Lock retention number; Gate A's §II items and go word | `store/anchor.py:16-20`; `proof/tsa.py:140`; `infra/README.md:3-6`; `infra/fargate.tf:2-4`; `infra/variables.tf` (*"NO default — structural"*, per the map `:928-929`); workstreams row 13 |
| F-8 | AC-2 · the type lock's place | Reconciling §5.6 lock 1's words with the tree (no `dispatch()`; the fence takes no token) | `ARCHITECTURE.md:537-553` (*"Reconciling this sentence's words with the symbols the tree carries is the founder's"*) |
| F-9 | AC-4 · the retry ladder and the standing artifact | The Registry-seeded contact cadence and ladder; the re-ratification cadence of the `emergency_handoff` artifact; SEC-5's limit value | `ARCHITECTURE.md:1309-1331` (*"Registry-seeded re-ratification cadence"*), `:1332-1340` (*"a Registry-seeded cadence"*); `intake/damper.py` header (SEC-5 open, per the map `:78-79`) |
| F-10 | AC-5 · AC-12 (throughput) · AC-15 (restore) | Production-shaped staging and a restore target: Gate A | `MERGED_FLOORS_PROPOSAL.md:38-40` (law 4); `run_evals.py:175-183` (exit-drill waiver: *"Lifts at the first environment"*) |
| F-11 | AC-7 · the manual depth | The hired professional accessibility auditor and the founder's own smoke passes; native speakers (AC-14's lanes); the console copy for any new control | `GROUNDWORK.md:836-843` (§7e, D-061); workstreams row 4 (D10: *"The initial authority/guard change remains a founder-reserved enactment and merge"*) and row 17 (Q12) |
| F-12 | AC-8 · the two waivers | `exit-drill` lifts at the first environment; `judgment-invariants` lifts in *"the act that builds that surface"* after the Judge-Agent charter | `run_evals.py:153-183`; `GROUNDWORK.md:397-401` (*"Judge-Agent charter written before any feature that judges a person"*) |
| F-13 | AC-10 · reconcile | The 0089 schema change (a migration — F-1) and the reconcile widening; the provisional settings' replacement by a provider's timeouts | `RULINGS_2026-09-03.md:12` (ruling 7, PROVISIONAL); the map `:568-569`; `notify/send.py` header per the map `:479-482` |
| F-14 | AC-12 · AC-13 · G-6's guard | Any schema/verifier/checker change is *"a reserved safeguard enactment"* / *"his merge"* | workstreams §(b) row 19; E-1's preparation README (quoted there) |
| F-15 | AC-13 · AC-16 | Member authentication beyond `unverified` (Q-36's tier word; SSO is Phase 2); the shield officer and named backup as tenant-registry entries; the TCR-1 predicate's ratification | 0078:10-15 (Q-36); `GROUNDWORK.md:352-353`; `ARCHITECTURE.md:120-125` (*"rides the lock agenda (§7b item 16) for ratification"* — whether item 16 was ruled at D-058 is §7's could-not-determine 6) |
| F-16 | AC-15 · every leg | Performers for merge, restore, shred, hold and tenant-exit touch migrations (F-1) and the retention/exit rulings the map lists (`:930-935`) | as cited |
| F-17 | the demonstration's leaf choice and the ADA phrase | D-1 (α)/(β) | `GROUNDWORK.md:206-207` vs F-3 |

Not founder-gated, said explicitly so it is not deferred by reflex: D-2, D-4, D-6's
movers, D-7, D-8's local-signer seam, D-9's fakes, AC-9, AC-11's example count, the
AC-3 matrix, the AC-2 matrices, the corpora's authoring, and the AC-16 producer.

## 7 · ACCOUNTING

### 7.1 Tip movement, disclosed

At the start (2026-09-23T21:01:54Z) HEAD was `d4cc1e36`; at the close
(2026-09-23T21:41:00Z) it was `43cfa832`. `origin/main` was `187deac9` at both
instants. Six commits landed in this worktree during the run (`1b90fe8f`, `c1bb123a`,
`d92be4c4`, `c5d0f55f`, `f07ce312`, `43cfa832`); `git diff --name-only d4cc1e36..43cfa832`
lists 15 paths, 10 under `exchange/` and 5 under `evidence/`, none elsewhere — the
brief's continue condition holds and no product-code claim above is affected. Three
consequences: (i) `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` was
read as a 180-line untracked file ending at its §2.11; commit `d92be4c4` names the
investigation "complete", so the committed version may carry sections this map did
not see; (ii) three evidence maps landed after this run began and were not read
(`evidence/maps/integration-order-2026-09-24.md`, `evidence/maps/authority-inventory-
2026-09-24.md`, and the "two-hands map" of `43cfa832`); (iii) the untracked set at the
close differs from the start (`integration-gap-2026-09-24.md` and a source12 outcome
audit appeared; the start's five untracked paths were committed). I opened none of the
new files.

### 7.2 What I could not determine

1. **Whether any test cited here passes at `187deac9`.** Nothing was run, by
   instruction. "Witnessed by X" means X exists on `origin/main` and asserts the
   property.
2. **Whether ruling 5 of 2026-09-03's v0 seating stands** for the ride-back and sample
   sentences. `exchange/RULINGS_2026-09-03.md:10` says ratified; `exchange/THE_HANDOFF.md:
   392-395` says *"Ask; do not choose."* Reported as F-4, not resolved.
3. **Whether §7b item 16 (the TCR-1 predicate's reach) was ruled at D-058.** D-058 ruled
   "every founder item"; I did not re-read item 16's disposition. Marked in F-15.
4. **The walled sheets' forks** (the sealed-vs-typed `ack_deadline`; the VOID word; the
   dispatcher lane's ⚑s) — reported only through the docstrings that cite them
   (`console_api.py:2758-2765`; `assign/store.py`, `console/dispatch_read.py` per the
   journey2-wiring investigation). `sheets/` was not opened.
5. **The quality and currency of the preserved packets.** I read lead documents and
   READMEs, and I relied on `evidence/maps/workstreams-2026-09-24.md`'s quoted verdicts
   for review outcomes (C-1, G-4, E-1, M-7). Whether any packet's bytes still apply
   over `187deac9` is `integration-order-2026-09-24.md`'s subject, which I did not read.
6. **Producers for `report.media_stored` and `notice.clarify_sent`** were not scanned
   by name; their absence in §2 is inferred from the absence of any media or clarify
   module in the origin/main inventory. Every other "no producer" in §2 was grepped.
7. **AC-1's two readings** (channels; the ride-back class) and **AC-5's two clocks** —
   the founder's, not mine.
8. **Whether the D-137 landing fires on the demonstration's own stub** — depends on the
   witness's stub latency against `BUDGETS["card_landing_seconds"] = 4.5`; the loop
   witnesses route without landing, so a confident stub does not land. At production
   latency it does (`triage/ratify.py:4-7`). Both paths are on the D-10 story.
9. **`late_not_campus`'s producer** — `store/fold.py:98-99` says *"has no producer at
   all"*; I did not re-verify beyond that file's own words.

### 7.3 Corrections — to the journey map, and to the code's own prose (reported, not edited)

- **Journey map, AC-10's CMMS-race sub-verdict (`:357-359`, "no race suite at the
  floor").** Wrong on `origin/main`: `packages/spine/tests/test_workorder.py:212`
  `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` drives 100 threads on one
  card (`:237-238`) and asserts one winner, 99 typed `in_flight` refusals, one row and
  one `workorder.drafted` seal (`:240-255`). AC-10's headline verdict (not met) stands
  on its kill-matrix and reconcile legs.
- **Journey map, J3 (f) and J4 (f) ("a value for `mark_ambiguous`'s threshold (an
  unratified number)").** Ruling 7 of 2026-09-03 (`exchange/RULINGS_2026-09-03.md:12`)
  makes `older_than_seconds`, the dead-letter ceiling and the page target *"PROVISIONAL
  SETTINGS, MARKED"*. The map reported `worker.py:160-164`'s words; those words are now
  stale against the rulings file. The wiring is still absent (G-16).
- **Journey map, J2 (f) ("the ride-back/sample send wording — needs the founder's
  seating act").** Ruling 5 of 2026-09-03 ratified the seating drafts as v0; the map did
  not carry the ruling. THE_HANDOFF's "ask" caveat is carried here (F-4).
- **`packages/spine/worker.py:160-164`** (*"an unratified number"*) and
  **`packages/spine/verification.py:36-40`** (*"whose words need the founder's seating
  act"*) are stale against `exchange/RULINGS_2026-09-03.md` rulings 7 and 5 — the code
  is `origin/main`'s and the rulings are `exchange/`'s; neither was edited.
- **`START_HERE.md`'s line cites into `scripts/land.sh`** (`:337`, `:373-374`, `:375`,
  `:436`) do not match `origin/main`: `command -v gh` is at `:480`, `npm --prefix web
  test` at `:535`, `python3 evals/run_evals.py` at `:537`. The sentences are true; the
  numbers drifted. Reported for the accountable hand.
- **`packages/spine/tests/test_walk_join.py:18-24`** still says the assignment hop is
  unwalked because `assign.*` is unratified (Q-18); 0084 ratified the pair on
  2026-08-09. The map already reports this (`:1044-1048`); repeated here because §2 ⑤
  relies on it.
- **My own §2 ①** cites the deflection writers `app.py:352`/`:395` from the map without
  re-verification; marked *(not re-verified)* in place.

### 7.4 Counts, each with its definition

- **HTTP route registrations: 48** — lines at column 0 matching `^@router\.(get|post)\(`
  in `packages/spine/api/console_api.py` (33) and `^@app\.(get|post)\(` in
  `packages/spine/api/app.py` (9), plus the nested SPA catch-all `@target.get(...)` at
  `app.py:1262` (1). Session routes (5) are not counted here; the map's 48 counts them
  and not the console health/stale reads it lists separately — the two totals agree by
  coincidence of method, not by identity: **this map's 48 = 33 + 9 + 1 + 5 session
  routes**, re-derived: `git show origin/main:packages/spine/api/session.py | grep -c
  '^@router\.\(get\|post\)'` was not run; the 5 is the map's number. Definition kept
  honest: 43 counted by me, 5 carried.
- **Test modules: 118** — files matching `packages/spine/tests/test_*.py` on
  `origin/main`.
- **Migrations: 123** — `db/migrations/*.sql` on `origin/main`, `0001_tenants_and_rls.sql`
  through `0123_the_second_ratification_names_the_first.sql`, gapless by
  `test_migrations.py`'s rule (not re-run).
- **Literals added after 0002: 15** — one per `INSERT INTO spine.event_literals` in
  0076 (1), 0079 (1), 0084 (2), 0094 (1), 0095 (1), 0102 (1), 0114 (1), 0120 (4), 0122
  (2), 0123 (1). 0002's own total was not counted (the code's own figures differ: "all
  75 literals", 0084 header; "88 closed literals", `assign/store.py:18`, the model's).
- **Production call lines, grep-based** (`(^|[^a-zA-Z_.])name\(` over
  `packages/spine/**/*.py` on `origin/main`, excluding `/tests/`, `def name(` lines and
  comment lines): `draft_work_order` 0 · `record_poll` 0 · `close_work_order` 0 ·
  `record_manual_entry` 0 · `abandon_draft` 0 · `resume_send` 0 · `mark_ambiguous` 0 ·
  `reassess_notice` 0 · `issue_token` 0 · `load_token` 0 · `verify_export` 0 ·
  `shred_envelope` 0 · `person_implicating` 0 · `checkpoint_card` 1
  (`worker.py:981`) · `export_card` 1 (`console_api.py:1466`) · `attest_verification` 1
  (`console_api.py:3169`) · `discharge_audience` 1 (`console_api.py:1372`). Statespec
  action callers by literal string (`"guide"`, `"protect_complete"`,
  `"resolve_pending_proof"`, `"seal_proof"`, `"no_impact_determination"`,
  `impact_estimated_`, `SET protect`): 0 outside `statespec/` and `walk.py:197`'s CAS.
  This scan sees neither dynamic dispatch nor calls from outside `packages/`; it agrees
  with the journey map's AST scan on every function both scanned.
- **Web fetch callers per console act** (grep of API path literals in
  `web/src/**/*.tsx`, non-test): assign 1 (`Dispatch.tsx:557`); acknowledge, reassign,
  acknowledge-on-behalf, approve, reject, resolve, discharge, handoff-confirmed,
  escalations/resolve, stale/resolve, pages/acknowledge, quarantine/readmit, freeze,
  lift, export, ledger, holds, notices, queue, dispatch, session ≥ 1 each; ratify,
  route, not-campus, withdraw, instruction, corrections, confessions,
  attest-verification: **0** (word matches in `Storm.tsx:24` and elsewhere are comments,
  not fetches).
- **Verification map: 12 `reporter_ride_back` · 18 `affected_sample` · 6
  `operator_attestation`** — the map's count of 0005 rows; I re-verified only the six
  `access.*` rows (2 ride-back, 4 sample).
- **`exchange/` top-level entries at read time: 188** — `ls exchange` in this worktree
  (HEAD + untracked), excluding `founder-lane`, `sealed-lane` and any `*DOSSIER*` name.
  **Workstreams: 39** — the routing document's figure (`FOUNDER-DECISIONS-2026-09-24.md:
  17`), not re-derived.
- **Tier D estimate: ~4 product files + 1 module, ~8 functions, ~600 LOC; ~5 test
  modules, ~10 tests, ~500 lines; 0–1 migration** — inference (§4).
- **Gaps: 23 rows (G-0…G-22)**; **founder-gated rows: 17 (F-1…F-17)**; **ACs: 16**,
  verdicts carried from the map unchanged (0 met · 8 partial · 8 not met) with one
  sub-verdict corrected (§7.3).

### 7.5 Files written by this run

In the repository: only `evidence/maps/skeleton-critical-path-2026-09-24.md` (this
file). In the session scratchpad
(`/private/tmp/claude-501/…/546409d0-…/scratchpad/`): `worker.py`, `model.py`,
`run_evals.py` — verbatim `git show origin/main:<path>` copies used for line-numbered
reads; no product code was imported or executed. No canon, product, test, git state or
configuration was changed. Walls held throughout (§ header).

*End of map. Every section above was appended in order; the run was not stopped.*
