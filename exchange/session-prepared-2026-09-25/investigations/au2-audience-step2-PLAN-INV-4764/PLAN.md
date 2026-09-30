*Saved by the orchestrator from investigator 4764 (AU-2 plan, ruling 166)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4764: the PLAN for AU-2, canon's audience step 2 (the doubt rules, the staleness axis, and the ceiling with its park), all in Phase 1 under the founder's ruling 166

Clock (`date`): Wed Sep 30 23:37:09 IST 2026 (18:07:09 UTC), read at closure.

## Basis

**Tips I read.**
- **r17** = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read it through my own detached worktree `<S>/4764/wt`, which I have now removed.
- **origin/main** = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
- **W2's local `main` ref is stale.** It reads `cc207fd5`, not `aec4670b`. I used `origin/main`.
- Every file this plan changes is identical at main and r17 except two. `ARCHITECTURE.md` lines 418–707 are unchanged. `verification.py` and `escalation.py` differ because the ride-back pair extracted `leaf_and_class` and `open_task` there. AU-2 therefore builds on r17.
- **C** (records, read-only) is at `8ff58c8c3`.

**Effort.** I ran as my definition pins it (extra-high). The founder asked for high, but I have no control over that setting.

**Measurements (worker 4764, one container, removed).**
- `SPINE_TEST_WORKER=4764 python3 <S>/4764/measure_campus.py <wt>`. Output is in `<S>/4764/measure_campus.out`. Result: container ready with 128 migrations in 17.4 s, container removed.
- `python3 <S>/4764/shards.py <wt> <names>` computes the shard partition only; it touches no database.

**Where the brief is wrong or incomplete against the bytes.**
1. **The campus supports no doubt relation, so every rule adds 0 people.** This answers item 1's "the people it adds on the fictional campus (measured)". The stored campus holds:
   - **0 people.** `memberships rows [(0,)]` and `declared_dependencies rows [(0,)]`.
   - **No doubt edge.** Its 33 edges are `backup_to 4, contains 5, escalates_to 5, governed_by 6, located_in 4, part_of 1, route_to 6, scheduled_at 5`.
   - No `adjacent_to`, `segment_of_route`, `depends_on`, `serves` or `supplies` edge.
   - Only `db/migrations/0032_the_synthetic_campus_graph.sql` seeds the graph (`:57`, `:109`). No migration seeds people.
2. **A ratified starting set for the rules already exists, and it sits in a walled lane.** `exchange/MERGED_DRAFTS_PROPOSAL.md:211-214` (ratified D-058, `:1-7`) says: *"The founder lane's issue-specific doubt table (per-leaf seeds, permitted traversals, inclusion bias, stops — elevator/entrance/route/power/water/thermal/lighting/intrusion/obstruction/security/life-safety/network/transit/space/residential/research/event/information) is the richer starting set and carries over re-keyed to the merged leaves."* That table is in `exchange/founder-lane/`, which I may not open. The hand's reading of ruling 166 does not mention it.
3. **Binding the approval token needs no token change.** The binding already exists: the case token's digest is `approvals.snapshot_digest`, which is the commitment over `threshold_versions::text` (`packages/spine/notify/token.py::snapshot_commitment:386-456`). Only the sealed content changes.
4. **No registry stores the 10%.** It is `GROUNDWORK.md:786` prose, cited as an absence by `criteria/people.py::NO_DOUBT_EXPANSION_CEILING:794-799`.
5. **The provisional-settings register does not exist yet.** Ruling 72 names `exchange/PROVISIONAL_SETTINGS.md`. It is absent in both trees; `RULINGS_2026-09-24.md:458-460` says it "is created by the first provisional number".

## §0 What exists

**The canon.**
- `ARCHITECTURE.md:393-394`: *"AI may hypothesize the radius; only the graph computes the people; doubt resolves toward the plausibly exposed."*
- Step 2 (`:418-425`): *"Apply **doubt-expansions** — versioned rules like "water intrusion: include floor below," "route closure: include whole accessible route" — inclusion is the default at the margin; **membership staleness is itself a doubt axis** … data stale past its freshness threshold (batch campuses, adapters in `sync_degraded`) triggers inclusion-bias — a day-old departure list may never silently narrow the audience."*
- Narrowing (`:431-435`): *"a *narrowing* below the computed set is an operator act with recorded reason and floor-1 scrutiny"*.
- Depth truncation (`:413-418`) is *"a visible narrowing at the margin"* carrying the floor-4 clock.
- The ceiling (`:705-707`): *"any expansion whose resolved set exceeds a fraction of the tenant's population (Registry seed) requires ratification before send — campus-wide reach is never reachable by rule composition alone."*
- Set-binding (`:624-631`): the token's hash includes *"the full Registry-threshold version set the computation consumed (depth bound, doubt-expansion ceiling, magnitude seeds…)"*.
- Invalidation (`:587-592`): *"Any change to content or criteria after approval invalidates it"*.
- Lock 3 (`:615-622`): the send worker *"independently re-verifies"*.
- Ratified seeds, `GROUNDWORK.md` §7d:
  - row 9 (`:786`): 10%.
  - row 10 (`:787`): depth bound 4.
  - rows 6–7 (`:783-784`): the magnitude bands and the envelope, which belong to RA-1.

**The engine.**
- `packages/spine/criteria/expand.py::expand:239`, whose docstring (`:249-259`) says:
  - The ontology's relations are *"the LEGAL SET, not a per-issue rule — the issue-class → relations mapping … exists nowhere in this repo"*.
  - It validates caller relations (`:310-317`).
  - It walks doubt edges *"BOTH directions"* (`:385-386`) and walks certain edges first (`:378-381`).
  - Under the C5-9 ruling it follows unnamed adjacencies (`:406-426`, `:446-452`).
  - It sets `under_doubt` (`:464`) and seals `doubt_expansion:{doubt,relations}` (`:502-505`).
- `packages/spine/criteria/people.py`:
  - `resolve_people:337` selects `superseded_at IS NULL AND valid_from <= window_end AND (valid_to IS NULL OR valid_to > window_start)` (`:392-397`).
  - `stale = (now - as_of) > freshness_threshold` (`:402`) *"marks and does not act"* (`:66-70`).
  - `dedupe_recipients:690` combines reasons with `under_doubt` as AND and `stale` as AND (`:713-714`).
  - `seal_assessment:950` writes by-reference traces (`:1064-1072`) and referees `SEC_5_6_THRESHOLDS` (`:756`, `:1127-1139`).
  - It stages `impact.assessed` with every narrowing (`:1228-1259`).
- `packages/spine/notify/draft.py`:
  - `DEPTH_BOUND = 4` (`:44`), `CRITERIA_VERSION = "criteria/v1"` (`:47`), `FRESHNESS_THRESHOLD = timedelta(days=2)` (`:54`, *"SUPPLIED VISIBLY — see Q-23"*).
  - `_assess:213` calls `expand(..., max_depth=DEPTH_BOUND)` with doubt off (`:230-232`).
  - It uses a window of −1 day / +7 days (`:258-259`).
  - It seals `NO_MAGNITUDE_SEEDS`/`NO_DOUBT_EXPANSION_CEILING` (`:275-281`) and `margin_expanded` from the seal (`:295-296`).
  - `reassess_notice` reuses `_assess` (`notify/reassess.py:94`, `:273`).
- The issue class exists on the chain. `route/apply.py::route_card:440` seals `issue_class`. `verification.py::leaf_and_class:208-321` (r17) reads it with ratified-before-machine precedence. That function refuses a machine leaf with no run and any leaf without a verification row. `assess_and_draft` takes no class (`draft.py:57-60`).

**Vocabulary and the store.**
- The class list has 36 routing leaves plus the non-routing `unknown` (`0005:40-77`; measured `(True, access 6), (True, condition 9), (True, service 10), (True, utility 11), (False, unknown 1)`).
- `adjacent_to` carries `{"expands": "doubt_only", "relations": ["below","above","shares_wall","shares_chase","same_surface"]}` (`0005:165`). It is the only `doubt_only` edge (measured).
- `segment_of_route` is marked `fwd` (`0005:168`) and `connects_to` is `none`. The `uses_route` edge is `terminal` with no member relation to receive it (`expand.py:59-65`; `0050`'s CHECK allows only `residence|registration|role`).
- Release tables are INSERT-only under `ENABLE ALWAYS` (`0005:266-296`). The `releases.kind` vocabulary was widened for `notice_templates`, which set the BUILD_AUTHORED/FOUNDER_RATIFIED-with-cite pattern (`0103:180-183`, `:252-276`, `:328-332`).
- `spine.impact_snapshots` refuses UPDATE, DELETE and TRUNCATE (`0006:195`) but not INSERT.
- `spine.impact_deltas` (`0007:48-66`) has `CHECK ((direction <> 'removal' AND kind <> 'expanded') OR ratified_by IS NOT NULL)` and no immutability trigger.
- Memberships are bitemporal beliefs: an `as_of <= now()` trigger and supersession instead of rewrites (`0050`, `0051`).
- `spine.send_policy` holds `blast_radius_cap {"cap": 150}` (`0067:22-35`, measured).
- The event words `impact.expanded` and `impact.reassessed` are in the closed literal set (`statespec/model.py:716`) with lexicon cells `null` (`web/src/console/lexicon.ts:222-223`).

**The approval.**
- `compose.py::record_approval:573` derives `NEWEST_SNAPSHOT` (`:110-113`, `:739`) and inserts `rendering_hash`, the artifact and `snapshot_commitment` (`:850-857`).
- The artifact groups traces by `(declared, high_need, under_doubt, stale, edge_types)` (`:188-196`) and is hash-bound (`:343-359`).
- `dispatch.py::current_epoch:244` refuses on:
  - state or approval (`:353-361`);
  - an unmatched signed snapshot;
  - a freeze;
  - an over-cap signed audience: *"a DISTINCT SECOND approval is required, and that ceremony is unbuilt"* (`:426-441`).
- The same module declares *"NO REAPER … NO DEAD-LETTER"* (`:48-68`).
- `reassess.py` invalidates when criteria change (`:278-282`) and retouches with a CAS (`:319-343`).

**Other readers of the audience.**
- `send.py::_signed_audience:413`, with the count check `signed == traces` at `:587-592`.
- `confession.py`:
  - borrows the harm's threshold set, split by `_AUDIENCE_THRESHOLD_KEYS` (`:64-65`, `:199-217`);
  - runs no graph walk.
- `ride_back.py::_the_one_person:194-217` asks the reporter only if the newest snapshot names exactly one person.
- `restore_reach.py::_high_need:584`.
- `notify/living_candidate.py`, which has *"no product caller"* (`:3`). Its record check is closed:
  - `_EXPANSION_FIELDS`, `_AUDIENCE_FIELDS`, `_REASON_FIELDS` and `_PERSON_FLAGS` (`:233-251`) must match exactly (`_record:206-209`);
  - `_thresholds` demands `{"depth_bound","doubt_expansion"}` with `doubt False, relations None` (`:225-230`).
- `console/notice_read.py` shows the operator only `recipient_count` (`:267-277`, `:399-409`).
- `app.py::notice_page:986` carries *"NOT ONE THING ABOUT ANY OTHER PERSON … the page must be safe in a stranger's hands"* (`:1045-1048`).
- `escalation.py::sweep_stale:133` clocks drafts and `pending_approval` as `notice_draft`.

**Witnessed today.**
- `test_criteria_expand.py::Expansion`: doubt on/off, relations, C5-9.
- `test_criteria_people.py::ResolvePeople::test_A_MEMBERSHIP_OUTSIDE_THE_WINDOW_IS_NOT_REACHED_BOTH_EDGES` (`:105`) and `test_STALENESS_IS_MARKED_AND_ITS_SOURCE_NAMED` (`:131`).
- `test_criteria_seal.py::SealAssessment::test_THE_RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT_NOT_SUBSTITUTED` (`:230`).
- `test_walking_skeleton.py::test_STEP_2_NOT_RUN_IS_A_DISCLOSED_NARROWING_NOT_A_SILENT_FLOOR`.
- `test_reassess.py::test_a_CRITERIA_change_INVALIDATES` (`:185`).
- `test_living_candidate.py`.

**Ledger rows (word for word, `exchange/CAPABILITY_LEDGER.md`).**
- `:133` L-S6: "Step 2, the doubt-margin expansion, is not invoked (G-LS-3)" — AMBER.
- `:155` G-LS-3: "unsettled: whether step 2 is Phase-1 scope" — AMBER.
- `:186` G-A11-b — RED.
- `:194` G-A14-a — RED.
- The gap list: `crucible/BOOK_V_THE_GAP_LIST.md:878` (V-U03) and `:1586`.

## §1 The design

The design splits into four units in order: the staleness axis (AU-2a), the criteria check at the wire (AU-2b), the rules (AU-2c), and the ceiling with its decision (AU-2d). Each reuses the existing engine.

**1.1 The staleness axis (AU-2a). Buildable now; it implements canon's own words.**
- **Rule S-1:** a live belief that is stale (`now - as_of > FRESHNESS_THRESHOLD`) and whose recorded end falls after its own `as_of` (`valid_to > as_of`) does not exclude its person. That is a departure the source had not yet observed when it last spoke.
  - The person is included, with `stale=True` and a new `Recipient.departure_unconfirmed=True`.
  - An observed departure (`valid_to <= as_of`) excludes the person as today.
  - A fresh belief excludes the person as today.
- **Where it lives:** one limb in `resolve_people`'s WHERE, `OR (valid_to > as_of AND %(now)s - as_of > %(threshold)s)`. The flag is set from the same predicate.
- `Person.departure_unconfirmed` = AND across reasons, matching `stale`.
- The traces key goes into `seal_assessment`. The artifact grouping in `compose.py:188-196` gains the flag.
- `CRITERIA_VERSION` becomes `criteria/v2`.
- `FRESHNESS_THRESHOLD` now decides inclusion, so under ruling 72 it becomes **PROVISIONAL (48 h)**. That is Q-23's own recommendation and today's value.
- `adapters in sync_degraded`: no membership-adapter state exists (grep: `sync_degraded` is work-order only). This is named, not built.
- **These inclusions do not count toward the ceiling** (reading R-2, §7 F-7).
- **Idempotent:** the rule is a pure predicate over immutable beliefs.
- **Failure:** a naive clock is refused by the incumbent `TypeError` (`people.py:349-355`).

**1.2 Refusing old criteria at the wire (AU-2b). This follows the principle of the founder's ruling 163.**
- `current_epoch` gains one refusal inside the approval leg: the signed snapshot's `criteria_version` differs from the engine's → `EpochStale("criteria changed since approval: a fresh assessment and a named human's approval are needed")`.
- This is refused outright like the expiry leg. It is not a new `EPOCH_COMPONENTS` entry (`dispatch.py:338-344`).
- The visible invalidation (approved → `pending_approval`, clocked) is the existing `reassess_notice` "invalidated" branch. It rides RA-1's reassess caller (§1.6).
- Until RA-1 lands, a refused approval is fail-closed but unclocked (`dispatch.py:48-68`). There are no persisted approvals at T0.

**1.3 The rules (AU-2c). Built only after he ratifies F-1/F-2.**
- **The migration `01NN`:**
  - `releases.kind` += `doubt_rules`;
  - `spine.doubt_rules(release_id, leaf → taxonomy_leaves, relations text[], whole_route bool, authority, cite)`, a global INSERT-only table;
  - the `authority`/`cite` CHECKs copied from `0103:252-276`;
  - his rows as `doubt-rules/v1` FOUNDER_RATIFIED with a cite.
  - **No candidate rows ship** (D-1).
- **The reader** is `criteria/doubt.py::rule_for(cur, leaf)`. It picks the release in force (authority first, then recency, as in `notify/templates.py::release_in_force:213`) and returns that release's row or `None`.
- **`_assess` step 2:**
  - read the leaf with `newest_leaf` (D-3);
  - look the rule up with `rule_for`;
  - call `expand(doubt = relations non-empty or whole_route, doubt_relations = relations, one doubt hop)`;
  - seal `doubt_rules` as `{release, leaf, relations, whole_route, hops: 1}`, or as `not_consumed(...)` citing "no ratified release / no row for this leaf";
  - set `criteria_version = "criteria/v3+<release>"`.
- **Disclosure:** with no leaf, no release or no row, the audience stays certain-edge only and says so (`margin_expanded=False`). It never refuses a draft.
- **`expand` changes:**
  - one doubt hop: a doubt edge is followed only from a node reached by certain edges;
  - both-direction walking stays, is stated, and leans toward inclusion;
  - the `whole_route` traversal is built only as ratified in F-2.
- **Pinning for an active notice** (the B-6 analog, `ARCHITECTURE.md:491-498`) belongs to RA-1. The seal records the rules release so RA-1 can pin it.

**1.4 The ceiling and the decision (AU-2d). Built after AU-2c; §7 F-3 recommends design W, and W is what can be built without waiting.**
- **Measure at `_assess`:**
  - M = the people present only by doubt edges (`Person.under_doubt`);
  - C = everyone else;
  - N = the tenant's population (F-4 default: `count(DISTINCT member_ref)` over live beliefs valid at `now` ∪ live declarations, counted in SQL with no rows leaving the database);
  - `exceeded` = `100·M > 10·N`, or cap protection `C ≤ cap < C+M`, with the cap read from `send_policy`.
- **Seal** the full set C+M. `doubt_expansion_ceiling` becomes consumed: `{percent: 10, population: N, margin: M, exceeded, cap_protection}`. This replaces `NO_DOUBT_EXPANSION_CEILING` for this path.
- **While the margin is exceeded the notice cannot be approved.** `record_approval`, under its existing lock, refuses unless a ratification naming this snapshot is recorded. The refusal reaches the operator as a 409 through the existing route (`console_api.py:1846-1847`). The draft's existing approval clock (`notice_draft`) escalates an undecided park. No new sweep class is needed.
- **The decision act.** `POST /api/console/cards/{card_id}/margin {decision: ratify|decline, reason}` behind `require_operator`. The actor is `operator.handle`. The act first takes `lock_notice_parent` (`notify/locking.py:17`) on the card's ordinary draft (`draft|pending_approval`).
  - **ratify:**
    - stage `impact.expanded{snapshot_id, margin: M, reason, _actor human}` and an `impact_deltas('expanded','addition', ratified_by)` row in one transaction;
    - refused by name if C+M > cap.
  - **decline:**
    - stage `impact.reassessed{snapshot_id, direction:"removal", margin: M, cause, _actor human}` and an `impact_deltas('reassessed','removal', ratified_by)` row (tx1);
    - then re-run `_assess` outside the lock. It excludes exactly the margin people of the named snapshot, identified from that snapshot's own `inclusion_traces` reason refs, and seals S2 with `decision: {declined_from: S1}`;
    - new margin people in S2 are measured afresh and are never silently covered by the old decline;
    - refused by name if C = 0, pointing to the existing discharge act.
- **One decision per snapshot.** The check runs under the card lock; a second decision is refused naming the first.
- **Crash between tx1 and S2.** `record_approval` refuses with "the decline is recorded, not yet applied". Re-submitting is idempotent: it skips the record and re-runs `_assess`.
- **Races.** Approval and both decision acts take the same parent-first locks, so they serialize.
- **Lock 3.** `current_epoch` re-verifies: a signed snapshot with `exceeded` needs a staged human `impact.expanded` naming it. The decision is always read from the staged word, never from the mutable `impact_deltas` row.
- **`artifact_hash` is unchanged** (D-5).

**1.5 What an approval signs, and what happens to earlier approvals.**
- **Today** it signs `criteria_version`, `graph_release_ref`, `memberships_digest` and `threshold_versions`. The last holds depth 4, `doubt_expansion{false,null}`, 172800 s, `ontology_release`, `rules_applied`, and two `not_consumed` declarations. `recipient_count` and traces are bound through the artifact instead (`token.py:412-423`).
- **After AU-2** it also signs the criteria version (v2, then v3+release), the provisional freshness value, the `doubt_rules` record, and the consumed ceiling. `token.py` does not change.
- **Earlier approvals:**
  - AU-2b refuses them at the wire and a human re-approves over a fresh assessment (ruling 163's principle);
  - RA-1's reassess caller makes that visible.

**1.6 Who else reads the audience, and what changes for each.**
- **Draft and approval:** above.
- **Send:** unchanged. The signed set is sent.
- **Living re-read (RA-1):**
  - shares `_assess` and `reassess.py`, so AU-2c makes `reassess` compare the fresh seal's composite version, not its parameter;
  - shares `living_candidate.py`'s closed field lists (AU-2a and AU-2c update them in the same landing, D-10);
  - shares the park and decision mechanics and their census entries (D-7);
  - RA-1 owns the addition path to an active notice, which design P needs.
- **Confession:** no graph walk; it borrows the new threshold keys automatically through `registry_thresholds` (`:215-217`).
- **Last-inch sweep:** unchanged. Margin people who are high-need are recipients like anyone else.
- **Ride-back:** margin people make the snapshot name more than one person, so `_the_one_person` returns `None` (F-5).
- **AC-11:** RT-2 owns the properties (§8).
- **AC-15's "SIS-as-the-incident":** S-1 is the safeguard; RX-6 owns the floor.
- **AC-16:** AU-2 adds counts only, with no reporter field.

## §2 What the machine may not do

The machine:
- never sends to a margin over the ceiling without a named human's recorded ratification, and lock 3 re-checks this;
- never removes a margin person without a named human's recorded reason;
- never ratifies itself;
- never builds on candidate rules;
- never lets a missing leaf, release or row refuse a draft, and never lets it narrow silently;
- never lets a stale, unobserved departure narrow the audience;
- never puts a person-place pair in a seal;
- never puts an inclusion reason on the shareable `/n/` page;
- never pushes a signed audience over the E9.2 cap by inclusion;
- never trusts `impact_deltas` as the authority for a decision.

## §3 What a person sees

**The operator.**
- In the case room's terms row, which DESIGN.md §5.3 (`:392-394`) requires to show *"the set's size and its basis"*: counts for certain, at the margin, and on stale records.
- While parked: why approval waits, and the two decisions.
- Every one of these words is DRAFT, not seated (F-9).

**The margin member and the stale-record member.** They get the same seated notice words as everyone else. Their own reason appears only behind the one-time-code door of ruling 144, in a later member-page unit. It is never on `/n/`, because a forwarded link would reveal where the member lives or studies.

**The reporter and the stranger's verifier.** Nothing changes. The verifier reads no impact payloads (grep: none).

## §4 The paths

**AU-2a (no migration).**
- `criteria/people.py`
- `notify/draft.py`
- `notify/compose.py` (grouping)
- `notify/living_candidate.py` (the closed lists and `_reason` only)
- `console/notice_read.py` (`audience_basis`)
- new `tests/test_who_else_is_told.py`
- `ARCHITECTURE_MAP.md` (regenerate: `python3 tools/archmap.py > ARCHITECTURE_MAP.md`)

**AU-2b (no migration).**
- `notify/dispatch.py`. LK-2 owns this file, so AU-2b follows LK-2.
- the E2E module

**AU-2c (migration `01NN`).**
- `db/migrations/01NN_the_doubt_rules_are_his.sql`
- new `criteria/doubt.py`
- `criteria/expand.py`
- `notify/draft.py`
- `notify/reassess.py` (the version comparison)
- `verification.py` (`newest_leaf` extraction)
- `living_candidate.py` (`_thresholds`)
- the witness docstring in `test_walking_skeleton.py`
- `test_criteria_expand.py`
- the E2E module
- the map
- Instruments moved (ruling 64: a register entry, an ordinary door and a bypass door):
  - `test_migrations` `ALLOWED_WEAKENINGS["01NN"]=["DROP CONSTRAINT"]`
  - `KNOWN_WIDENINGS += ("01NN","spine.releases.kind","0103",("doubt_rules",))`
  - `GLOBAL_TABLES`
  - the ENABLE ALWAYS anchor
  - `db/apply_harness.py::GLOBALS`, plus a weakening probe if its gate asks for one
  - `test_access_matrix` surfaces 85 → 86
  - `test_tenant_coherence` RI-trigger count, if the FK moves it

**AU-2d (no migration).**
- `people.py` or `draft.py` (the measure)
- `compose.py` (the approval guard)
- `dispatch.py` (lock 3)
- `api/console_api.py` (one route)
- the E2E module
- `test_notify_compose.py`
- `test_criteria_seal.py` (the `:230` docstring and shape)
- Instruments: `store/fold.py::HUMAN_ACT_LITERALS` += `impact.expanded`; `test_human_act_actor` `MIXED_ACTOR_LITERALS` += `impact.reassessed` and `HUMAN_ACTOR_SITES`; the `test_console_text_boundary` SWEEP row. All need a register entry and a bypass door.

**AU-2s.**
- `web/src/console/CaseRoom.tsx`
- its test
- the lexicon (`null` cells)
- a design door (ruling 147)

**Across all units:**
- None of the fourteen bound files is on any list. Journey 1 pins only session-less routes (`:169-182`), and the new route is gated.
- No sealed path is touched.
- No canon file is touched.

## §5 The witnesses, red first

All of these go in the module `test_who_else_is_told`. At d3c31be4 the partition puts it in shard 2 and moves 2 existing modules; other names move 13–141 modules.

Construction for every E2E: the living-loop campus pattern (`test_journey_2_operator_accepts.py::OperatorAccepts::setUpClass:235-306`), the `LivingLoop` helpers `_report:702`, `_sign_in:696`, `_notice_of:639`, `_authority:2491` and `_skeptic:2597`, plus `loop._confident`, `loop.FakeWire`, and `worker.beat`, each run with `errors == {}`.

Every witness is bounded: no skip, a fixed number of beats, no clock override, no trigger disablement.

1. **E1 (AU-2a).**
   - **Failure mode:** a stale feed's unobserved departure drops a resident.
   - **Fixture:** add resident X with `as_of NOW−3d, valid_to NOW−2d`. Controls:
     - a fresh resident with the same departure;
     - a stale observed departure (`valid_to <= as_of`);
     - a person with one clean reason and one stale-departure reason.
   - **Steps:** report, beat, then the `GET …/notices` count.
   - **First red:** the count is 4 where 5 is expected, because `people.py:395` excludes X (`valid_to ≤ window_start`, `draft.py:258`).
   - **Then:** the basis field, the approval route, a beat, X's delivery row, and the export verified.
   - **σ:** the WHERE limb.
2. **E2 (AU-2b).**
   - **Fixture:** a snapshot sealed through the product's own `_assess(..., criteria_version="criteria/v1")`, then `compose_notice` and the approval route.
   - **First red:** the beat mints delivery rows, because `current_epoch` has no criteria check.
   - **σ:** the criteria check.
3. **E3 (AU-2c).**
   - **Fixture:** a water-intrusion card on 3F; `adjacent_to` 3F→2F→1F `{below}`; his ratified rule.
   - **First red:** the 2F resident is absent, because doubt is off at `draft.py:230-232`.
   - **Also asserted:** the 1F resident is absent (one hop), the seal records the release, and a no-rule control is disclosed.
   - **σ:** the rule-driven `doubt=` argument.
4. **E4 (AU-2d).** The legs: ratify then send, decline then send certain only, within-ceiling control, and cap protection (140+15).
   - **First red:** approval succeeds over an exceeded margin, because `record_approval` has no ceiling guard.
   - **σ:** the guard.
5. **Isolated witnesses**, only for failure modes no E2E can reach:
   - the migration store's own refusals (a FOUNDER_RATIFIED row without a cite; an UPDATE), in `test_criteria_expand.py`;
   - the unapplied-decline approval guard, driven through the product functions, in `test_notify_compose.py`.
6. **Seconds:** not measured. A container with 128 migrations measured 17.4 s. The makers report `Ran N tests in X s`.

## §6 Decisions for the orchestrator (first and second recommendation)

- **D-1.** Recommended: ship no candidate rule rows; the draft goes to him as a sheet. Second: BUILD_AUTHORED rows (the `0103` precedent).
- **D-2.** Recommended: scalars are code constants quoting §7d, sealed (the `DEPTH_BOUND` precedent). Second: `send_policy` rows.
- **D-3.** Recommended: extract `verification.newest_leaf` and keep `leaf_and_class`'s refusals. Second: catch a narrowed error.
- **D-4.** Recommended: reuse `impact.expanded` for ratify and `impact.reassessed` for decline. Second: new words under ruling 151.
- **D-5.** Recommended: `artifact_hash` unchanged, with the decision re-checked at lock 3. Second: the decision inside the artifact, which would refuse all older artifacts.
- **D-6.** Recommended: the module name `test_who_else_is_told`. Second: host the classes in existing modules.
- **D-7.** The park, the decision and the census are shared with RA-1. Recommended: the first unit to land owns the register entry. Second: RA-1 owns them.
- **D-8.** Recommended: one doubt hop as an engine rule, sealed as `hops:1`. Second: a per-row column.
- **D-9.** Recommended: the composite version string. Second: a separate seal key plus a wire comparison.
- **D-10.** Recommended: always record the hop count, and update `living_candidate` in the same landing. Second: conditional keys.

## §7 Forks for the founder (the build must not wait where a lawful default exists)

**F-1 — the rules for all 36 classes.** Recommended: he ratifies or corrects this draft with the founder-lane table beside him (the hand cannot open that lane). Second: he publishes the re-keyed founder-lane table himself. Meanwhile AU-2a and AU-2b are built.

Derivation codes:
- **C** = canon names the rule.
- **H** = the hand's physical argument from the relation names and the class.
- **F** = a judgement about danger, which is his.

People each rule adds on the stored campus: **0 for every row (measured).**

| Classes | Relations | Whole route | Derivation |
|---|---|---|---|
| access.route | — | yes | C (`ARCH:420`) |
| access.vertical_transport · entrance · parking · transit_boarding · wayfinding | — | yes | H (`MERGED_DRAFTS:182-183`, "access-class doubt rules") |
| condition.water_intrusion | below | — | C (`ARCH:419-420`) |
| utility.electric_power · domestic_water · hot_water · ventilation_air | shares_chase | — | H |
| utility.sanitary | below, shares_chase | — | H |
| utility.lighting · condition.surface_obstruction · service.grounds | same_surface | — | H |
| condition.pest | shares_wall, shares_chase | — | H |
| utility.fuel_gas · condition.life_safety_system | above, below, shares_wall, shares_chase | — | F |
| condition.structural_envelope | above, below, shares_wall | — | F |
| condition.environmental | shares_wall, shares_chase | — | F |
| condition.hazardous_material | all five | — | F |
| utility.thermal · network_communications · building_controls · central_distribution · condition.security_hardware · information · the nine other service.* classes | — | — | H (certain edges only, stated explicitly) |

The table counts 36 classes: C 2, H 29, F 5.

**F-2 — "whole accessible route" is not expressible with the ratified marks.** The draft traversal: from an access seed, the routes that depend on it (`depends_on` reversed, certain), then every segment of those routes (`segment_of_route` reversed, under doubt, one hop). People attach only through declarations. Recommended: ratify this traversal. Second: defer it and disclose certain-only.

**F-3 — does a notice with a parked margin wait?**
- **Recommended: W.** The notice waits only for the approval act. At that sitting the approver ratifies, or declines with a recorded reason. W can be built now.
- **Second: P.** The certain audience is sent first and the margin parks, clocked. P needs RA-1's addition path for any ratification after the send.
- **The person-safety cost:** under W, an approver under time pressure is pushed toward a recorded decline; under P, the margin would be owed but, until RA-1, could not be fulfilled after the send.

**F-4 — the denominator, "the tenant's population".** Recommended: count it from the mirror, sealed. Second: a declared per-tenant figure.

**F-5 — do margin people count as "people beyond the reporter" under D-058?** Recommended: no. Second: yes, which is the letter. Default until he rules: the letter.

**F-6 — declared (high-need) people in a parked margin.** Recommended: they are never parked or declined. Second: canon's letter. Default until he rules: the letter, with the count shown.

**F-7 — two readings of staleness.**
- The S-1 scope versus a broad reading (every departure within the staleness horizon).
- Stale inclusions are kept outside the ceiling.
- The default is S-1.

**F-8 — Q-23: the freshness threshold, PROVISIONAL 48 h under ruling 72.**

**F-9 — words, all DRAFT and unseated.**
- The basis line: "{c} certain · {d} at the margin · {s} on stale records".
- The park: "Decide about the {m} people at the margin first ({pct}% of {population} is the ceiling)".
- The buttons: "Include them" and "Leave them out (reason recorded)".
- The cap line: "Including them would exceed the send cap of {cap}".
- The event labels for `impact.expanded` and `impact.reassessed`.
- The member's line, behind the one-time-code door: "You were told because you are listed at a place next to the one affected; when we cannot rule someone out, we include them."

**F-10 — canon cells to amend.**
- GROUNDWORK's Phase 1 and Phase 2 lines (`:212-213`, `:371-372`) now contradict ruling 166.
- The ceiling sentence (`:705-707`) needs a reading of its denominator and of what parks.
- Step 2 (`:418-425`) needs one doubt hop and both directions stated.

## §8 The cut

**Order and dependencies.**
1. **AU-2a**, now. A separate witness maker writes E1 red first, then the builder, then a door.
2. **AU-2b**, after LK-2 and AU-2a. Witness maker, builder, door.
3. **F-1 and F-2** go to him.
4. **AU-2c**, after his word. Migration queue, a bypass door, and a byte-equality test of his rows against his ratified record (the `0104` precedent).
5. **AU-2d**, after AU-2c and AU-2b. Bypass door.
6. **AU-2s**, after AU-2d. Design door.
7. **RT-2**, after AU-2d, with properties handed to it:
   - doubt never removes a person;
   - certain edges win over doubt edges;
   - one doubt hop;
   - staleness never narrows;
   - a margin person is always either in the audience or held for a decision, never absent;
   - changing any threshold changes the digest.

**Records (the hand, not a maker).**
- `PROVISIONAL_SETTINGS.md`
- CHECKER_CHANGES entries
- ledger moves (G-LS-3 is settled by ruling 166; L-S6)
- the ratification sheet
- the digest

**File owners.**
- `dispatch.py`: LK-2, then AU-2b, then AU-2d.
- `living_candidate.py` closed lists: AU-2. Everything else in that file: RA-1.
- `compose.py`, `people.py`, `draft.py`: AU-2, in the order above.
- AU-2 units never run side by side, because each changes `_assess`.

**Done, for each unit.**
- Red, then green, for its E1–E4 witness:
  `SPINE_TEST_WORKER=<id> PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_who_else_is_told -v` → `OK`.
- Each touched incumbent module → `OK`.
- `python3 tools/archmap.py --check` → exit 0.
- A σ removal turns the witness red at the named assertion.
- The oracle runs at integration, not in the maker's hands.

## §9 What I could not establish

- What the walled founder-lane doubt table actually contains.
- The seconds per shard (would take a full oracle run, which I may not start).
- Whether `event_staging` refuses an UPDATE to these literals (the `0127` guard's scope is unread).
- Whether `test_capability_ledger` requires a ledger row for a new console route.
- The exact anchor values at integration (other units move them first).
- The owner field that a zero-certain re-draft would need (not needed under W).

## Closure

- My worktree is removed (`git worktree list` shows no 4764 entry).
- Container `spine-intake-test-pg-4764` is gone (`docker ps -a` count 0).
- I wrote only under `<S>/4764/`: `measure_campus.py`, `measure_campus.out`, `shards.py`, `shards2.py`.
- I changed no tracked byte and opened no walled path.
