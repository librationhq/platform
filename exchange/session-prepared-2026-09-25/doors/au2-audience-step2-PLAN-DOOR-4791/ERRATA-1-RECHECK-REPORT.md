*Saved by the orchestrator from door 4791's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4791 — RE-CHECK of AU-2's PLAN-ERRATA-1 (investigator 4764), against my first report (B1–B5, A1–A20)

## Basis

- **Who I am.** Door 4791, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined, because I cannot change the setting.
- **Independence.** I made none of this: not the errata, not the plan, and none of RA-1, LK-1/LK-2 or IF-2. My only earlier part was the refusal these cures answer, and I judge the cures, not my own work.
- **Tips.**
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read in a fresh detached worktree at `<S>/4791/wt`, now removed.
  - origin/main `85434a0e`.
  - C `850ad271b` (records only).
- **Read whole.**
  - The errata: 417 lines as saved, including the hand's header line.
  - `QUESTIONS-RESERVED-2026-10-01.md` (99 lines, Batch E included).
- **Read in part.**
  - IF-2's plan `send-crash-recovery…/PLAN-V5.md` §1.4–§1.8, i.e. lines 394–653.
  - At r17: `dispatch.py` (`claim_for_send` `:704-735`, `proceed_to_wire` `:738-800`, `_release` `:1037-1060`, `verify_hold_epoch`), `worker.py:1770-1790`, `worker._seal`, `correction.issue_correction` and `console_api.py:2559-2690`.
  - At r17 also: `test_criteria_expand.py` (`:70-95`, `:365-381`, `:525-534`, `:630-681`, `:748-782`), `test_capability_ledger.py` (`:199`, `:446`, `:522`), `ARCHITECTURE.md:992-996`, `0002:140-150`, `send.py:890-897`, `DESIGN.md:366-374`, `test_console_lexicon.py`, and `0031`/`0103`'s kind and cite constraints.
- **What I ran.** Everything ran on worker 4791, one container at a time, from scripts under `<S>/4791/m/`.
  - **The errata's AU-2b as a measurement prototype** (`proto_e3_au2b.py`). The refusal sits in `proceed_to_wire` after the epoch compare (r17 has no LK-2 token step to place it after), for `NOT harm_correction` only, with `_release` before `EpochStale`, and AU-2a's version bump to v2 applied. A `noscope` variant is the σ with the scope removed.
  - **The directional walk as a prototype** (`proto_a3.py`).
  - **Three drivers:** `strand_drive.py` for E2, `b1_drive.py` for a confession across a version change, and `measure_a3.py`.
  - **A DDL probe of E-4's `spine.doubt_rules`** (`measure_a16.py`), applied to a scratch database and never written as a migration file.
  - **`shards2.py`,** which calls `partition()` only.
  - **Module runs through `run_modules.py`.**
  - Nothing was committed. After every prototype I ran `git checkout --`; the final `git status --short` printed 0 lines at `d3c31be4`.
- **Clock.** Began `Thu Oct 1 04:08:09 IST 2026`; closed `Thu Oct 1 04:25:00 IST 2026` (22:55:00 UTC, Sep 30).

## Findings, by the charge's items

**(1) B1: a confession is never refused. Cured.**
- **The scopes.**
  - AU-2b's check is `NOT harm_correction` (E-3).
  - AU-2d's guard and lock 3 are "for an ordinary notice only" and "skip it" (E-5).
  - The refresh takes ordinary notices only and "skips confessions too" (E-3).
  - The decision act refuses a confession by name (E-5).
- **Driven with the scoped prototype.** The engine was on `criteria/v2`. The confession snapshot was `('criteria/v1', True)`, and the fence returned **executed**.
- **Driven with the σ (`noscope`).** Same setup; the fence was **REFUSED** with "criteria changed since approval: …". So the scope is what lets the confession through, and E2's σ bites.
- **The legs are specified.**
  - E2's B1 leg goes through the correction route (`console_api.py:2559`) and the confession route (`:2666`).
  - E4's B1 leg is "a confession of an exceeded, ratified harm is approved and sent".
  - Both carry a σ on the scope.
  - The E2 leg has an ordering hazard (A1).

**(2) B2: counted and ended, never stranded at the claim. Cured.**

*Driven:*
- **Placement.** The errata's placement refuses at the wire, not at the claim (E-3: "no refusal at the claim").
- **Counting.** With `_release` before `EpochStale`, the refusal is counted. Driven on a v1-signed notice under the prototype:
  - beats 1, 2 and 3 were each refused, with the outbox going `('pending', 1, 1)` → `('pending', 2, 1)` → `('pending', 3, 1)`;
  - `_release` increments `attempt_count` at r17 (`dispatch.py:1044-1047`);
  - my first run, with the check at the claim, left the count at 0.

*Read:*
- **IF-2's ending.** PLAN-V5 §1.4(a) counts every `_release` except one made because the freeze or the cap moved (`_HELD_SINCE_CLAIM`); refusals inside `claim_for_send` are not counted (`:400-402`). §1.5 D3 moves an ordinary notice from approved to `pending_approval`, clears its approval, stages `notice.send_ended` and runs `complete_protect`. §1.8 pages `send_dead_letter` at any hour.
- **The re-approval path.** LK-2 §1.5 step 3 has `record_approval` mint the case token. PLAN-V5 §1.7's `_rearm_dead_letters` and its guard trigger require `a.approved_at > OLD.dead_lettered_at AND NOT n.harm_correction` (`:568-573`, `:603-611`).
- **The refresh.** The errata's reason for it is true:
  - re-approval binds `NEWEST_SNAPSHOT` (`compose.py:739`);
  - `reassess_notice` refuses anything that is not `approved` (`reassess.py:265-269`);
  - the only drafters are `worker.py:665` and `:1087`.
  - The organ order is lifecycle → dispatch → last_inch → chain (`worker.py:1778-1784`), so the notice IF-2 ends is refreshed in the same beat.
  - It is isolated per notice and idempotent (E-3).
- **The refresh does not break another notice's send.**
  - `verify_hold_epoch` deliberately does not re-check the release or the newest snapshot ("post-mint the cohort is FROZEN IN ROWS"), so held rows of an active notice are unaffected.
  - The fence's newest-snapshot check only refuses notices whose snapshot is already stale.
- **The ceiling is named.** A snapshot sealed before RA-1 carries no `seeds`, so the human rejects instead.

*Not driven (unbuilt at r17):* IF-2's ending and re-arm, LK-2's token, RA-1's `seeds`, and the refresh itself.

**(3) B3: cured.**
- **F-7 is in the shape asked.** E-13 F-7(1) lists options A (A1/A2), B, C, D and E. B is named as the ambitious road. A1 is the first recommendation and B the second. My measurement is quoted exactly (146 + 5 → 151, refused at the claim, 0 told; r17 sent 146 over 292 rows).
- **§2 is corrected** (E-8), though conditions are missing (A8).
- **S-1's ceiling is named:** no age bound, and the day-old list is fresh under 48 h (E-2).
- **AU-2a's build is stated as waiting** (E-2, E-14).
- **What remains:** costs in person terms are missing from B and C, and the second recommendations are missing elsewhere (A7). The cap path under A1 is under-specified (A2).

**(4) B4: cured.**
- The two words are `impact.margin_ratified` and `impact.margin_declined`.
- AU-2d's migration only inserts into `event_literals`: no table, no anchor.
- Their cells go into canon's closed table under ruling 151. `ARCHITECTURE.md:994-995` is that table's `impact.` row at r17 ("reassessed · expanded · danger_flagged").
- `impact.expanded`, `impact.reassessed` and `impact_deltas` are not used, and "No `impact_deltas` row is written" (E-5).
- The census moves are listed: `HUMAN_ACT_LITERALS`, `_HUMAN_ACT_PAYLOADS` (test_human_act_actor.py:362), `HUMAN_ACTOR_SITES`, `SWEEP`, `CLOSED_LITERALS`, the lexicon's `null` cells and §11-A35 (which `test_console_lexicon` holds equal to the null keys, `:765-775`).

**(5) B5: cured.**
- AU-2c's paths gain `acquire_candidate`. It computes C from the signed snapshot's sealed `doubt_rules` record (release, leaf, relations, `relations_reverse`, whole_route, one hop), never from the release currently in force, and honours a sealed decline.
- `_thresholds` accepts the signed values.
- `criteria_changed` becomes `engine_of(version) != ENGINE_VERSION`.
- There is one leg through RA-1's observer in E3 ("no organ seal") and one in E4 (a declined notice makes no organ seal). Each fails under the σ: a certain-only C, or a decline not honoured.
- **Residue:** one key path (A4), and a transition that goes unobservable, which is the safe side (A10).

**(6) The first report's advisories, one by one.**
- **A1 (edges): cured.** E-1:56 gives 36.
- **A2 (E1's numbers): cured.** E-11 E1 reads "5 where 6", with dara as a new member. That matches my drive: `[('draft', 5)]` at r17, 6 under the prototype.
- **A3 (both directions): cured.**
  - E-4 walks `relations` forward and `relations_reverse` backward; `doubt_relations_rev=None` means today's behaviour.
  - Measured over floors 4→3→2→1, all `{below}`, seeded at floor-3:
    - rev None reached floor-2 and floor-4 (today);
    - rev `('above',)` reached floor-2 only;
    - rev `('below',)` explicit reached floor-2 and floor-4.
  - With the prototype in the tree, `test_criteria_expand` ran 27, OK (45.3 s), including the three named incumbents and the C5-9/doubt-F1 tests. `test_criteria_people` (23), `test_living_candidate` (23) and `test_walking_skeleton` (5) were all OK.
  - Residue: the seal must carry `relations_reverse` (A3 below).
- **A4 (incumbents): cured.** They are assigned to witness makers, with register entries (E-10). The quoted figure for `test_notify_dispatch` is stale (A5 below).
- **A5 (staging is mutable): cured as the hand decided.** The guard and lock 3 read the folded `spine.events` row (INSERT-only, `0002:146`). The one-beat wait holds on every campus, because `_seal` folds before its signer check.
- **A6 (the version handover): cured.** E-4 defines the version in force, `engine_of`, and who compares what, and puts `dispatch.py` on AU-2c's paths.
- **A7 (D-7 is stale): cured** (E-7, E-12).
- **A8 (F-10 not in words): cured.** Exact before→after texts are drafted. I checked GROUNDWORK:212-213 and :371-372 and ARCH:420, :432 and :705-707 against r17. Placeholders remain for F-4/F-7's answers (A7 below).
- **A9 (§18's Judgment row): cured** as F-11.
- **A10 (F-1 against the founder-lane table): cured.** F-1 carries D-058, `stale_policy` and traces A/B, and says the F rows are his.
- **A11 (F-7, "R-2"): cured.** "R-2" is withdrawn, S-1 is stated as a reading, and the day-old example is named.
- **A12 (the numerator): cured** as F-4(3).
- **A13 (the buttons): cured.** "Include them — {d} more people will be told" and "Leave them out — {d} people will not be told by this notice (reason recorded)" meet DESIGN.md:370.
- **A14 (red bases): cured** (E-11).
- **A15 (`newest_leaf`): cured.** It returns `None` and never raises.
- **A16 (FK and cite shape): cured.** Probed on a scratch DDL:
  - admitted: a cite "ruling 193 2026-10-01" and a cite "A44-RAT 2026-08-16";
  - refused: FOUNDER_RATIFIED with no cite (`CheckViolation`), a free-text cite (`CheckViolation`), a leaf outside the taxonomy (`ForeignKeyViolation`), an unknown taxonomy release (`ForeignKeyViolation`), and UPDATE and DELETE (INSERT-only trigger);
  - a relation outside the ontology is admitted by the store, as E-4 intends; the reader discloses it.
- **A17 (the partition): cured, and the errata is right.** Measured: relative to r17 plus RA-1's module (154 modules), `test_who_else_is_told` lands in shard 3 and moves 2 (`test_worker_seams`, `test_writer_order`).
- **A18 (which files differ): cured.** `git diff --stat 85434a0e d3c31be4` over E-1's first list gives "13 files changed"; over its second list it prints nothing.
- **A19 (ruling 192): cured.**
- **A20 (the capability ledger): the errata's disagreement is right, and I concede.** `test_capability_ledger.py` imports `_resolved` (`:199`), uses it (`:446`) and checks only from row to route (`:522`). My grep for `app.routes`/`APIRoute` missed it. The conclusion stands: a new route needs no row.

The hand's other decisions are consistent with the bytes:
- A5's one-beat wait;
- the refresh (my relayed B2 cure did loop; I concede);
- the observer comparing the engine part while the wire compares the whole composite.

**(7) Can makers build asking nothing?**
- **AU-2b, once LK-1/LK-2/IF-2/RA-1 are integrated: yes,** with A1, A5 and A6 applied.
- **AU-2c, once F-1 is answered (and F-2, for the access rows): yes,** with A3, A10 and A11.
- **AU-2d: yes on F-4/F-6's defaults and F-11's "built as ruled",** with A4 and A9.
- **AU-2a: after F-7's answer, a short errata building to his option,** carrying A2 if he chooses A1.

**(8) Batch E's SR-13 shape: partly met.**
- Every option is listed, the first is the recommendation, and the ambitious road is named in every fork.
- Costs in person terms are missing on several options, second recommendations are named only in F-7(1), and F-6(1)'s interaction with cap protection is unnamed (A7).

## What a person sees

- **A person harmed by our guidance whose harm predates a criteria change.** The confession now goes out (driven: executed).
- **The people in an approved notice when the criteria change.** Their notice is refused at the wire, counted, and after about 30 minutes and three beats ended visibly with a page. It is then refreshed and re-signed over the fresh audience. It no longer sits "approved" for ever: the refusal is counted now (driven 1→2→3); the ending and page are IF-2's (read).
- **The operator.** The buttons state the consequence in people. A ratification made moments ago is refused once with "sign again after the next beat", about 30 s.
- **A declined margin member.** Told nothing by that notice, and this is stated (E-9).

## BLOCKING

**None.**

## Advisory

- **A1. Give E2's confession leg an order that cannot collapse.**
  - With `DEAD_LETTER_MIN_AGE_SECONDS` patched to 0, IF-2 ends the harm on the beat after its third counted refusal and detaches its approval.
  - After that, `mint_correction_audience`'s join (notice → approval → snapshot, `confession.py:133-150`) finds nothing. `authorize_confession_send` also needs `correction.issued` folded, which costs one beat.
  - Cure: state the order (confession armed before the harm's third count). Better: model the case B1 is about. The harm is sealed, approved and sent under the version then in force, the version in force is then patched, and the confession follows.
- **A2. Under F-7(1)A1, name everything the cap path must carry.**
  - E-10's AU-2a addition names only "E-5's route, words migration, `notify/margin.py` and census".
  - Without the measure and seal key (`cap_protection` over D = S), the approval guard (`compose.py`) and lock 3, an operator can still approve 151 and strand them.
  - Cure: list those three explicitly in AU-2a's paths for that option.
- **A3. The seal must record `relations_reverse`.**
  - PLAN.md:158's `doubt_rules` seal (`{release, leaf, relations, whole_route, hops: 1}`) is not amended.
  - Measured: expand's own `doubt_expansion` record is identical (`{'doubt': True, 'relations': ['below']}`) whether rev is None or `('above',)`. Without it, two different traversals seal the same record, against ARCH:624-631's set-binding.
  - Cure: amend the seal shape.
- **A4. Give the decline record one key path.**
  - E-4 reads `doubt_expansion_ceiling.decision.declined_from`.
  - E-5 seals `decision: {declined_from: S1, staging_ref}` but names no parent key, and E-5's ceiling key list omits `decision`.
  - Cure: state one path in both places.
- **A5. Update AU-2b's incumbent figure.**
  - E-10 says 13 of 17 ERROR, quoting my claim-placement prototype.
  - Under the errata's wire placement, `test_notify_dispatch` gives 1 ERROR (`test_AN_UNCHANGED_EPOCH_PROCEEDS`) and 1 FAIL (`test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED`, 'pending' != 'executed') of 17 (measured).
  - The other seven modules I ran were OK: `test_confession` 53, `test_send_worker` 20, `test_notify_token` 20, `test_console_approve` 11, `test_terminal_organ` 28, `test_lifecycle` 35, `test_living_loop` 20.
  - The fixture cure is unchanged.
- **A6. Keep the refresh to cards on the live span.**
  - As worded, it re-reads memberships for any non-terminal card, including `resolved_pending_proof`.
  - `record_approval` refuses off-span drafts, so no human can use that read.
  - Cure: filter on `compose.OFF_SPAN` (the anti-locating guard's spirit, ARCH:486-489).
- **A7. Bring Batch E fully into SR-13's shape.**
  - Add costs in person terms for: F-1 (1) and (2) ("his time" is not a person cost); F-2 (1); F-4 (1) (a notice whose whole audience exceeds 10% goes without a ceiling decision when its margin alone is under it) and (2); F-5 (1); F-7(1) B (meanwhile unobserved departures narrow as today) and C; F-7(2)(i); F-7(3)(c) (a departure dated more than 48 h ago on a dead feed narrows).
  - Name the second recommendation in F-1, F-4 and F-11.
  - Name F-6(1)'s interaction with cap protection. If high-need margin people can never be declined, they alone can push a notice over the cap, and the strand returns.
  - Ask F-10 after F-4 and F-7, whose answers fill its placeholders.
- **A8. Condition §2's new sentence.** E-8's "never lets a step-2 inclusion turn a notice the cap would send into one the cap refuses …" is true only under F-7(1)A, and not under F-6(1) when high-need people alone cross the cap. Condition it on those answers.
- **A9. Drop the redundant isolated witness, or give it a σ of its own.**
  - "A ratification in staging, not folded, is refused at approval" is the same σ as E4's leg "ratify → 409 while in staging → beat → 200".
  - By TESTING_DOCTRINE §1 (S2) it carries no signal.
  - Cure: drop it, or name a σ that only it catches.
- **A10. Name the RA-1 transition.** After AU-2c, active notices signed under `criteria/v2` have `engine_of` ≠ `criteria/v3`. They read `unobservable: criteria_changed` until they end. This is the safe side, but E-4 should say so.
- **A11. Move AU-2c's wire comparison into the fence, or name the window.**
  - The comparison against `criteria_version_in_force(cur)` is a Python check made before the fence UPDATE.
  - A rules release ratified between the check and the UPDATE is not caught.
  - Cure: put the comparison in the fence's WHERE (the release tables are INSERT-only), as LK-2 does for its token leg, or name the window.

## Could not verify

- IF-2's ending and re-arm, LK-2's case token, and RA-1's `seeds` and `_sweep(now)`. They are unbuilt at r17, so I read them in their plans only (PLAN-V5 §1.4–§1.8; LK-2 §1.4–1.5; RA-1 errata).
- The refresh itself, never run.
- E2's full re-approval loop, end to end.
- AU-2c/AU-2d behaviour beyond the directional walk and the DDL probe. No rules table or margin exists at r17.
- `DEAD_LETTER_MIN_AGE_SECONDS`'s home module; it is unbuilt.
- The founder-lane table, its `stale_policy` and traces A/B. Walled, never opened.
- Seconds per shard.

## Closure

- **Container.** `spine-intake-test-pg-4791` is gone (`docker ps -a` count 0). No volume is named 4791, and the 4 dangling volumes predate this run (2026-09-12 to 09-15).
- **Worktree.** Removed (`worktree remove` exit 0; `worktree list | grep -c /4791/` → 0). Its tree was clean at `d3c31be4` before removal.
- **Writes.** I wrote only under `<S>/4791/m/`. I opened no walled path and made no push, `gh` or network call.
- **Harness refusals.** None in this run.

SAFE
