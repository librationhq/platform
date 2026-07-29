# DIRECTED_DRAFTS — MANDATE 2(b) build-start proposals

**Status:** PROPOSED FOR FOUNDER RATIFICATION · **Authority:** none until
ratified · **Scope:** fixed issue taxonomy v0; synthetic-campus ontology and
criteria-expansion rules v0; verification-class map v0 · **Data:** fictional
only · **Date:** 2026-07-28

Nothing in this file is canon merely because it is specific. These are three
linked proposals intended to remove BP-9/TCR-4's Monday-morning invention gap.
If ratified, the enum strings and rule identifiers below become versioned spine
contracts; before ratification they are review material.

The proposals preserve the mechanics already settled in `ARCHITECTURE.md`:

- U1's emergency floor runs before and independently of U2. An issue type never
  suppresses the 911/campus-safety redirect.
- U2 produces one bounded issue type or `unknown`; low confidence and `unknown`
  go to `triage_review`.
- U3 resolves entities without guessing. Routing is deterministic from issue
  type, ratified entities, urgency, calendar, and the pinned graph release.
- U8 may hypothesize impact, but only the deterministic criteria engine resolves
  people.
- Criteria expansion is inclusion-biased, bounded, release-pinned, and
  explainable. A bound hit is a clocked warning, not silent exclusion.
- Verification is measured on the person served where that is meaningful and
  safe. CMMS status alone never produces `verified_resolved`.

## 1 · PROPOSED — fixed issue taxonomy v0

### 1.1 The enum

**Proposed identifier:** `issue-taxonomy/v0`

```text
plumbing_water_sewer
electrical_power_lighting
elevator_lift
accessible_route_entry
hvac_thermal_air_quality
life_safety_adjacent_system
structural_building_envelope
door_window_hardware
interior_space_furnishing
grounds_landscape_stormwater
roadway_parking_mobility
custodial_sanitation
waste_recycling
pest_vector
security_adjacent_access_control
building_automation_it_seam
central_utility_distribution
research_critical_environment_equipment
environmental_hazardous_material
food_service_kitchen_equipment
unknown
```

There are **20 known members plus `unknown`**. That is intentionally coarse
enough to remain stable across campuses and fine enough to distinguish
accountable routing, impact physics, and verification method. Campus-local shop
names and synonyms map into these types; tenants do not add private enum
members. The Phase-1 U2 floor in `DIRECTED_FLOORS.md` consequently gives each
known member two known-label cases before boundary, abstention, and `unknown`
cases are counted.

### 1.2 Member boundaries and default routing capability

The “default route” below is a capability, not a hard-coded department name.
The ratified campus graph maps that capability to one locally named
`response_team`, `duty_role`, or `maintenance_provider`. A campus may call its
plumbing shop “Zone Trades” or contract its elevators; the issue type does not
change.

| Issue type | Included boundary | Excluded boundary / precedence | Default routing capability |
|---|---|---|---|
| `plumbing_water_sewer` | Building domestic-water supply, plumbing fixtures, sanitary lines, drains, and localized pipe or fixture leaks | Exterior stormwater → `grounds_landscape_stormwater`; weather entry → `structural_building_envelope`; campus thermal/fuel mains → `central_utility_distribution` | plumbing |
| `electrical_power_lighting` | Building electrical distribution, panels, circuits, receptacles, normal lighting, local standby power, and UPS service | A protected fire/life-safety function takes `life_safety_adjacent_system`; an isolated lab endpoint takes `research_critical_environment_equipment`; a facilities-control network fault takes `building_automation_it_seam` | electrical |
| `elevator_lift` | Passenger, freight, service, wheelchair, and platform lifts; controls and machinery whose failed function is vertical transport | Loss of an accessible path without lift failure → `accessible_route_entry`; an entrapment still receives the U1 emergency overlay | vertical transport |
| `accessible_route_entry` | A failed accessible path or access feature: ramp, curb cut, accessible entrance, automatic door operator, required clear width, tactile/wayfinding feature, or accessible-route obstruction | Elevator mechanics → `elevator_lift`; ordinary door hardware that does not defeat access → `door_window_hardware`; this type takes precedence when the reported loss is accessibility itself | accessibility continuity |
| `hvac_thermal_air_quality` | Heating, cooling, ventilation, exhaust, pressure balance, ordinary odor, and non-regulated indoor-air or thermal-comfort conditions | Suspected regulated contamination → `environmental_hazardous_material`; fire smoke-control function → `life_safety_adjacent_system`; BAS/OT failure without a specific HVAC endpoint failure → `building_automation_it_seam` | HVAC |
| `life_safety_adjacent_system` | Impairment of fire alarm, detection, sprinkler, suppression, smoke control, emergency lighting, eyewash/shower, or other installed life-safety equipment | This is an equipment-condition class, not an “emergency” verdict; active fire, smoke, injury, or entrapment takes the U1 emergency path first | life-safety systems |
| `structural_building_envelope` | Roof, facade, foundation, load-bearing element, exterior glazing system, weather barrier, and weather-driven water entry | Local plumbing leak → `plumbing_water_sewer`; ordinary operable-window hardware → `door_window_hardware`; imminent collapse takes the U1 emergency path | structural/envelope |
| `door_window_hardware` | Mechanical door and window hardware, closer, hinge, latch, non-electronic lock, glazing, and operability | Failed accessible function → `accessible_route_entry`; electronic credential/access system → `security_adjacent_access_control`; envelope-wide leak → `structural_building_envelope` | architectural hardware |
| `interior_space_furnishing` | Interior walls, ceilings, flooring, fixed casework, furnishings, finishes, and ordinary room obstructions | Obstruction of an accessible route → `accessible_route_entry`; sanitation problem → `custodial_sanitation`; structural distress → `structural_building_envelope` | interiors/carpentry |
| `grounds_landscape_stormwater` | Trees, planting, irrigation, exterior drainage, stormwater inlets, surface flooding, snow/ice response, and ordinary open-space upkeep | Road or parking infrastructure → `roadway_parking_mobility`; loss of the only accessible path → `accessible_route_entry`; building water/sewer → `plumbing_water_sewer` | grounds/stormwater |
| `roadway_parking_mobility` | Campus roads, parking lots and structures, loading areas, transit stops, bike facilities, traffic-control hardware, and mobility surfaces | The accessible-route function takes `accessible_route_entry`; landscaping or storm drain upkeep takes `grounds_landscape_stormwater` | mobility infrastructure |
| `custodial_sanitation` | Cleaning, ordinary spills, restroom servicing, sanitation supplies, and condition cleanup within custodial competence | Regulated or unknown hazardous substance → `environmental_hazardous_material`; plumbing failure → `plumbing_water_sewer`; waste collection system → `waste_recycling` | custodial |
| `waste_recycling` | Trash, recycling, compost, collection points, compactors, dumpsters, and missed or overflowing material streams | Biohazardous/regulated material → `environmental_hazardous_material`; ordinary room cleaning → `custodial_sanitation` | waste/recycling |
| `pest_vector` | Insects, rodents, birds, and other pest/vector conditions requiring campus pest management | Suspected hazardous contamination or exposure → `environmental_hazardous_material`; landscape damage alone → `grounds_landscape_stormwater` | pest management |
| `security_adjacent_access_control` | Electronic locks, card readers, intrusion/panic alarms, cameras, emergency call stations, and physical-access control systems | Active threat or crime takes the U1 emergency/safety path; accessible automatic-door function → `accessible_route_entry`; purely mechanical hardware → `door_window_hardware` | physical security/access control |
| `building_automation_it_seam` | BAS and facilities-OT controllers, sensors, gateways, time sync, control networks, and an IT/facilities integration whose failed function is building control or visibility | General campus Wi-Fi, endpoint, application, or classroom-technology help is outside this facilities taxonomy; a clear physical endpoint failure is classified to that endpoint, such as `hvac_thermal_air_quality` | building controls / facilities IT |
| `central_utility_distribution` | Central plant and campus distribution of steam, chilled/hot water, natural gas, compressed air, and campus-scale utility mains | Isolated building plumbing/HVAC/electrical endpoint → its endpoint class; isolated research endpoint → `research_critical_environment_equipment` | central utilities |
| `research_critical_environment_equipment` | Research-continuity endpoints: ultra-low freezers, incubators, cold/environmental rooms, fume-hood service, lab gas/air/vacuum endpoints, and specialized research-support equipment | A broad upstream power or utility outage keeps the upstream type; an installed life-safety device keeps `life_safety_adjacent_system` | research continuity |
| `environmental_hazardous_material` | Suspected chemical, biological, radiological, asbestos, lead, mold, fuel, or other regulated/unknown hazardous material or contamination | Ordinary comfort/odor complaint → `hvac_thermal_air_quality`; ordinary spill within custodial competence → `custodial_sanitation`; active exposure still receives the U1 emergency overlay | environmental health and safety |
| `food_service_kitchen_equipment` | Commercial cooking, refrigeration, warewashing, serving, and dining-production equipment whose failed function is food service | Campus-wide upstream power, water, or utility failure keeps its upstream type; ordinary sanitation takes `custodial_sanitation` | dining/food-service equipment |
| `unknown` | Campus-relevant condition that is too ambiguous, genuinely novel, or has two co-primary functions with no supportable dominant type | Never means “not campus,” “low urgency,” or “other but close enough”; it cannot auto-route | none → `triage_review` |

### 1.3 U2 classification rules

1. **Classify the primary failed campus function, not severity.** Urgency and
   safety adjacency remain U4 fields; the U1 emergency overlay remains
   independent.
2. **Do not turn suspected cause into fact.** The report “the accessible lift
   is unavailable and water is in its machine room” is `elevator_lift` when
   the card's primary failed function is vertical transport. Water remains in
   the evidence and the resolved entities; it does not require an invented
   compound enum.
3. **Special-purpose function takes precedence over generic hardware.** A
   broken automatic operator on the only accessible entrance is
   `accessible_route_entry`, not `door_window_hardware`. A fire-alarm network
   impairment is `life_safety_adjacent_system`, not
   `building_automation_it_seam`.
4. **Use the upstream class only when the upstream service is itself the
   reported failure.** One failed ultra-low freezer is
   `research_critical_environment_equipment`; a building feeder outage that
   also stops that freezer is `electrical_power_lighting`.
5. **One card has one U2 key.** Downstream affected assets, routes, spaces,
   services, and people are carried by U3/U8 and the decision graph. If two
   independent functions are genuinely co-primary and no dominant function is
   supportable, output `unknown`; a named operator owns the classification.
6. **Uncertainty stays visible.** Low confidence, schema abstention, and
   `unknown` all route to `triage_review`. Neither a model nor a tenant synonym
   table may silently coerce `unknown` into the nearest known member.
7. **Human corrections are sealed.** An operator may ratify or change the U2
   type, with the old value, new value, actor, reason, taxonomy version, and
   consequent route/verification recomputation recorded.

### 1.4 Boundary cases the U2 golden set must carry

These are semantic boundaries, not paraphrase quotas:

| Boundary | Known side A | Known side B / safe route |
|---|---|---|
| Lift unavailable with water in machine room vs ordinary pipe leak | `elevator_lift` when vertical transport is the failed function | `plumbing_water_sewer` when the leak is the failed function and the lift is not affected |
| Mechanical door problem vs loss of accessible entry | `door_window_hardware` | `accessible_route_entry` |
| Electronic credential failure vs accessible door-operator failure | `security_adjacent_access_control` | `accessible_route_entry` |
| BAS gateway unavailable vs one thermal zone physically failed | `building_automation_it_seam` | `hvac_thermal_air_quality` |
| Ordinary air/odor complaint vs suspected regulated contaminant | `hvac_thermal_air_quality` | `environmental_hazardous_material` |
| General electrical circuit vs protected fire-alarm function | `electrical_power_lighting` | `life_safety_adjacent_system` |
| Local lab endpoint vs broad upstream service failure | `research_critical_environment_equipment` | electrical or central-utility member, as evidenced |
| Roof/weather entry vs pipe/drain vs exterior stormwater | `structural_building_envelope` | `plumbing_water_sewer` or `grounds_landscape_stormwater` |
| Active threat/fire/exposure vs equipment-condition label | any applicable U2 type may still be returned | U1 emergency redirect fires first and remains an overlay |
| Two independent co-primary failures with no supportable dominant function | no guessed known member | `unknown` → `triage_review` |

### 1.5 Versioning and closure

- Ratification freezes these strings as `issue-taxonomy/v0`. A later addition
  creates a new version; it never repurposes an old string.
- Historical cards retain the taxonomy version they used. Reclassification is a
  new recorded claim, never an in-place rewrite.
- Every known member must have: a campus-level fallback `route_to` edge, U2
  golden cases, and exactly one entry in the verification map below. A schema
  assertion compares those key sets.
- `unknown` has no automatic route and no automatic verification class. Its rate
  is observed as taxonomy evidence; it is not silently converted into an
  “other” bucket.

## 2 · PROPOSED — synthetic-campus ontology and expansion rules v0

### 2.1 Ontology contract

**Proposed identifier:** `synthetic-campus-ontology/v0`

The ontology has two lifecycles:

1. **Release configuration:** ratified, immutable graph nodes and edges used for
   routing and structural expansion.
2. **Runtime membership:** bitemporal, freshness-stamped relations from opaque
   `member_ref` values to released entities. Runtime membership is snapshotted
   into `impact.assessed`; it is not made immutable merely by being graph-shaped.

Every released node and edge carries:

```text
tenant_id
entity_or_edge_id
ontology_version
graph_release_id
valid_from
valid_to
provenance {source_document, page_or_locator, ingestion_run_id}
ratified_by
ratified_at
```

Every runtime membership edge additionally carries:

```text
source_system
recorded_at
as_of
freshness_state {fresh, stale, sync_degraded}
valid_from
valid_to
```

An extractor may hold an unresolved draft element, but no
`unknown_entity_type` is permitted in a released graph. Untyped or unratified
elements fail release validation rather than routing people from a guess.

### 2.2 Entity types

| Entity type | Lifecycle | Meaning and minimum constraint |
|---|---|---|
| `campus` | release | One tenant root; no real institution identity in the synthetic fixture |
| `zone` | release | Ratified geographic or operating scope used for ownership and policy |
| `building` | release | A named facility with a stable campus identifier |
| `level` | release | A floor/level within one building |
| `space` | release | Room, suite, lab, corridor, service room, or other addressable interior space |
| `entrance` | release | Building/site entry point, including accessibility attributes |
| `route` | release | Named traversable path or service route; may be accessible, egress, service, or mobility |
| `route_segment` | release | A bounded part of one or more routes: corridor, ramp, stair, bridge, walkway |
| `outdoor_area` | release | Quad, lawn, plaza, yard, or other non-road exterior area |
| `mobility_area` | release | Road, parking area/structure, loading area, transit stop, or bike facility |
| `asset` | release | Individually addressable maintainable object: lift, panel, pump, door operator, freezer |
| `asset_system` | release | Ratified system grouping whose behavior is not inferred from mere membership |
| `utility_segment` | release | Circuit, feeder, loop, main, riser, branch, or other distribution segment |
| `service` | release | Consumable campus capability such as normal power, chilled water, ventilation, networked BAS control, or dining production |
| `org_unit` | release | Accountable organizational unit; contains teams but is not itself a person |
| `response_team` | release | Internal operating team eligible to own a card |
| `maintenance_provider` | release | External contractor eligible to own or attest work under a ratified contract path |
| `duty_role` | release | On-call or accountable role resolved at runtime to a named human |
| `escalation_policy` | release | Ordered ladder and clock policy; it is configuration, not executable prose |
| `calendar_policy` | release | Business hours, quiet hours, academic churn windows, and exception dates |
| `recipient_group` | release | Ratified class definition, never an inline recipient list; membership resolves at impact time |
| `member_ref` | runtime only | Opaque subject reference. Names, diagnoses, and reach handles do not live in the graph node |

### 2.3 Edge-type enum

```text
contains
located_in
adjacent_to
part_of
depends_on
segment_of_route
connects_to
alternate_for
group_covers
route_to
backup_to
escalates_to
governed_by
member_of
occupies
uses_route
uses_service
declared_depends_on
```

The list is closed for v0. Endpoint constraints and expansion direction are
part of each edge type's meaning, not campus-tunable interpretation.

### 2.4 Per-edge-type routing and criteria-expansion rules

“Forward” means stored `source → target`. “Reverse” means the engine begins at
an affected target and finds sources that depend on it. **Structural depth**
counts only release-to-release impact expansion. Runtime member resolution is
terminal and non-recursive; its edge remains in the inclusion trace but does
not consume another structural hop.

| Edge type | Valid shape | Routing use | Criteria-engine rule |
|---|---|---|---|
| `contains` | physical parent → physical child | Reverse traversal may find progressively broader routing scopes | If the parent is affected, expand **forward** to children. Never expand child → parent for impact; a room problem does not imply the whole building. Counts one structural hop |
| `located_in` | asset/system/entrance/route segment → space/level/building/outdoor/mobility area | Supplies the entity-to-scope chain for routing specificity | **No automatic impact expansion.** Co-location alone is not dependency. People resolve through `occupies`; affected service areas require explicit `depends_on` or `group_covers` edges |
| `adjacent_to` | space/route segment/outdoor area ↔ same-class spatial entity, with relation `below`, `above`, `shares_wall`, `shares_chase`, or `same_surface` | Context only | Disabled by default. Traverse only when a versioned doubt rule whitelists the issue type and relation. v0 permits one hop across `below` or `shares_chase` for `plumbing_water_sewer` and `structural_building_envelope`; the inclusion trace is marked `doubt_expansion` |
| `part_of` | component/team → system/org unit | May locate the accountable organization after a route resolves | **No automatic impact expansion.** Membership in a system does not prove that one component failure disables the whole. Actual dependency must be represented by `depends_on` |
| `depends_on` | consumer entity → prerequisite asset/system/utility/service/route | May explain a cross-shop coordination path; never chooses the primary owner by itself | From an affected prerequisite, traverse **reverse** to every active consumer. `required` dependencies include; a conditionally active edge includes when true; unknown conditional state includes with a warning. Counts one structural hop |
| `segment_of_route` | route segment → route | Route context may change the responsible scope | From an affected segment, expand **forward** to the whole route. Never infer that every segment is physically failed; the route is affected because its continuity is broken. Counts one structural hop |
| `connects_to` | route/segment/entrance ↔ place or another segment | Used for guidance and cross-card route-coherence checks | **No automatic recipient expansion.** Connectivity does not prove dependence; `depends_on`, `uses_route`, or `group_covers` must say who relies on it |
| `alternate_for` | route/service/asset → same-capability route/service/asset | Surfaces a candidate alternate to the guidance composer/operator | Never subtracts recipients and never auto-expands. An alternate is guidance evidence only after its current availability is proven; its existence cannot silently narrow the affected set |
| `group_covers` | recipient group → route/space/building/service/asset/zone | None | From an affected target, traverse **reverse** to the group. Counts one structural hop. An empty or unpopulated referenced group emits `coverage_gap`, never zero affected people |
| `route_to` | routable scope → response team/duty role/maintenance provider; attributes include nonempty `issue_types`, calendar, urgency band, priority, and SLA | **Primary routing edge.** Most-specific matching scope wins; tie or absence becomes `routing_exception` | Never traversed for impact |
| `backup_to` | response team/duty role/provider → response team/duty role/provider | Resolves the backup owner and acknowledgment fallback | Never traversed for impact |
| `escalates_to` | response team/duty role/provider → duty role/team under an escalation policy | Resolves the stale/escalation ladder | Never traversed for impact |
| `governed_by` | scope/team/group → calendar policy or escalation policy | Applies the ratified calendar, clock, and ladder | Never traversed for impact |
| `member_of` | member ref → recipient group | None | Terminal reverse lookup from an affected group to members valid in the impact window. Stale data is included, not used to narrow; `sync_degraded` freezes removals |
| `occupies` | member ref → space/level/building, with source kind `residence`, `registration`, `schedule`, or `role` | None | Terminal reverse lookup from affected place to members valid in the impact window. Access is only through this typed criteria join; there is no person-location query surface |
| `uses_route` | member ref → route | None | Terminal reverse lookup from affected route to its users. A one-person result remains a lawful affected sample; no diagnosis is carried |
| `uses_service` | member ref → service | None | Terminal reverse lookup from affected service to its users, valid in the impact window |
| `declared_depends_on` | member ref → asset/route/space/service, with `relation`, `placed_at`, optional `revoked_at`, and `blocks_member` | None | Terminal reverse lookup unioned for every reached target. `blocks_member=true` marks the member `high_need`. The edge stores the dependency, never a diagnosis, and remains visible/revocable to the member |

### 2.5 Deterministic routing rule

For inputs `(issue_type, resolved_entities, urgency, calendar_time,
graph_release_id)`, the proposed v0 router:

1. Rejects `unknown` and low-confidence classification into `triage_review`;
   it does not run an approximate route.
2. Builds ordered candidate scopes from each resolved entity: the entity
   itself, its `located_in` scope, reverse `contains` ancestors, zone, and
   campus fallback.
3. Selects active `route_to` edges whose `issue_types`, urgency band, and
   `calendar_policy` match.
4. Chooses the highest-specificity edge, then its explicit integer priority.
   Exactly one top candidate must remain. No candidate or a tie produces
   `routing_exception`; a tie-break by row order is forbidden.
5. Resolves the target to a named human through `duty_role` and the named-human
   registry; records `backup_to`, `escalates_to`, the accepted SLA, and
   acknowledgment deadline.
6. Seals the complete edge path and release version. Human override is
   reasoned and sealed; it does not mutate the release.

Release validation requires exactly one campus-level fallback `route_to` edge
for every one of the 20 known issue types. More-specific edges may override it,
but the compiler must prove that every valid input cell has one deterministic
winner. `unknown` deliberately has no fallback.

### 2.6 Bounded-depth criteria algorithm

The proposed expansion algorithm is breadth-first and monotone:

1. Start from operator-ratified affected entities at structural depth 0, with
   the pinned graph release and impact window.
2. Traverse only the expansion-enabled directions in §2.4:
   `contains` forward, eligible `adjacent_to`, `depends_on` reverse,
   `segment_of_route` forward, and `group_covers` reverse.
3. The maximum structural depth is the already-ratified Registry value:
   **4 hops**. A path may not repeat an entity. An entity reached again may
   gain another reason trace, but only its shortest path is expanded.
4. At every reached entity/group, run the terminal relations `member_of`,
   `occupies`, `uses_route`, `uses_service`, and
   `declared_depends_on`. Terminal resolution does not recurse and therefore
   cannot bypass the structural bound.
5. If an eligible structural edge would reach a new entity past depth 4, seal
   `truncated_at_depth{entity, edge, path, rule_version}` and open the same
   clocked waiting task required by `ARCHITECTURE.md` §5.5.
6. Union and deduplicate members. Every member retains at least one inclusion
   trace containing seed, directed edge path, terminal membership/declaration,
   source/freshness, valid time, taxonomy version, ontology/rule version, and
   graph release.
7. Stale membership includes the last known row and freezes removals.
   Unpopulated referenced classes emit `coverage_gap`. Neither condition can
   compute as silent zero.
8. A newer graph release never silently replaces the pinned one. Relevant new
   coverage is a proposed addition with its own stale-escalation clock.
9. No edge rule subtracts. Any narrowing is a named operator act. Population
   ceiling, living-audience magnitude guard, approval envelope, and
   removal-ratification rules still apply after expansion.

This is the generalized form of the elevator class: **failed prerequisite →
dependent route/capability → covered group or runtime membership → person**.
The same algebra covers circuits, utility loops, accessible entrances,
research endpoints, and campus services without an issue-specific graph
walker.

### 2.7 Fictional worked traces

All identifiers below are synthetic. `member-0101` is an opaque fixture
reference, not a real person.

#### Trace A — elevator to route-dependent members

Released entities:

```text
asset:elevator-03
route:accessible-north
recipient_group:north-route-dependent
maintenance_provider:lift-provider-test
duty_role:access-continuity-on-call
```

Released/runtime edges:

```text
route:accessible-north
  depends_on -> asset:elevator-03

recipient_group:north-route-dependent
  group_covers -> route:accessible-north

member_ref:member-0101
  member_of -> recipient_group:north-route-dependent

member_ref:member-0102
  declared_depends_on -> asset:elevator-03
  {relation: "cover me when this lift is unavailable", blocks_member: true}

asset:elevator-03
  route_to -> maintenance_provider:lift-provider-test
  {issue_types: [elevator_lift], calendar: always, priority: 10}

maintenance_provider:lift-provider-test
  escalates_to -> duty_role:access-continuity-on-call
```

With `elevator-03` affected:

1. reverse `depends_on` reaches `accessible-north` at depth 1;
2. reverse `group_covers` reaches `north-route-dependent` at depth 2;
3. terminal reverse `member_of` includes `member-0101`;
4. terminal reverse `declared_depends_on` includes `member-0102` as
   `high_need`;
5. the verification map selects `affected_sample` for `elevator_lift`.

No model selects either member. Both inclusion paths are reproducible from the
pinned release and bitemporal runtime rows.

#### Trace B — electrical feeder to research dependencies

```text
service:lab-normal-power
  depends_on -> utility_segment:circuit-l2

space:lab-204
  depends_on -> service:lab-normal-power

asset:freezer-07
  depends_on -> service:lab-normal-power

member_ref:member-0103
  occupies -> space:lab-204

member_ref:member-0104
  declared_depends_on -> asset:freezer-07
  {relation: "this freezer holds my work", blocks_member: true}
```

An affected `circuit-l2` expands in reverse to `lab-normal-power` at depth 1,
then to `lab-204` and `freezer-07` at depth 2. Terminal resolution includes
`member-0103`; the declaration includes `member-0104` as `high_need`. A broad
feeder outage remains `electrical_power_lighting`; the freezer is an affected
asset, not a reason to relabel the upstream failure.

### 2.8 Release-blocking validators

A v0 graph release is invalid if any of these fail:

- every node/edge has allowed endpoint types, provenance, ratifier, tenant, and
  non-overlapping validity;
- `contains` is acyclic and has no cross-tenant edge;
- no unresolved draft element or `member_ref` is embedded in the immutable
  release;
- every `route_to.issue_types` value belongs to `issue-taxonomy/v0`;
- every known issue type has exactly one deterministic campus fallback and no
  scope/calendar cell has a tied winner;
- `backup_to` and `escalates_to` ladders terminate or expose a deliberate
  manual-path terminal;
- every `recipient_group` referenced by `group_covers` has a ratified membership
  source or is explicitly marked unpopulated so the engine emits
  `coverage_gap`;
- no campus configuration enables impact traversal through `located_in`,
  `part_of`, `connects_to`, `alternate_for`, or any routing/policy edge;
- a full expansion replay at depths 0 through 6 proves termination, the depth-4
  marker, insertion-order invariance, tenant isolation, and inclusion traces.

## 3 · PROPOSED — verification-class-per-issue-type map v0

### 3.1 The three classes

**Proposed identifier:** `verification-map/v0`

```text
reporter_ride_back
affected_sample
operator_attestation
```

| Class | Required proof for `work_done → verified_resolved` | What does not count |
|---|---|---|
| `reporter_ride_back` | A governed, approved verification ask to the reporter and an affirmative response that the observable condition/fix holds | CMMS closure, dispatch of the ask, silence, or operator opinion |
| `affected_sample` | A governed, approved ask to a deterministic, versioned sample of the affected set, stratified across affected entity/route and declared-dependency/high-need reasons where present; the sampled affirmative outcomes and selection trace are sealed | Choosing only easy recipients, counting gateway acceptance as confirmation, or replacing nonresponse with operator attestation |
| `operator_attestation` | A named operator or qualified maintainer records the test/inspection performed, result, evidence reference, and reason person-facing verification is unsafe or not meaningful for this issue class | Bare CMMS status, “looks fixed,” or the same unexamined paperwork that moved the work order to closed |

`operator_attestation` is the **floor class**, not a convenience downgrade. It
is the default only where asking a person to test the repair would be unsafe or
would not verify the technical function. A card cannot wait out a person-facing
class and then call the lack of response an operator attestation.

### 3.2 Total map

| Issue type | Proposed default verification class | Judgment |
|---|---|---|
| `plumbing_water_sewer` | `reporter_ride_back` | Local leaks, fixtures, and drains are directly observable by the person served; shared outages promote to affected sample |
| `electrical_power_lighting` | `affected_sample` | Restoration can be partial across circuits/areas; sample across resolved downstream entities rather than trusting one panel status |
| `elevator_lift` | `affected_sample` | One contractor closure or one car test does not prove the route works for the people who depend on it |
| `accessible_route_entry` | `affected_sample` | Usability must be measured across the route-dependent class, not merely by a maintainer without that access need |
| `hvac_thermal_air_quality` | `affected_sample` | Conditions vary across served zones and time; one thermostat or operator reading can hide an affected pocket |
| `life_safety_adjacent_system` | `operator_attestation` | A qualified functional inspection/test is required; occupants must not be asked to trigger or approach safety equipment to prove it |
| `structural_building_envelope` | `operator_attestation` | Structural/envelope sufficiency requires qualified inspection or instrumented evidence; reporter feedback may supplement but cannot establish it alone |
| `door_window_hardware` | `reporter_ride_back` | Ordinary operability is directly observable; if the failed function is accessibility, the card should have used `accessible_route_entry` |
| `interior_space_furnishing` | `reporter_ride_back` | The served person can confirm whether the obstruction, finish, or furnishing problem actually ceased |
| `grounds_landscape_stormwater` | `reporter_ride_back` | Local exterior conditions are observable; broad multi-route conditions promote to affected sample |
| `roadway_parking_mobility` | `affected_sample` | A route or mobility surface may work for one approach and fail for another; sample across affected approaches/classes |
| `custodial_sanitation` | `reporter_ride_back` | The condition is directly observable and the reporter can say whether service reached the real location |
| `waste_recycling` | `reporter_ride_back` | Collection/overflow resolution is directly observable; broad service interruption promotes to affected sample |
| `pest_vector` | `reporter_ride_back` | Recurrence at the reported place is person-observable; silence within the window remains unverified rather than becoming a paper closure |
| `security_adjacent_access_control` | `affected_sample` | Credential/access restoration must be tested across affected access classes without exposing or exporting the full access roster |
| `building_automation_it_seam` | `operator_attestation` | The failed function is facility control/visibility; telemetry and an end-to-end control test are more probative than occupant perception |
| `central_utility_distribution` | `affected_sample` | A plant or loop can report normal while downstream branches remain out; sample across served entities and declared dependents |
| `research_critical_environment_equipment` | `affected_sample` | The affected lab owners/declared dependents can verify the research-continuity endpoint; maintainer status alone cannot prove the work was preserved |
| `environmental_hazardous_material` | `operator_attestation` | Qualified EHS clearance is required; no person should be asked to re-enter, smell, touch, or otherwise test a suspected hazard |
| `food_service_kitchen_equipment` | `reporter_ride_back` | The reporting dining operator can test the endpoint in ordinary operation; dining-wide disruption promotes to affected sample |
| `unknown` | **none** | U2/human triage must ratify a known issue type or explicitly select a verification class with a recorded reason before verification can begin |

The proposed distribution is **8 reporter ride-back, 8 affected-sample, 4
operator-attestation, plus `unknown` with no default**. The balance is not a
quota; it follows observability and risk. The four operator defaults are the
classes in which a person-facing test is unsafe or technically incapable of
proving the repaired function.

### 3.3 Class-selection and fallback rules

1. The system records
   `verification.class_selected{taxonomy_version, issue_type,
   verification_map_version, class, reason, actor}` when the resolve track
   opens.
2. A `reporter_ride_back` default **promotes to `affected_sample`** when the
   criteria engine identifies affected people beyond the reporter or a shared
   service/route. It never demotes automatically.
3. If the report has no eligible reporter at class-selection time:
   - use `affected_sample` when the criteria engine resolves any affected
     person;
   - use `operator_attestation` only when no eligible person exists, with that
     fact and the technical evidence requirement recorded.
4. An `affected_sample` with exactly one eligible affected person remains a
   sample of one. With zero eligible people at class-selection time it may use
   `operator_attestation` with a recorded no-eligible-person reason.
5. Nonresponse is not “no eligible person.” Once a reporter/sample ask is
   issued, failure to obtain the required response within the ratified
   **72-hour** window produces `closed_unverified`; it cannot trigger a weaker
   class.
6. `operator_attestation` cards may also collect reporter/member feedback, but
   that feedback does not replace the qualified test named in the map.
7. A human override to a different class records the old/new class, actor,
   reason, evidence shown, and whether the change weakens person-facing
   verification. A weakening requires the same floor-1 scrutiny as any other
   narrowing.
8. CMMS `closed`, contractor invoice, or elapsed time can move only to
   `work_done`. None can satisfy any of the three verification classes by
   itself.
9. Ride-back and sample messages remain governed send classes under AC-2; all
   delivery states retain their honest channel ceilings.
10. A schema assertion requires:

```text
known(issue-taxonomy/v0)
  == keys(verification-map/v0) excluding unknown
```

Any future taxonomy version therefore fails red until routing coverage, golden
cases, and verification mapping change in the same ratified release.

## 4 · Ratification questions

The founder can ratify the proposals independently, but the following seams
must remain atomic:

1. **Taxonomy:** ratify the 20 strings, the “primary failed function” rule, and
   `unknown` as a non-routing member.
2. **Ontology:** ratify the 22 entity types, 18 edge types, directionality,
   depth accounting, and the rule that non-expanding edges cannot be
   campus-enabled for impact.
3. **Verification:** ratify the total map and the no-downgrade-on-nonresponse
   rule.
4. **Cross-artifact invariant:** no taxonomy member is buildable until its
   routing fallback, U2 golden coverage, and verification-map row all exist
   under the same versioned release.

My recommendation is to ratify all three as v0. The taxonomy is deliberately
operational rather than encyclopedic; the ontology makes dependency explicit
instead of inferring it from co-location; and the verification map keeps the
strongest available evidence centered on the person without asking people to
test conditions that require a qualified professional.
