# MERGED DRAFTS — the two-basis ratification artifact for §7b item 20

**Status: RATIFIED BY THE FOUNDER 2026-07-28 (D-058) — the build-start
contracts of record (`issue-taxonomy/v0` = the 36-leaf merged set ·
`synthetic-campus-ontology/v0` = 24 entities / 24 attributed edges ·
`verification-map/v0` as merged). Both ★ ruled at first recommendation;
the four atomic seams ratified together.** · **Bases:**
`sealed-lane/DIRECTED_DRAFTS.md` (vault-free) + `founder-lane/DIRECTED_DRAFTS.md`
(maximal knowledge) — same foreign model family, opposite information sets ·
**Merger:** the accountable hand, per the founder's 2026-07-28 ruling 3 (D-056)
· **Date:** 2026-07-28

**The headline convergence.** Working blind to each other, both lanes
independently arrived at: a CLOSED versioned taxonomy with an honest
non-routing `unknown` · deterministic class-keyed routing with
most-specific-wins and no tie-breaks-by-luck · a release/runtime split with
opaque member refs and NO person-location surface · inclusion-biased bounded
expansion (depth 4, terminal member resolution non-recursive) where stale
data broadens or parks but never silently narrows · co-location never
implying dependency · alternates never subtracting audience · empty
referenced groups emitting `coverage_gap`, never zero · the exact three
verification classes with CMMS-closed-proves-nothing and
no-downgrade-on-nonresponse. That architecture is now two-lineage-proven;
what diverges is vocabulary and granularity, flagged **★** below with
recommendations.

---

## Part I — Issue taxonomy, merged (`issue-taxonomy/v0`)

### The schema: founder-lane shape (recommended)

The founder lane's deepest contribution: the demo's labels mixed four
dimensions (capability, setting, owner, severity), and the sealed lane's flat
enum, while operationally clean, still carries some of that mixture. The
merged schema separates them:

```text
IssueClassificationV0
  taxonomy_version
  primary_class                 exactly one leaf or unknown
  secondary_classes[]           zero to three; never route alone
  condition                     unavailable | degraded | intermittent |
                                blocked | damaged | unsafe_suspected |
                                contamination_suspected |
                                information_incorrect | planned_change |
                                restored_pending_verification | unknown
  context_facets[]              general_campus | residential | instructional |
                                research | administrative | library |
                                athletics | event | construction |
                                transportation | parking | public_realm
  continuity_impacts[]          step_free_mobility | basic_needs |
                                residence_habitability | instruction |
                                research_materials | research_operations |
                                transportation | communications |
                                scheduled_activity | safe_egress | hygiene |
                                unknown
  candidate_classes[] · rationale_refs[] · confidence · abstained
```

U1/U4's emergency, urgency, safety-adjacent, access-impact, and
person-implicating fields remain separate (both lanes; canon). Facets
describe why an issue may matter; **they never become recipient lists**
(founder-lane law, concurring with sealed's routing-capability separation).

### The merged leaf set ★

**★ Granularity is the one real taxonomy divergence:** sealed proposes 20
coarse trade-shaped leaves; the founder lane proposes 28 finer
capability-shaped leaves — but leaves genuine campus report classes
(custodial, waste, pest, food service, building controls, central plant,
grounds, hazmat) folded into broad buckets that CANNOT route to their real
shops under class-keyed routing (both lanes agree routing keys on class;
one `condition.environmental` covering custodial+waste+pest cannot land on
three different providers deterministically). **Recommendation: the founder
lane's 28 leaves + 8 gap-fills carried over from the sealed lane in the
founder lane's naming style = 36 known leaves + `unknown`.** Every sealed
boundary/precedence rule survives in the mapping.

| Family | Merged leaves (36 + unknown) | Provenance |
|---|---|---|
| Access (6) | `access.vertical_transport · access.entrance · access.route · access.parking · access.transit_boarding · access.wayfinding` | founder-lane (sealed's `elevator_lift` + `accessible_route_entry` split finer; sealed's precedence rules — "access function outranks generic hardware" — carry over verbatim) |
| Utility (11) | `utility.electric_power · utility.lighting · utility.domestic_water · utility.hot_water · utility.sanitary · utility.thermal · utility.ventilation_air · utility.fuel_gas · utility.network_communications` + **`utility.building_controls`** (BAS/OT seam — sealed gap-fill) + **`utility.central_distribution`** (campus plant/mains — sealed gap-fill; endpoint-vs-upstream rule from BOTH lanes: use the upstream class only when the upstream service is itself the reported failure) | founder-lane 9 + sealed 2 |
| Built condition (9) | `condition.water_intrusion · condition.structural_envelope · condition.surface_obstruction · condition.environmental · condition.security_hardware · condition.life_safety_system · condition.information` + **`condition.pest`** (sealed gap-fill) + **`condition.hazardous_material`** (suspected regulated/unknown hazmat — sealed gap-fill; EHS is a distinct routing capability AND a distinct verification class, which is why it cannot stay folded into a condition flag) | founder-lane 7 + sealed 2. `condition.information` is founder-lane-unique and load-bearing: wrong campus guidance is a first-class issue wired to the correction machinery — the sealed lane had no home for it |
| Service (10) | `service.transit · service.parking · service.space_availability · service.residential · service.research_critical · service.event` + **`service.custodial`** + **`service.waste`** + **`service.grounds`** (landscape/stormwater/snow-ice upkeep) + **`service.food_operations`** (all four sealed gap-fills) | founder-lane 6 + sealed 4 |
| Unknown (1) | `unknown` — routes to `triage_review`; never aliases to a broad bucket; no automatic route, no automatic verification class; its rate is observed as taxonomy evidence | both lanes, near-verbatim convergent |

**Folded, deliberately (recorded so the fold is a decision, not a loss):**
sealed's `door_window_hardware` → `condition.structural_envelope` (glazing/
enclosure) / `condition.security_hardware` (locks/latches) / `access.entrance`
(when the failed function is access — both lanes' precedence law);
`interior_space_furnishing` → `service.space_availability` +
`condition.environmental`; `roadway_parking_mobility` → the access/service
parking+transit leaves + `condition.surface_obstruction`.

### Taxonomy laws (union — the lanes concur on all eight)

1. Narrowest supported primary class; classify the failed campus function,
   never severity or owner (both).
2. Emergency is orthogonal and fires before U2 (both).
3. Owner is downstream — no team/vendor/contract name in the enum; the
   graph routes the class (both; the sealed "default routing capability"
   column becomes the graph's capability vocabulary).
4. Protected identity is absent from class selection; declared dependencies
   affect impact, never class (founder-lane, sealed concurs by omission).
5. Multi-cause explicit: one primary + ≤3 secondaries, no compound enums
   (founder-lane; sealed's rule 2 "suspected cause is not fact" carries).
6. Unknown is honest and mandatory (both, verbatim-convergent).
7. Tenant tags map to base leaves and cannot fork semantics (founder-lane;
   sealed's "campus synonyms map in, no private members" identical).
8. Changes are releases: new version, migration map, routing/verification
   coverage, permanent eval cases — never repurposed strings; historical
   cards keep their version; reclassification is a new sealed claim
   (both, near-verbatim).

Plus sealed's **cross-artifact schema assertion**, extended to the merged
set: `known(issue-taxonomy/v0) == keys(verification-map/v0) == leaves with a
campus-level fallback route_to == leaves with U2 golden coverage` — a
taxonomy member is not buildable until all four exist in one ratified
release (sealed §4.4; founder-lane release-validator concurs).

### Behavioral fixtures

The founder lane's 12 fixture rows + the sealed lane's 10 boundary-pair
rows carry over as the U2 golden set's mandatory semantic boundaries
(re-keyed to merged leaf names); the founder lane's demo-migration table
governs the demo-label mapping (both lanes independently ruled the demo's
labels are reference, never platform truth — DW-8/sealed §1.1).

---

## Part II — Campus ontology + expansion rules, merged (`synthetic-campus-ontology/v0`)

### The two-lifecycle contract (verbatim-convergent)

Release configuration (immutable, ratified, per-element provenance +
validity + ratifier) vs runtime membership (bitemporal, freshness-stamped,
opaque `member_ref`, snapshotted into `impact.assessed`). No
`unknown_entity_type` in a released graph; untyped elements fail release
validation. Both lanes, near-identical text — ratify as written.

### Entity types: union = 24

Sealed's 22 + two founder-lane-unique additions that are REAL coverage
gains: **`scheduled_activity`** (course section/event/shift — the impact
surface for "Lecture Hall 220 is closed and today's section needs a room";
the sealed lane had no activity representation at all) and
**`source_system`** (CMMS/SIS/directory as a first-class provenance node
with freshness policy — sealed carried source only as row metadata).
Name-reconciliation (one concept, one name): `level`=floor_zone ·
`zone`=site_zone · `duty_role`=duty_seat · `maintenance_provider`=
external_maintainer · `recipient_group`=recipient_group_rule ·
`calendar_policy`=calendar_window · `escalation_policy` stays (founder-lane
represents ladders as edges; the policy node carries the clocks — both
survive). Sealed's `asset_system`, `utility_segment`, `outdoor_area`,
`mobility_area` stay (founder's `service_zone`/`stop`/`parking_zone` map
onto `utility_segment`/`mobility_area` members).

**★ Rules-as-nodes:** the founder lane puts `routing_rule · impact_rule ·
verification_rule · notice_template` IN the graph as nodes; the sealed lane
keeps routing as attributed `route_to` edges and the maps as versioned
config artifacts referenced by the release. **Recommendation: sealed's
representation for v0** — the attributed edge keeps the "exactly one
deterministic winner per input cell" compiler proof simple, and both lanes
already agree the rules are versioned, released, and validator-guarded;
whether they render as nodes is representation, not law. Revisit only if
release tooling wants rule-diffing as graph-diffing.

### Edge types: union = 24, closed for v0

Sealed's 18 as the base algebra, plus six founder-lane edges that add real
semantics: **`serves` / `supplies`** (directional utility flow, cleaner
than overloading `depends_on` for provider→consumer traversal),
**`backed_by`** (never expands audience; creates a BACKUP-VERIFICATION
requirement — unknown backup status keeps dependents included, never
assumes failover), **`scheduled_at`** (space → in-window activities,
reverse), **`sourced_from`** (element → source_system provenance/freshness),
**`maintained_by`** (asset → maintainer for work-order projection +
verification prerequisites, distinct from routing). Founder's
`ABOVE`/`BELOW` fold into sealed's attributed
`adjacent_to{below·above·shares_wall·shares_chase·same_surface}`;
founder's `ACCESS_PATH_TO` folds into `depends_on` + the access-class doubt
rules (same computed behavior, one fewer primitive). Every edge keeps the
convergent core laws:

- `located_in`/co-location NEVER expands impact (both lanes, emphatic);
- `alternate_for` never subtracts and proves current usability before it
  becomes guidance (both);
- `group_covers` reverse, one structural hop, empty → `coverage_gap` (both);
- terminal member relations (`member_of · occupies · uses_route ·
  uses_service · declared_depends_on` + founder's `scheduled_at`-derived
  participation) are non-recursive and cannot bypass the structural bound
  (both);
- `declared_depends_on` unions in with `blocks_member` ⇒ `high_need`,
  stores no diagnosis, stays member-visible/revocable (both, verbatim);
- routing/policy edges are never traversed for impact (both).

### Routing + expansion algorithms (convergent; sealed's text governs)

Sealed's six-step deterministic router (candidate scopes → active
`route_to` matches → highest specificity → explicit priority → exactly one
winner or `routing_exception`; tie-break-by-row-order forbidden; sealed
edge path + release; reasoned human override) and sealed's nine-step
bounded BFS (depth-4 structural, shortest-path expansion, truncation
marker + clocked task, stale-includes/removals-freeze, no-silent-zero,
pinned-release with proposed-additions, no edge subtracts) are the merged
algorithms — the founder lane's versions are the same machine in different
prose. Two founder-lane sharpening carried in: the per-edge `stale_policy`
column (include | park | stop, explicit per edge) and the 10% tenant
population ceiling parking for human ratification (canon's Registry value,
now named in the algorithm). The founder lane's **issue-specific doubt
table** (per-leaf seeds, permitted traversals, inclusion bias, stops —
elevator/entrance/route/power/water/thermal/lighting/intrusion/
obstruction/security/life-safety/network/transit/space/residential/
research/event/information) is the richer starting set and carries over
re-keyed to the merged leaves, joined with sealed's worked traces A/B as
release-validation replay fixtures.

### Release validators (union of both lists)

Every element: endpoint-legal, tenant-single, provenance + validity +
ratifier · `contains` acyclic, no cross-tenant edge · no draft element or
embedded member_ref/roster/reach-handle in a release · every `route_to.
issue_types` ∈ merged taxonomy · every known leaf: exactly one campus
fallback, no tied winner in any cell, an owner path + backup/manual
terminal + verification rule · ladders terminate or expose a deliberate
manual terminal; escalation cycles release-invalid · every referenced
membership class has an adapter or explicit manual-list source, else
marked unpopulated so `coverage_gap` fires · every `alternate_for` states
its usability-verification method (founder) · every external-maintainer
asset has a projection rule + contractor-verification prerequisite
(founder) · no campus config can enable impact traversal on non-expanding
edges (sealed) · changed edges emit human-readable diffs + replay their
routing/recipient fixtures (founder) · synthetic coverage-gap, stale-source,
cycle, depth-truncation, and mid-incident-release cases must FAIL before a
release can ratify (founder) · full expansion replay at depths 0–6 proves
termination, the depth-4 marker, insertion-order invariance, tenant
isolation, inclusion traces (sealed).

---

## Part III — Verification-class map, merged (`verification-map/v0`)

### The enum (identical in both lanes — ratify as written)

`reporter_ride_back · affected_sample · operator_attestation`, with both
lanes' converged laws: CMMS `closed`/invoice/elapsed time move work only to
`work_done`, never satisfy a class · attestation is the FLOOR class, never
a convenience downgrade, and a card cannot wait out a person-facing window
and call silence an attestation · nonresponse inside the ratified **72h**
window ⇒ `closed_unverified`, never a weaker class · ride-back defaults
PROMOTE to affected_sample when the engine finds people beyond the
reporter; never auto-demote · a sample of one is lawful · zero eligible
people (recorded) permits attestation with the technical-evidence
requirement · a class override records old/new/actor/reason/evidence and a
WEAKENING takes floor-1 scrutiny · every verification send is a governed
send class under AC-2 with honest delivery ceilings · elevated cards run
verification through the shield officer + named backup; implicated-chain
roles see nothing · a later credible harm report reopens through
correction machinery — verification is evidence at a time, not immunity.

### Founder-lane quantitative additions (recommended — the sealed lane has
no numbers here)

Sample completion floors: **all reachable when N≤10 · 10 when 11≤N≤99 ·
30 when N≥100**, with ≥1 completed response from every nonempty
inclusion-reason stratum or a sealed unreachable-explanation; invites are
opaque; **zero unresolved negative responses** — one credible "not fixed
here" splits scope or reopens, never averages away; every reachable
`high_need` stratum gets ≥1 completion or a recorded unreachable.
Attestation reason codes (closed set of 6: no_affected_person_identified ·
affected_people_unreachable · contact_would_create_safety_or_privacy_risk ·
effect_requires_instrumented_or_regulated_test · pre_service_no_person_yet ·
reporter_declined_and_no_sample_population). Safety-adjacent or
contractor-maintained assets: **two evidence legs** (maintainer completion
record + institution-side witnessed functional check — paperwork alone
never verifies). The founder lane's `verification.*` event sub-namespace
(plan_selected · ride_back/sample approved/sent · response_received ·
negative_received · attestation_recorded · prerequisite_satisfied ·
confirmed · unobtainable) descends into §5.7's namespace at build, and its
anti-gaming fixture list (10 cases) joins the AC suites.

### The merged per-leaf map (36 leaves; defaults reconciled)

Where the lanes assigned the same concept differently (sealed
`plumbing`=ride_back vs founder `domestic_water`=affected_sample), the
difference was SCOPE ASSUMPTION, not law — both lanes' scope rules produce
the identical runtime behavior (single reachable reporter + localized ⇒
ride-back; multi-space/multi-person/shared-service ⇒ sample). The merged
default is the **localized default + mandatory promotion**, per leaf:

- **`reporter_ride_back` default (12):** access.entrance ·
  access.wayfinding · utility.lighting · condition.water_intrusion ·
  condition.surface_obstruction · condition.environmental ·
  condition.pest · service.custodial · service.waste · service.grounds ·
  service.food_operations · utility.hot_water — each with the founder
  lane's condition-specific success question and the promotion rule armed.
- **`affected_sample` default (18):** access.vertical_transport ·
  access.route · access.parking · access.transit_boarding ·
  utility.electric_power · utility.domestic_water · utility.sanitary ·
  utility.thermal · utility.ventilation_air · utility.network_communications ·
  utility.central_distribution · condition.information (the
  audience-of-record IS the frame; correction dispatched first) ·
  service.transit · service.parking · service.space_availability ·
  service.residential · service.research_critical · service.event —
  stratified per the completion floors. (12 + 18 + 6 = 36 ✓)
- **`operator_attestation` default (6):** condition.life_safety_system ·
  condition.structural_envelope · condition.security_hardware ·
  condition.hazardous_material · utility.fuel_gas ·
  utility.building_controls — the classes where asking a person to test
  is unsafe or technically non-probative; each carries the two-leg
  evidence rule where safety-adjacent, and both lanes' law that occupant
  feedback may supplement but never substitute.
- **`unknown`: none** — a named human selects a supported plan before
  verification can begin (both lanes, verbatim-convergent).

---

## The atomic seams (union — what must ratify together)

1. **Taxonomy:** the 36 strings + families, the narrowest-primary law,
   `unknown` non-routing, the facet layer as non-recipient metadata.
2. **Ontology:** the 24 entity types, 24 edge types, directionality +
   depth accounting, non-expanding edges never campus-enablable.
3. **Verification:** the total 36-leaf map, completion floors,
   no-downgrade-on-nonresponse, the two-leg safety rule.
4. **Cross-artifact invariant:** no leaf is buildable until its routing
   fallback, U2 golden coverage, and verification row exist in the same
   ratified release (the schema assertion).

## The ★ divergences for the founder's eye

1. **Leaf granularity: 36 (merged) vs 28 (founder-lane) vs 20 (sealed).**
   Recommend 36 — the founder lane's dimensional design with the sealed
   lane's routing-real coverage; class-keyed deterministic routing is the
   forcing argument.
2. **Rules-as-nodes vs attributed edges + config artifacts.** Recommend
   sealed's representation; law identical either way.
3. (Resolved without residue: ABOVE/BELOW vs attributed adjacency;
   ACCESS_PATH_TO vs depends_on+doubt — same machine, fewer primitives.)

**What ratification means (item 20):** ratifying adopts the merged v0
identifiers above as versioned spine contracts at build start — with the
★ resolutions as recommended or as you amend. Both lanes' staked verdicts
were BUILD FROM THESE after accountable-hand review; the founder lane's
stated dependency ("a precise taxonomy cannot save a card that may dispose
of its notice duty") is discharged by D-057's FX-1/FX-4 cures.
