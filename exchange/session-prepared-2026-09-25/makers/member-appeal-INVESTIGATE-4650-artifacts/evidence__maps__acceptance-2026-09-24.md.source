# The capability-to-acceptance map — the sixteen floors against `origin/main` (2026-09-24)

*Report-only investigator map (Claude Fable 5.1, worker id 4423). The plan of record under
ruling 73 of 2026-09-24 (`exchange/RULINGS_2026-09-24.md:462-497`: "Phase 1 is re-baselined
to the critical path, sized in landings, with the floors unchanged … the
capability-to-acceptance map, once published by the hand, is the plan of record and the date
bends to the gate"). Nothing in the product was run. This file is the ONLY file this run
writes; it is regenerated at every weekly sitting from the tree (decision brief §7.3).*

## Header — tip, date, method, the four kinds

- **Tip:** `origin/main` = `50e5fd614d1db998ca000f3cfd6c0d83505d6955` (`git fetch origin main`
  then `git rev-parse origin/main`, 2026-09-24; short `50e5fd61`, the expected value). Its
  commit: "doctrine: the sealed pair stops teaching a retired rule", 2026-09-24 04:01 IST.
  `git log --oneline 187deac9..origin/main` lists exactly two commits (`a7faaeee` records,
  `50e5fd61` doctrine); `git diff --stat 187deac9..origin/main` touches 6 files (`AGENTS.md`,
  `CLAUDE.md`, `exchange/PRESUMED_RULINGS.md`, `exchange/RULINGS_2026-09-23.md`,
  `fix_plan.md`, `session/HANDOFF_LOG.md`) and nothing under `packages/`, `web/`, `db/`,
  `evals/`, `verifier/`, `scripts/`, `infra/`. So the product bytes the sibling maps read at
  `187deac9` are byte-identical at `50e5fd61`; every product claim below was nevertheless
  re-read from `50e5fd61`.
- **Worktree at read time:** branch `claude/checkpoint-continuation-20260923`, HEAD
  `eb3cda7e` ("record: the founder's ruling 90 …"); `git status --short` showed two
  untracked paths, `exchange/EXECUTION-PLAN-2026-09-24.md` and `exchange/enacting-2026-09-24/`
  (the second only listed, not read). Not on `origin/main` (checked with `git cat-file -e`):
  `exchange/RULINGS_2026-09-24.md`, `exchange/SEATED_SENTENCES_2026-09-24.md`,
  `exchange/DECISION-BRIEF-2026-09-24.md`, `exchange/FOUNDER-DECISIONS-2026-09-24.md`, every
  `evidence/maps/*-2026-09-24.md`, `evidence/captures/approval-review-oracle-cure-2026-09-14.txt`,
  `db/migrations/0125_*` — the founder's rulings of today, the seated register and the maps
  are branch-only records until the records landing.
- **Method:** static reading only. `git show origin/main:<path>`, `git ls-tree -r origin/main`,
  and `git archive origin/main <paths> | tar -x` into the session scratchpad for `cat -n` and
  `grep` over the exact `50e5fd61` bytes. Production-caller counts are `grep -rn
  --include='*.py' -E "(^|[^a-zA-Z_.])<name>\("` over `packages/spine` excluding `/tests/`,
  `def <name>(` lines and comment lines (the skeleton map's definition; sees no dynamic
  dispatch). No test, oracle, container, scan, network call, `gh`, or product import. The
  floors are quoted from `exchange/MERGED_FLOORS_PROPOSAL.md` as `git show origin/main:` gives
  it — never from a map — and its sha256 (`7b3892ba…3532`, `shasum -a 256`) equals
  `evals/check_pins.py:28` `FLOORS_SHA256`, so the quoted floors are the pinned floors.
- **Walls held:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any
  `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, the vault — not opened, not listed. No key,
  no person-data; every number here is a count of fictional fixtures or of lines.
- **The four kinds** (the founder's routing document, `exchange/FOUNDER-DECISIONS-2026-09-24.md:5-20`,
  and the brief's §1): **preserved code** = bytes under `exchange/` on work branches, none
  on `main`; **component evidence** = a fictional rehearsal on one machine with an outcome
  report and a verdict word, establishing the exact bytes it ran and nothing about `main`;
  **integrated behaviour** = a production entry point on `origin/main` (a route, a worker
  organ, `main()`) plus a named test that exercises it; **platform completion** = every AC
  at its ratified floor + the full oracle + accepted by the founder at the gate — not reached.
- **Status words** (the journeys roll-up's definitions, kept, `evidence/maps/journeys-2026-09-24.md:952-958`):
  **MET** = the ratified floor is satisfied by production code plus a named test on
  `origin/main`; **PARTIAL** = the mechanism exists in production code with at least one
  witness but the floor is not reached or a named leg is absent; **NOT MET** = the core
  property has no production performer, or no witness.
- **Unit vocabulary:** `U0`–`U12` and `U-D10` are the integration-order map's units
  (`evidence/maps/integration-order-2026-09-24.md:610-648`); `N1`–`N20` are landing units
  named here where no U-number applies (each is one PR-sized change under ruling 89: green
  CI, one non-builder review, a declared basis, the build hand merges); `L0`–`L9` are the
  brief's lanes (§7.1) as the untracked execution plan carries them. **The standing gate on
  every landing:** ruling 63 settled Q13 (the scanner may read every tracked path by
  machine); P0's `0124` is still absent from `main` (`git ls-tree origin/main db/migrations/`
  ends at `0123_the_second_ratification_names_the_first.sql`; 123 files), so every unit that
  adds a migration lands after `U0`; migration numbers are the landing hand's under SR-3
  (ruling 88). Ruling 65's one-hand arrangement and the founder's sitting of 2026-09-24
  supersede the 2026-09-23 PARK as the rulings file records it (this map cannot establish
  the sitting itself; see accounting).
- **The eight steps and their performers on `50e5fd61`, in one line each** (re-verified
  `def` lines): ① `api/app.py:463` `create_report` → `intake/damper.py:736` `submit_report`
  → `intake/intake.py:36` `intake_report`; SMS `app.py:544`. ② `worker.py:508` `_understand`
  → `walk.py:19` `understand_and_route` → `understand/pipeline.py:1379` `run_pipeline`;
  human `triage/ratify.py:72` `ratify` via `console_api.py:1025`. ③ `route/apply.py:287`
  `route_card` → `route/resolve.py:146` `resolve`; human `console_api.py:1115`. ④
  `workorder/store.py:168` `draft_work_order` — **0 production callers**. ⑤
  `assign/store.py:197` `assign_card`, `:332` `acknowledge` via `console_api.py:2743`/`:2805`.
  ⑥ `notify/draft.py:56` `assess_and_draft` (five of six steps, `:6-10`). ⑦
  `notify/compose.py:558` `record_approval` via `console_api.py:1656`; `worker.py:748`
  `_dispatch` → `notify/send.py:469` `run_send` over an adapter `main()` never passes
  (`worker.py:1581-1583`). ⑧ `store/fold.py:179` `fold_staging` every beat (`worker.py:973`);
  `store/anchor.py:122` `checkpoint_card` only `if sign is not None` (`worker.py:979-985`);
  `proof/export.py:59` `export_card` via `console_api.py:1387`; `verification.py:128`
  `attest_verification` via `console_api.py:3115` is the only production ending.

## 1 · The sixteen rows

| AC | The floor, verbatim (short) · `exchange/MERGED_FLOORS_PROPOSAL.md:line` (criterion `GROUNDWORK.md:line`) | Status today on `origin/main` `50e5fd61` — and the one sentence of integrated behaviour that justifies it | Tests and runs that witness it today (paths; runs = outcome report path + verdict word) | What is owed, as landing units, in order | Founder-gated (ruling / F-item) | First landing that moves the row |
|---|---|---|---|---|---|---|
| **AC-1** | *"8 distinct scenarios (variation) × clean-seed repetition to ≥30 total runs, zero flakes; fresh-tenant seeding; verifier invoked as a separate process over only the export + public material. PLUS the D-057 negative leg … and the D-059 extension leg"* — `:53` (criterion `:255-268`: `resolved` + `protect_complete`, ≥1 U-pass, *"both Phase-1 channels"*, *"reporter-ride-back verification (not operator attestation)"*) | **NOT MET.** No process on `main` can carry a card to `resolved`: the worker's `main()` assembles no adapter and no signer (`worker.py:1581-1583`; organ 3's seam reads *"no provider exists at T0"*, `:1062`; anchoring is `"unconfigured"` unless `sign` is injected, `:979-985`), `draft_work_order` has 0 production callers (`workorder/store.py:681-682` says so of `close_work_order` too), the protect track is never moved out of `impact_assessing` (`impact.assessed` is staged by `draft.py` outside `commit_action`; `guide`/`protect_complete`/`resolve_pending_proof`/`seal_proof` have 0 callers outside `statespec/`), and the only resolve ending is a named operator's attestation (`verification.py:123-125` `FLOOR_CLASS = "operator_attestation"`; the ride-back sends are *"arcs 4b/4c … whose words need the founder's seating act"*, `:36-38`). | Integrated, on stubs: `packages/spine/tests/test_living_loop.py::test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (`:625`; stubbed mind `:58-60`, `FakeWire` `:130-142`, fake signer `:961-976`), `test_full_loop_rehearsal.py::test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (`:540`; never crosses `/webhooks/email/events` or `/n/{token}`, `:100-106`), `test_walk_join.py` (`:1`; local test-TSA `:86-106`, fold → `checkpoint_card` → `export_card` → `verify_export`, tampered `row_hash` fails at `chain`, `:318-355`; assignment hop *"NOT WALKED"* `:18-24`), `test_walking_skeleton.py` (5 tests, authorized-but-unsent). Library chain to `verified_resolved` by attestation: `test_verification.py:351`. Model-level D-057 leg only: `test_statespec.py:102,107` (`withdraw`/`reject` *never completes protect*). Standalone verifier: `test_third_party_verifier.py` (10 tests; five tamper families; `imports NO libration code`). **Runs:** `exchange/verification-retained-ratification-2026-09-19/rehearsal/OUTCOME-run02.md:5` — *"PASS for the fourteen exact fictional PostgreSQL contracts"*; `exchange/member-system-proof-worker-2026-09-15/README.md:20` — *"passed 24/24 methods"* (local fictional tokens; *"neither a production signer nor trust material"*, `:18`); `exchange/terminal-hold-invariants-2026-09-15/guard-candidate/v2/README.md:29` — *"All 80 methods passed"* (maker's run; reviewer-two ran 8, `reviewer-two/independent-review.md:32`); `evals/records/tsa/DIGEST.txt` — *"Status: Granted."* (two real tokens over `sha256(fix_plan.md)`, an egress witness, not a card anchor). No run anywhere reaches `resolved`. | `U11a` the ninth organ `_draft_work_orders` (`OwnStore`; elevated withheld and counted, ruling 75) → `U11b` the fourth stale arm on the sealed `ack_deadline` (ruling 74) → `U11c` F-008 (A): `close_work_order` takes a typed cause and walks `resolve_work_done`; console close route → `U11d` protect-track movers (`impact_estimated_{k}`, `guide`) + the real served/discharged predicate for `protect_complete` (FX-1 leg red on draft disposal) → `N2` both fake wires threaded (`email_adapter` through `beat → _dispatch → run_send`; ruling 71) → `N3` the ride-back ask as a governed send class on `/n/{token}` with the seated §1 sentences (F-009 (A); rulings 76, 90; 0–1 migration for the ask token) → `N1` `main()` assembles a local TSA signer from env (`store/anchor.py:96` `local_tsa_signer`) → `U11e` the terminal organ: `resolve_pending_proof` → fold → checkpoint → route export → in-tree `verify_export` → `seal_proof` (`card.proof_finalized`) → `N4` the one story test on the entrance opener (β, ruling 76) with assign/acknowledge driven through the routes, GREEN from the standalone verifier as a subprocess over the ROUTE export → **Tier F:** `N4b` the scenario generator over `reports[]` (ruling 22 of 2026-09-03) + fresh-tenant runner + law-2 run record + the D-059 `late_not_campus` performer (`fold.py:98-99`: *"has no producer at all"*) | Closed today: F-2 by **71** (SMS + email), F-3/F-17 by **76** (β walks), F-4 by **90** (words seated; his strike-and-amend stands, **69**). Still his: the funded key + ceiling for a real U-pass (F-5, no ruling today; `worker.py:1522-1527`); real reach (F-6: SES domain this week by him, Twilio at the pilot shape — **85**); the production TSA and CA pin (F-7; `anchor.py:19-20`); P0's `0124` before any migration (`U0`, **65**). | `U11a` (L2; the plan says a maker is on it now — a claim this map did not verify). |
| **AC-2** | *"the 9-mutation × 3-lock × 2-channel matrix (54) AND the 6-send-class × 3-lock matrix (18 …) + 200×2 race trials binding to the AUTHORIZATION EPOCH (D-057). Zero provider calls, zero dispatch records, on every one"* — `:54` (criterion `:269-270`) | **PARTIAL.** The schema and worker locks are on the production send path — `notify/dispatch.py:700` `claim_for_send` pins the epoch inside the claim and `:734` `proceed_to_wire` compares-and-proceeds *"INSIDE the claim"* (`:736-743`); `notices.approval_id` and the insert-only approvals (`0006:190`) are the schema lock — but the type lock binds only the `ApprovalToken` constructor (`notify/token.py:11-17`, its stated bypass ceiling) and `issue_token`/`load_token` have 0 production callers, and no matrix or race harness exists. | `test_console_approve.py` (12; hold-to-sign via the route), `test_notify_dispatch.py` (17), `test_epoch_hold.py` (10; `test_RESUME_verifies_the_epoch_too` `:270`), `test_revoked_during_hold.py` (7), `test_stop_during_hold.py` (7), `test_notify_token.py` (20), `test_walking_skeleton.py::test_THE_MACHINE_NEVER_APPROVES_ITS_OWN_DRAFT` (`:215`), `test_send_classes.py` (1), `test_console_notices.py` (16; the wired `notice-invariants` GATE_CHECK, `evals/run_evals.py:124`). **Runs:** `exchange/dispatch-recovery-implementation-2026-09-15/v4/reviewer-two/REPORT.md:60` — *"FULL DISPATCH: NOT SAFE TO LAND"* (the strict wire/event race, refused); `evidence/captures/approval-review-oracle-cure-2026-09-14.txt` (branch-only) — `RESULT: RED` on the D10 guard for G-1, the approval-integrity cure (`integration-order §1.2`). | `U-D10` D10 v3 guard (first instrument landing under 64; ruling 70) → `U0` P0 → `U1` G-1 + its refusal-wording successor (`0125` renumbered at landing) → `N5` the type check on the send path once his lock-1 line lands (ruling 77: the fence at `claim_for_send`/`proceed_to_wire` is lock 1) → `N3` (the ride-back class joins the send classes) → `N6` the two parametrised matrices (54 + 18) and a two-thread race harness at `claim_for_send`/`proceed_to_wire` with mid-claim revocation, 200 × 2 channels, asserting zero adapter calls and zero delivery rows → `U12` the coordinated wire/event candidate (durable intent, fenced second transaction, truthful dispatch fact; L5) | F-8 closed by **77**, but its one line rides in **his enacting commit (66)** — not on `main` at `50e5fd61` (`ARCHITECTURE.md:535-552` unchanged). D10's enactment: **70**. P0: **65**. | `U-D10` (L3), then `U1`; `N5` the day his line is on `main`. |
| **AC-3** | *"exhaustive pair matrix + 1,000 sequences/channel … with the sealed lane's 12 named per-channel conditions asserted as mandatory members"* — `:55` (criterion `:271`) | **PARTIAL.** Every delivery move on `main` passes the schema trigger `spine.delivery_moves_are_lawful()` (defined `0070:55`, last redefined `0089:81`; `0089:144-150` makes `outcome_ambiguous` terminal) under the `delivery_honesty_ceiling` CHECK (`0006:124`), driven by `notify/send.py::_move` and `:1336` `record_dlr`; no test enumerates the ordered pair matrix or randomises sequences (`grep -rl 'product(' packages/spine/tests/` → none). | `test_send_worker.py` (17; `test_a_TRANSPORT_DEATH_is_outcome_ambiguous` `:308`), `test_cascade_wire.py` (12), `test_cascade.py` (14), `test_cascade_cancel.py` (20; crosses `/webhooks/email/events`), `test_channel_suppressions.py` (13), `test_notice_page.py` (18; the `/n/{token}` proxy fact, `app.py:799-809`), `test_send_deferral.py` (9). **Runs:** none beyond the oracle's own rows. | `N2` (email rows exist only when an `email_adapter` is supplied, `send.py:475-478`) → `N7` a generator over the `0089` edge list per channel driving `_move` and `record_dlr` through every ordered pair and 1,000 seeded sequences per channel, with the 12 sealed-lane conditions as named members → real DLR fidelity is Phase-2/pilot (`email.py:9-18`) | Real carrier states (F-6, **85**): the SMS `carrier_delivered` rung needs a status-callback route and a provider; not needed for the matrix. | `N2` (L4), then `N7`. |
| **AC-4** | *"The product matrix (32) PLUS the sealed obligations … (merge hold transfer · duplicate handoff receipt · manual-path exhaustion · premature terminalization · safety-desk failure) PLUS the D-057 paired leg: fires within seed clock AND seals a valid standing-artifact reference (FX-2). ≈40 traces, all mandatory"* — `:56` (criterion `:272-273`) | **PARTIAL.** A web-admitted tripwire report is deflected and sealed by `POST /api/reports/{id}/deflection-rendered` (`app.py:304`; `redirect.deflection_sealed` `:352`, `redirect.contact_attempted` `:395`) and only a named human's `POST …/handoff-confirmed` (`console_api.py:994` → `triage/release.py:30` `confirm_handoff`) releases the hold; there is no SMS deflection route (`app.py` registers 9 routes, none for SMS deflection), no retry ladder (`app.py:373-380`: the cadence *"and the clock"* are named, not built), SEC-5 is open (`intake/damper.py:34`), and no `emergency_handoff` standing artifact is written anywhere. | `test_overlay_release.py` (8; *"the first emergency card ever to terminate"*, `:1-9`), `test_intake_interstitial.py` (4), `test_intake.py` (18), `test_sms_inbound.py` (10), `test_api.py` (20), `test_damper.py` (60), `test_console_escalations.py` (20). **Runs:** `evals/records/door-the-loop-closes-2026-08-30.md:16` — *"THE VERDICT: CONFIRM"* (the M5a release, a door record on `main`). | `N8a` the SMS deflection path and the queued-web seal (the `contact_attempted` writer for non-web admissions) → `N8b` the retry ladder on a PROVISIONAL cadence (ruling 72; `exchange/PROVISIONAL_SETTINGS.md`) + SEC-5's limit as a provisional setting → `N8c` the `emergency_handoff` standing-artifact class (a migration, after `U0`) with its re-ratification cadence provisional → `N8d` the ≈40-trace matrix (8 phases × 4 outcomes + the five sealed obligations + the FX-2 leg) | F-9's NUMBERS are the hand's under **72** (provisional, ratified weekly); the artifact's migration waits on `U0` (**65**); the safety-desk ladder's named contacts are a tenant-registry fact (fictional seats suffice for the floor, law 6). | `N8a` (after L2; no founder act). |
| **AC-5** | *"200 runs in the founder lane's two modes (onset begins breaker-CLOSED per D-055 canon) with the sealed lane's five failure shapes distributed across both modes; ≤5.0s maximum per report (the promise is to the individual), p95 reported, zero silent loss, zero ordering inversion of tripwire/LEP priority"* — `:57` (criterion `:274`) | **PARTIAL.** The landing mechanism is production code — `run_pipeline` (`understand/pipeline.py:1379`) lands a card for a human under `BUDGETS["card_landing_seconds"] = 4.5` (`:107`, D-135) and `_land_for_a_human` (`:1423`) with the durable breaker (`test_provider_health.py`); the raw row is with the operator from intake (`console.queue`), and the pipeline pass starts on a beat of up to `BEAT_SECONDS = 30` (`worker.py:285`); the floor's 200 timed runs on production-shaped staging (law 4, `:38-40`) have never been run. | `test_pipeline.py` (83; `test_AC5s_TRANSITION_SHAPE_is_UNDER_the_floor_since_D135` `:452`, `test_a_DEGRADED_run_lands_the_card_in_triage_review` `:2286`, `test_a_hung_call_is_abandoned_inside_the_FIRST_PROGRESS_budget` `:750`), `test_provider_health.py` (5), `test_living_loop.py::test_the_workers_BREAKER_is_the_DURABLE_one_and_has_no_fallback` (`:1489`), `test_spend.py` (11). **Runs:** `exchange/inference-whole-pass-2026-09-23/monitoring-wait-source11-v1/OUTCOME-run01.md:5` — *"FAILED. Source11 is not qualified by this worker run"* (pipeline span 21.677 s); `evidence/maps/worker-latency-analysis-2026-09-24.md:304-306` — 4.406 s PASS at 0.7 ms loopback RTT vs 21.677 s FAIL at 7.8 ms (recomputed from saved records); `exchange/inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md:149` — *"PASS CONFIRMED"* (dispatch11 bytes; establishes no timing); `evals/records/dag-probe-2026-08-26-023438.json` — Fireworks p50 759 ms, 30/30 measured (the D-135 basis for 6.0 s, `pipeline.py:83-90`). | `U0` → `U10` the inference lane ported onto the whole-file worker (candidate03 finalization, Q5 unit, publication recovery) → `N9a` one whole-journey cohort on current source with the host's latency state recorded per run → `N9b` the AC-5 campaign: 200 runs, onset + open-breaker modes, five failure shapes, ≤5.0 s max, p95, zero loss, zero inversion — on production-shaped staging with a separate load generator | The two clocks (intake landing vs pass landing) are an ambiguity the founder has not ruled (skeleton map §1.2 AC-5; not put to him today). Staging is Gate A (F-10; **85** keeps AWS/ECS in Phase 2), so the timed floor cannot be met on this machine under law 4. Q5's enactment (U10; answer 34). | `U10` (L6, after `U0`, item 1 and Q5); the campaign only when a staging environment exists. |
| **AC-6** | *"824 (sealed allocation) AS THE CORPUS + the founder lane's GRADING LAW (100% on hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro on adjudicated outputs; no stratum below 90%; Wilson intervals + raw confusion matrices; ≥25% adversarial; language floors)"* — `:58` (criterion `:275`) | **NOT MET.** The oracle's scored layer is empty — `evals/run_evals.py:192-194` `CASES = [ ]` — and the only graded real-provider run is a held record: 13 corpus files under `packages/spine/tests/corpus/` carry 179 cases (sum of top-level JSON objects per file: 8+12+6+3+28+21+6+21+10+10+24+18+12) plus 1 golden (`packages/spine/tests/golden/aspen_elevator.json`), validated for shape in CI but graded against no model; paid runs are *"HELD on the founder's §5.1 fork (D-104)"* (`evals/tranche/README.md:16-22`). | `test_corpus.py` (53; the cases' shape, not the mind), `test_replay.py` (11; the golden transcript replayed in CI — a mechanism at n = 1), `test_understand.py` (35; the wired `action-plane-typed` GATE_CHECK, `run_evals.py:129`), `test_prompts.py` (42), `test_openai_adapter.py` (27), `test_client.py` (28). **Runs:** `evals/records/the-62-final.json` — `ran_at 2026-08-26`, `cases_run 59`, `passed 12`, `spend_total_usd 2.28` (a real-provider tranche, stopped and held; stratum semantics not read here); `evals/records/the-47-split-2026-08-28.md`. | `N10a` author the remaining 645 cases per the sealed allocation (728 U-step + 96 composer) — fictional register only → `N10b` wire the golden set into `CASES` (or a corpus row) with the grading law's arithmetic (Wilson intervals, confusion matrices, per-stratum floors) so a stratum below floor reds the oracle → `N10c` the graded runs on the real provider (held) | The funded key and monthly ceiling (F-5; pivot ④; not ruled today); Q11 hidden-evaluation custody stays deferred (**84**); AC-6 stays at 824 (**73** declined the 240 narrowing). | `N10b` (L8) — the mechanism can land before any authored case; `N10a` authoring runs beside it. |
| **AC-7** | *"the 50-row matrix, exhaustive automated scans, 24 journeys × 3 modalities (72 runs), all 4 AT pairs, 6 degraded profiles — PLUS the CDC Clear Communication Index ≥90 on every outbound template and the one-bar network profile"* — `:59` (criterion `:276-287`: task completion keyboard-only AND by screen reader for eight named tasks) | **NOT MET.** The automatable layer exists on both surfaces and says of itself *"THIS FILE DOES NOT CLAIM AC-7 IS MET, AND CANNOT"* (`web/src/a11y.test.tsx:11`); three of the eight named tasks have no console control at all — ratify, route, not-campus, attest-verification, corrections and confessions have API doors and 0 web fetches (`grep` of the path literals over `web/src/**/*.tsx`; `Storm.tsx:24-27` *"READ-ONLY, deliberately"*), so the *triage*, *route/assign* and *correction* scripts cannot be walked by anyone. | `web/src/a11y.test.tsx` (12 `it(`), the nine console witnesses (`CaseRoom` 55, `ConsoleShell` 31, `Quarantine` 26, `Dispatch` 24, `Escalations` 23, `Holds` 23, `Ledger` 19, `Storm` 11, `reason` 7 — counted `^\s*(it|test)\(`), `test_readability_floor.py` (4; CDC ≥ 90 measured on shipped templates), `test_member_surface_floor.py` (5; the standing 911 line), `test_notice_templates.py` (47), `test_console_panel_sentences.py` (16; the D10 guard's subject). **Runs:** none — no audit, no AT run, no one-bar profile. | `U-D10` → `U3` console server composition (0126–0128) → `U4` tenant transaction units → `U5` the web console tip (Q6 question first) → `N11a` the missing controls (ratify · route · not-campus · attest · corrections · confessions) with focus moved to the result, copy under D10 → `N11b` the 24 task scripts + the one-bar network profile + the 6 degraded profiles as browser-driven runs → `N11c` the 50-row matrix document → the 72 manual runs by the auditor | The professional accessibility auditor, the founder's smoke passes and native speakers (F-11; §7e `GROUNDWORK.md:845-`; Q12 deferred, **84**); Q6 (whether landing U5's labels is the reserved enactment; answer 35) is his; button words are routine W1–W6 copy under **70**. | `U-D10` (L3); `N11a` is the first row-moving product landing. |
| **AC-8** | *"Sealed's 24 per-gate meta-tests … + the founder lane's empty-command-list harness mutation + the full 1,440-case injection corpus"* — `:60` (criterion `:288-294`: all six GATE_CHECKS proven EXECUTED or founder-waived) | **PARTIAL.** `evals/run_evals.py:120-147` declares the six GATE_CHECKS; four run real commands (`notice-invariants`, `action-plane-typed`, `policy-floors`, `pii-lint`) and two carry founder-dated waivers (`:153-184`, both *"WAIVED (founder, 2026-08-19 …) — NOT REMOVED"*); no meta-suite mutates the harness and no injection corpus exists; whether the oracle is green at `50e5fd61` is not recorded in the tree. | `test_gate_shards.py` (21), `test_suite_integrity.py` (8), `test_check_landing.py` (85; the deterministic checker), `test_policy_floors.py` (5), `test_fictional_register.py` (12) + `test_pii.py` (14) (the `pii-lint` row, `:145`), `test_section22_seal.py` (12), `test_landing_control.py` (46); CI = six shards of `spine-statespec` + `canon-pins` + `db-apply` (`.github/workflows/ai-code-gates.yml:40-46`; `evals/statespec_shards.py:140` `GLOB = "test*.py"`). **Runs:** `evidence/captures/ci-raw-118.txt` on `main` — six shards and *"success-condition (the oracle)|completed|success"* for PR #118 (an earlier tip); the newest in-tree capture. No capture at `50e5fd61`. | `N12a` the oracle meta-suite over `run_evals.py` (24 = 6 × {passes · absent · nonzero · falsely-reported}) + the empty-command-list mutation, an instrument landing under 64/89 (bypass door, `exchange/CHECKER_CHANGES.md`) → `N12b` the scanner cure (subject = the tracked tree, SR-2(ii), **88**) → `N12c` the 1,440-case injection corpus (9 surfaces × 8 families × 16 + 288 controls) → the two waivers lift at their named events | F-12: `exit-drill` *"Lifts at the first environment"* (`run_evals.py:175-183`; Gate A is his, **85**); `judgment-invariants` lifts *"in the act that builds that surface"* after the Judge-Agent charter (`:154-160`; `GROUNDWORK.md:397-401`). Ruling **63** made the local complete oracle lawful. | `N12b` (L3, the second instrument landing named by the plan); `N12a` next. |
| **AC-9** | *"1,000 histories, 5,024 matches, independent reference model … + the fixed 24 boundary probes + the 23P01 exclusion-constraint leg"* — `:61` (criterion `:295-297`) | **NOT MET.** No production code answers "what did the system know about card X at time T": `grep -rniE 'as_of_query|as-of|bitemporal'` over `packages/spine` (non-tests) finds only two prose mentions (`notify/token.py:390`, `criteria/people.py:954`); the append-only `spine.events` with `recorded_at` is the substrate (`ARCHITECTURE.md:1730-1739`), and no test mentions `23P01` (`grep -rl 23P01 packages/spine/tests/` → none). | `test_proof_chain.py` (2), `test_schema_immutability.py` (5), `test_migrations.py` (10), `test_human_act_actor.py` (10) — the record's immutability, not a query. **Runs:** none. | `N13a` an as-of query layer over `spine.events`/`spine.card_merkle` (system time) and the graph/memberships (valid time) → `N13b` the generative harness: 1,000 histories × ≥20 events, 5 random queries each, an independent pure reference model, the 8 × 4 mandatory strata, the 24 fixed probes → `N13c` the adjacent-parent-windows 23P01 schema test | None (not founder-gated; skeleton map §6 says so). | `N13a` (L7; buildable on `main` today, no migration expected). |
| **AC-10** | *"12-boundary × 250 = 3,000 matrix … + the founder lane's 100 CMMS-race leg (lane-unique; proves the per-card create LEASE) + the 15-minute `outcome_ambiguous` reconcile-or-escalate assertion"* — `:62` (criterion `:298-300`) | **NOT MET.** The founder's race leg is met in isolation at its floor number — `test_workorder.py:212` runs 100 threads on one card and asserts one winner, 99 typed `in_flight` refusals, one row, one seal (`:237-255`; `workorder/store.py:175-179`) — but nothing recovers a send crash in production (`resume_send` and `mark_ambiguous`: 0 production callers; `worker.py:160-171`: *"not run … No dead-letter, no reaper"*), `outcome_ambiguous` is schema-terminal (`0089:144-150`; `send.py:103-104`), and no kill harness exists. | `test_workorder.py` (66; `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` `:212`), `test_send_worker.py:308`, `test_epoch_hold.py:270`, `test_revoked_during_hold.py:310,430`, `test_stop_during_hold.py:223` (the resume path's refusals, in isolation), `test_drain_worker.py` (14). **Runs:** `exchange/dispatch-recovery-implementation-2026-09-15/v4/reviewer-two/REPORT.md:60` — *"FULL DISPATCH: NOT SAFE TO LAND"* (superseded in intent by `U12`). | `N14a` wire `resume_send`/`mark_ambiguous` into the beat with `older_than_seconds`, the dead-letter ceiling and the page target as PROVISIONAL settings (ruling 7 of 2026-09-03; **72**), a claim reaper and a dead-letter task → `N14b` a migration reopening `outcome_ambiguous` for `delivery.resent_on_ambiguity` (after `U0`) and the reconcile-or-escalate window → `U12` the coordinated wire/event candidate (SIGKILL before/after accept, backend loss) → `N14c` the kill harness: 12 durable boundaries × 250, ≥1,000 per channel, seeds retained | `U0` for the migration (**65**); the numbers are the hand's under **72**; `U12`'s maker must be of a different lineage (plan L5). | `N14a` (L4/L5; no founder act). |
| **AC-11** | *"20 property classes … + sealed's split depth (2,000/property CI · 20,000/property signoff) + sealed's 24-axis breadth and covering arrays + the founder lane's ≥20 explicit edge examples per property"* — `:63` (criterion `:301-302`) | **PARTIAL.** Routing has a seeded property suite at a disclosed distance from the floor — `test_route_properties.py:47-52` `EXAMPLES_PER_PROPERTY = 24` beside `RATIFIED_EXAMPLES_PER_PROPERTY = 2000` (*"the honest measure of how far AC-11 is from met, and it is owed"*), laws p1–p12 (`:626-840`), *"The 20 classes"* named in the class docstring (`:493`) — while recipient resolution (`criteria/expand.py:239`, `criteria/people.py:337`) has example tests only (`grep -E '@given|hypothesis|EXAMPLES_PER' test_criteria_*.py` → one prose mention, `test_criteria_expand.py:251`). | `test_route_properties.py` (26 test methods), `test_route.py` (28), `test_graph_release.py` (24), `test_criteria_expand.py` (28), `test_criteria_people.py` (25), `test_criteria_declared.py` (26), `test_criteria_dedupe.py` (16), `test_criteria_seal.py` (36). **Runs:** none. | `N15a` raise `EXAMPLES_PER_PROPERTY` to 2,000 (CI time is the cost; a signoff mode at 20,000) and add the ≥20 explicit edge examples per property + the 24 generator axes and covering arrays → `N15b` a recipient-resolution property suite over `criteria/*` (the wrong-recipient harm class), the remaining classes of the 20 | None. | `N15a` (one constant and a generator change; buildable on `main` today). |
| **AC-12** | *"hot tenant 2,000 ev/s × 60 min on the pinned small box … + the founder lane's multi-tenant contention leg … + anchor freshness ≤5 min throughout. Verifier: the 30-family × (4+1) corpus WITH families 11 (whole-card withholding) and 17 (blob substitution) deepened to 100 negatives each … (342 fixtures total)"* — `:64` (criterion `:303-306`) | **PARTIAL.** The verifier detects a withheld or altered card in production-shaped exports — `proof/verify.py:143` `verify_export` (canonical → chain → merkle → timestamp → coverage → head, `verifier/README.md:31-40`) and the standalone `verifier/verify_libration_export.py` — but no salted-commitment check exists in either (`grep -rniE 'salt|commitment' packages/spine/proof verifier` → none), `tsa2_ref`/`institution_push_ref` are columns with no writer (`0002:248-250`; no `packages/` writer), `checkpoint_card` runs only when `sign` is injected (`worker.py:979-985`), and no throughput run exists. | `test_proof_verify.py` (9), `test_proof_export.py` (1), `test_proof_chain.py` (2), `test_proof_merkle.py` (2), `test_third_party_verifier.py` (10), `test_tsa_charter.py` (3; the two recorded tokens re-verified offline every oracle), `test_console_ledger.py` (9), `test_walk_join.py:342-355` (tamper at `chain`). **Runs:** `evals/records/tsa/DIGEST.txt` — *"Status: Granted."* (DigiCert and Sectigo, 2026-08-26, over `sha256(fix_plan.md)`); no anchor of any card outside tests; no throughput record. | `N1` (the signer seam; anchor cadence per beat) → `N16a` the salted-commitment (blob-substitution) check in `proof/verify.py` and the standalone verifier + the `tsa2_ref` second-signer writer (E-1's schema/verifier preparation, `member-system-proof-preparation`, is the base) → `N16b` the 342-fixture tamper corpus (30 families × 5, families 11 and 17 at 100) → `N16c` the throughput and contention run on the pinned box with anchor freshness ≤5 min (law 4; staging) | The production TSA and CA pin (F-7; `anchor.py:16-20`; `tsa.py:140` *"the chartered act, run by a hand, never a gate"*); E-1's *"reserved safeguard enactment"* wording (workstreams §(b) row 19) predates **64/89** — under them a guard/verifier change is an instrument landing with the bypass door; staging for the throughput leg is Gate A (F-10, **85**). | `N1` (L7), then `N16a`. |
| **AC-13** | *"Founder-lane 120-case matrix … with the sealed lane's honest-answer-class, throttle, and proofing legs asserted as mandatory strata, + the uniform-shape assertion extended to response-size buckets"* — `:65` (criterion `:307-314`) | **NOT MET.** The appeal is a table that cannot be removed (`0004:211` `spine.appeals`; `0112_the_appeal_cannot_be_removed.sql`) and nothing produces `appeal.opened`/`appeal.routed`/`appeal.answered` (only `statespec/model.py:685` names them); there is no member door to an own record, no departed-member door, and no `record-expired` answer (`grep -rniE 'record[-_]expired|departed'` over non-test `packages/spine` → one docstring in `console_api.py:2956`). | `test_appeal_permanence.py` (9; schema only), `test_session.py` (18), `test_session_oidc.py` (40; the console session, not a member's), `test_member_surface_floor.py` (5). **Runs:** none; the workstreams map records A-7 as *"no sealed-answer path yet"* (`evidence/maps/workstreams-2026-09-24.md:659`). | `U7` member session + own record (recomposed binding without the stopped R3 bytes) → `N17a` the appeal producer + route (`appeal.opened` → the named human → `appeal.answered` sealed), from the `member-appeal-workflow-2026-09-15` packets → `N17b` the departed-member door with proofing (recycled-handle alone fails) → `N17c` the post-shred `record-expired` answer (a `shred_envelope` caller; 0 today) → `N17d` the 120-case identity × record × coverage matrix with uniform failure shape incl. response-size buckets | Member authentication beyond `unverified` (F-15; Q-36; SSO is Phase 2 and sits directly behind the skeleton, **78/81**); the reporter's return and appeal sentences are seated (**90**, drafts §3). | `U7` (L1-adjacent; independent of U1–U6 for its bytes). |
| **AC-14** | *"12-lane × 200 corpus … + … 30/30 affirmative-control with the model UNAVAILABLE, 30/30 forced-refusal routing toward emergency review, and the ≤10% benign-false-redirect ceiling PER LANE"* — `:66` (criterion `:315-319`) | **PARTIAL.** The tripwire fires without the model on the intake path — `intake/tripwire.py` (English + Spanish seed, `:37`, `:72`) engages the overlay inside `intake_report` before any model call, the durable breaker skips steps when open, and a refusal lands the card in `triage_review` (`test_pipeline.py:2286`) — but only 28 tripwire-lane cases are committed (`tripwire_lanes.json` 18 + `t2_tripwire_lanes.json` 10), two of twelve lanes exist, and the magnitude-guard leg has no caller (`notify/reassess.py:74` `reassess_notice`: 0 production callers). | `test_intake.py` (18), `test_corpus.py` (53; the lanes' cases), `test_intake_interstitial.py` (4), `test_provider_health.py` (5), `test_pipeline.py` (refusal → `triage_review`), `test_reassess.py` (4; the guard in isolation), `test_walk_front.py` (4). **Runs:** `evals/records/emergency03-repro.json` — the `emergency.03` content-vs-router probe (2026-08-26; timing rows, no verdict word). | `N18a` a caller for `reassess_notice` at the living-audience seam (the magnitude guard parks for ratification) → `N18b` the ten missing script lanes (2,372 utterances; fictional; the D-02 stems stay his) + the affirmative-control and forced-refusal legs as a lane runner → `N18c` the ≤10 % benign-false-redirect ceiling per lane | Native-speaker review of the lanes (F-11; Q12 deferred, **84**); the D-02 tripwire stems are *"not seated … and remain his"* (**90**). | `N18a` (L4; no founder act). |
| **AC-15** | *"the founder lane's 3 deterministic boundary runs (48/48 assertions …) as the named core, + the sealed lane's 120 randomized-schedule replays in the three kill-window strata … The H-5 executable-spec co-gate (D-055) binds both"* — `:67` (criterion `:320-338`) | **NOT MET.** No performer exists for a merge, a restore, an in-gap shred, a hold re-performance or a tenant-exit: `card.merged`, `card.reopened`, `card.reterminalized`, `anchor.superseded` and `retention.*` have 0 non-test, non-statespec producers (`grep -rnF` per literal; `store/envelope.py:74` mentions `retention.shredded` in prose only); the harm-correction machinery alone is built (`console_api.py:2411` corrections, `:2515` confessions). | `test_confession.py` (53), `test_correction.py` (7), `test_freeze.py` (14), `test_console_freeze.py` (15), `test_statespec.py` (29; the H-5 model), `test_living_loop.py` ⑧–⑪ (correction and confession on the beat). **Runs:** none; `evals/records/cold-restore-drill-2026-08-26.md` is a repository-continuity drill by a fresh hand, not a database restore inside the anchor cadence. | `N19a` performers for merge (`card.merged`) and reopen/reterminalize → `N19b` the retention envelope's shred and hold performers (`shred_envelope` caller; `retention.*` seals; migrations after `U0`) → `N19c` the restore-inside-cadence leg (a restore target) → `N19d` the tenant-exit ceremony with the held/discovery carve-out (W8-1) → `N19e` the harness: 3 deterministic boundary interleavings × 11 perturbations × 16 assertions, then 120 randomized replays stratified 40/40/40 | Migrations wait on `U0` (**65**); the restore target and the Object-Lock retention number are Gate A's (F-7/F-10, **85**); the exit ceremony touches the KEK, a founder-reserved act (F-16). | `N19a` (after L2; the largest owed set on the map). |
| **AC-16** | *"the founder lane's registry-generated full matrix … with the sealed 8×2×2 as mandatory members + the 100+100 elevation/non-elevation legs + retro-elevation 100/100 + the static schema proof … + the zero-leak log scan"* — `:68` (criterion `:339-350`) | **NOT MET.** The shield's reading half is built — `route/apply.py:304-332` refuses to hand an elevated card to its presumptive chain, `console/queue.py:147` withholds elevated content, the queue reads under `spine_console_reader` (`app.py:414`) — but nothing on `main` ever SETS `shield_level = 'elevated'` (`grep -rnE "elevated\s*=|SET elevated|'elevated'"` over non-test `packages/spine` finds only reads: `route/apply.py:281`, `console/queue.py:147`, `console/quarantine_read.py:40`; `person_implicating`: 0 callers), no shield-officer or backup seat exists in any migration, and the whole-chain export names every reporter to any seat (`export_card`, `proof/export.py:59`). | `test_access_matrix.py` (6; *"GENERATED from the live role + surface registries … CANNOT STALE"* — change-detection over DB grants, `:1-30`), `test_console_route_guard.py` (7; the authorization census), `test_route.py:469,532` (elevated refusal), `test_console.py:544,562,621,1310,1393,1793` (withholding, existence-scoping, read-time shield), `test_workorder.py:329,661,730,898,1259` (packet minimality), `test_tenancy_guard.py` (11). **Runs:** `evals/records/door-h3-reporter-shield-2026-08-27.md:17` — *"DOOR — VERDICT: CONFIRM"* (the ledger gate). | `N20a` the elevation producer at route time (own-chain AND person-implicating → `shield_level='elevated'`; the TRV-1 negative direction) and retro-elevation → `N20b` the shield-officer and named-backup seats (fictional, seeded for the floor) and the officer's resolve path → `N20c` the shielded export view (no reporter-identifying field in any foreign projection; the static schema proof) → `N20d` the 100+100 / 100/100 legs over the registry matrix + the zero-leak log scan | The shield-officer seat is his to create in a migration (**75**); TCR-1's predicate rides §7b item 16 (F-15; whether ruled at D-058 is undetermined, skeleton §7.2 item 3); the whole-chain-vs-shielded export is a fork the personas map raised and the hand reads as already required (brief §2.3). | `N20a` (after `U11a`, which `N20a`'s withheld-elevated count depends on). |

**Totals, defined as above:** MET 0 · PARTIAL 8 (AC-2, 3, 4, 5, 8, 11, 12, 14) · NOT MET 8
(AC-1, 6, 7, 9, 10, 13, 15, 16) · 16. Same verdicts as the journeys roll-up and the brief
§2.1, each re-derived here from `50e5fd61`; the one place a verdict could be read otherwise
is AC-6 (accounting §4.2).

## 2 · The critical path in landings

The order below is the plan's (`exchange/DECISION-BRIEF-2026-09-24.md` §7.2, as the untracked
`exchange/EXECUTION-PLAN-2026-09-24.md` §2 sequences it after rulings 63–90), with the AC rows
each landing moves. A landing "moves" a row when it changes the row's status word or lands a
named leg of the floor; "witnesses" means it adds a test at floor scope without changing the
status. Nothing here is a date.

1. **`U0` · P0 (`0124`) by the other hand** (ruling 65; "next after doctrine-min", which is
   `50e5fd61`) — moves nothing directly; unblocks every migration-bearing unit (AC-1's `N3`
   if it needs a token table; AC-4 `N8c`; AC-10 `N14b`; AC-15 `N19b`; the console lanes).
2. **The records landing** (today's rulings, the seated register, the maps, this file; raw
   run records stay on the evidence branch, SR-2(iii)) — moves nothing; makes rulings 63–90
   and the plan of record citable under rule 36.
3. **`U-D10` · the D10 v3 wording guard** (ruling 70; first instrument landing under 64/89,
   creates `exchange/CHECKER_CHANGES.md`) — moves AC-2 (G-1 can go green) and AC-7 (six
   packets' console copy unblocked).
4. **`U11a` · the ninth organ `_draft_work_orders`** (ruling 75) — moves AC-1 (step ④
   reachable in a running process for the first time); `U11b` · the fourth stale arm on the
   sealed `ack_deadline` (ruling 74) — witnesses AC-1's clock law; neither needs a migration.
5. **`N12b` · the scanner cure** (SR-2(ii), ruling 88; second instrument landing) — moves
   AC-8 (the local complete oracle measures the tracked tree).
6. **`U1` · G-1 + its refusal-wording successor** (after `U0` and `U-D10`; `0125` renumbered
   at landing) — moves AC-2 (approval bound to an authenticated reviewed artifact).
7. **`U11c` · F-008 (A) typed close cause + console close**, **`U11d` · protect-track movers
   and the real `protect_complete` predicate** — move AC-1 (the resolve track can reach
   `work_done` on a no-CMMS campus; the protect track can complete and the FX-1 leg is red).
8. **`U2`, `U2b`, `U2c` · the landing floor** (migration release runner; report text
   boundary; OIDC expiry) — move nothing on this map; prove the floor under 89 (`U2c` owes
   a second review only if the plan keeps two; 89 needs one).
9. **`N2` · both fake wires in the worker** (ruling 71) — moves AC-1 (both channels' states
   in the export, disclosed as a fake's) and AC-3 (email rows exist to drive).
10. **`N5` · the type check on the send path** — after his lock-1 line is on `main` (77, 66)
    — moves AC-2's type-lock leg.
11. **`N3` · the ride-back ask** (F-009 (A); ruling 76's β; the seated §1 sentences, 90) —
    moves AC-1 (verification by the reporter, not attestation) and AC-2 (the ride-back class
    joins the governed send classes).
12. **`N1` · the local TSA signer in `main()`** — moves AC-1 (production anchors) and AC-12
    (anchor cadence on the beat; the production authority stays his).
13. **`U11e` · the terminal organ** (`resolve_pending_proof` → export → verify → `seal_proof`)
    and **`N4` · the one story test** on the entrance opener, GREEN from the standalone
    verifier over the route export — moves AC-1 to the walking skeleton's definition (one
    report, eight steps, honest fakes); AC-1's floor (8 × ≥30, two negative legs) remains
    `N4b`.
14. **`U3` → `U4` → `U5` · the console composition, the tenant units, the web tip** (after
    `U1`; Q6 to him before `U5`) — move AC-7 (the console's task surfaces) and AC-4/AC-16
    (holds, quarantine, terminal-hold guard as the schema belt for `U11d`).
15. **`N11a` · the missing console controls** — moves AC-7's triage/route/correction scripts
    from unwalkable to walkable.
16. **`N6`, `N7` · the AC-2 matrices and race harness; the AC-3 pair matrix and sequences**
    — move AC-2 and AC-3 to their floors (fakes; zero adapter calls).
17. **`U12` · the coordinated wire/event candidate** (L5, a different lineage's maker) and
    **`N14a`–`N14c` · send-crash recovery and the kill harness** — move AC-10 (and AC-2's
    strict race claim).
18. **`N8a`–`N8d` · the emergency arc** — move AC-4 to ≈40 traces.
19. **`N13a`–`N13c` · the as-of layer and harness** — move AC-9 to its floor (no founder act).
20. **`N16a`, `N16b` · the blob-substitution check, second signer, 342 fixtures** — move
    AC-12's verifier half; `N16c` waits on staging.
21. **`N15a`, `N15b` · property depth and the recipient-resolution suite** — move AC-11.
22. **`N18a`–`N18c` · the magnitude caller and the lanes** — move AC-14.
23. **`N20a`–`N20d` · the elevation producer, the seats, the shielded export, the legs** —
    move AC-16.
24. **`U7` → `N17a`–`N17d` · member session, appeal, departed door, post-shred** — move AC-13.
25. **`U10` → `N9a` → `N9b` · the inference lane and the AC-5 campaign** (after `U0`,
    item 1, Q5) — move AC-5; the 200 timed runs need staging.
26. **`N10b` → `N10a` → `N10c` · the golden set wired, the 824 authored, the graded runs** —
    move AC-6; the graded runs wait on the key.
27. **`N19a`–`N19e` · the worst-night performers and harness** — move AC-15; the largest set
    and the last, because it composes every cure above.
28. **`N12a`, `N12c` · the oracle meta-suite and the injection corpus** — move AC-8 to its
    floor; the two waivers lift at the first environment and the Judge-Agent charter.
29. **The phase gate** — this map at all sixteen floors met, the full oracle, every remaining
    dependency and unestablished claim listed; his judgment (SR-11's first stage).

Parallelism as the plan states it: `U11*` and the instrument landings run beside the records
landing; `U2*` is independent of everything; `U12` opens off-tree once `U3` lands; `U10` and
the proof units run in parallel after item 1. The pacing bound is one machine and one plan's
weekly limit until the second seat exists (ruling 80).

## 3 · What no landing can move

Each is an act of the founder's, a body's, or an account's; the ruling that governs it is
named. Nothing below is designed around.

| The act | Rows it holds | The ruling / reservation |
|---|---|---|
| **His one enacting commit today** — the R1/R2 addenda (R2 with the door-identity sentence struck), the standing-authority amendment, the §5.6 lock-1 line, the 4 s → 6 s line, the section22-count re-seal, the co-keeper Vision text | AC-2 (`N5` waits on the lock-1 line); AC-5's canon alignment; every standing amendment after it | Rulings **66, 67, 72, 77, 87**. Not on `main` at `50e5fd61`: `ARCHITECTURE.md:246` still reads *"(Registry seed: 4s)"* and `:535-552` carries the unamended lock-1 sentence and its AS BUILT note. |
| **P0's `0124`** by its owner | every migration-bearing unit (§2 item 1) | Ruling 44 of 2026-09-15 (0124 is P0's); **65** (P0 next after doctrine-min); SR-3 (**88**) allocates later numbers at landing. `main` ends at `0123`. |
| **The SES test-mail domain**, registered and verified on his accounts; the domain name placed outside the tree | AC-1's email channel on a real wire; AC-3's real bounce/DLR | **85** ("this week, by him"); the hand writes the step list naming no key or domain; until then email demonstrates on the ruled fake (**71**). |
| **A Twilio account with toll-free verification** | AC-1's SMS reach beyond `gateway_accepted`; AC-4's handoff sends; the SMS `carrier_delivered` rung | **85** ("when the pilot shape needs it"); **78** (a first conversation exists, no date); ruling 20's never-line: no real wire without his word. |
| **The funded provider key and the monthly ceiling** | AC-1's real U-pass; AC-6's graded runs; AC-14's real-mind legs; AC-5's campaign on a real provider | The pivot's ④ (`fix_plan.md:9306-9310`, as the skeleton map cites it); `worker.py:1522-1527`; `evals/tranche/README.md:16-22` *"held on his word"*. Not ruled today. |
| **The production TSA authority, the CA pin, the second authority, institution-held storage** | AC-1's anchor beyond a local test-TSA; AC-12's two-TSA and freshness legs | `store/anchor.py:16-20` (*"a FOUNDER/config choice"*); `proof/tsa.py:140` (*"the chartered act, run by a hand, never a gate"*); D-128 ruling 10 named the pair. |
| **Gate A: the §II items and the go word; a staging environment and a restore target** | AC-5 (200 timed runs), AC-12 (throughput), AC-15 (restore leg), AC-8's `exit-drill` waiver | `infra/README.md:3-6` (*"STRUCTURALLY UN-APPLIABLE"*); `infra/fargate.tf:2-4`; **85** (AWS/ECS stays Phase 2); floors law 4 (`:38-40`). |
| **The professional accessibility auditor's 72 runs; the founder's smoke passes; native speakers for the twelve lanes** | AC-7's manual depth; AC-14's language floors | §7e D-061 (`GROUNDWORK.md:845-`); Q12 stays deferred (**84**). |
| **The two AC-8 waivers' lifting events** | AC-8 | `run_evals.py:153-184`: `judgment-invariants` lifts *"in the act that builds that surface"* after the Judge-Agent charter; `exit-drill` *"Lifts at the first environment"*. |
| **The shield-officer seat and the work-order cadence value** (a migration of his) | AC-16's officer/backup legs; AC-1's elevated cards on the work-order path | **75** (*"both his to create, neither asked today"*); D-136's boundary. |
| **Member authentication beyond `unverified`; SSO** | AC-13's doors | Q-36 (0078); SSO is Phase 2, placed directly behind the skeleton (**78, 81**). |
| **The seated words' strikes and amendments; the D-02 tripwire stems; the three class phrasings** | AC-1's ride-back page; AC-14's lanes; the console headlines | **69, 90** (`exchange/SEATED_SENTENCES_2026-09-24.md`; strike by dated line at a sitting; stems *"remain his"*). |
| **Q5's enactment (the inference lane's authority) and Q6 (whether U5's labels are the reserved enactment)** | AC-5 (`U10`); AC-7 (`U5`) | Answers 34 and 35 of 2026-09-14 (integration-order §C rows U5, U10); not ruled today. |
| **Q11 (hidden-evaluation custody)** | AC-6's held evaluation set | **84** (deferred to the phase-gate digest). |
| **Any narrowing of a floor** | all | **73** (*"floors unchanged"*; AC-6 stays at 824); floors law 7 (`:45-47`): lowering one needs his recorded amendment with evidence. |
| **The vault's owed rows; the freeze, the stamp, branch protection, the sealed set** | none on this map; the ceremony around every landing | **87**; ruling 20 (the never-line), confirmed in every batch's "does not change" section. |
| **Real use of any kind** | none in Phase 1 | The three stages (brief §2.2): functional completion → readiness for the adversarial examination → authorization for real use; the last two are his and the campus's. |

## 4 · Accounting

### 4.1 What this map could not verify

1. **That any test named above passes at `50e5fd61`.** Nothing was run, by instruction.
   "Witnesses" means the test exists on `origin/main` and asserts the property. The only
   in-tree oracle record is `evidence/captures/ci-raw-118.txt` (PR #118, an earlier tip);
   the two landings since `187deac9` carry no capture and their `session/HANDOFF_LOG.md`
   entries state no oracle result; `gh` was not used.
2. **That the founder gave rulings 63–90.** `exchange/RULINGS_2026-09-24.md:29-33` says so
   itself: *"That he gave these rulings is NOT ESTABLISHED by anything in this repository."*
   This map cites them as the plan of record because ruling 73 names this map as such.
3. **Whether P0 (#177) is in CI**, whether a Journey-2 maker is running off `50e5fd61`, and
   whether his enacting commit exists on any branch — all claims of the untracked
   `exchange/EXECUTION-PLAN-2026-09-24.md` (read for its unit names only). On `main`,
   `0124` is absent and the canon lines are unamended (§3 rows 1–2).
4. **The stratum semantics of `evals/records/the-62-final.json`** (`cases_run 59`,
   `passed 12`): read as raw fields, not graded against the AC-6 law.
5. **Whether the founder ruled §7b item 16 at D-058** (TCR-1's predicate) — carried from the
   skeleton map's own could-not-determine.
6. **The AC-5 two-clock ambiguity** (intake landing vs pass landing) — not put to him in
   batches 1–9; the row keeps both clocks.
7. **Not read:** `evidence/maps/integration-gap-2026-09-24.md`,
   `evidence/maps/two-hands-2026-09-24.md`, `evidence/maps/authority-inventory-2026-09-24.md`,
   `evidence/maps/workstreams-2026-09-24.md` (only its line 102 and 659 were grepped),
   `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` (394 lines; its forks are
   ruled by 74 and 75, which this map relies on instead), `exchange/enacting-2026-09-24/`
   (listed only), the personas map beyond its definitions and its six-change table, the
   decision brief beyond §2 and §7. Whether `test_route_properties.py` uses `hypothesis`
   (16 lines match `hypothesis|@given`) was not resolved; the row cites its seeded generator.
8. **Line-exact witnesses inside `web/src/console/Dispatch.tsx`** for the assign fetch: six
   `/assign` path literals and a `fetch(` at `:213` were counted; the skeleton map's `:557`
   was not confirmed as the assign POST line.

### 4.2 Where a map's claim differed from the bytes (both stated)

1. **The golden case's path.** Skeleton map §4.1 D-1 and ruling 76's question text say
   `tests/golden/aspen_elevator.json`; on `origin/main` the file is
   `packages/spine/tests/golden/aspen_elevator.json` (`git ls-tree -r origin/main --name-only
   | grep golden`; `tests/golden/` does not exist). Same file, wrong prefix.
2. **Literals added after 0002.** Skeleton §7.4 counts 15 with "0120 (4)"; the bytes: 0120's
   one `INSERT INTO spine.event_literals` (`0120:44-`) carries three values (`page.sent`,
   `page.acknowledged`, `page.stale_escalated`); the other migrations match the map (0076 1,
   0079 1, 0084 2, 0094 1, 0095 1, 0102 1, 0114 1, 0122 2, 0123 1) → **14**, not 15.
   0002's own table has 75 rows (`sed -n 23,112p … | grep -c "^\s*('"`), agreeing with
   0084's header.
3. **The founder-gated list's size.** The brief to this worker names "F-1…F-10"; the skeleton
   map's §6 carries **F-1…F-17**. This map cites the seventeen; four are closed today (F-2 by
   71, F-3/F-17 by 76, F-4 by 90, F-8 by 77 pending his commit) and F-1's Q13 gate by 63.
4. **`OUTCOME-run02.md`'s path.** The skeleton map (G-3) cites it bare; it lives at
   `exchange/verification-retained-ratification-2026-09-19/rehearsal/OUTCOME-run02.md`
   (verdict `:5` *"PASS for the fourteen exact fictional PostgreSQL contracts"*).
5. **`member-system-proof-worker-2026-09-15/README.md` line cites.** The skeleton map cites
   `:20` for *"neither a production signer nor trust material"*; that sentence is `:18`;
   `:20` is *"passed 24/24 methods"*.
6. **"All 80 methods passed."** The workstreams/skeleton quote is the maker's v2 README
   (`guard-candidate/v2/README.md:29`); reviewer-two's own run was *"8 methods passed"*
   (`reviewer-two/independent-review.md:32`) with a *"bounded SAFE TO LAND"*. Both stated in
   the AC-1 row.
7. **`app.reader_seat`.** Skeleton §4.2's AC-16 row names it; no such symbol exists on
   `main` (`grep -rn reader_seat packages/spine` → none). The existence-scoping is read-time
   logic in `console/queue.py` under the `spine_console_reader` role (`app.py:414-423`),
   witnessed by `test_console.py:562,621`.
8. **Two docstrings on `main` are stale against rulings, not defects:** `verification.py:36-38`
   (*"whose words need the founder's seating act"* — seated by 90) and `worker.py:160-164`
   (*"an unratified number"* — provisional under ruling 7 of 2026-09-03 and 72). The skeleton
   map already reported the second; the first is now also settled.
9. **The decision brief's L4** (`§7.1`) lists *"the in-app inbox delivery path (D-019 read
   semantics)"* as a channel landing; ruling **71** reads AC-1's pair as SMS + email and makes
   the in-app inbox demand-driven, so no in-app unit appears on this map.
10. **The decision brief's §2.1** says the SES domain is *"your calendared act … week 9 is
    next week"*; ruling **85** makes it his act this week. The row carries 85.
11. **The routes count re-derived:** `console_api.py` 33 `@router.` registrations, `app.py`
    9 `@app.`, `api/session.py` 5 — 47 plus the SPA catch-all = the skeleton map's 48;
    agreement, stated so the number carries its command.
12. **Corpus and lane counts re-derived:** 179 corpus cases (13 files, per-file counts in
    the AC-6 row) + 1 golden, and 28 tripwire-lane cases (18 + 10) — agreeing with the
    journeys and skeleton maps.
13. **Production-caller counts re-derived** (the skeleton's §7.4 definition, run over
    `50e5fd61`): `draft_work_order` 0 · `record_poll` 0 · `close_work_order` 0 ·
    `record_manual_entry` 0 · `abandon_draft` 0 · `resume_send` 0 · `mark_ambiguous` 0 ·
    `reassess_notice` 0 · `issue_token` 0 · `load_token` 0 · `verify_export` 0 ·
    `shred_envelope` 0 · `person_implicating` 0 · `checkpoint_card` 1 (`worker.py:981`) ·
    `export_card` 1 (`console_api.py:1466`) · `attest_verification` 1 (`console_api.py:3169`)
    · `discharge_audience` 1 (`console_api.py:1372`) · `confirm_handoff` 1
    (`console_api.py:1016`) · `acknowledge_on_behalf` 1 (`console_api.py:3075`; it commits
    no `resolve_ack`, F-007 (A) unbuilt) · `sweep_stale` 1 (`worker.py:1089`) — all
    agreeing with the skeleton map.
14. **AC-6's status word.** Under the roll-up's own definition ("mechanism … with at least
    one witness"), the golden transcript replayed in CI (`test_replay.py`, in the
    `spine-statespec` row) could read PARTIAL. This map keeps **NOT MET** because the floor's
    subject — adjudicated model outputs under the grading law — has no CI mechanism at all
    (`CASES` is empty) and the only graded run is held; the difference is stated so the
    founder's ruled baseline (0 · 8 · 8, ruling 73's question) is not silently moved.

### 4.3 Counts, each with its command

- **Test modules: 118** — `git ls-tree -r origin/main --name-only | grep -E
  '^packages/spine/tests/test_[^/]*\.py$' | wc -l`; per-module `def test_` counts are the
  numbers in parentheses in §1 (`grep -c 'def test_'`).
- **Migrations: 123** — `… | grep -E '^db/migrations/[0-9]{4}_.*\.sql$' | wc -l`; last file
  `0123_the_second_ratification_names_the_first.sql`.
- **Web test files: 10** — `… | grep -E '^web/src/.*\.test\.tsx?$'`; `it(`/`test(` counts
  in the AC-7 row (`grep -c -E '^\s*(it|test)\('`).
- **Evidence on `main`:** `evidence/captures` 99 files, `evidence/doors` 78,
  `evidence/makers` 38, `evidence/landings` 43, `evidence/verify` 35, `evidence/briefs` 62
  (`git ls-tree -r origin/main --name-only | grep '^evidence/' | sed … | uniq -c`);
  `evals/records/` 118 files incl. `tsa/` (5).
- **Landing units named here:** 16 U-units carried (`U0`, `U1`, `U-D10`, `U2`, `U2b`, `U2c`,
  `U3`–`U12`) with `U11` split into `U11a`–`U11e`; 20 new N-units (`N1`–`N20`, some with
  letters), each one PR-sized change under ruling 89. Sizes are not estimated here; the
  skeleton map §4 carries order-of-magnitude sizes for the Tier-D subset.
- **Floors quoted: 16**, from `exchange/MERGED_FLOORS_PROPOSAL.md:53-68` at
  sha256 `7b3892ba160d2e33f5ebed7e05d8e1997b4c594f5b4ba8c45a518cfa64403532`.

### 4.4 Files written by this run

In the repository: only `evidence/maps/acceptance-2026-09-24.md` (this file), uncommitted.
In the session scratchpad: a `git archive origin/main` extraction of `packages/spine`,
`web/src`, `evals`, `verifier`, `db/migrations`, `scripts`, `.github`, `infra`, the canon
files and `exchange/MERGED_FLOORS_PROPOSAL.md`, used for line-numbered reads; nothing was
imported or executed. No canon, product, test, git state, sealed file or configuration was
changed. Walls held throughout.

*End of map.*

*Note appended 2026-09-24 by the build hand: P0 merged as `555d21e4` (#177) after this map was written at `50e5fd61`; every line above that reads 0124 as absent or U0 (P0) as pending is true of `50e5fd61` and stale on `main`; the next regeneration at the weekly sitting re-derives them. Nothing else in the map is affected by P0.*
