*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the investigator's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the investigator did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed.*

# INVESTIGATOR 4681: the capability ledger read against the integrated tree W2

## Basis

**The trees I read.** I read these read-only. I checked them out nowhere, stashed nothing and edited nothing.
- **W2:** `~/.codex/worktrees/platform-landing/Libration AI Platform`.
- HEAD is `9887e5b5f7db25fbf9efd8c1d5be397813971d72`, the tip the brief expects. It had not moved when I re-read it at the end.
- `git status --short` printed 0 lines, both at the start and at the end.
- **P, the held Cut C performer:** `~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677`, HEAD `419912b4d656bd05387c81cd1ee55fede789f59e`. I read it only to learn what Cut C does, and I count none of it as integrated.
- **C, the records checkout:** `~/Work/.libration-platform-worktrees/claude-continuation-20260923`, HEAD `a682060d0d89e7e5d5bb9c5bea68c30b0233b895`.
- **Not read, as the brief orders:** the cure worktree `gh-cut-c-performer-cure-4680`. Every statement below about Cut C is therefore as of `419912b4`.

**The commit segments** (each is `git -C W2 rev-list --count <range>`):

| range | what it holds | commits |
|---|---|---|
| `ac26388c..HEAD` | everything W2 has beyond `main` | **137** |
| `ac26388c..76ba356a` | R16 | **88** |
| `76ba356a..fa196756` | Cuts A and B | **22** |
| `fa196756..HEAD` | today | **27** |
| — | merge commits | **0** |

- 88 + 22 = 110 and 110 + 27 = 137, which matches the brief.

**The ledger in W2 is the ledger on `main`.**
- `git diff --stat ac26388c HEAD -- exchange/CAPABILITY_LEDGER.md exchange/CAPABILITY_LEDGER_IDS.txt exchange/investigations/capability-map-INV-4526.md packages/spine/tests/test_capability_ledger.py` lists no file.
- The only file of that set W2 changed is `ARCHITECTURE_MAP.md` (+161/−9).
- `exchange/` and `evidence/` are also unchanged between `main` and W2.
- So every row's words describe `main`, and W2's code is newer than the words.

**My row count.**
- **Definition:** every line of the ledger that begins `| ` and has at least eight `|`-separated cells, excluding the header line and the `---` separator.
- **Command:** `python3 <scratch>/4681/parse.py <W2>/exchange/CAPABILITY_LEDGER.md rows.json`.
- **212 rows.** Every row has exactly 8 cells.

| state | rows |
|---|---|
| GREEN | 59 |
| AMBER | 59 |
| RED | 64 |
| WAITS-FOUNDER | 12 |
| SCOPE-PHASE-2 | 12 |
| SCOPE-PHASE-4 | 2 |
| SCOPE-PHASE-5 | 3 |
| SUPERSEDED→G-J1-b2 | 1 |

| class | state split |
|---|---|
| ac | AMBER 17 · RED 47 · WAITS-FOUNDER 8 |
| integration | GREEN 1 · AMBER 9 · RED 2 · SCOPE-PHASE-2 3 · WAITS-FOUNDER 4 |
| journey | AMBER 16 · RED 8 · SUPERSEDED 1 |
| loop | GREEN 5 · AMBER 9 · RED 2 |
| refusal | GREEN 53 · AMBER 7 · RED 3 |
| scope | AMBER 1 · RED 2 · SCOPE-PHASE-2 9 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 |

- **I agree with the root's count in every figure.**
- The ledger's own `## Counts` block (`CAPABILITY_LEDGER.md:103-120`) also agrees.

**Mapping R16's units to W2 commits.**
- **The inventory:** C `exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json` holds **34 units** and **85 source picks**.
- **The method:** I computed `git patch-id --stable` for every pick and for every W2 commit. The script is `<scratch>/4681/mapunits.py`.
- **72 picks matched** a W2 commit exactly.
- **13 picks did not match**:

`ef6fd900`, `25dc69f7`, `cb37bcd2`, `12341b0a`, `dc2c34fe`, `3a1c4021`, `543f302c`, `460d8097`, `73717c11`, `24438a0f`, `91b29587`, `425afb52`, `a074ff49`.

I placed each of these on the W2 commit that sits between its unit's matched neighbours and carries the same subject. **That attribution rests on adjacency, not on byte identity.**
- **3 R16-range commits belong to no unit's picks:** `dedb9b23`, `69b6e390`, `b7f67b8a`.
- 72 + 13 + 3 = 88, the R16 segment.

**The sealed set.**
- W2's `tools/session.py:108` `SEALED` lists 12 paths.
- The C stop note lists 15, at `HANDOFF-2026-09-29-governed-handoff-stop.md:107`.
- I checked every path in Part 4 against the union of the two lists.

**Conventions for the rest of this report.**
- Paths without a prefix are in W2. `C:` means the records checkout and `P:` means the performer tree.
- **"A witness exists"** means that I found the test's `def` by name. **I ran no test.** Where I say that something passed, I cite the recorded run in C that says so.
- **Two recorded runs are cited in this report:**
- C `exchange/session-prepared-2026-09-25/makers/reviewed-local-integration-r16-ROOT.md:3,:5` records the **full oracle GREEN on `76ba356a`**, exit 0, with its seven rows passed, spine-statespec among them. Its own words add that it "gives no fresh per-shard/module/test counts".
- C `exchange/HANDOFF-2026-09-29-cut-c-performer.md:26` and `:34` record the governed-module runs.

**Disclosures.**
- **Effort:** I ran at my definition's pinned effort (extra-high), not at the high effort the founder asked for. I did not change it.
- **A slip:** one command used `cd <scratch>/4681 && python3 …`, which is against the brief's rule of no `cd` in chains. It wrote only my three scratch extracts. I used absolute paths after it.
- **Scripts:** I ran them with `PYTHONDONTWRITEBYTECODE=1`, and none imported W2 code.
- **Walls:** no walled path was opened, and no search printed a walled path.

---

## Part 1 — the 64 RED rows

**Before the table.**
- Every `ac` row's floor is `UNMEASURED`, and W2 has no floor record: `git ls-files evidence/floors | wc -l` → **0**. So "+floor" in the table means the floor is still owed.
- For every non-`ac` row the floor column is `n/a`.

**The tally** (a count of the W2 column below):
- **built locally: 7**
- **partial: 10.** Two of the ten are marked †: the row's deliverable is a document, the document exists, and "built locally" is withheld only because the brief's definition needs a driving test, which a document cannot have.
- **none: 47**

| id | capability (ledger's words, ≤15) | W2 | evidence (verified by name in W2) | built by | still missing (row's words / floor) | blocked |
|---|---|---|---|---|---|---|
| AC-9 | "What did the system know about card X at time T" | partial | `route:GET /api/console/cards/{card_id}/ledger/as-recorded` (`console_api.py:933`) calls `console.ledger::read_ledger_as_recorded` (`ledger.py:290`), whose docstring says "Stored timestamp selection, never a reconstruction of knowledge at T" (`:261`). Its `not_established` list (`:336`) names "graph or membership history" and "past or current card state". Web: `Ledger.tsx:302`. Witness: `test_ledger_as_recorded::AsRecordedLedger::test_real_route_selects_independent_time_model_without_a_sequence_shortcut` | R16 `bounded_as_recorded_ledger` (66325fbb); `bounded-as-recorded-console-pr77` (f50ff788, 173274fc) | the as-of layer itself; +floor | nothing |
| AC-13 | "The un-anchored appeal, the departed-member door and post-shred honesty" | none | The `appeal.*` literals appear only in migrations 0002, 0003, 0120 and 0127 and in `lexicon.ts:153-154`. No producer and no member record route exist | — | all; +floor | G-A13-a (WAITS-FOUNDER) — map `:502-506` "after A13-a" |
| G-LS-1 | "The ride-back ask: a governed send class on `/n/{token}`" | none | `verification.py` is unchanged from `main`. "ride-back" appears only in prose (`verification.py:17,36,53`; `console_api.py:3332`). The literal `verification.ride_back_sent` is seeded (`0002:85`) and has no producer | — | all | nothing structural: the words are seated (ruling 90; `SEATED_SENTENCES_2026-09-24.md:9`). The authorization basis of a machine send may be the founder's (Part 4, unit 1) |
| G-LS-2 | "Ruling 76's story as one E\* test: the accessible-entrance opener" | none | `access.entrance` appears only in corpus JSON. The stand-ins remain: `record_poll(` at `test_living_loop.py:2545` and the protect `UPDATE` at `:2571` | — | all | after G-LS-1 (map `:464`) |
| G-A1-a | "Scenario generator over 8 fictional scenarios, a fresh-tenant runner and a law-2 run record" | none | No such module exists. `test_process_export`'s docstring says "One received report, not a resolve journey" | — | all; +floor | after G-LS-2 (map `:471`) |
| G-A1-b | "A performer for `late_not_campus`, with the D-059 leg driven at the store" | partial | A facts-only read exists: `console.disposition_read::read_disposition_facts` (`:87`), `route:GET /api/console/cards/{card_id}/late-disposition`, and `web/src/console/LateDisposition.tsx`. `fold.py:100` still says "`late_not_campus` has no producer at all". Witness: `test_disposition_preflight::DispositionPreflight::test_served_history_still_needs_a_final_update` | R16 `late_disposition_preflight` (13195012, d0a359bf, 41cfbb5d, db0f7d2a, f0f4453e); `pending_preflight_word_docket` (7874319c); `direct_preflight_tenant_guard` (c0886f28) | the performer and the store leg; +floor | nothing named. PR-30 (C `PRESUMED_RULINGS.md:588`) says "Same-human final discharge adoption and shared store/proof writer ordering remain unresolved" |
| G-A2-a | "Land G-1 and D10 jointly: approval bound to an authenticated reviewed artifact" | none | No G-1 code exists in W2's `packages/spine` | — | all; +floor | the founder's act 10: `exchange/digests/2026-09-24.md:14` "lands after your act 10 (CI needs the Node step)". The CI workflow is sealed |
| G-A2-b | "The type check on the send path: `load_token` on the wire path" | none | `notify.token::load_token` (`:333`) has 0 production callers: `git grep "load_token("` finds only its `def` | — | all; +floor | after G-A2-a (map `:474`) |
| G-A2-c | "The 54 + 18 lock matrices, and a two-thread race harness at claim and wire" | none | `notify/dispatch.py` and its tests are unchanged from `main`. The governed races module tests the handoff fake, not notice dispatch | — | all; +floor | after G-A2-b (map `:475`) |
| G-A3 | "Per channel, a generator over the 0089 edge list: every ordered pair" | partial | `test_delivery_receipt_matrix::DeliveryReceiptMatrix::test_all_64_store_origin_receipt_cells`. Its own docstring: "64 producer cells … They are not the ordered state-pair floor, 1000 seeded sequences/channel, or the unavailable twelve mandatory conditions" | R16 `delivery_receipt_recovery` (14e09f56, 9cbbda78, 25b48aef) | the ordered-pair generator, the 1,000 sequences and the 12 conditions; +floor | nothing |
| G-A4-a | "The SMS deflection seal, and the writer for the queued web `contact_attempted`" | none | The render route refuses any report not from `member_web` (`app.py:443`, R16 PR79; witness `test_deflection_channel::DeflectionChannel::test_real_sms_report_refuses_without_changing_state`). An `engaged` card reads `no_compatible_predecessor` (`triage/handoff.py:721`) | — (PR79 narrows the route and builds neither half) | both halves; +floor | queued-web half: the "queued render/drain authority" hold (C stop note `:102`). SMS half: nothing named (Parts 3 and 4) |
| G-A4-b | "The retry ladder on a provisional cadence (ruling 72), and SEC-5's handoff-issuance limit" | partial | Cut B's store: settings v1 (`0127:84-88`: `next_contact_seconds` 60, `max_starts` 10, `reservation_horizon_seconds` 70); `emergency_handoff_permits` (`0127:229`); `spine.eh_budget` refuses when 10 or more permits fall in 70 s (`0127:1172`). There is **no performer in W2**: `worker.py`, `paging.py` and `triage/release.py` are unchanged from `main`, and `handoff.py` has no `sweep`. Witnesses committed red-first: `test_governed_handoff::GovernedHandoffCutCDiscoveryAndLadder::test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts`; `test_governed_handoff_races::GovernedHandoffCutCCap::test_C_W21a_the_eleventh_start_is_held_oldest_first` | Cut B (54bc56e4 + cures 7698e148…bb20744b); today's C-W commits (bce90337…9887e5b5) | the ladder performer (Cut C, held). The SEC-5 comment at `damper.py:34` is unchanged. +floor | Cut C's cure and doors (in flight) |
| G-A4-c | "The `emergency_handoff` standing-artifact class (a migration)" | **built locally** | `migration:0127_governed_emergency_handoff.sql` (artifacts `:93`, heads `:120`, revocations `:126`). `route:POST /api/console/emergency-handoff/artifacts` calls `triage.handoff::ratify_artifact`. Witness: `test_governed_handoff::GovernedHandoffProducer::test_cut_a_authenticated_artifact_is_committed_with_named_proof`, plus 21 in `GovernedHandoffCutBProducer`. C checkpoint `:26` records the whole module at 82 tests, whose only failure was the Walking test | Cut A (3c791d7f) + Cut B (54bc56e4 and cures) + today's 0127 amendments | +floor. FF-4: the literal table cites contract 4650, which is absent from W2 (checkpoint `:48`). No full oracle has run since R16 | nothing for the class. FF-4 is the founder's |
| G-A4-d | "The ≈40-trace matrix" | partial (ingredients only) | The C-W families exist as witnesses (e.g. `test_governed_handoff_races::GovernedHandoffCutCConfirmation::test_C_W23a_a_confirmation_during_the_fence_waits_and_keeps_the_history`). No generator crosses 8 base phases × 4 outcomes | today's C-W commits | the matrix: 32 traces + 5 obligations + the D-057 leg (`MERGED_FLOORS_PROPOSAL.md:56`); +floor | Cut C integration. The merge-hold-transfer leg needs G-A15-a (none) |
| G-A6-b | "Author the remaining 645 cases (824 − 179)" | none | No file under `packages/spine/tests/corpus` changed from `main` | — | all; +floor | nothing (authoring) |
| G-A7-a | "Screens for the 10 API-only acts, with focus-to-result and async announcements" | none | 0 non-test `web/src` references to each of `/ratify`, `/route`, `/not-campus`, `/attest-verification`, `/corrections`, `/confessions`, `/reopen`, `/close`, `/withdraw`, `/instruction` | — | all ten; +floor | after G-A2-a (the founder's act 10) and Q6 (map `:485`; §5 item 24) |
| G-A7-b | "The 24 task scripts … as browser-driven runs" | none | No browser harness exists | — | all; +floor | after G-A7-a (map `:486`) |
| G-A7-c | "The 50-row WCAG matrix document" | partial† | `design/ACCESSIBILITY_MATRIX.md`: 50 criterion rows (`grep -c '^| \[\?[0-9]\.[0-9]'` → 50; 50 distinct ids). `:3` "All 50 criteria are NOT VERIFIED here … it does not promote G-A7-c" | R16 `accessibility_matrix` (c86442cf) | the row's words are met by the document; no row is verified; +floor | nothing |
| G-A8-a | "The oracle meta-suite: 24 tests (6 gates × passes, absent, nonzero, falsely-reported)" | none | `evals/` and `test_gate_shards.py` are unchanged | — | all; +floor | nothing. It is an instrument change (+B), and its subject `evals/run_evals.py` is sealed (read only) |
| G-A8-b | "The 1,440-case injection corpus" | none | — | — | all; +floor | nothing |
| G-A9-a | "An as-of query layer over `spine.events` (system time) and … (valid time)" | partial | as AC-9 — a stored-time selection over `spine.events` only. `criteria/people.py:389` reads `as_of`/`valid_from` for current use; there is no as-of query | R16 (as AC-9) | the valid-time half; the read disclaims history; +floor | nothing |
| G-A9-b | "The generative harness: 1,000 histories, 5 queries each" | none | — | — | all; +floor | after G-A9-a (map `:492`) |
| G-A9-c | "The 23P01 exclusion-constraint leg" | none | `git grep 23P01` → empty. Memberships (`0050:91-92`) have `valid_from`/`valid_to` CHECKs and no EXCLUDE. No migration creates `btree_gist` | — | all; +floor | nothing named. Whether an EXCLUDE needs `btree_gist` is not established |
| G-A10-a | "`resume_send` and `mark_ambiguous` wired into the beat, a claim reaper and a visible dead-letter" | none | `notify.send::resume_send` (`:1070`) and `::mark_ambiguous` (`:1750`) have 0 production callers. `worker.py:196`: "`resume_send` and `mark_ambiguous` are not run" | — | all; +floor | nothing (the thresholds are provisional, ruling 72) |
| G-A10-b | "Reopen `outcome_ambiguous` for `delivery.resent_on_ambiguity` (a migration)" | none | The literal is seeded (`0002:69`) and has no producer | — | all; +floor | after G-A10-a |
| G-A10-c | "The coordinated wire/event candidate (U12, a different lineage's maker)" | none | — | — | all; +floor | after G-A10-a; it requires another lineage's maker |
| G-A10-d | "The kill harness: 12 durable boundaries × 250" | none | The Cut C process-death witnesses cover handoff attempts, not sends | — | all; +floor | after G-A10-c |
| G-A11-a | "Routing properties from depth 24 to 2,000 per property" | none | `test_route_properties.py` and `route/` are unchanged | — | all; +floor | nothing |
| G-A11-b | "A recipient-resolution property suite over `criteria/*`" | none | `criteria/` is unchanged | — | all; +floor | nothing |
| G-A12-a | "The salted-commitment (blob-substitution) check in both verifiers, and the `tsa2_ref` … writer" | none | `verifier/verify_libration_export.py` and `packages/spine/proof` are unchanged. `tsa2_ref` (`0002:250`) has no writer | — | all; +floor | nothing named. It is a verifier change (+B). Whether it touches the held per-card verifier lane (C stop note `:100`) is not established |
| G-A12-b | "The 342-fixture tamper corpus" | none | — | — | all; +floor | after G-A12-a |
| G-A13-b | "The appeal producer and route: `appeal.opened` … `appeal.answered` sealed" | none | as AC-13 | — | all; +floor | after G-A13-a (WAITS-FOUNDER; map `:503`) |
| G-A13-c | "The departed-member door with proofing" | none | `confirmed_departed` is only an audience-status word in `0007:80` | — | all; +floor | after G-A13-a |
| G-A13-d | "The post-shred `record-expired` answer (the first `shred_envelope` caller)" | none | `store.envelope::shred_envelope` (`:84`) has 0 callers. `record_expired` is only a CHECK word in `0004:221` | — | all; +floor | after G-A13-a |
| G-A13-e | "The 120-case identity × record × coverage matrix" | none | — | — | all; +floor | after A13-b..d |
| G-A14-a | "A caller for `reassess_notice`, so that the magnitude guard parks a notice" | partial (callee hardened; groundwork; no caller) | `notify.reassess::reassess_notice` (`:175`) has 0 production callers. Groundwork: `notify.living_candidate::acquire_candidate` ("There is deliberately no product caller", `:3`) and `notify.audience_delta::evaluate` ("Pure, unused"). Witnesses: `test_reassess_identity::ReassessIdentity::test_equal_count_swap_requires_a_new_approval`; `test_living_candidate::LivingCandidateInputs::test_invalid_inputs_refuse_before_any_sql_without_values`; `test_audience_delta::AudienceDiagnosticContract::test_strict_directional_and_inclusive_cumulative_boundaries` | R16 pr64-65, pr66, pr67, pr68, pr70-73, pr74 | the caller; +floor | `living_candidate.py:3`: "Production purpose/access-audit custody" is unresolved — possibly the founder's |
| G-A14-c | "The ≤10% benign false-redirect ceiling, measured per lane" | none | — | — | all; +floor | after G-A14-b (WAITS-FOUNDER; map `:509`) |
| G-A15-a | "A merge performer (`card.merged`) with hold transfer" | none | `card.merged` is seeded (`0002:81`) and appears only in the lexicon | — | all; +floor | nothing |
| G-A15-c | "Retention performers: the in-gap shred and hold (`retention.*`)" | none | No `'retention.` producer outside tests and statespec | — | all; +floor | nothing named |
| G-A15-d | "A restore inside the anchor cadence: a restore target and the re-execution legs" | none | No `restore.performed` producer | — | all; +floor | map `:513` "after §5 item 9" (the restore target and pinned box are the founder's) |
| G-A15-f | "The worst-night harness: 3 boundary runs × 11 perturbations × 16 assertions" | none | — | — | all; +floor | after A15-a..e (A15-e is WAITS-FOUNDER) |
| G-A16-a | "The elevation producer at route time (own-chain and person-implicating)" | none | No writer of `spine.reports.shield_level` (`0004:75-76`) in W2 code; `route/` is unchanged | — | all; +floor | nothing (see the Part 4 risk) |
| G-A16-c | "A shielded export view, and the static schema proof" | none | `proof/export.py` has no shield term | — | all; +floor | after G-A16-a |
| G-A16-d | "The 100 + 100, 100/100 and backup-30 legs over the registry matrix" | none | — | — | all; +floor | after A16-a..c (A16-b is WAITS-FOUNDER) |
| G-J4-a | "U2d: ship `infra/migrate.py` in the image, or state the host prerequisite" | partial† | `infra/README.md:161` "## 2026-09-28 — Existing migration-host prerequisites (G-J4-a / U2d)". `Dockerfile:89` still copies `packages/` only | R16 `migration_host_docs` (36a33696) | the image option is untaken ("The separate image-packaging choice remains open", `infra/README.md:166-167`) | the image option would edit `Dockerfile`, which is sealed |
| G-J4-b | "A process-level E\* test: uvicorn and the worker as real processes" | **built locally** (not admitted to E\*) | `test_process_export::ProcessExport::test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict` spawns `-m uvicorn` (`:150`) and `-m packages.spine.worker` (`:132`), and runs `verifier/verify_libration_export.py` (`:40`). A recorded run is the R16 oracle GREEN (C r16-ROOT `:3,:5`) | R16 `process_export` (1e007c3b, f020f32c, 87f5b38a) | E\* admission: its docstring says "E\* admission needs a dated doctrine append and an independent door; this module cannot admit itself" | nothing |
| G-J4-c | "A watcher on `last_beat_at` that pages on a stopped beat" | partial | `operations.beat_watch::main` (`:569`) and `::evaluate` (`:371`) observe `last_beat_at` and dispatch to `operations.alert_port::FictionalLocalPort`. Witness: `test_beat_watch::BeatWatchProcesses::test_real_stopped_worker_receipt_recovery_restart_second_episode` | R16 `fictional_stopped_beat_observer` (8 commits, bac3623b…23617d7d) | "pages": the receiver "is not a pager, operator, subscriber, device or real transport" (`infra/BEAT_WATCH.md:74`). It writes no page-lane row | a real recipient (excluded) |
| G-J5-c | "Sync the public verifier mirror … This is a network act" | none | — | — | all | a network act |
| G-I-2g | "[absent] The inbound webhook accepts Twilio's form-encoded body" | none | `sms_inbound` (`app.py:706`) still takes `SmsInboundIn` JSON; no form or signature code | — | all | after G-I-1g (WAITS-FOUNDER) |
| G-I-4g | "[absent] SNS signature validation on the email events webhook" | none | — | — | all | after G-I-3g (WAITS-FOUNDER) |
| G-FM-3 | "AC-12's anchor freshness ≤5 min, measured throughout G-FM-2" | none | — | — | all; +floor | G-FM-2 (WAITS-FOUNDER) |
| G-FM-4 | "AC-15's restore leg, timed on the pinned box" | none | — | — | all; +floor | rides G-A15-d; the pins are the founder's |
| J-1.interrupted | "Failure path, interrupted session for a member (J1)" | none | `report_read` (`app.py:523`) still says only J-1.outsider's one state | — | the status door | G-A13-a (WAITS-FOUNDER), per the row |
| J-1.appeals | "Failure path, appeals … nothing produces an appeal (AC-13)" | none | as AC-13 | — | all | AC-13 / G-A13-a |
| R-S7b.store | "The store itself refuses a terminal while an audience is owed (I1) or a notice is live (I5)" | **built locally** | `migration:0126_stored_terminal_holds.sql` (PR-42, C `PRESUMED_RULINGS.md:688`). Witnesses: `test_store_terminal_holds::StoredTerminalHolds::test_each_terminal_refuses_each_independent_hold_on_card_update`; `test_store_hold_api`; `test_store_hold_upgrade`. A recorded run is the R16 oracle GREEN | R16 `stored_terminal_holds_and_truthful_refusal` (bf1c38b4, 9ccac87b); `stored_hold_integration_compatibility` (0ae84714) | `0126:4` "Full I6, escalation/provenance and overlay expansion are NOT this predicate". The row's "whether it is owed is map §5 item 7" is answered only by a presumed ruling | nothing (PR-42 is reversible by the founder) |
| SC-standing | "The member's own standing surface: held, warned, appeal" | none | — | — | all | "G-A13-a's neighbour" (row); the appeal leg is after G-A13-a |
| SC-P1.dependency-register | "The dependency register, live from Phase 1 (E5.7)" | none | `3_Engineering.md:2156` still reads "⚠ Stub". No register file exists | — | all | nothing named. If its home is the constitution, `3_Engineering.md` is sealed |
| G-J3-e | "A last inch a named human walked stays walked" | **built locally** | f0aa0e0b changed `notify.restore_reach::open_restore_reach_tasks` (`:667`) and `::resolve_restore_reach_task` (`:803`). Witness: `test_walked_reach::WalkedReach::test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page`. A recorded run is the R16 oracle GREEN | R16 `walked_reach` (aa07ed81, dce995c3, af91071b, f0aa0e0b, 30ef4c63) | the row: "Whether a walked task counts as reach may be canon's". It is answered only by presumed PR-18/PR-19 (C `:438`, `:450`) | nothing (presumed and reversible) |
| G-A14-d | "The six person-danger tripwire classes ruled on 2026-09-02 … and 2026-09-03" | none | `tripwire.py` changed only its anchor, version and comments | — | all; +floor | the stems are the founder's (the row; `RULINGS_2026-09-24.md:1058` "not seated … and remain his") |
| R-S1.sms-help | "Ruling 19 … an inbound HELP files a card" | **built locally** | `route:POST /webhooks/sms/inbound`: `sms_inbound` (`app.py:706`) takes "the damped intake path and retains its keyword" (`:725-726`, `:759-810`). Witness: `test_sms_help::SmsHelp::test_HELP_files_a_marked_card_visible_to_human_intake`. A recorded run is the R16 oracle GREEN | R16 `sms_help` (a42ec275, 8718325d, 1d615cec, cee5376e) | nothing I found against the row's words | nothing |
| G-A14-e | "Ruling 14 loosens the tripwire's leading anchor" | **built locally** (EXACT only) | `tripwire.py:301` compiles EXACT as `re.escape(_fold(t)) + r"\b"`; `TRIPWIRE_VERSION = "v1.6"` (`:39`). Witnesses: `test_intake::IntakeSliceTest::test_ruled_exact_leading_anchor_preserves_other_boundaries`; `test_api::ApiSliceTest::test_exact_leading_hit_reaches_priority_then_confirmed_deflection` | R16 `tripwire_anchor` (8b8dae70, b84c8da6) | STEMS keep their leading boundary, by PR-29's narrow reading (C `PRESUMED_RULINGS.md:580-585`) of ruling 14 (`RULINGS_2026-09-02.md:27`, which names `_EXACT`). The counts are not re-measured; +floor | nothing (PR-29 is reversible) |
| R-S1.overflow-delete | "The Gate A role swap loses reports: spine_app has no DELETE" | none | `damper.py` still deletes from `spine.intake_overflow` (`:980`, `:1015`, `:1103`). The grant at `0116:50` is unchanged. W2's damper diff is a 3-line comment | — | all | a hold: "Overflow DELETE/maintenance … remain held" (C stop note `:102`) |
| G-A14-f | "the intake surface reads the safety-posture route on load to elevate … the 911 line" | **built locally** | `web/src/ReportPage.tsx:41` fetches `/api/intake/safety-posture`. Witnesses: vitest `web/src/a11y.test.tsx:462` "reads posture before typing and keeps true guidance above a usable form"; `test_intake_interstitial::Interstitial::test_an_open_breaker_ELEVATES_the_safety_line` | R16 `outage_surface` (d3939c4a, 37d1e22b, 69a78de7) | the vitest witnesses are outside the seven oracle rows (C r16-ROOT `:5`); +floor | nothing |
| G-J3-f | "Journey 3's forged approvals … Owed: a witness that refuses both" | none (no W2 change) | Candidates exist on `main` and in W2 and were **not driven against D1/D2 by me**: `test_console_approve::ApproveRoute::test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR` (D1's shape) and `test_console_route_guard::TheConsoleAuthorizationCensusIsDerived::test_EVERY_console_route_is_gated_except_the_named_exemptions` (D2's shape) | — | a witness shown to refuse both | nothing |

---

## Part 2 — the 59 AMBER rows

**How to read the table.**
- The middle column is the one thing that keeps the row AMBER, in the ledger's own words.
- **"Moved"** means W2 changed that stated reason. When I say "no" with no other evidence, it means the named mechanism and witness files are unchanged between `main` and W2 (`git diff --name-only ac26388c HEAD`), or the change touched only fixtures.

| id | what keeps it AMBER (ledger's words) | W2 moved it? |
|---|---|---|
| L-S2 | "Witnessed only on a stand-in: the loop test's mind is stubbed" | no (`understand/` unchanged) |
| L-S4.close | "The loop test closes by a direct `record_poll` call instead" | no (`test_living_loop.py:2545`) |
| L-S5.verify | "The reporter ride-back and the sample sends are missing (G-LS-1)" | no |
| L-S6 | "Step 2, the doubt-margin expansion, is not invoked (G-LS-3)" | no. `draft.py` changed only in db78ef9c (writer order) |
| L-S7 | "This runs over the fake wires only (ruling 71)" | no |
| L-S8 | "AMBER because no door could verify a real TSA" | no (`proof/` unchanged) |
| AC-1 | "One scenario runs once today. β … is not walked. There is no real understanding pass" | no. The 0126 stored holds are adjacent, not the stated reasons |
| AC-2 | "Lock 1's type check is not on the send path … G-1 is not on `main` … The policy floors are not built" | no (`load_token` has 0 callers) |
| AC-3 | "The schema admits an email row at `gateway_accepted` (docket A3)"; floor UNMEASURED | partly toward G-A3: 64 receipt cells (R16). Whether the email-row admission changed is not established |
| AC-4 | "The retry ladder is owed. SEC-5 is open" | partly — Part 3 |
| AC-5 | "It is timed only in isolation, on a stubbed call" | no |
| AC-6 | "179 of 824 cases authored" | no |
| AC-7 | "Ten console acts have an API route and no screen. No assistive-technology run" | no on the stated reasons. W2 adds the WCAG document, `lang` on two server documents (70eeb8ad) and retires a readability allowance (19840c1e) |
| AC-8 | "two are waived by the founder and not removed. Whether the full oracle is green …" | the R16 full oracle is recorded GREEN at `76ba356a` with the two waivers "printed unchanged" (C r16-ROOT `:3,:5`). That is not W2's tip, and a full oracle is "owed" (checkpoint `:28`) |
| AC-10 | "Resume, the reaper and the dead-letter are not wired" | no |
| AC-11 | "Routing runs at 24 examples per property … The recipient-resolution suite is missing" | no |
| AC-12 | "The salted commitment, the second signer and every load leg are missing" | no |
| AC-14 | "the tripwire covers 2 of 12 lanes … `reassess_notice` has no production caller" | no on the stated reasons (the anchor and posture read are separate rows) |
| AC-15 | "Merge, retention, restore and the exit ceremony do not" | no |
| AC-16 | "Nothing sets `shield_level = 'elevated'`. The export carries the whole tenant chain" | no |
| G-LS-3 | unsettled: "whether step 2 is Phase-1 scope" | no |
| L-S4.machine-done | "rest on a store-entry witness outside E\* and the carve-out list" | no |
| L-S7.zero-audience | "AMBER because both witnesses are isolated" | no. Its `test_terminal_organ` fixture was adapted for 0126 (bf1c38b4) |
| G-A2-d | unsettled: "whether that is AC-2's lock-3 policy floor is not settled" | no |
| G-A6-a | "No confusion matrix is computed" | no |
| G-A15-b | "door 4525's report is the one door on these witnesses" | no |
| J-1 | "The member cannot follow up beyond one read" | no. HELP now files a card (R-S1.sms-help) |
| J-2 | "Ten console acts have no screen" | no on the stated reason. W2 adds two read panels, and console reads refresh with the seat (7f652cc0) |
| J-3 | "A running process wires no provider … There is no reply path" | no |
| J-4 | "a database restart under a standing worker is not recovered … No door ran a uvicorn process … a watcher on the mark and a restore are not built" | partly. A real-uvicorn witness exists (G-J4-b) and a watcher exists (G-J4-c, partial). The send-crash, reaper, dead-letter and restore clauses are unchanged. The restart clause conflicts with G-J4-d (Part 5 D2) |
| J-5 | "The as-of question cannot be asked (AC-9)" | partly. A stored-time selection exists and disclaims being the as-of answer (`ledger.py:261`) |
| J-1.distress | "Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5" | partly. Door 4550's false `member_web` seal is refused (R16 PR79). The rest is in Part 3 |
| J-1.ambiguity | "there is no screen … U3 abstention is not walked" | no |
| J-all.inaccessible | "No assistive-technology run exists (AC-7). Ten acts have no screen" | no |
| J-2.interrupted | "server-side revocation is a seam (a copied token outlives logout)" | no |
| J-2.unavailable | "a seam with no pager wire … (no seat binding) … backup seat is missing" | no in W2. Held Cut C adds emergency pages on the same seam (Part 3) |
| J-3.stale-approval | "The fence is witnessed in isolation. G-1 is not on `main`" | no |
| J-3.delivery | "An ambiguous send is terminal with no reconcile … no running-process producer" | no. The walked reach and the queued-sibling recovery (25b48aef) are adjacent |
| J-all.privacy | "Missing: an elevation producer. The export is the whole tenant chain" | no |
| G-J1-b2 | "the act … is witnessed only in isolation and the one E\* witness … opens the link only" | no |
| J-1.outsider | "the reporter-facing words await the founder's word and no screen links to the read" | no |
| I-1 | "[seam] … NOTHING in this repo can reach a phone" | no |
| I-2 | "It takes JSON, not Twilio's form-encoded body" | no (HELP added, still JSON) |
| I-3 | "[seam] Email outbound (SES)" | no |
| I-4 | "[sandbox] … SES has never driven it" | no |
| I-6 | "No production signer posts to either" | no |
| I-7 | "[unconfigured] … until both rows are his" | no |
| I-8 | "[stub] … The stub's witness is isolated" | no |
| I-10 | "[seam] … A page row therefore claims only that the LAW ran" | no in W2. Cut C adds an `emergency_handoff` page subject (Part 3) |
| I-11 | "the public mirror's sync is not established (G-J5-c)" | no |
| R-S1.handoff-state | "The witnesses are isolated" | no (`test_overlay_release` unchanged); Part 3 |
| R-S1.sms-body | "The witness is isolated" | no |
| R-S2.pin | "The witness is isolated" | no |
| R-S7.ceiling | "The witnesses are isolated; the exhaustive matrix is G-A3" | no. There are more isolated witnesses, e.g. `test_delivery_receipt_matrix::DeliveryReceiptMatrix::test_sms_and_email_never_claim_read_or_rewrite_receipt` |
| R-S8.tamper | "this row's evidence holds no line the test's rule 13 reads as that module's green run" | no (`evidence/` unchanged) |
| R-S8.truncation | the same clause | no |
| R-S8.immutable | "No tracked record shows this module green by name" | no. The R16 record gives no per-module counts (r16-ROOT `:5`) |
| SC-P1.judge-charter | unsettled: "no judging feature exists in Phases 1–4 by design" | no |
| G-J4-d | "no §2 artifact … not in door 4579's recorded run … a half-open socket is not detected" | no. `test_worker_seams` changed only in fixture release (cefdceca, 6fb549df) |

---

## Part 3 — the governed emergency handoff against its rows

**What Cuts A and B establish in W2** (by name):
- **The migration.** `0127` adds eight relations: the global `emergency_handoff_settings` (`:80`) and seven tenant relations (`:93`, `:120`, `:126`, `:141`, `:180`, `:208`, `:229`).
- **Proof literals and the cap.** It adds the proof literals `emergency_handoff.artifact_ratified`/`artifact_revoked` and `redirect.handoff_progress`, and the page subject `emergency_handoff` (per W2's `ARCHITECTURE_MAP.md`). The start cap `eh_budget` is at `:1172`.
- **The producer.** `triage/handoff.py` holds the artifact producer, its reads, revoke and claim (13 public symbols, which agree with the map).
- **The fake.** `triage/handoff_fake.py::GovernedHandoffFake` is the durable fake.
- **The routes.** Six console routes: `POST /api/console/emergency-handoff/artifacts`, `GET …/artifacts/{artifact_id}`, `POST …/revoke`, `GET /api/console/emergency-handoffs`, `POST …/{episode_id}/claim`, and `GET /api/console/cards/{card_id}/emergency-handoff`.
- **The witnesses.** Counted with `grep -c '^    def test_'` and `grep -c '^    def acceptance_'`:
- `test_governed_handoff.py`: 91 test methods + 2 acceptance methods.
- `test_governed_handoff_races.py`: 32 test methods + 1 acceptance method.
- **No performer.** `worker.py`, `paging.py` and `triage/release.py` are byte-unchanged from `main` (`git diff --quiet` → rc 0), and `worker.py` has 0 `emergency_handoff` strings.
- **Recorded runs:**
- The whole governed module ran 82 tests, `FAILED (failures=1)`, the Walking test alone (checkpoint `:26`).
- The export transport case ran ok (`:24`).
- The 30-minute page acceptance PASSED on `fa196756`, and is owed again (`:25`).

**What Cut C adds** (P at `419912b4`, held, and refused by both of its doors):
- **The performer.** `handoff.py::sweep` (P `:1315`) and its helpers, including intent, fence and dispatch (`_intent :1110`) and permit reservation (`:1164`), which uses Cut B's store cap. It manualizes `ladder_exhausted` at `:1148`.
- **The pages.** `paging.py::page_emergency_handoffs` (P `:340`), which ignores the calendar window.
- **The organ.** `organ("emergency_handoff", …)` (P `worker.py:1695`), first in the beat and ungated.
- **The recorded run at its tip:** 91 OK, 32 OK, and the Walking test green (checkpoint `:34`).
- **Still owed:**
- cure 4680 and a re-judgment by both doors;
- a second witness unit for five paths (`:39`);
- the acceptances and a full oracle (`:38`);
- FF-1 to FF-5 (`:44-50`).
- **A finding about SMS cards.** P's `_UNDISCOVERED` (`:829`) nominates only cards whose overlay is `contact_attempted`. An SMS tripwire card sits at `engaged`, so it gets no episode and no page.

| row | Cut A + B in W2 | Cut C, once integrated | what REMAINS against the row's words |
|---|---|---|---|
| AC-4 (AMBER) | the standing class and the store; no ladder runs | a finite ladder over the fake, 1–4 contacts at a 60 s cadence (v1 settings); overdue and manual pages | the SMS path (below). SEC-5 (`damper.py:34` still reads "SEC-5 REMAINS OPEN"). The floor of ≈40 traces is UNMEASURED. Receipts are fake only (the contract excludes real contact, `:183`) |
| G-A4-a (RED) | nothing. PR79's refusal (R16) makes an SMS card's lack of a seal explicit; its card read says `no_compatible_predecessor` | nothing: discovery skips `engaged` cards | **all of it: the SMS deflection seal**, and the queued-web `contact_attempted` writer, which is behind the "queued render" hold (stop note `:102`). `test_api::ApiSliceTest::test_exact_leading_hit_redirects_while_queued_without_a_card` shows a queued web report redirects with no card to seal |
| G-A4-b (RED) | the cadence and cap constants (`0127:84-88`); the permits table; the store refuses a permit when 10 already fall inside 70 s (`eh_budget`), and that refusal is latent with no producer | the ladder and the permit reservations that make the cap bite (C-W21a–c) | the ladder is one attempt per contact, and the cadence is provisional (ruling 72). **SEC-5's issuance limit: not established as met.** The cap limits governed fake starts per tenant; it does not limit episode creation. Contract 4650 `:183` says no "full AC4/SEC5 completion is claimed", the stop note `:96` says "it does not close all of AC4 or SEC5", and the damper comment is unchanged |
| G-A4-c (RED) | **built locally** (Part 1) | nothing to the class | FF-4 (the literal table cites contract 4650, which is not in W2). PR-81 (C `:1016`) records the 0091 caution "minting vocabulary is a founder act" as preserved, not repealed — the founder may reverse it. Synthetic tenants only (the contract says so at `:9`; the non-synthetic leak is door 4679's B1, under cure) |
| G-A4-d (RED) | ingredients: fence, store and fake witnesses | the C-W families (discovery, the ladder, process death, cap, confirmation races) | **the ≈40-trace matrix itself**: 32 = 8 base phases × 4 outcomes, plus merge hold transfer, duplicate receipt, manual exhaustion, premature terminalization, desk failure and the D-057 leg (`MERGED_FLOORS_PROPOSAL.md:56`). The merge leg needs G-A15-a (none). The contract excludes dependency-danger (`:183`) |
| R-S1.handoff-state (AMBER) | the row's own witnesses (`test_overlay_release`) are unchanged | C-W23a–c exercise confirmation racing dispatch | "The witnesses are isolated" stands; E\* admission is a door's act |
| J-1.distress (AMBER) | the false `member_web` seal path is closed by R16 PR79 (`app.py:443`) | the ladder, for web-predecessor cards only | **the SMS dead end is unchanged** (an `engaged` card is never discovered), along with the ten lanes (G-A14-b, WAITS-FOUNDER) and SEC-5 (as above) |
| I-10 (AMBER) | the migration widens the page subject | a second page subject on the same seam | a seam only; no pager wire |
| J-2.unavailable (AMBER) | an owner-claim route (`…/claim`) | window-blind emergency pages | no pager wire; the page answer's seat binding is not established by me; the shield backup seat is WAITS-FOUNDER |
| R-S1.handoff (GREEN), R-S1.deflection (GREEN) | the new routes require a session (`GovernedHandoffCutBProducer::test_z_all_new_routes_require_actual_session`). R16 adds a non-web refusal to the render route | — | the states are unchanged; no regression was measured by me |
| J-5 / L-S8 (AMBER) | the additive `verifier/EXPORT_FORMAT.md`; the transport case passed (`:24`) | — | per the checkpoint (`:24`), the transport case does not prove "card-free whole-verifier coverage or external anchoring" |

---

## Part 4 — the next eight units, ranked

**Scope rules I applied.**
- **Excluded:** every WAITS-FOUNDER and SCOPE row, everything behind a hold, and anything needing a real provider or the network.
- **Sealed check:** no path below is in either sealed list (`tools/session.py:108` and the C stop note `:107`).
- **Sizes** use the brief's scale: S = one maker, under a day; M = two to three units; L = a campaign.

**Unit 0 is not ranked because it is in flight:** Cut C's cure, then doors, integration, the second witness unit and the acceptances. Units 3 and 4 wait on it.
- Units 3 and 4 touch `worker.py` or the performer.
- Landing them beside Cut C is the E-7 error (THE_HANDOFF §8.8).

### 1. G-LS-1 — the ride-back ask (M)
- **Rows it serves:** G-LS-1; L-S5.verify; AC-1's β/ride-back leg; J-3's "no reply path".
- **Why it ranks first:**
- The reporter is never asked whether the fix held; the loop attests on the basis "no sample send exists yet" (map `:310`).
- AC-1 requires a "reporter ride-back" (`GROUNDWORK.md` AC-1 row).
- It is prerequisite to units 2, 8-alt and G-A1-a.
- The words are seated (ruling 90; `SEATED_SENTENCES_2026-09-24.md:9`).
- **What it touches:**
- `verification.py` (`attest_verification :191`)
- `api/app.py` (`notice_page :986`)
- `notify/token.py` (`issue_token :243`)
- `notify/dispatch.py` (`proceed_to_wire :738`)
- the literal `verification.ride_back_sent` (`0002:85`)
- **Migration:** possibly one (map `:463`: "0–1 migration").
- **Witnesses, red first:**
1. One end-to-end test: a report reaches `work_done`; the reporter's fake SMS carries an opaque link; the page asks the seated question; YES seals `verification.confirmed` with class `reporter_ride_back`; attestation is refused while the reporter can be asked; the export is GREEN in the published CLI.
2. Isolated witnesses only for written failure modes: a forged or used token, a double answer, and "I can't tell" sealing nothing.
- **Could become the founder's:** a machine-initiated send needs an approval basis (AC-2). Deciding who authorizes a standing send class is the reserved fork contract 4650 names (`:11`).

### 2. G-LS-2 — ruling 76's accessible-entrance story as one end-to-end run (S, after unit 1)
- **Rows it serves:** G-LS-2; L-S4.close; AC-1 β; it unblocks G-A1-a.
- **Why:** it is the walking skeleton's own definition (`GROUNDWORK.md:206`), and it retires the stand-ins at `test_living_loop.py:2545` and `:2571`.
- **What it touches:** a test module under `packages/spine/tests/`, and product code only if protect completion has no organic producer for this story (not established).
- **Migration:** none expected.
- **Witness:** the story itself, red until unit 1 lands.
- **Could become the founder's:** E\* admission is a dated append to `exchange/TESTING_DOCTRINE.md` §8. A milestone claim must not be headlined.

### 3. G-A4-a, SMS half — the SMS distress card leaves its dead end (M, after Cut C)
- **Rows it serves:** G-A4-a; J-1.distress; AC-4.
- **Why:** a person who texts a danger word gets the 911 reply, and then the card sits `engaged` forever. It gets no episode and no page, and it can reach no terminal lawfully.
- **What it touches:**
- `api/app.py::sms_inbound` (`:706`)
- `triage/handoff.py` (the source read, `:704-721`) and the performer's `_UNDISCOVERED`
- **Migration: yes.** 0127's predecessor predicate is `member_web`-only (contract §3), and 0127 cannot be edited.
- **Witness, red first:** an end-to-end run: SMS tripwire → reply → seal → episode or visible manual obligation → page → a named human confirms → the terminal is permitted → the export verifies.
- **Could become the founder's:**
- whether an SMS reply counts as a rendered deflection (`app.py:415` "a seal for an unshown surface would be a false event");
- widening eligibility beyond PR-81's representation.
- The queued-web half is behind a hold and is excluded.

### 4. G-A10-a — send-crash recovery: resume, the ambiguous sweep, a reaper and a visible dead-letter (M, after Cut C)
- **Rows it serves:** G-A10-a; AC-10; J-3.delivery; J-4. It unblocks G-A10-b to d.
- **Why:** a recipient whose send was in flight when the worker died is never retried or told, and the operator sees nothing (`worker.py:196`).
- **What it touches:**
- `worker.py` (`beat`)
- `notify/send.py` (`resume_send :1070`, `mark_ambiguous :1750`) and `notify/dispatch.py`
- a console read
- **Migration:** possibly, for the dead-letter or `superseded` state that L-S7.zero-audience's ceiling names.
- **Witness:** a real worker killed between claim and wire; the next beat resumes it or marks it ambiguous; the operator reads it.
- **Could become the founder's:** the thresholds are provisional under ruling 72. Re-sending an ambiguous row is G-A10-b; keep it out.

### 5. G-A1-b — the late not-campus performer (M)
- **Rows it serves:** G-A1-b; AC-1's D-059 leg.
- **Why:** it is the operator's honest late exit for a card whose audiences were already told. The read panel already exists (PR-30).
- **What it touches:**
- `statespec/model.py` (`late_not_campus :281`)
- `store/fold.py` (`:96-104`, a named human act)
- `api/console_api.py` (next to `console_dispose_not_campus :1250`)
- `console/disposition_read.py`
- `notify/lifecycle.py`
- **Migration:** not established.
- **Witness:** an end-to-end run: guided card → named human disposes it late → audiences discharged or final update → terminal → export.
- **Could become the founder's:** PR-30's two unresolved items (C `:588`).

### 6. G-A16-a — the reporter-shield elevation producer (M)
- **Rows it serves:** G-A16-a; AC-16; J-all.privacy. It unblocks G-A16-c.
- **Why:** it protects a reporter who implicates a person. Nothing writes `shield_level = 'elevated'` today (the column is at `0004:75-76`).
- **What it touches:**
- `route/apply.py` (`route_card :440`)
- `console/queue.py`
- U1's `person_implicating` (TCR-1, `ARCHITECTURE.md:110`, `:258`)
- **Migration:** not required for the column; a monotone-elevation guard would need one.
- **Witness:** a person-implicating report elevates at route time; an implicated-chain seat is refused the content; a pure condition report does not elevate.
- **Could become the founder's:** "Elevated adds shield-officer review" (`GROUNDWORK.md` §7e), and the shield seats are the founder's (G-A16-b). Elevating before those seats exist may leave content with no lawful reader.

### 7. G-A9-a (the valid-time half) with G-A9-c (23P01) (M)
- **Rows it serves:** G-A9-a; G-A9-c; AC-9; J-5.
- **Why:** the verifier's question "what did the system know at T" is unanswerable today, and W2's read disclaims answering it (`ledger.py:261`).
- **What it touches:**
- `console/ledger.py` (`:290`)
- `criteria/people.py` (`:389`)
- memberships (`0050:91-92`)
- **Migration: yes**, for the EXCLUDE constraint. No migration creates `btree_gist`; whether one is needed is not established.
- **Witness:** a history built through the real stores, queried at two times, compared to an independent reference model; an overlapping membership is refused with 23P01.
- **Could become the founder's:** if the extension needs a database-owner act.

### 8. G-J3-f — a witness that refuses the forged approvals D1 and D2 (S)
- **Rows it serves:** G-J3-f; the integrity of J-2 and J-3.
- **Why:** an approval sealed under the wrong human's name, or a confession route without a session, left the journey rehearsal green (`evidence/doors/m4-j3-2026-09-25/DOOR-4551.md:137-138`).
- **What it touches:** tests only. **Migration:** none.
- **The unit may reduce to a measurement.** First establish, by the two sabotage runs, whether the existing candidates already refuse D1 and D2: `ApproveRoute::test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR` and `TheConsoleAuthorizationCensusIsDerived::test_EVERY_console_route_is_gated_except_the_named_exemptions`.
- **Could become the founder's:** no.

**Next after the eight, not ranked:**
- G-A15-a, merge with hold transfer. It also carries G-A4-d's merge leg.
- G-A14-a, the reassess caller. Blocked by "access-audit custody unresolved".
- The reporter's return, seated §3 (`SEATED_SENTENCES_2026-09-24.md:46`), on unit 1's token pattern. It serves J-1.interrupted, but the row itself cites G-A13-a, which is WAITS-FOUNDER. That is likely the founder's.

---

## Part 5 — disagreements between the ledger's prose, the map and the tree (none resolved)

**D1. R-S7b.store: the ledger says a test pins a store gap; the test now pins an engine refusal.**
- **Ledger `:296`:** "It does not today, and `test_console_holds::Holds::test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` pins the gap."
- **The test** (`test_console_holds.py:813`): "**2026-09-24 (R-1, door 4471 A3): INVERTED** … the statespec's `terminals_unblocked` refuses this card … no CHECK was added". It asserts 409 (`:837-838`).
- **What differs:** the test pins the engine's refusal, not the store's gap. This holds on `main` and in W2. In W2, 0126 also adds the store holds.

**D2. The ledger contradicts itself on a database restart under a standing worker.**
- **J-4 `:225`:** "A database restart under a standing worker is not recovered (… so run_forever never reconnects)."
- **G-J4-d `:330`:** "A standing worker survives a database restart … Built (f3051bc2…)".
- **The tree:** `worker.py:1644` says "…as `OperationalError`, for `run_forever` to reconnect."

**D3. G-A14-f: the ledger says no web file reads the posture route; W2 and its map say one does.**
- **Ledger `:336`:** "no file under web/ reads it".
- **W2:** `web/src/ReportPage.tsx:41` fetches `/api/intake/safety-posture`, and W2's `ARCHITECTURE_MAP.md:48` says "§5.1a(iv): the intake surface reads this ON LOAD".
- `main` agrees with the ledger.

**D4. R-S1.sms-help: the ledger says HELP files nothing; W2 files a card.**
- **Ledger `:333`:** "app.py:668-669 returns the HELP reply before intake and files nothing".
- **W2 `app.py:725-726`:** "HELP takes the damped intake path and retains its keyword".

**D5. G-A14-e: the ledger says both lists keep a leading boundary; W2 dropped it for EXACT.**
- **Ledger `:334`:** "still compiles both the exact list and the stems with a leading word boundary".
- **W2 `tripwire.py:301`:** EXACT has no leading `\b`; STEMS keep theirs.
- **Ruling 14** (`RULINGS_2026-09-02.md:27`) asks only to "loosen the leading anchor for `_EXACT`".

**D6. G-J3-e: the ledger says a walked last inch reopens; W2's witness says it does not.**
- **Ledger `:331`:** "today the next sweep opens a NEW task for the same person on the same notice".
- **W2 witness:** `WalkedReach::test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page`, driven by f0aa0e0b.

**D7. J-1.distress: the ledger's false-seal concern is refused in W2.**
- **Ledger `:227`:** the render route "could advance one and seal a false `surface: member_web` deflection".
- **W2 `app.py:443`** refuses any report whose source is not `member_web`.

**D8. A class of rows: RED with mechanism `—` while W2 holds the named mechanisms.**
- **The rows:** G-A4-c, G-J4-b, R-S7b.store, R-S1.sms-help, G-A14-e, G-A14-f, G-J3-e, plus the partial rows of Part 1.
- **Why the ledger's test does not refuse them:** its rule 11 reads only the mechanism column, and here that column is `—`.

**D9. Inside W2: the worker says nothing watches `last_beat_at`; a watcher now does.**
- **`worker.py:224`:** "nothing anywhere WATCHES this column".
- **`infra/BEAT_WATCH.md:3`:** "This independent process observes `spine.tenants.last_beat_at`". The mechanism is `operations/beat_watch.py`.
- The map quotes the worker's line (INV-4526 `:369`).

**D10. CDC ≥ 90: the map calls it measured; the test says it cannot be automated.**
- **Map INV-4526 `:343`:** "CDC ≥90 on templates: measured in isolation (`test_readability_floor`)". The ledger's AC-7 (`:143`) lists "the CDC readability floor on the templates" in the automated layer.
- **`test_readability_floor.py:157`:** "CDC ≥ 90 is a third of the floor and is NOT automatable here … OWED TO A HUMAN PASS". W2's `design/ACCESSIBILITY_MATRIX.md:13` says the same of the maps.

**D11. The map says the store enforces neither I1 nor I5; W2's 0126 enforces them.**
- **Map INV-4526 `:313`:** "The store enforces neither I1 nor I5 by constraint".
- **W2:** `0126` enforces I1 plus the owed and in-flight legs. This is a time difference, and it is also D1's subject.

**D12. Two sealed lists differ.**
- **C stop note `:107`:** "The sealed15 are … `CLAUDE.md` … `1_Vision.md`, `CAMPAIGN_CONTRACT.md`".
- **W2 `tools/session.py:108`:** `SEALED` has 12 entries. It lacks those three and names `packages/spine/understand/prompts.py` and `packages/spine/pyproject.toml` by full path.

**D13. Contract 4650's discovery permits more than the held performer nominates.**
- **Contract 4650 (C):** `:43` "Engaged-only and source-incompatible cases can have a manual discovery record"; `:65` "Discovery runs every beat".
- **P `handoff.py:829`:** `_UNDISCOVERED` nominates only `overlay='contact_attempted'` cards.
- "can" is permissive, so this may not be a violation; it is a gap against the SMS dead end.

**D14. The map and the seated sentences imply different dependencies for the appeal.**
- **The map** (INV-4526 `:503-505`) places appeal, departed-member and record-expired "after A13-a", the member session.
- **The seated §3** (`SEATED_SENTENCES_2026-09-24.md:46`) puts the reporter's return and its appeal on "the same token-page pattern", with no session.

**D15. Ledger rows restate figures against the ledger's own law.**
- **The law** (`:93`): "A capability cell never restates a date, a count or a run", "enforced at consolidation".
- **Rows that restate:**
- I-7 `:245` restates "59 run, 28 passed … ran_at 2026-08-29T04:42Z";
- AC-15 `:151` restates "7144 · 29492 · 45";
- AC-6 `:142` restates "179 of 824".
- These may be known debt rather than breach.

**Agreements I checked (not disagreements).**
- **W2's map headline figures agree with the tree:**

| map figure | tree measurement | command |
|---|---|---|
| 97 modules | 97 | `git ls-files 'packages/spine/*.py' ':!packages/spine/tests/*'` |
| 162 test-directory files, 153 of them `test*.py` | 162 / 153 | `git ls-files` over the test directory |
| 127 migrations | 127 | `git ls-files` over `db/migrations` |
| 61 routes | 60 top-level decorator lines, plus the indented `@target.get` at `app.py:1559` | `git grep` for route decorators |

- **The 0126 and 0127 rows of the map** (`0127` = 7, 30, 37, 7, 0) match HEAD when recounted by the map's own regex method, both at `ce911f40` and at HEAD. This holds even though `0127`, `console_api.py` and `handoff.py` changed after the map's last regeneration at `ce911f40`.

---

## Could not verify

- **No test was run by me.**
- Every "witness exists" is by name only.
- "Passes" appears only where C records it: r16-ROOT `:3,:5` (the full oracle at `76ba356a`, with no per-module counts) and checkpoint `:24-26` and `:34`.
- **No full oracle is recorded at W2's tip `9887e5b5`** (checkpoint `:28`: "owed").
- **The state of the C-W witnesses in W2** (committed red-first) is not recorded in anything I read.
- **Cut C after its cure** is unknown. I did not read the cure 4680 worktree, so every Cut C statement holds only as of `419912b4`.
- **Whether existing tests refuse D1 and D2** is not established; no sabotage run was made.
- **Whether the permit cap satisfies SEC-5, and whether an SMS reply counts as a rendered deflection**, are judgments. I did not establish either.
- **Whether AC-3's "email row at `gateway_accepted`" changed in W2** is not established.
- **E\* membership of any W2 witness** was not assessed; that is a door's reading.
- **The map's "474 public symbols"** was not recounted.
- **Thirteen R16 picks are attributed by adjacency**, not by patch-id (Basis).
- **Whether the web vitest witnesses ran at R16** is not established. They are not among the oracle's seven rows.
- **Depth of reading:**
- `ARCHITECTURE.md`: only `:110`, `:205-214` and `:258`.
- `GROUNDWORK.md`: §6 read only through Phase 1 (`:200-240`); §7e read at `:805-860`.
- `exchange/STANDING_AUTHORITY.md`: only SET TWO (`:87-111`).
- `exchange/TESTING_DOCTRINE.md`: only §2 and its §8 headings.
- **Walls:** nothing walled was opened, and nothing hold-close is quoted.
