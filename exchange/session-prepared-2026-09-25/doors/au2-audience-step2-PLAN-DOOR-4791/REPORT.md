*Saved by the orchestrator from door 4791's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4791: the PLAN door on AU-2, canon's audience step 2 (investigator 4764's plan; rulings 166 and 179)

## Basis

- **Who.** Door 4791, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran under the pinned setting because I cannot change it.
- **Made none of it.** I did not write the plan, its brief, RA-1's plan or errata, LK-1/LK-2's plan, or any code or witness judged here. This is the first time I have touched AU-2.
- **Tips.**
  - r17 is `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read in my own detached worktree `<S>/4791/wt` (now removed).
  - origin/main is `85434a0e40a8baea4ca094a29e73f407a55e47ff`.
  - C was `558a8130d` when I started. It moved to `0b4e57c91` during my run (records only). I read rulings 189–192 and `exchange/PROVISIONAL_SETTINGS.md` at that later tip.
- **Read whole:**
  - the standing door brief and my unit brief;
  - the plan (C `…/au2-audience-step2-PLAN-INV-4764/PLAN.md`, 455 lines) and the investigator's brief;
  - RULINGS_2026-09-30: batches 8 to 18 (rulings 150–192), and 163, 166, 175, 178, 179, 185, 187 closely;
  - RA-1 `PLAN-ERRATA-1.md`, whole;
  - THE_HANDOFF §8, TESTING_DOCTRINE, and STANDING_AUTHORITY rules 20 and 28–38.
- **Read in part:** RA-1 `PLAN.md` step 2; the LK-1/LK-2 plan §1.4–1.5; PRESUMED_RULINGS PR-10 and PR-12; MERGED_DRAFTS_PROPOSAL :1-8 and :160-230.
- **Product files read at r17:**
  - `notify/draft.py` whole, `notify/reassess.py` whole, `criteria/expand.py` whole;
  - `criteria/people.py` lines 1-475 and 620-1260;
  - `notify/living_candidate.py` 150-518, `notify/dispatch.py` 1-80 and 236-800, `notify/compose.py` (record_approval);
  - `notify/confession.py` 55-240, `notify/send.py` 405-500 and 584-592, `notify/token.py` 386-460, `notify/locking.py`;
  - `verification.py` 200-322, `ride_back.py` 170-225, `store/fold.py` 60-191, `statespec/model.py` 470-560;
  - migrations 0002, 0005, 0006, 0007, 0050, 0051, 0103 and 0127 (the staging guard);
  - the instruments named in charge 6.
- **What I ran.** Everything ran on worker 4791, one container at a time, using scripts under `<S>/4791/m/`:
  - `measure1.py`: the stored campus, the T0 seed, whether staging and deltas can be mutated, and expand()'s direction handling;
  - `e1e3_drive.py`: E1 and E3 at r17 and under a prototype;
  - `shards.py`: imports `partition()`; never runs `main()`;
  - `run_modules.py`: incumbent modules one at a time;
  - `strand_drive.py`: E2 and the cap leg;
  - `b1_drive.py`: a confession across criteria versions.
- **The prototype is a measurement, not a build.** `proto_au2a.py` and `proto_au2b.py` wrote AU-2a (S-1 exactly as §1.1 words it) and AU-2b (a refusal inside `current_epoch`, as §1.2 words it) into my scratch worktree. Nothing was committed. I reverted with `git checkout --`, and `git status --short` then printed 0 lines at `d3c31be4`.
- **Clock.** I started at `Thu Oct 1 02:57:35 IST 2026` and closed at `Thu Oct 1 03:46:47 IST 2026` (22:16:47 UTC, Sep 30).

## Findings, by charge

**1. AU-2a, the staleness axis (S-1).**
- **At r17, E1's fixture was driven on the living campus through the product's own routes and beat.** Resident X (`as_of NOW−3d`, `valid_to NOW−2d`), plus three controls:
  - fern: fresh, observed departure;
  - sage: stale, `valid_to ≤ as_of`;
  - dara: a *new* member with one clean reason and one stale-departure reason.
  - Result: `GET …/notices` read `[('draft', 5)]`, with people `[dara, nadia, okafor, tam, wren]`. X was absent, excluded by `people.py:395` against `draft.py:258`'s window start.
- **Under the prototype limb,** the count was 6 with X present. Fern and sage stayed excluded and the version sealed `criteria/v2`. The limb does what S-1 says.
- **The predicted numbers are off.** The plan's "4 where 5" holds only if the dual-reason control is an existing resident (see A2).
- **The ceiling reading is the founder's, not the hand's.** "Stale inclusions do not count toward the ceiling" is written into §1.1 as design, citing "reading R-2", which nothing in the plan defines. F-7 lists it only as a statement. It is his reading: canon says "membership staleness is itself a doubt axis" (ARCH:421), and the ceiling says campus-wide reach "is never reachable by rule composition alone" (ARCH:705-707). See A11.
- **PS-7 is settled.** `FRESHNESS_THRESHOLD` is in C's register as PS-7, and ruling 192 (C `RULINGS_2026-09-30.md:432`) ratified 48 h provisional, entered as PS-15. F-8 is therefore closed (A19).
- **S-1 can strand a whole notice over the cap (B3).**

**2. AU-2b.**
- **Where the refusal lands.**
  - `current_epoch` runs at the claim (`dispatch.py:722`) before the claim UPDATE, as well as at the wire (`:781`).
  - A refusal placed "inside the approval leg" therefore refuses at the claim. It is never `_release`d, so IF-2 never counts it.
  - LK-2's plan §1.4(c)/D-1 avoids exactly this, and names the result as a strand.
  - Driven under the prototype: the send was refused on three beats. The outbox stayed `[('pending', 0, 1)]`, with 0 delivery rows and 0 pages, and the notice stayed `approved`. A re-approval returned 409 ("an approval MOVES a draft or a re-touched pending_approval"), and no escalation task opened.
  - The plan's claim that "the visible invalidation … rides RA-1's reassess caller" is untrue: RA-1's errata (Basis 1, §1 Scope) gives `reassess_notice` no caller. This is B2.
- **The seed.** A fresh 128-migration apply has 0 approvals, 0 approval_tokens, 0 notices and 0 snapshots (measured). The plan's "0 at T0" is true.
- **The confession is refused (B1).**
- **An incumbent module goes red.** `test_notify_dispatch` gave 13 of 17 ERROR under the prototype (A4).

**3. AU-2c, the rules and the engine.**
- **One hop.** Today's `expand` has no hop limit: floor-1 was reached at depth 2 under doubt (measured). The one-hop change is needed, and E3's "1F absent" witnesses it.
- **Both directions.** Walking relations `('below',)` from floor-3, over edges 4→3→2→1 that all carry `below`, reached floor-2 **and floor-4**. `('above',)` reached nothing. So `below` and `above` collapse into one symmetric relation. F-1's water_intrusion row, "below | C", as built includes the floor above (A3).
- **F-2 is correctly the founder's.** `segment_of_route` is marked `fwd` (0005:168), and a reversed traversal is outside the marks. `uses_route` is terminal and has no receiving relation.
- **Release in force.** `templates.release_in_force:213` is authority-first ✓.
- **Migration details (A16):**
  - 0103's cite CHECK (`^A[0-9]+-RAT …`, 0103:272) will not admit a cite that names a ruling;
  - the `leaf` FK must be composite, because `taxonomy_leaves` is keyed `(release_id, leaf)` (0005:199).
- **The composite version string:**
  - reassess is named ✓;
  - the token needs no change: `snapshot_commitment` binds `criteria_version` and `threshold_versions::text` (token.py:386-456) ✓;
  - RA-1's `criteria_changed` (RA-1 PLAN.md:133) and the wire comparison are not handled (B5, A6).
- **Privacy, by reading and one drive.**
  - Traces carry reason refs, flags and edge types only (`people.py:1064-1072`). The `impact.assessed` payload carries node ids and counts, never a person (`:1231-1258`).
  - E3's sealed trace at r17 was `[{'stale': False, 'under_doubt': False, 'edge_types': []}]`.
  - Neither verifier mentions "impact": `git grep` over `verifier/verify_libration_export.py` and `packages/spine/proof/verify.py` printed nothing.
  - The margin case and the member's line cannot be driven before AU-2c and the member-page unit exist.

**4. AU-2d under ruling 179 (design W).**
- **The approval guard.** It runs under `record_approval`'s lock (`compose.py:774-788`). The snapshot itself is derived before the lock (`:739`, "Derivation stays outside this short transaction"), so a race fails closed ✓.
- **The route and its actor.** They follow the approve route's pattern (`console_api.py:1775-1847`) ✓.
- **The record and its idempotency are coherent:** one decision per snapshot; a crash between tx1 and S2 followed by an idempotent re-submit.
- **The staged word is as mutable as `impact_deltas`.** A staged `impact.expanded` row took UPDATE rowcount 1 and DELETE rowcount 1. 0127's guard covers only its own literals, and `impact_deltas` has no triggers. Lock 3's premise is false (A5).
- **The event words are the founder's (B4).** The act also meets §18's person-judgment row (A9).
- **The confession inherits `exceeded` (B1).**
- **What the rushed operator sees.** Two buttons, "Include them" / "Leave them out (reason recorded)". Neither states its consequence in people, which DESIGN.md:370 requires. When cap protection applies, decline is the only lawful act (A13).

**5. Every consumer.**
- **Send:** unchanged ✓. `_signed_audience` resolves membership refs without a validity filter (send.py:413-490), so S-1's people are sent.
- **Ride-back, last inch, AC-16:** as the plan says ✓.
- **Confession:** B1.
- **RA-1's C (the living-audience observation) is carried by neither plan (B5).**
  - RA-1's errata assigns `acquire_candidate` to AU-2 (§1.6; D-13's first recommendation).
  - AU-2's plan carries only `_thresholds` and the closed lists (§1.6; §4 AU-2c).
  - `acquire_candidate` hard-codes `doubt=False, doubt_relations=None` (living_candidate.py:479).

**6. Instruments.** Every one named exists at r17:
- `ALLOWED_WEAKENINGS` (precedent "0103", test_migrations.py:1283); `KNOWN_WIDENINGS` (:1444 precedent); `GLOBAL_TABLES` (:56);
- the ALWAYS anchor, 106 (:1356); apply_harness `GLOBALS` (:68); access matrix 85 (:254);
- `HUMAN_ACT_LITERALS` (fold.py:82; `impact.expanded` was unseated at :141-148); `MIXED_ACTOR_LITERALS` (test_human_act_actor.py:163); `HUMAN_ACTOR_SITES` (:237); `SWEEP` (test_console_text_boundary.py:428).

Each is flagged for a register entry and a bypass door ✓. What the plan does not name:
- the incumbent witnesses its units redden or edit, and who edits them (A4);
- that D-7 is stale (A7).

`test_capability_ledger.py` contains no route census (no `app.routes`/`APIRoute`), which settles the plan's §9 item 4 by reading (A20).

**7. The witnesses.**
- **E1:** red at r17, driven, green under the prototype. Its numbers need fixing (A2).
- **E3:** red at r17, driven. The water-intrusion card routed and drafted `recipient_count 1`, `people ['loop-thirdfloor']`, with the 2F and 1F residents absent.
- **E2:** at r17 it sends (accepted 3, suppressed 1, 4 delivery rows, `notice_active`), so it is red. That red does not discriminate, because v1 equals v1 at r17 (A14).
- **E4:** its base is AU-2c's tip, not r17 (A14).
- **Partition, re-measured:** 153 modules. `test_who_else_is_told` lands in **shard 2** and moves **2** (`test_worker_seams`, `test_writer_order`) ✓. If RA-1's `test_living_audience` lands first, both land in shard 3 and 79 modules move (A17).
- **Seconds:** not measured for the module. My single-class drivers took 17.6–22.5 s including about 17 s of container start.

**8. The forks as they would reach him.**
- **Is F-1 a lawful draft without the walled table?** Yes, as the hand's marked draft under ruling 166's reading (ruling 156's shape), provided it discloses what A3 and A10 name.
- **Is F-10 stated in his words to amend?** No; no amendment text is drafted (A8).
- **Can makers build AU-2a now, asking nothing?** Not yet. B3 must be cured first, and A2 and A4 applied. With those done, the prototype of AU-2a's limb, flag, grouping, closed lists and version bump was green in 16 of the 17 incumbent modules I ran and in all six bound modules.

## What a person sees

- **The operator.**
  - Parked drafts: counts in the terms row, and two buttons that do not say what each costs in people.
  - Once the cap is crossed, only "Leave them out" is lawful.
  - An approved notice refused under AU-2b as written reads "approved" for ever: no clock, no page, and re-signing is refused (measured).
- **A margin member.** Told in the seated words. Their reason is not on `/n/`. If declined, they are told nothing and have no record of it.
- **The stale-record member (X).** Told (prototype).
- **The people in a notice whose certain audience is 146 but whose S-1 total is 151.** Told by nothing: the notice strands at the cap (measured). At r17 the same notice flew with 292 delivery rows.
- **A person our guidance harmed, where the harm predates a criteria change.** The confession a human approved never leaves (measured).
- **The reporter and the stranger's verifier.** Nothing changes.

## BLOCKING

**B1. AU-2b's criteria check refuses every confession whose harm was signed under an older criteria version, and AU-2d's guard and lock 3 inherit the same defect.**
- **The mechanism.** By law, the confession copies the harm's signed `criteria_version` and its full `threshold_versions` (`confession.py:133-152`, `:199-217`, `:227`).
- **Driven under the AU-2a+AU-2b prototype:**
  - the engine was `criteria/v2`;
  - the confession snapshot was `('criteria/v1', True)`;
  - `compose_and_approve_confession` succeeded;
  - the fence raised "criteria changed since approval: a fresh assessment and a named human's approval are needed".
- **Control at r17:** the fence reported `executed`.
- **No escape.** A new correction borrows the same harm, so it is refused again.
- **AU-2d, by reading.** A confession of a harm whose snapshot sealed `exceeded: true` inherits it. No decision names the confession snapshot, so the guard and lock 3 as worded refuse it.
- **Consequence.** Canon's "we tell that person first" (ARCH:681-687) breaks. No incumbent test catches this, because fixtures seal the harm and the confession under one version.
- **Cure.**
  - Scope the AU-2b check, the AU-2d guard and lock 3 to `NOT harm_correction`. A confession's audience is named, not computed; this is reassess.py's own reasoning at :196-224.
  - Add a cross-version confession leg to E2 and to E4.

**B2. AU-2b as designed strands a criteria-stale approval for ever and leaves nobody told. The plan's rescuer does not exist.**
- **Where it lands.** The refusal goes "inside the approval leg" of `current_epoch`, which `claim_for_send` calls at `dispatch.py:722` before claiming. The item is never claimed, never `_release`d and never counted by IF-2. LK-2's plan §1.4(c)/D-1 names this as the reason it refuses only in `proceed_to_wire`.
- **Driven under the prototype:** three beats each refused; outbox `[('pending', 0, 1)]`; 0 delivery rows; 0 pages; notice `approved`; re-approve 409; no escalation task.
- **The false dependency.** "It rides RA-1's reassess caller" (§1.2, §1.5) is untrue: RA-1's errata gives `reassess_notice` no caller.
- **Cure.** Follow LK-2's shape:
  - pin the criteria version at the claim;
  - refuse in `proceed_to_wire` after `_release`, so IF-2 counts the refusal and ends it (approved → pending_approval, a page — ruling 130);
  - the human then re-approves;
  - restate the dependency as LK-2 plus IF-2;
  - E2 asserts the ending and the re-approval path.

**B3. AU-2a's S-1 inclusions can push the signed audience over E9.2's cap. The whole notice then strands at the claim, and the certain audience is not told. §2's sentence that the machine "never pushes a signed audience over the E9.2 cap by inclusion" is false for S-1.**
- **Driven under the AU-2a prototype:** 146 fresh residents plus 5 S-1 residents gave `recipient_count [151]`. The approval returned 200. Every beat was refused with "the signed audience is 151 people and E9.2's cap is 150 … a DISTINCT SECOND approval is required, and that ceremony is unbuilt". The outbox stayed pending with 0 attempts, 0 deliveries, 0 pages, 0 sent.
- **At r17** the same place gave `[146]`, `notice_active`, and 292 delivery rows.
- **What makes it worse:**
  - no act can decline a stale inclusion (the decline in §1.4 is for the margin, AU-2d);
  - S-1 has no lower bound on the departure's age: any never-superseded belief with `valid_to > as_of` counts, however old.
- **Cure.**
  - Put the choice to him inside F-7, with this measurement. The options: cap-protect S-1 through W's decision act (AU-2a then waits for AU-2d's act); bound S-1's age; or accept the strand.
  - Correct §2.
  - Name S-1's ceiling.

**B4. D-4 has the hand seal `impact.expanded`, and write `impact_deltas(kind='expanded')`, for a margin the rules computed. The record holds that this word's meaning is the founder's to rule.**
- **What canon and the store say.** Canon spends `expanded` on "an AI-proposed expansion beyond the rules" (ARCH:431-432). 0007:57-60 calls it "an EXPANSION beyond the rules". reassess.py:25-26 calls `kind='expanded'` "an operator-RATIFIED beyond-the-rules claim".
- **The precedent.** model.py:533-541 and fold.py:141-148 unseated the word ("It comes back with whatever producer his ruling on the word brings"). PRESUMED_RULINGS PR-10's second note (records door 4484 A2): "a collision with canon's meaning, so THE WORD is his fork".
- **Why it collides.** The doubt margin is the output of step 2's "versioned rules", so it is not beyond the rules. Reusing the word is the hand ruling his fork (ruling 20).
- **Scope.** This binds AU-2d.
- **Cure.** Take D-4's second option (new words minted by AU-2d's migration, their cells enacted under ruling 151, door-checked, strikable by him), or put the word to him as a fork. Treat the decline's `impact.reassessed` the same way ("0007 gives `reassessed` to the RULES recomputing", model.py:529-531).

**B5. RA-1's living-audience observation after AU-2c is carried by neither plan.**
- **The hand-off that never lands.** RA-1's errata (§1.6, D-13's first recommendation, "AU-2's plan carries C") assigns `acquire_candidate` to AU-2. AU-2's plan carries only `_thresholds` and the closed field lists.
- **What goes wrong after AU-2c:**
  - `acquire_candidate` still walks `doubt=False` (living_candidate.py:479), so approved margin people read as "dropped": false departures, false parks, and RA-1's draft words tell the operator they "are no longer in it".
  - Or RA-1's `criteria_changed` (`criteria_version != CRITERIA_VERSION`, RA-1 PLAN.md:133) refuses every notice sealed under the composite `criteria/v3+<release>`, and the B-2 guard goes blind.
  - Neither plan honours a sealed decline in C, or pins the rules release (B-6, ARCH:491-498; "belongs to RA-1" — RA-1 does not carry it). Under ruling 185, AR-1 rides within-guard additions under the standing approval in Phase 1. A declined or new-release margin could then ride.
  - No witness in either plan catches any of this: RA-1's W1 campus has no doubt edge, and AU-2's E3 and E4 never run RA-1's observer.
- **Scope.** This binds AU-2c.
- **Cure.** An AU-2 errata, before AU-2c is built, adding `acquire_candidate` to AU-2c's paths:
  - C is computed from the signed snapshot's sealed `doubt_rules` record (pinned release, one hop) and honours a sealed decline;
  - RA-1's version comparison reads the composite;
  - one E3 or E4 leg observes a standing notice that has a margin, through RA-1's observer, with no false delta.
  - Or adopt RA-1's D-13 second option (`unobservable: doubt_baseline`) until then.

## Advisory

- **A1. The stored campus holds 36 edges, not "33".**
  - Measured by type: backup_to 4, contains 5, escalates_to 5, governed_by 6, located_in 4, part_of 1, route_to 6, scheduled_at 5. These match the plan's own per-type counts, which sum to 36.
  - Cure: correct the headline.
- **A2. E1's predicted first red depends on a fixture choice the plan does not state.**
  - With the dual-reason control as a new member, r17 reads 5 and green reads 6 (measured). With an existing resident it would read 4 and 5.
  - Cure: name which, and restate the numbers.
- **A3. Walking both directions makes `below`/`above` symmetric.**
  - Measured: `('below',)` from floor-3 reached floor-2 and floor-4.
  - Consequence: F-1's per-class below/above choices are inert, and "water_intrusion | below | C" is not canon's "floor below" as built.
  - Cure: say so in F-1 and F-10, or walk directional relations in their stated direction. Give E3 a floor-above control.
- **A4. Incumbent witnesses the units redden or edit are not on the path lists.**
  - AU-2a: `test_full_loop_rehearsal.py:754-757` expects the literal `"criteria/v1"`; 1 FAIL under the prototype, OK at r17.
  - AU-2b: `test_notify_dispatch` gave 13/17 ERROR ("criteria changed since approval…"); its fixtures seal v1 at :79, :266, :312; OK at r17.
  - AU-2c: the `test_walking_skeleton` docstring.
  - AU-2d: `test_criteria_seal` :230 "docstring and shape".
  - Cure: list them, assign them to a witness maker rather than the builder, and register any changed assertion.
- **A5. The "staged word" lock 3 reads is mutable.**
  - Measured UPDATE and DELETE on a staged `impact.expanded` row, rowcount 1 each. 0127's guard covers only its own literals.
  - Cure: read the INSERT-only `spine.events` row (0002:146), or guard these literals with an immutability trigger (a migration and an instrument). Correct §1.4 and §2. This settles the plan's own §9 item 3.
- **A6. From AU-2c on, "the engine's version" at the wire is undefined.**
  - `dispatch.py` is not on AU-2c's paths.
  - `_assess(criteria_version=)` and E2's fixture interact with the composite string.
  - Cure: define the comparison once the version is composite, and add `dispatch.py` to AU-2c's paths.
- **A7. D-7 is stale.**
  - Under ruling 179 AU-2d's park is the notice waiting at approval, not an escalation task. RA-1 moves no census entry (its errata: "No bypass door is owed, because no instrument changes").
  - Cure: AU-2d owns its moves and its register entry.
- **A8. F-10 carries no amendment text.**
  - Cure: draft exact before/after texts, on ruling 150's precedent, for:
    - GROUNDWORK:212 and 371-372;
    - ARCH:418-425 and ARCH:705-707;
    - the §5.5 words behind B4.
- **A9. Excluding a person from receiving guidance is classed as Judgment in the constitution.**
  - `3_Engineering.md:2173` reads "Judgment — Gates 1+3 (and floor 1 scrutiny)". Canon §5.5 requires "floor-1 scrutiny" for a narrowing (ARCH:433).
  - The decline records a reason and a named human; notice, appeal and decay are unaddressed.
  - Cure: put the reconciliation with ruling 179 to him as a fork.
- **A10. F-1's own text must carry what D-058 already settled.**
  - D-058 ratified the founder-lane table as "the richer starting set" (MERGED_DRAFTS:211-214).
  - The per-edge `stale_policy (include | park | stop)` it carried in (:208-209) is absent from both S-1 and the table's shape.
  - Its replay fixtures, "sealed's worked traces A/B", are walled too.
  - The five F rows are not derivable, so under ruling 156 they are his to supply.
  - Cure: carry all of this in F-1.
- **A11. F-7 must offer the ceiling-exclusion as options, not a statement.**
  - Present stale inclusions inside versus outside the ceiling as options, with canon's "membership staleness is itself a doubt axis" and the dead-feed consequence.
  - Define or remove "reading R-2".
  - §1.1's "implements canon's own words" overstates: S-1 is a reading, and canon's "day-old departure list" does not trigger under the ruled 48 h.
- **A12. The ceiling's numerator is a reading.**
  - The plan measures M, the margin alone. "Any expansion whose resolved set exceeds" can also be read as C+M.
  - Cure: name it, with its consequence, in F-4 and F-10.
- **A13. F-9's words fail DESIGN.md:370.**
  - The law reads "every send act states its human consequence … in people, beside the button". The draft buttons need "{m} people will not be told by this notice".
  - Cure: fix the words, and tell him, beside ruling 179's cost, that cap protection forces a decline until E9.2's second approval exists.
- **A14. The red bases are not r17 for every witness.**
  - E2's discriminating base is AU-2a's tip, not r17. E4's is AU-2c's tip.
  - E3 should also be the divergence witness `test_walking_skeleton`'s docstring promises: `margin_expanded` true matching the sealed doubt.
- **A15. D-3 needs one more sentence on `newest_leaf`.**
  - It must return `None`, never raise, inside `_assess`, so that §1.3's "never refuses a draft" holds.
  - The leaf is read from mutable staging (verification.py:226).
- **A16. The migration's constraints need two corrections.**
  - The FK must be `(taxonomy_release, leaf)` → `taxonomy_leaves(release_id, leaf)`.
  - 0103's cite regex `^A[0-9]+-RAT …` (0103:272) must be replaced by a shape his ruling-based cite can take.
- **A17. The partition was re-measured.**
  - Shard 2, moving 2 modules.
  - Shard 3 (79 moved) if RA-1's module lands first.
  - Seconds per shard are unmeasured.
- **A18. The plan's Basis says every changed file is identical at main and r17 "except two". That is false.**
  - `api/console_api.py` (+87), `store/fold.py` (+14) and `web/src/console/lexicon.ts` also differ (`git diff --stat 85434a0e d3c31be4`).
  - The build base is r17, so this is harmless.
- **A19. F-8 is closed, and Basis item 5 is superseded.**
  - Ruling 192 (2026-10-01) ratified `FRESHNESS_THRESHOLD` at 48 h provisional (PS-7, PS-15).
  - The register now exists (C `0b4e57c91`).
- **A20. The plan's §9 item 4 is answered by reading.**
  - `test_capability_ledger.py` holds no route census, so the new console route needs no ledger row from that test.

## Could not verify

- **Walled sources.** The founder-lane doubt table and the sealed-lane worked traces. I opened neither.
- **AU-2c and AU-2d behaviour.** No rules table and no margin exist at r17. The margin's privacy leg, E4's red, the decision act's races and B1's AU-2d limb were read, not driven.
- **IF-2's counting rule.** "Not counted: every refusal inside `claim_for_send`" reached me only as LK-2's plan quotes it. I did not open IF-2's plan v5.
- **Shards and seconds.** Per-shard seconds and the headroom under the 1,800 s cap (no oracle run).
- **Anchor values at integration.**
- **Program ownership.** RX-6's and RT-2's.
- **The r17 cap control's delivery rows.** I did not examine the states of the 292 rows.
- **`test_full_loop_rehearsal`'s diff.** unittest truncated it. I attributed the failure to line 757's literal by reading, and the module was OK at r17.

## Closure

- **Container.** `spine-intake-test-pg-4791` is gone (`docker ps -a` count 0).
- **Volumes.** None is named for 4791. The machine's 4 dangling volumes were created 2026-09-12 to 09-15, before my run.
- **Processes.** None of mine is running.
- **Scratch worktree.** Removed with `worktree remove`, exit 0; `worktree list | grep -c /4791/` prints 0.
- **Files written.** Only under `<S>/4791/m/`. I opened no walled path.
- **What the harness refused.** It refused `sleep 60` followed by `cat …/au2a_run1.out`, with the message "Blocked: sleep 60 followed by: cat … To wait for a condition, use Monitor with an until-loop". I do not have Monitor. I then used `until <file check>; do sleep N; done` loops in Bash, the form that message names; none was refused. I disclose it here so the orchestrator can judge.

REFUSED
