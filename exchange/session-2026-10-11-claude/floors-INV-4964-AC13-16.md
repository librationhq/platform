*Saved verbatim by the orchestrating hand from worker 4964's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 4964: floors AC-13 to AC-16 measured on main `a2eed0dfb` (clock 15:06 IST)

**How I measured.** I worked on a scratch `git archive a2eed0dfb` with the walled paths excluded unopened; it is now deleted. Only Python 3.14.3 was run, not CI's 3.12. The ratified text is `exchange/MERGED_FLOORS_PROPOSAL.md:65-68` (MERGED FLOOR column), the ★ at `:4-7` and `:84-86`, and the amendment at `:99-125`. The property text is `GROUNDWORK.md:246-249` and `:307-350`. Each run is `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4964 PYTHONPATH=<scratch> python3 -P -m unittest packages.spine.tests.<module>`, one module per call.

## AC-13
**Ratified text (`:65`):** "Founder-lane 120-case matrix (the stronger structure — it separates identity status from record status from coverage status) with the sealed lane's honest-answer-class, throttle, and proofing legs asserted as mandatory strata, + the uniform-shape assertion extended to response-size buckets (founder-lane-unique, anti-enumeration)." The founder column defines the 120 as "12-cell identity×record×coverage matrix × 10 input/order variants".

| clause | grade | evidence |
|---|---|---|
| Un-anchored appeal routes to a named human; a sealed answer closes it | RED | `test_journey_1_member_reports.py:90-91`: "no producer — no route, no organ, no member door". The only non-test writers of `spine.appeals` are the probes at `db/apply_harness.py:949,953`. |
| Departed-member non-SSO door with proofing and a uniform failure shape | RED | No code found. The only grep hit outside tests is console seat validation (`console_api.py:3156`). |
| Post-shred `record-expired` | RED | It exists only as a CHECK value (`0004_intake_and_cures.sql:220-221`). `shred_envelope` (`store/envelope.py:84`) has 0 production callers. |
| 120-case matrix | RED | None exists. |
| Honest-answer-class stratum | AMBER (schema only) | Four classes plus the `answered_is_sealed` CHECK (`0004:210-227`). `test_appeal_permanence`: Ran 9, OK (17.1 s). It tests permanence, not answering. |
| Throttle stratum | RED | The only throttles are the intake damper's (§5.0 step 4). |
| Response-size buckets | RED | Nothing measures them. |

The ledger row (`CAPABILITY_LEDGER.md:149`, RED, "no producer and no member record route") agrees.

## AC-14 ★
**Ratified text (`:66`):** "★ Sealed's 12-lane × 200 corpus (the tripwire is bytes/tokens — script diversity IS the test; 3 languages under-tests exactly the 2:14 AM reporter the floor exists for) + the founder lane's operational legs, all lane-unique: 30/30 affirmative-control with the model UNAVAILABLE, 30/30 forced-refusal routing toward emergency review, and the ≤10% benign-false-redirect ceiling PER LANE (protects the safety desk from a lazy over-broad list). Magnitude-guard boundary cases fold into AC-11 property 18 (dedup noted)."

**What the ★ ratified.** The founder took the first recommendation (`:6-7`, "12 lanes + the operational legs"). The sealed column says what the corpus is: 2,400 utterances = 12 language/script lanes × 200. Each lane has 100 positives and 100 hard negatives, with at least 30 obfuscated positives and at least 30 literal-trigger-benign negatives. Simplified and Traditional Chinese are separate lanes, and campus activation adds lanes but never removes them.

| clause | grade | evidence |
|---|---|---|
| The 12 × 200 corpus | RED | Main has 28 cases: `tripwire_lanes.json` 18 + `t2_tripwire_lanes.json` 10, counted with Python over `cases`. By language: en 17 · es 3 · ar 3 · zh-Hans 3 · ko 1 · vi 1. 25 are marked `tripwire:false` (the file's own note calls them emergencies the lexicon misses) and 3 `true`. The corpus has 0 hard negatives and no obfuscated or literal-benign tags. The lexicon (`intake/tripwire.py:49-80`, v1.6) is English and Spanish only. |
| Affirmative control 30/30 with the model down | AMBER (mechanism), RED (count) | SMS reserved words at `api/app.py:264-270`. `test_intake_interstitial`: Ran 4, OK (20.8 s), covers the open breaker elevating the 911 line. There is no 30-case runner. |
| Forced refusal 30/30 | AMBER (mechanism), RED (count) | One witness: `test_triage.py:280-293`, a refused card sorts first. `test_triage`: Ran 19, OK (18.8 s). |
| ≤10% benign false-redirect per lane | RED | No benign set exists for any lane and nothing measures the rate. |
| Breaker open → redirect plus sealed deflection | AMBER | The tripwire runs before any model call (`test_intake`: Ran 17, OK, 17.4 s). The SMS deflection seal is missing (`test_journey_1…:92-101`). |
| Over-magnitude delta parks | AMBER | The re-touch exists (`notify/reassess.py:27-29`). `test_reassess`: Ran 4, OK (17.4 s), including `test_OUT_OF_BAND_growth_RETOUCHES_the_approver`. It has 0 production callers (`protect.py:220-222`, `escalation.py:39`). |

The ledger row (`:150`, AMBER) is right on "2 of 12 lanes" and on the missing caller. Its "28 of 2,400 utterances" counts cases that do not have the floor's shape: 25 of the 28 are lexicon misses and none is a hard negative.

## AC-15
**Ratified text (`:67`):** "Both, they answer different questions: the founder lane's 3 deterministic boundary runs (48/48 assertions — proves the exact guard boundaries) as the named core, + the sealed lane's 120 randomized-schedule replays in the three kill-window strata (proves composition under schedules nobody chose). The H-5 executable-spec co-gate (D-055) binds both." The amendment (`:108-113`) runs the restore leg on the pinned small box.

| clause | grade | evidence |
|---|---|---|
| 3 deterministic boundary runs, 48/48 | RED | No harness. A grep for `worst.night` or `kill.window` over packages, evals, tools and scripts finds 0 files. |
| 120 replays, stratified 40/40/40 | RED | None, and no record exists to read. |
| H-5 co-gate | GREEN as built, not yet bound to a harness | `test_statespec`: Ran 34, OK (3.4 s). `explore()` printed 7144 states · 30036 edges · 46 actions fired · 0 never fired · 0 invariant and 0 commutation violations. |
| The incident's components (`GROUNDWORK.md:320-338`) | RED | Production producers per literal (`grep -rnF`, outside tests and statespec): `card.merged` 0, `card.reterminalized` 0, `anchor.superseded` 0, `retention.shredded` 0, `retention.exit_accounting` 0, `card.reopened` 1 (`notify/correction.py:108`). There is no restore performer and no tenant-exit ceremony. |

The ledger row (`:151`) is stale. It says "7144 · 29492 · 45"; main gives 30036 edges and 46 actions. It grades AMBER where the floor is RED.

## AC-16
**Ratified text (`:68`):** "The founder lane's registry-generated full matrix (anti-stale by construction) with the sealed 8×2×2 as mandatory members + the 100+100 elevation/non-elevation legs + retro-elevation 100/100 + the static schema proof that no foreign projection type carries reporter-identifying fields + the zero-leak log scan."

| clause | grade | evidence |
|---|---|---|
| Registry-generated matrix | AMBER | `test_access_matrix`: Ran 6, OK (17.9 s). Its own header (`:26-42`) says it covers grants only: who may reach a surface, not what the surface shows. |
| The 8×2×2 traces | RED | None. |
| 100+100 elevation and non-elevation | RED | Nothing sets `shield_level='elevated'`; the column defaults to `'default'` (`0004:75-76`), and the only uses are reads (`route/apply.py:434`, `worker.py:1156`). `contracts.person_implicating()` has 0 production callers. |
| Retro-elevation 100/100 | RED | Nothing produces elevation, so nothing retro-elevates. |
| Static schema proof | RED | The export carries the tenant's full chain (`proof/export.py:11-14`). |
| Zero-leak log scan | RED | None. |
| Named backup can resolve | RED | No shield-officer or backup seat in any migration; only comments mention it (`0001:40`, `0015:60`, `0076:35,101`). |

The read half works: `test_route`: Ran 29, OK (62.0 s), including `:469`, an elevated card is never handed to its chain. The ledger row (`:152`, AMBER) has the right facts; by clause the floor is RED with one AMBER clause.

## Open lists for the founder
1. **AC-13:** the ratified text gives the 12 cells and the 10 variants as counts only; the throttle threshold and the response-size bucket edges are not named. Ruling 252's "minimal appeals path" is the anchored appeal only (a disposition contested through the report door). AC-13 also names the un-anchored question and the departed-member door with proofing, while member authentication and SSO are Phase 2 (`evidence/maps/acceptance-2026-09-24.md:205`). Does ruling 252 narrow AC-13, or does Phase 1 build all of it?
2. **AC-14:** which twelve lanes? Only the Simplified/Traditional split is named, and the list sits in the sealed-lane file, which is walled. Is the sealed column's "+ 48 state cases" part of the ratified floor? The merged text says only "12-lane × 200 corpus". What counts as "obfuscated"? Native-speaker review is deferred (Q12, acceptance map `:202`).
3. **AC-15:** the 11 perturbations and 16 invariants are counts without lists. "3 × 11 × 16 = 48/48" is not a product (3 × 16 = 48), so what does 48 count? Where does each kill window start and end?
4. **AC-16:** which 8 surfaces? `GROUNDWORK.md:341-350` names eight (queue, card, CMMS packet, delivery projections, exports, U5 panels, merge history, semantic recall), but the ratified text does not say these are the eight. The merged text drops the founder column's "named-backup 30 cases" although GROUNDWORK keeps that leg; what is its count? The officer seat is a migration that is his to create.

## What an unlanded branch closes
- **`claude/j3-lexicon-4945` at `3638060f8` (tripwire v1.11)** changes, over main: `tripwire.py` +234/−7, `test_intake` +366, `test_api` +93, `t2_tripwire_lanes.json` +2/−2.
  - It adds only English and Spanish terms, windows and a misspelling table. It adds no script lane, so coverage stays 2 of 12.
  - The corpus stays at 28 cases (4 true, 24 false), because one case moved from false to true.
  - `test_intake` on the tip: Ran 21, OK (20.4 s), which matches maker 4945's claim.
  - The last door, 4949 in round 3, refused v1.10 (B1). No door report on v1.11 exists in `journeys/`.
  - It closes no AC-14 clause; it raises recall in English and Spanish.
- **Other branches:** j1, j2, j4, j5 and corpus-sweep touch no files for AC-13, AC-15 or AC-16 (checked by diff names).

## Could not establish
- Python 3.12 behaviour, which is CI's oracle.
- The enumerations in the sealed and founder lanes (walled).
- Whether the export exposes reporter fields to a foreign seat. I read the docstring but did not drive it.
- Maker 4945's flip counts ("278 strings now fire").

My container count is 0. Three containers belonging to workers 4937, 4938 and 4952 were running and I did not touch them. The scratch copy is deleted and the worktree's status is unchanged.

REPORT-ONLY
