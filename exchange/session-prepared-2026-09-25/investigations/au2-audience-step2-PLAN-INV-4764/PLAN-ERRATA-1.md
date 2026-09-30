*Saved by the orchestrator from investigator 4764's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN — AU-2, ERRATA 1 (investigator 4764): the cures for door 4791's refusal

**Clock** (`date`, IST): I began at Thu Oct 1 03:50:59 IST 2026 and closed at Thu Oct 1 04:04:54 IST 2026 (22:34:54 UTC, Sep 30).

**How to read this.**
- This is append-only. `PLAN.md` is not edited.
- Each erratum names the `PLAN.md` line(s) it corrects and the finding it answers, then gives the corrected text in full.
- A maker builds from `PLAN.md` plus this errata. Where the two differ, this errata governs.
- Where this errata says "unchanged", the plan's text stands.

## Basis

**Trees.**
- r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read it in my own detached worktree `<S>/4764/wt`, now removed.
- origin/main = `85434a0e40a8baea4ca094a29e73f407a55e47ff`.
- C = `7f34d82b0`.

**What I read in C.**
- The door's report, whole.
- `RULINGS_2026-09-30.md` batches 12–18 (rulings 165–192).
- `PROVISIONAL_SETTINGS.md` PS-1…PS-15.
- `QUESTIONS-RESERVED-2026-10-01.md` (SR-13's shape).
- RA-1 `PLAN-ERRATA-1.md` whole, and `PLAN.md:120-145`.
- LK-1/LK-2 `PLAN.md` §1.4–1.6 and D-1.
- The send-crash plan `PLAN-V5.md` §1.2, §1.4, §1.5 and §1.7 (IF-2).

**Effort.** My definition pins extra-high effort; the founder asked for high. I ran as defined.

**What I ran.**
- Only `<S>/4764/shards3.py`. It imports `partition()` and runs no database.
- I started no container.
- Every other measured figure below is the door's, and each is attributed to it. I read the door's outputs under `<S>/4791/m/` to confirm them and copied none of its scripts.

**Verified against the bytes before curing** (each at r17 unless marked):
- **B1:** `confession.py:133-152`, `:199-217`, `:227`; `reassess.py:196-224`.
- **B2:** `dispatch.py:722` (claim), `:781-791` (wire, `_release` at `:784`/`:787`); PLAN-V5 §1.4 "Not counted: every refusal inside `claim_for_send`"; LK-2 §1.4(c)–(d).
- **B3:** the door's `cap_au2a.out` (151, three refusals, outbox `('pending', 0, 1)`, 0 rows) and `strand_r17.out` (146 → `notice_active`, 292 rows); PLAN-V5 §1.4 (a cap refusal is never counted).
- **B4:** `ARCHITECTURE.md:431-432`; `0007:57-60`; `statespec/model.py:529-541`.
- **B5:** RA-1 errata §1.6 and D-13; RA-1 `PLAN.md:133`.
- **A5:** `0002:109-150` (`spine.events` is INSERT-only, ENABLE ALWAYS) and `0006:189-192` (`spine.approvals` the same).
- **A3:** the fixture convention `test_criteria_expand.py:79-81`; the witnesses at `:365-381` and `:525-534`.
- **A9:** `3_Engineering.md:2173`.
- **A13:** `design/console/DESIGN.md:370-373`.
- **A18:** `git diff --stat 85434a0e d3c31be4` over AU-2's files.

---

## E-1 · The Basis (corrects PLAN.md:13, :25 and :31; answers A1, A18 and A19)

Corrected text:
- **Build base.** AU-2 builds on r17.
  - **These files it touches differ between main `85434a0e` and r17:** `ARCHITECTURE.md`, `design/console/DESIGN.md`, `api/app.py`, `api/console_api.py`, `console/holds.py`, `escalation.py`, `notify/freeze.py`, `notify/templates.py`, `statespec/model.py`, `store/fold.py`, `verification.py`, `worker.py` and `web/src/console/lexicon.ts`.
  - **These are identical:** `criteria/*`, `notify/draft.py`, `compose.py`, `dispatch.py`, `reassess.py`, `living_candidate.py`, `send.py`, `confession.py`, `token.py`, `console/notice_read.py`, `GROUNDWORK.md` and `db/apply_harness.py`.
- **Item 1.** The stored campus holds **36 edges**: backup_to 4, contains 5, escalates_to 5, governed_by 6, located_in 4, part_of 1, route_to 6, scheduled_at 5.
- **Item 5, superseded.** `exchange/PROVISIONAL_SETTINGS.md` exists in C since ruling 188. `FRESHNESS_THRESHOLD` = 48 h is ratified provisional (ruling 192; PS-7, amended by PS-15).

## E-2 · §1.1, the staleness axis (replaces PLAN.md:125-138; answers B3, A11 and A19)

**1.1 The staleness axis (AU-2a). Its build waits on the founder's answer to F-7 (E-13).**
- **Rule S-1 is the hand's reading of canon's step 2 (ARCH:421-425), not canon's words.**
  - The condition: a live belief is stale (`now − as_of > FRESHNESS_THRESHOLD`, 48 h, ratified provisional by ruling 192) and its recorded end falls after its own `as_of` (`valid_to > as_of`). That is a departure the source had not yet observed when it last spoke.
  - Such a belief does not exclude its person.
  - An observed departure (`valid_to <= as_of`) excludes as today, and so does a fresh belief.
- **S-1's ceiling, named.**
  1. **No lower bound on the departure's age.** A never-superseded stale belief with `valid_to > as_of` includes its person however long ago the date passed.
  2. **Canon's own example does not trigger under 48 h.** A day-old departure list is fresh, so a scheduled departure on it still narrows.
  - F-7(3) puts both to him.
- **Where it lives.**
  - One limb in `resolve_people`'s WHERE: `AND (valid_to IS NULL OR valid_to > %(ws)s OR (valid_to > as_of AND %(now)s - as_of > %(thr)s))`, with the same `now` and threshold the function already takes.
  - `Recipient.departure_unconfirmed` is true exactly for a row admitted only by that limb.
  - `Person.departure_unconfirmed` is the AND across reasons, like `stale`.
  - The flag becomes a traces key in `seal_assessment` and a grouping key in `compose.rendering_artifact`.
  - `notify/living_candidate.py`'s `_REASON_FIELDS`, `_PERSON_FLAGS` and `_reason` projection gain the flag in the same landing (E-10).
- **Version and threshold.**
  - `CRITERIA_VERSION` becomes `criteria/v2`.
  - `FRESHNESS_THRESHOLD`'s comment cites ruling 192 and PS-15.
- **`sync_degraded`:** no membership-adapter state exists. Named, not built.
- **The ceiling and the cap are F-7(1) and F-7(2).**
  - Until he answers, AU-2a is not built.
  - Once answered, AU-2a is built to his option. Under F-7(1)A, the cap path of the decision act (E-5) lands with AU-2a or before it.
- **Idempotent:** the rule is a pure predicate over immutable beliefs.
- **Failure:** a naive clock is refused by the incumbent `TypeError` (`people.py:349-355`).

## E-3 · §1.2, the criteria check at the wire (replaces PLAN.md:140-144; answers B1 and B2)

**1.2 Refusing old criteria at the wire (AU-2b). Built after LK-1, LK-2, IF-2 and RA-1 are integrated.**
- **Where the refusal lands.**
  - `proceed_to_wire` gains one refusal, after LK-2's `load_case_token` step: for an **ordinary** notice (`NOT harm_correction`), if the signed snapshot's `criteria_version` is not the version in force, it calls `_release` and then raises `EpochStale("criteria changed since approval: a fresh assessment and a named human's approval are needed")`.
  - The version in force is `draft.CRITERIA_VERSION` until AU-2c, and `criteria_version_in_force(cur)` from AU-2c on (E-4).
  - The claim pins it: `current_epoch` already pins `approval.signed_snapshot_id`, and that row is immutable (0006:193-196). No new epoch key; no refusal at the claim.
- **IF-2 ends it.** The `_release` is counted (PLAN-V5 §1.4(a)). After `REFUSED_AFTER_ATTEMPTS` = 3 counted refusals, with the approval at least `DEAD_LETTER_MIN_AGE_SECONDS` = 1,800 s old (both ratified provisional, ruling 190, PS-13):
  - the item goes to `dead_letter`;
  - the notice goes `approved → pending_approval` with its approval cleared;
  - `notice.send_ended` is sealed;
  - the on-call gets a page of kind `send_dead_letter` (PLAN-V5 §1.5, §1.8; ruling 130).
- **The refresh — without it, a re-approval loops (see Disagreement 3).**
  - Re-approval binds `NEWEST_SNAPSHOT` (`compose.py:739`), which would still be the stale snapshot, and nothing seals a fresh ordinary assessment for a pending notice: `reassess_notice` refuses anything but `approved` (`reassess.py:265-269`), and `assess_and_draft` is called only by the worker for newly routed cards (`worker.py:665`, `:1087`).
  - So AU-2b adds `draft.refresh_stale_assessments(conn, *, tenant_id, now) -> int`. For each ordinary notice in `draft|pending_approval` whose newest ordinary snapshot's `criteria_version` is not the version in force, whose `seeds` are recorded (RA-1's column) and whose card passes `assert_active_card`, it runs `_assess(conn, tenant_id=…, card_id=…, entities=list(seeds), now=now)`.
  - The notice does not move. It is idempotent, because afterwards the newest snapshot is current. Each notice is isolated in its own try/except.
  - It is called once per beat from `worker._sweep` (the `last_inch` organ, RA-1's signature carrying the beat's `now`), after RA-1's observer, in its own try/except. `refreshed` is added to the return only when it is non-zero.
  - The `last_inch` organ runs after `dispatch` in the same beat (`worker.py:1778-1784`), so the notice IF-2 ends is refreshed before any human can act.
  - **Ceiling:** a snapshot sealed before RA-1 has no `seeds` and cannot be refreshed. Re-approving it is refused at the wire again, and IF-2 ends it again, visibly. The human's lawful end is to reject it. The count on the fictional seed is 0 (the door measured 0 approvals after a fresh apply).
- **The human re-approves** through the console route. LK-2 mints the case token, IF-2's `_rearm_dead_letters` admits the item (`approved_at > dead_lettered_at`, PLAN-V5 §1.7), and the next beat sends.
- **The cost in people.** A notice approved within 30 minutes before a criteria change is not sent for up to about 30 minutes plus three beats. It then needs a fresh signature over the fresh audience.
- **A confession is never refused by this check (B1).** Its audience is named, not computed: `reassess.py:196-224` gives this reasoning for refusing to reassess one, and C1a copies the harm's version and thresholds by law (`confession.py:133-152`, `:199-217`). The refresh skips confessions too.

## E-4 · §1.3, the rules (amends PLAN.md:146-165; answers A3, A6, A15, A16 and B5)

The plan's bullets stand, with these corrected in full.

**The migration `01NN`, corrected (A16):**
- `spine.doubt_rules(release_id → spine.releases, taxonomy_release text NOT NULL, leaf text NOT NULL, relations text[] NOT NULL, relations_reverse text[] NOT NULL, whole_route bool NOT NULL, authority, cite)`.
- Constraints:
  - `FOREIGN KEY (taxonomy_release, leaf) REFERENCES spine.taxonomy_leaves (release_id, leaf)`;
  - `PRIMARY KEY (release_id, leaf)`;
  - 0103's authority/cite pairing CHECK;
  - the cite shape `cite IS NULL OR cite ~ '^(A[0-9]+-RAT|ruling [0-9]+) [0-9]{4}-[0-9]{2}-[0-9]{2}$'`;
  - INSERT-only under `forbid_release_mutation`, ENABLE ALWAYS.
- **Relations are walked in their stated direction (A3; the first option, because it breaks no incumbent — see below).**
  - A row `A adjacent_to B {relation: R}` reads "B is R of A", which is the convention of the incumbent fixture at `test_criteria_expand.py:79-81`.
  - `relations` are matched on forward walks and `relations_reverse` on reverse walks. Water intrusion's ratified row would carry `relations {below}` and `relations_reverse {above}`.
  - The engine holds no relation vocabulary: the pairs are the ratified row's (F-1).
  - `expand()` gains `doubt_relations_rev: tuple | None = None`. `None` means "the same as `doubt_relations`", which is today's symmetric behaviour for every existing caller.
  - **Why this breaks no incumbent (read, not run):**
    - `test_A_DOUBT_EDGE_IS_TRAVERSED_BOTH_WAYS` (`:525-534`) walks with no filter;
    - `test_THE_DOUBT_MARGIN_NARROWS_TO_THE_RELATIONS_ASKED_FOR` (`:365-381`) walks forward on `below`;
    - `test_THE_SOURCE_CONTAINS_NO_LITERAL_LIST_OF_EDGE_TYPES` (`:748`) scans for edge types, not relation names.
- **The reader never raises into a draft.** A row naming a relation outside the ontology's legal set is sealed as `not_consumed(...)`, the audience is certain-edge only, and the fact is disclosed.

**The version (A6, B5):**
- `criteria/doubt.py` holds `ENGINE_VERSION = "criteria/v3"` (AU-2d moves it to `v4`).
- `criteria_version_in_force(cur) -> str` returns `f"{ENGINE_VERSION}+{release_id or 'none'}"`.
- `engine_of(version) -> str` returns the part before `+`.
- **Who compares what:**
  - `_assess` seals `criteria_version_in_force(cur)`. Its existing `criteria_version=` parameter stays: `reassess` and the E2 fixture use it.
  - `reassess.py:278` compares the fresh seal's version with the approved one.
  - **The wire and the refresh** compare the **whole** composite, because ARCH:587-592 invalidates an approved-but-unsent notice on any criteria change. `dispatch.py` is on AU-2c's paths.
  - **RA-1's observer** compares `engine_of` only. The rules release of an active notice is pinned from its signed record (B-6, ARCH:491-498).

**`newest_leaf` (A15):**
- `verification.newest_leaf(cur, tenant_id, card_id) -> str | None` returns `None`, and never raises, when no leaf-bearing seal exists. `leaf_and_class` keeps every refusal it has.
- The leaf is read from `event_staging` (`verification.py:226`), which is mutable. That is the same read attestation uses. The snapshot seals the leaf it used (`doubt_rules.leaf`).

**RA-1's observation (B5; AU-2c owns this and lands after RA-1):**
- `living_candidate.acquire_candidate` computes C under the signed snapshot's sealed `doubt_rules` record, never the release in force: the record's release, leaf, `relations`, `relations_reverse`, `whole_route` and one hop.
- When the signed snapshot's `doubt_expansion_ceiling.decision.declined_from` names a snapshot (E-5), C removes that snapshot's declined people who are still present only through step 2.
- `_thresholds` accepts exactly the signed record's values.
- `notify/living_audience.py`'s `criteria_changed` becomes `engine_of(version) != ENGINE_VERSION`.

## E-5 · §1.4, the ceiling and the decision (replaces PLAN.md:167-188; answers B1, B4, A5, A9, A12 and A13; under ruling 179)

**1.4 The ceiling and the decision (AU-2d). Built after AU-2c and RA-1; ruling 179's design W.**

**Measure at `_assess` (both measures are sealed):**
- **D** = the people present only through step 2: every reason `under_doubt`, or — under F-7(1)A — `departure_unconfirmed`.
- **M** = the people in D present only through doubt edges.
- **C** = everyone else.
- **N** = F-4's denominator, by default `count(DISTINCT member_ref)` over live beliefs valid at `now` ∪ live declarations. It is computed in SQL inside the active card context, so no rows leave the database.
- **`exceeded`** = `100·M > 10·N` (F-4's first reading of the numerator), or cap protection `C ≤ cap < C + |D|` with the cap read from `send_policy`.
- Seal the full set. `doubt_expansion_ceiling` = `{percent: 10, population: N, margin: M, decidable: |D|, exceeded, cap_protection}`. `ENGINE_VERSION` becomes `criteria/v4`.

**The new words (B4; D-4's second option).**
- AU-2d's migration inserts `impact.margin_ratified` and `impact.margin_declined` into `spine.event_literals` (namespace `impact`). The words are proposed in F-9.
- Their cells in canon's closed table (`ARCHITECTURE.md:994-995`) are enacted under ruling 151 by the maker the orchestrator names, checked by a door against ruling 179 and the store, and reported by a digest line; he may strike them.
- `impact.expanded`, `impact.reassessed` and `impact_deltas` are not used. No `impact_deltas` row is written.

**The act.**
- The route: `POST /api/console/cards/{card_id}/margin`, with body `MarginDecisionIn {decision: "ratify" | "decline", reason}` (`extra="forbid"`; `reason` uses `session.storable_text`), behind `require_operator`. The actor is `operator.handle`.
- It lives in `notify/margin.py` (new): `ratify_margin` and `decline_margin`.
- Both take `lock_notice_parent` on the card's ordinary notice in `draft|pending_approval`, and refuse by name if:
  - the newest ordinary snapshot is not `exceeded`;
  - a decision already names that snapshot, in staging or in events (the refusal names the first decision);
  - the notice is a confession.
- **Ratify:**
  - refused by name when `C + |D|` exceeds the cap (E9.2's second approval is unbuilt);
  - otherwise stages `impact.margin_ratified{notice_id, snapshot_id, decidable, reason, _actor human}`.
- **Decline:**
  - refused by name when C = 0, pointing to the existing discharge act;
  - tx1 stages `impact.margin_declined{…}` and commits;
  - it then calls `_assess(conn, …, entities=list(S1.seeds), now=…, declined_from=(S1, staging_id))`. That keyword is reachable only from this act. It removes S1's D members that are still present only through step 2, and seals S2 with `decision: {declined_from: S1, staging_ref}`;
  - S2's new margin, if any, is measured afresh;
  - re-submitting after a crash between tx1 and S2 finds the staged decline and only re-runs `_assess`.

**The approval guard (A5).**
- `record_approval`, under its existing lock and for an ordinary notice only, refuses if the newest snapshot is `exceeded` unless a human `impact.margin_ratified` naming it is **folded into `spine.events`** (INSERT-only under ENABLE ALWAYS, `0002:109-150`).
- A ratification still in staging is refused with "the inclusion is being written into the record; sign again after the next beat". The chain organ runs after dispatch (`worker.py:1778-1784`), so this costs one beat (PS-1: 30 s). Disagreement 2 offers an alternative.

**Lock 3.**
- In `proceed_to_wire`, after AU-2b's check, for an ordinary notice only: a signed snapshot that is `exceeded` needs the folded ratification naming it. Otherwise `_release` and `EpochStale`, which IF-2 counts.
- Neither the guard nor lock 3 reads `event_staging` or `impact_deltas` as the authority.

**A confession (B1)** inherits its harm's `exceeded` by law (`confession.py:199-217`). The guard and lock 3 skip it.

**The decline is Judgment in the constitution** (`3_Engineering.md:2173`). F-11 puts the reconciliation with ruling 179 to him (A9). It is built as ruled meanwhile.

`artifact_hash` is unchanged (D-5).

## E-6 · §1.5 (replaces PLAN.md:193-195)

**Earlier approvals** are refused at the wire (E-3), ended by IF-2 and refreshed, and a human then re-approves. Confessions are exempt (B1).

## E-7 · §1.6 (replaces PLAN.md:200-205; answers A7 and B5)

- **Living re-read (RA-1).** E-4 lists every change AU-2 owes it: the version check, pinned rules, the declined set, the closed lists and `_thresholds`.
- **The park and decision's census moves and register entry are AU-2d's alone.** Under ruling 179 the park is the notice waiting at approval, and RA-1 moves no census entry (A7).
- **Confession:** it never meets the AU-2b, AU-2d or lock-3 checks (B1). It borrows the threshold keys through `registry_thresholds`.
- The plan's other bullets stand.

## E-8 · §2 (replaces PLAN.md:223-224; answers B3 and A5; adds one line)

- The machine never lets a step-2 inclusion turn a notice the cap would send into one the cap refuses without a named human's recorded decision.
  - When the certain audience fits the cap and the inclusions would push it past, the notice waits for the decision act, and including them is refused by name while E9.2's second approval is unbuilt.
  - **The plan's sentence "never pushes a signed audience over the E9.2 cap by inclusion" was false for S-1.** The door measured 146 + 5 → 151, with the whole notice stranded at the claim. AU-2a is not built until F-7 is answered.
- It never trusts `event_staging` or `impact_deltas` as the authority for a decision. The guard and lock 3 read the folded `spine.events` row.
- It never refuses or strands a confession on the criteria, ceiling or decision checks.

## E-9 · §3 (amends PLAN.md:228-233)

- **The operator sees** F-9's words (corrected), including the consequence in people beside each button (DESIGN.md:370).
- **A declined margin member** is told nothing by that notice and has no record of it until F-11's legs are built. This is stated, not hidden.

## E-10 · §4, the paths (replaces PLAN.md:239-292; answers A4, A6, A7 and B5)

The unit list below adds, to the plan's own list, the incumbents each unit changes. They are assigned to that unit's **witness maker**, never its builder, and every changed assertion or fixture is a register entry (rulings 64 and 89).

**AU-2a:**
- `criteria/people.py`, `notify/draft.py`, `notify/compose.py`, `notify/living_candidate.py`, `console/notice_read.py` (`audience_basis`), `tests/test_who_else_is_told.py`, `ARCHITECTURE_MAP.md`.
- **Incumbent:** `test_full_loop_rehearsal.py:757`'s expected `"criteria/v1"` becomes `draft.CRITERIA_VERSION`, and from AU-2c `criteria_version_in_force` (the door measured 1 FAIL under the prototype).
- Under F-7(1)A the decision act's cap path joins here: E-5's route, words migration, `notify/margin.py` and census, with D = S.

**AU-2b:**
- `notify/dispatch.py` (LK-2 owns it; AU-2b follows), `notify/draft.py` (`refresh_stale_assessments`), `worker.py::_sweep` (one call), the E2 class.
- **Incumbent:** `test_notify_dispatch`'s fixtures at `:79`, `:266` and `:312` seal `criteria/v1`. They become the engine's version in force (the door measured 13 of 17 ERROR under its prototype).

**AU-2c:**
- The plan's list, plus `dispatch.py` and `notify/living_audience.py` (the version check) and `acquire_candidate`/`_thresholds`.
- **Incumbent:** `test_walking_skeleton`'s STEP-2 docstring gains a dated line (its cards carry no leaf, so `margin_expanded` stays false).
- The plan's anchors stand.

**AU-2d:**
- The migration (the two words: `event_literals` INSERTs only, so no table and no anchor move).
- `criteria/people.py` (the measure), `notify/draft.py`, `notify/margin.py` (new), `compose.py` (the guard), `dispatch.py` (lock 3), `api/console_api.py` (one route).
- `statespec/model.py` (the closed literal tuple + 2), `lexicon.ts` (two `null` cells), DESIGN.md §11's A35 register row (the list `test_console_lexicon` holds equal), and `ARCHITECTURE.md:994-995`'s cells (ruling 151).
- **Instruments:**
  - `store/fold.py::HUMAN_ACT_LITERALS` + both words;
  - `test_human_act_actor` (`_HUMAN_ACT_PAYLOADS` + two; `HUMAN_ACTOR_SITES` + `notify/margin.py`);
  - `test_console_text_boundary.SWEEP` + `MarginDecisionIn.reason`.
- **Incumbent:** `test_criteria_seal.py:230`'s docstring gains a dated line saying `_assess` now consumes the ceiling. Its assertion is unchanged, and `NO_DOUBT_EXPANSION_CEILING` stays.
- AU-2d owns all of these moves and one register entry, with an ordinary and a bypass door (A7).

**AU-2s:** unchanged.

**Across all units:** unchanged.

## E-11 · §5, the witnesses (replaces PLAN.md:296 and :302-326; answers A2, A3, A14, A17, B1, B2, B3 and B5)

**Partition (re-measured, `shards3.py`).**
- On r17 alone, `test_who_else_is_told` goes to shard 2 and moves 2 modules.
- With RA-1's `test_living_audience` landed first, it goes to shard 3 and moves 2 modules relative to RA-1's tree. RA-1's own module moves 79 relative to r17.

1. **E1 (AU-2a). Base: r17.**
   - **Campus:** the living campus's four residents; **dara, a new member** with one clean reason and one stale-departure reason; X (`as_of NOW−3d`, `valid_to NOW−2d`); controls fern (fresh, observed departure) and sage (stale, `valid_to ≤ as_of`).
   - **First red:** the console count reads **5 where 6** is expected. X is excluded by `people.py:395` against `draft.py:258` (door-measured: `[('draft', 5)]`, people `[dara, nadia, okafor, tam, wren]`).
   - **Then:** the stale-records count is 1 (dara is not flagged, by AND); fern and sage are absent; approve; beat; X has a delivery row; the export verifies.
   - **Under F-7(1)A:** a cap leg — 146 fresh + 5 like X → approve 409 (cap) → decline → approve → 146 sent.
   - **σ:** the WHERE limb.
2. **E2 (AU-2b). Base:** r17 + AU-2a + LK-1/LK-2 + IF-2 + RA-1. It does not discriminate at r17 (A14).
   - **Fixture:** a snapshot sealed through `_assess(criteria_version="criteria/v0-fixture")`, a version other than the one in force; then `compose_notice` and the console approve route. `mock.patch.object(dispatch, "DEAD_LETTER_MIN_AGE_SECONDS", 0)`, LK-2's E-L2 precedent.
   - **First red:** beat 1 mints delivery rows, because the base has no criteria check.
   - **Then:**
     - three beats refused and counted;
     - IF-2's ending (`dead_letter`, `pending_approval`, `notice.send_ended`, a `send_dead_letter` page);
     - the same beat's refresh seals a snapshot under the version in force with the same seeds;
     - the re-approve route returns 200;
     - the next beat sends.
   - **B1 leg:** a harm approved under the fixture version, a correction and a confession through `console_api.py:2559`/`:2666`, a beat, and the confession is sent.
   - **σ:** the check; the refresh call; the `NOT harm_correction` scope.
3. **E3 (AU-2c). Base: AU-2c's base, under his ratified row.**
   - **Campus:** 3F reported; `4F→3F`, `3F→2F` and `2F→1F` all `{below}`.
   - **First red:** 2F is absent, because doubt is off (`draft.py:230-232`).
   - **Then:**
     - 1F is absent (one hop), and 4F is absent (the floor above; A3's control);
     - the seal records the release, and `margin_expanded == sealed doubt`, true (A14);
     - a no-row control is disclosed;
     - **B5:** once active, one beat with RA-1's organ makes no organ seal for the notice.
4. **E4 (AU-2d). Base: AU-2c's tip.**
   - **First red:** approval of an exceeded margin (4 certain + 1 margin, N = 5) returns 200, because it has no guard.
   - **Legs:**
     - ratify → 409 while in staging → beat → 200 → sent;
     - decline → S2 → sent to C only, with `impact.margin_declined` human in the chain;
     - a within-ceiling control;
     - cap protection, 146 + 5;
     - **B1:** a confession of an exceeded, ratified harm is approved and sent;
     - **B5:** a declined notice, once active, makes no organ seal.
5. **Isolated witnesses** (no E2E reaches these):
   - the store's refusals: a FOUNDER_RATIFIED row with no cite; an UPDATE; a leaf outside the taxonomy (the composite FK); a ruling-shaped cite accepted;
   - a relation outside the ontology's set, which the reader discloses;
   - a ratification in staging, not folded, is refused at approval, driven through the product functions.

## E-12 · §6 (amends PLAN.md:333, :334 and :337)

- **D-3** adds: `newest_leaf` returns `None`, never raises.
- **D-4 is settled** as its second option (E-5).
- **D-7 is replaced:** AU-2d owns its census moves and register entry.
- **New D-11:** the refresh lives in `_sweep`, first choice, because it needs the beat's `now`. The second choice is a step in IF-2's `_recover_sends`, which has no `now`.

## E-13 · §7, the forks, in SR-13's shape (replaces PLAN.md:344-401)

Each fork lists every option; the first listed is the recommendation unless said otherwise; the ambitious road is named; each cost is in people.

- **F-1 — the rules for 36 classes (rulings 156, 166).**
  - D-058 ratified the founder-lane table as "the richer starting set" (MERGED_DRAFTS:211-214). It carried in a per-edge `stale_policy (include | park | stop)` (:208-209) and "sealed's worked traces A/B" as replay fixtures (:213-214). All three sit in lanes the hand may not open. The five F rows cannot be derived, so under ruling 156 they are his to supply.
  - **(1) He ratifies or corrects the hand's marked draft** (PLAN.md:353-366, the relations walked directionally per E-4), supplying the five F rows, the `stale_policy` values and traces A/B. Recommended. Cost: his time; the rules are fictional until the pilot.
  - **(2) The ambitious road:** he publishes the re-keyed founder-lane table whole, and the hand builds exactly that. Its seeds, stops and `stale_policy` need a further errata. Cost: his time, and a longer build.
  - **(3) Only the two canon rows now.** Cost: 34 classes' margins are not told in Phase 1, against ruling 166.
  - People added on the stored campus: 0 for every row (measured).
- **F-2 — the whole-route traversal.** Unchanged in content.
  - **(1) The ambitious road, recommended:** ratify the traversal. People who declared a route are told when any segment closes.
  - **(2) Defer.** Access margins are certain-edge only and disclosed; those people are not told.
- **F-3 — closed** by ruling 179 (design W).
- **F-4 — the denominator and the numerator (A12).**
  - **(1)** The mirror count and M. Recommended.
  - **(2) The ambitious road:** a declared per-tenant population (a Registry value, stable against a truncated feed). Cost: a new stored value and an activation step.
  - **(3)** Numerator C + M. Every large notice with any margin parks, so rushed approvers decline, and margin people are left untold more often.
- **F-5 — does the margin count as "beyond the reporter"?**
  - **(1) The ambitious road, recommended:** it does not. The reporter can still be asked.
  - **(2)** The letter. The default meanwhile: the reporter cannot be asked on cards that have a margin.
- **F-6 — high-need people inside a parked margin.**
  - **(1) The ambitious road, recommended:** never parked or declined, because they asked to be told.
  - **(2)** The letter, which is the default. A rushed decline can leave the most at-risk untold.
- **F-7 — the staleness axis (B3, A11).** There is no "reading R-2": the plan never defined it, and it is withdrawn.
  - **(1) The cap.** Measured by the door: 146 fresh + 5 S-1 → 151; every beat refused at the claim, never counted (PLAN-V5 §1.4) and never ended; 0 told. r17 sent 146 (292 rows).
    - **A — cap-protect S-1 through the decision act.** A1: the act's cap path lands with AU-2a. A2: AU-2a waits for AU-2d. Recommended, A1 first. Cost: the stale-record people over the cap are declined by a named human and not told by that notice; the 146 are told.
    - **B — the ambitious road:** build E9.2's distinct second approval first. Nobody is left out. Cost: S-1 waits for a new ceremony unit. Second recommendation.
    - **C — bound S-1's age.** It narrows the problem and does not remove the strand.
    - **D — accept the strand.** All 151 are told nothing, with no page. Not recommended.
    - **E — the machine drops over-cap inclusions itself.** Forbidden by ARCH:431-435; named only.
  - **(2) Do stale inclusions count toward the ceiling?**
    - **(i) The ambitious road, recommended:** outside. A dead feed's residents are told unless the cap intervenes.
    - **(ii) Inside.** Canon's "staleness is itself a doubt axis" (ARCH:421). A dead feed parks every such person at signing, and a rushed decline leaves them untold.
  - **(3) Scope.**
    - **(c)** Any unobserved departure does not narrow within a horizon of `FRESHNESS_THRESHOLD` after its date. This covers canon's day-old list and bounds the age, and the 48 h then decides inclusion as ruling 192's reading says. Recommended.
    - **(b) The ambitious road:** any unobserved departure, unbounded. People who left long ago are told.
    - **(a)** S-1 as planned. People on a list less than 48 h old whose departure did not happen are not told.
- **F-8 — closed** by ruling 192 (PS-7, amended by PS-15).
- **F-9 — words, all DRAFT and not seated.**
  - The basis line, as PLAN.md:391.
  - The kicker: "Waiting for your decision · {d} people at the margin ({pct}% of {population} is the ceiling)".
  - The buttons: "Include them — {d} more people will be told" and "Leave them out — {d} people will not be told by this notice (reason recorded)".
  - The cap line: "Including them would put this notice over the send cap of {cap}; a second approval is needed and is not built yet. Leave them out to send to {c} people now."
  - The event words `impact.margin_ratified` ("a named human includes the doubt margin beyond the ceiling") and `impact.margin_declined` ("a named human leaves the doubt margin out of this notice, with a reason").
  - The member's line: as PLAN.md:396.
  - **Told to him beside ruling 179's cost:** cap protection forces a decline until E9.2's second approval exists.
- **F-10 — canon texts, before → after (ruling 150's shape).**
  - **GROUNDWORK:212-213:** "criteria engine v1 (deterministic, synthetic memberships incl. declared dependencies)" → "criteria engine v2 (deterministic, synthetic memberships incl. declared dependencies; doubt-expansion rules for every issue class, the staleness axis and the ceiling — ruling 166; the fictional rules replaced at the pilot)".
  - **GROUNDWORK:371-372:** "criteria engine v2 (freshness stamps, ratified doubt-expansion rules)" → "criteria engine v2 on the pilot's real memberships (its roster feed's measured freshness; the pilot's ratified doubt-expansion rules replacing the fictional campus's — ruling 166)".
  - **ARCH:418-425:** after "include whole accessible route"" insert "(one doubt hop from the certain set; an adjacency row `A adjacent_to B {relation: R}` reads 'B is R of A', walked forward on R and backward on its ratified reverse)". After "triggers inclusion-bias" insert "(as built: [F-7(3)'s answer, drafted as (c): a departure the source had not observed does not narrow within the freshness threshold after its date])".
  - **ARCH:705-707:** after "before send" insert "— the expansion's resolved set is the people present only through a doubt-expansion rule, measured against the distinct people the tenant's own mirror and live declarations hold at the assessment, both sealed (rulings 166, [F-4]); the ratification is a named human's recorded act at signing, or a recorded decline that leaves them out of that notice (ruling 179)".
  - **ARCH:431-435 (behind B4):** after "(`impact.expanded{by, reason}`);" insert "a doubt margin the rules computed beyond the ceiling is ratified at signing as `impact.margin_ratified{by, reason}` or left out of that notice as `impact.margin_declined{by, reason}` (ruling 179);".
- **F-11 (new) — the decline is Judgment (A9).** `3_Engineering.md:2173`: "Excluding a person from receiving guidance | **Judgment** — Gates 1+3 (and floor 1 scrutiny)". Ruling 179's decline carries a named human and a reason. Notice, appeal and decay are unaddressed.
  - **(1) The ambitious road, recommended:** keep ruling 179's decline and add the missing legs — notice through the one-time-code door when it exists; AC-13's appeal covering declined people; decay (the decline binds one notice only). Cost: the notice leg waits on the member units.
  - **(2)** A §18 precedent row classing the at-signing decline as discernment within ruling 179's bounds (his keystrokes). Cost: declined people get no notice and no appeal.
  - **(3)** A second human co-signs every decline. Cost: slower; nobody else is told meanwhile.
  - Built meanwhile: the decline as ruled.

## E-14 · §8, the cut (replaces PLAN.md:405-431)

**Order.**
1. **AU-2b** first: after LK-1, LK-2, IF-2 and RA-1. It does not wait on him.
2. **AU-2a waits on his answer to F-7.** Under F-7(1)A1 it carries the act's cap path and the words migration.
3. **F-1, F-2 and F-4–F-11** go to him as Batch E.
4. **AU-2c**, after his F-1 word and after RA-1.
5. **AU-2d.**
6. **AU-2s.**
7. **RT-2.**

**File owners:**
- `dispatch.py`: LK-2, then AU-2b, then AU-2c, then AU-2d.
- `worker.py::_sweep`: RA-1, then AU-2b.
- `living_candidate.py` and `living_audience.py`: RA-1, then AU-2.

The plan's records, done-evidence and RT-2 properties stand.

## E-15 · §9 (amends PLAN.md:445-446; answers A20)

- **Item 3 is answered by A5:** staging is mutable; the decision is read from `spine.events`.
- **Item 4 is answered:** `test_capability_ledger` checks only that a route a row names exists (`:446`, `:522`). A new route needs no row.

---

## Disagreements with the door

1. **A20's reason.** `test_capability_ledger.py` does read the route census: it imports `_resolved` at `:199` and uses it at `:446`. It checks one direction only, row to route (`:522`). The door's conclusion holds; its stated reason does not.
2. **A5's cure leaves a lag.** `spine.events` is written by the chain organ, which runs after dispatch in the same beat (`worker.py:1778-1784`). Lock 3 reading it would refuse a same-window ratification once, and that refusal would be counted. I kept the orchestrator's decision and made the approval guard also require the folded event (E-5), at a cost of one beat.
   - My alternative: bind the decision into the approval's own row. `spine.approvals` is INSERT-only under ENABLE ALWAYS (`0006:189-192`), and the send re-hashes the artifact (`send.py:894`).
   - That would need a conditional key in `artifact_hash`. The orchestrator may choose it instead.
3. **B2's cure, as relayed, loops.** A re-approval binds the stale snapshot (`compose.py:739`), and no producer refreshes a pending notice (`reassess.py:265-269`; `worker.py:665`, `:1087`). E-3 adds the refresh, and with it a dependency on RA-1's `seeds`.
4. **B5's "the composite".** The observer compares the engine part only, with the rules release pinned (B-6, ARCH:491-498). The wire compares the whole composite. This is a clarification, not a dispute.
5. **A17's "79 move"** counts RA-1's own move. Relative to RA-1's tree, AU-2's module moves 2.

## Could not verify

- IF-2's names and counting at r17. IF-2 is unbuilt; I read them in PLAN-V5 only.
- RA-1's final `_sweep(now)` signature and `seeds` column; they are unbuilt.
- The incumbents the refresh, the one-hop rule and the directional walk affect beyond those named. I read them and ran none.
- Seconds per shard.
- The founder-lane table, its `stale_policy` and traces A/B (walled).
- Whether the 0127 staging guard's scope covers any AU-2 word. It is moot, because AU-2 reads `spine.events`.

## Closure

- My worktree is removed (`worktree list | grep -c /4764/` → 0).
- No container was started (`docker ps -a` → 0).
- I wrote only `<S>/4764/shards3.py`.
- Nothing tracked was edited, and I opened no walled path.
