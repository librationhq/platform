# DIRECTED — Build-Start Drafts v0

**Status.** Three proposals for accountable-hand ratification: issue taxonomy v0; campus ontology and per-edge expansion rules v0; verification-class map v0. They descend the committed mechanics without creating authority. Every rule below is versioned configuration, compiled into an immutable graph release, and tested before it can affect a person.

## Part I — Issue taxonomy v0

### 1. Design decision

The issue taxonomy must classify **what capability or condition failed**, not which office owns it or which campus setting contains it. The demo’s useful breadth labels—access, facilities, housing, research, parking, transportation, events, classroom, construction, safety-adjacent, other—mix four different dimensions. If copied into the spine, the same water outage becomes “housing” in a residence hall, “research” in a lab, and “facilities” elsewhere, even though the failed capability is domestic water in all three.

Taxonomy v0 separates:

- a fixed **primary issue class** used by U2 and routing;
- a **condition** describing how it failed;
- zero or more **context facets** describing the institutional setting;
- zero or more **continuity-impact facets** describing what may be interrupted;
- U1/U4’s existing emergency, urgency, safety-adjacent, access-impact, and person-implicating fields, which remain separate because they govern different protections.

### 2. Classification schema

```text
IssueClassificationV0
  taxonomy_version
  primary_class                 exactly one leaf or unknown
  secondary_classes[]           zero to three leaves; never route alone
  condition                     exactly one condition or unknown
  context_facets[]              zero or more
  continuity_impacts[]          zero or more
  candidate_classes[]           ranked alternatives with confidence
  rationale_refs[]              report spans and resolved entity refs
  confidence
  abstained
```

The separate U1/U4 record continues to carry:

```text
campus_relevant
emergency_like
safety_adjacent
urgency = low | medium | high | critical
person_implicating
access_impact = none_observed | possible | explicit
```

`access_impact` may rise from issue class, affected entity, declared dependency, or operator evidence. It never depends on a diagnosis or a named protected category.

### 3. Fixed leaf set

| Family | Leaf code | Meaning / inclusion | Exclusions |
|---|---|---|---|
| Access | `access.vertical_transport` | Elevator, platform lift, or other vertical step-free movement unavailable or degraded | Entrapment still fires the emergency overlay; it is not merely this class |
| Access | `access.entrance` | Automatic door, powered operator, accessible entrance, threshold, or entrance hardware | General lock/security behavior may also carry `condition.security_hardware` as secondary |
| Access | `access.route` | Step-free path, ramp, curb cut, sidewalk, interior accessible route, or required connection | A room being unavailable is `service.space_availability` |
| Access | `access.parking` | Accessible stall, aisle, garage access path, permit accommodation, or accessible drop-off | General garage closure without an access consequence is `service.parking` |
| Access | `access.transit_boarding` | Accessible stop, boarding pad, lift/ramp boarding, or paratransit continuity | Whole-route service is `service.transit` |
| Access | `access.wayfinding` | Accessibility-relevant signage, detour information, or navigational communication | General incorrect guidance uses `condition.information` |
| Utility | `utility.electric_power` | Loss or instability of supplied electrical power | A single failed luminaire is `utility.lighting` |
| Utility | `utility.lighting` | Interior/exterior lighting loss affecting use of a place or route | Sparking/exposed conductors carry safety flags and may redirect |
| Utility | `utility.domestic_water` | Potable/cold water service loss, pressure loss, or contamination concern | Active leakage is `condition.water_intrusion` primary or secondary |
| Utility | `utility.hot_water` | Hot-water service interruption | Space temperature is `utility.thermal` |
| Utility | `utility.sanitary` | Toilet, sewer, drainage, handwashing, or sanitary-service interruption | General cleanliness is `condition.environmental` |
| Utility | `utility.thermal` | Heating or cooling service outside usable bounds | Lab-specific ventilation remains `utility.ventilation_air` |
| Utility | `utility.ventilation_air` | Ventilation, exhaust, make-up air, fume-hood support, or indoor-air service | Active gas/smoke still invokes emergency handling |
| Utility | `utility.fuel_gas` | Non-emergency fuel-gas service interruption | Suspected leak is emergency-like and never waits on U2 |
| Utility | `utility.network_communications` | Network, telephony, alerting connectivity, or communications infrastructure | Content errors are `condition.information` |
| Built condition | `condition.water_intrusion` | Leak, flooding, seepage, or water where it should not be | A service outage without active water is a utility class |
| Built condition | `condition.structural_envelope` | Wall, ceiling, roof, window, structure, or enclosure defect | Immediate collapse indicators redirect as emergency-like |
| Built condition | `condition.surface_obstruction` | Ice, debris, broken surface, blocked path, trip/slip obstruction | Construction is a context/cause, not a primary issue class |
| Built condition | `condition.environmental` | Waste, sanitation, pest, odor, or non-emergency environmental condition | Hazardous atmosphere invokes the emergency path |
| Built condition | `condition.security_hardware` | Door latch, lock, gate, access-control hardware, or perimeter condition | It is a condition signal, never a judgment about a person |
| Built condition | `condition.life_safety_system` | Alarm, suppression, emergency lighting, call station, or similar system impaired but not presently alarming | An active fire or immediate threat redirects before classification |
| Built condition | `condition.information` | Campus guidance, signage, schedule, closure, or status information is missing, stale, or wrong | The correction machinery governs any harmful prior guidance |
| Service | `service.transit` | Shuttle, bus, route, stop, or paratransit service changed or unavailable | Accessible boarding consequences add the access leaf |
| Service | `service.parking` | Lot or garage service, entry, availability, or permit continuity | Accessible parking consequences add the access leaf |
| Service | `service.space_availability` | A room, classroom, office, venue, or common space cannot serve its scheduled use | The physical cause remains a secondary class when known |
| Service | `service.residential` | Residence operation or resident support service unavailable where no narrower utility class fits | Water, thermal, sanitary, or power remain their utility primary |
| Service | `service.research_critical` | Research-critical asset/service continuity such as cold storage or controlled environment | Does not encode the value of the research or name a person |
| Service | `service.event` | Event operation or venue-readiness continuity where no narrower class fits | Event is otherwise a context facet |
| Unknown | `unknown` | No leaf is supportable above the confidence gate | It routes to `triage_review`; never alias to “facilities” |

### 4. Condition and context facets

**Condition enum:**

```text
unavailable | degraded | intermittent | blocked | damaged |
unsafe_suspected | contamination_suspected | information_incorrect |
planned_change | restored_pending_verification | unknown
```

`unsafe_suspected` is a claim about a condition. It does not label a person, prove an emergency, or replace U1’s deterministic floor.

**Context facets:**

```text
general_campus | residential | instructional | research |
administrative | library | athletics | event | construction |
transportation | parking | public_realm
```

**Continuity-impact facets:**

```text
step_free_mobility | basic_needs | residence_habitability |
instruction | research_materials | research_operations |
transportation | communications | scheduled_activity |
safe_egress | hygiene | unknown
```

These sets describe why an issue may matter. They do not become recipient lists.

### 5. Taxonomy laws

1. **One physical/service truth.** Select the narrowest supported primary class. A residence-hall water outage is `utility.domestic_water + residential`, not “housing.”
2. **Emergency is orthogonal.** `emergency_like` can coexist with any class and fires before U2.
3. **Owner is downstream.** No team, department, vendor, or contract name appears in the issue enum. The graph routes the class.
4. **Protected identity is absent.** Class selection cannot read a disability roster, medical fact, or person identity. Declared dependencies affect impact, not issue class.
5. **Multi-cause is explicit.** One primary and up to three secondary classes preserve compound incidents without creating combinatorial enum values.
6. **Unknown is honest.** `unknown` is required; low confidence or conflict cannot be rounded to a broad operational bucket.
7. **Tenant tags do not fork meaning.** A campus may attach local labels and work codes, but each maps to one base leaf and cannot alter its semantics.
8. **Changes are releases.** Adding, splitting, merging, or deprecating a leaf requires a taxonomy release, migration map, routing/verification coverage, and permanent eval cases.

### 6. Behavioral fixtures

| Fictional report signal | Primary | Condition | Context / secondary |
|---|---|---|---|
| “Elevator 2 is out; the only step-free route to floor 4 is gone.” | `access.vertical_transport` | `unavailable` | `instructional`; `step_free_mobility` |
| “No water in rooms or bathrooms on residence floors 2–3.” | `utility.domestic_water` | `unavailable` | `residential`; `basic_needs` |
| “Water is running behind the wall below the riser.” | `condition.water_intrusion` | `degraded` | `residential`; secondary `utility.domestic_water` |
| “The east wing is above the usable temperature range.” | `utility.thermal` | `degraded` | `residential`; `residence_habitability` |
| “The lab exhaust serving the hood bank stopped.” | `utility.ventilation_air` | `unavailable` | `research`; safety flag evaluated separately |
| “Freezer 14 is warming and samples may be affected.” | `service.research_critical` | `degraded` | `research`; `research_materials` |
| “The accessible boarding pad at stop 14 is closed.” | `access.transit_boarding` | `blocked` | `transportation`; secondary `service.transit` |
| “The shuttle route is suspended but boarding areas are intact.” | `service.transit` | `unavailable` | `transportation` |
| “Lecture Hall 220 is closed and today’s section needs a room.” | `service.space_availability` | `unavailable` | `instructional`; `scheduled_activity` |
| “A barricade blocks the only ratified accessible path.” | `access.route` | `blocked` | `construction`; `step_free_mobility` |
| “A dark walkway and broken glass could hurt someone.” | `utility.lighting` | `unavailable` | secondary `condition.surface_obstruction`; safety-adjacent |
| “Something is wrong near the student center.” | `unknown` | `unknown` | `general_campus`; operator clarification |

### 7. Demo-to-v0 migration

| Demo label | v0 treatment |
|---|---|
| `access` | Split among the six `access.*` leaves |
| `facilities` | Resolve to the actual utility/built-condition leaf; otherwise `unknown` |
| `housing` | Usually `residential` context; `service.residential` only when no narrower class exists |
| `research` | Usually `research` context; `service.research_critical` for critical research continuity |
| `parking` | `service.parking` or `access.parking` |
| `transportation` | `service.transit` or `access.transit_boarding` |
| `events` | Usually `event` context; `service.event` only for event-operation continuity |
| `classroom` | `instructional` context plus `service.space_availability` or the physical cause |
| `construction` | Context/cause; classify the blocked route, unavailable space, hazard, or utility |
| `safety_adjacent` | Existing U4 flag; never the primary class |
| `other` | `unknown`, which forces review rather than pretending classification succeeded |

## Part II — Campus ontology and per-edge expansion rules v0

### 1. Ontology boundary

The decision graph is released institutional configuration, not a general knowledge graph. Its job is to answer three bounded questions:

1. Who owns this class/entity now?
2. Which entities may be affected through ratified dependencies?
3. Which current memberships or declared dependencies resolve those entities to people?

Individual memberships, schedules, and declared dependencies remain in restricted typed tables. A recipient-group node is a **query definition and provenance contract**, never a browsable roster. The graph release may reference a membership class; it does not embed its people.

### 2. Node types

| Kind | Purpose | Minimum fields beyond common provenance |
|---|---|---|
| `campus` | Tenant root | tenant key, local timezone |
| `site_zone` | Grounds, precinct, district, or outdoor zone | parent campus, geometry ref if used |
| `building` | Building or structure | site, institutional asset ID |
| `floor_zone` | Floor or named vertical zone | building, ordinal/name |
| `space` | Room, suite, corridor, exterior area | container, space use |
| `entrance` | Door/entry point treated as a route node | building/space, accessibility attributes |
| `route` | Named travel path or transit route | mode, accessible-route status |
| `route_segment` | Atomic traversable segment | endpoints, directionality |
| `stop` | Transit/paratransit stop | route refs, boarding attributes |
| `parking_zone` | Lot, garage, level, accessible-stall zone | site/building, access attributes |
| `asset` | Maintainable physical asset | asset class, location, source-system key |
| `service` | Supplied institutional capability | service class |
| `service_zone` | Bounded area/circuit served by a service or asset | service, source-system key |
| `scheduled_activity` | Course section, event, shift, or reservation relevant to impact | activity class, valid-time schedule |
| `organization_unit` | Team or office | institutional key |
| `duty_seat` | Named accountable role independent of current person | authority, schedule/on-call rule |
| `external_maintainer` | Contractor or outside service owner | contract/reference key, escalation contact class |
| `recipient_group_rule` | Definition for resolving a group from memberships | membership class, freshness SLA, purpose |
| `source_system` | CMMS, SIS, scheduling, directory, or maintained list | adapter class, freshness policy |
| `calendar_window` | Academic/event/churn window | start/end rule, purpose |
| `routing_rule` | Class/entity/calendar to owner path | issue classes, priority, owner/co-owner |
| `impact_rule` | Conditional expansion behavior | issue classes, edge types, limits |
| `verification_rule` | Issue/scope to verification plan | map version |
| `notice_template` | Ratified content structure | issue/impact applicability, languages |

Every released node and edge carries:

```text
tenant_id, stable_id, release_id, valid_from, valid_to,
recorded_at, source_ref, source_locator, ingestion_run_id,
ratified_by, schema_version
```

### 3. Restricted dynamic relations

These relations are bitemporal records outside the browsable configuration graph but are traversable only by the typed criteria engine:

```text
member RESIDES_IN space
member PARTICIPATES_IN scheduled_activity
member HOLDS_ROLE_IN organization_unit|space|activity
member DECLARES_DEPENDENCY_ON asset|route|space|service
member REACHABLE_AT reach_handle
```

The engine returns opaque member refs plus inclusion traces. It exposes no “where is this person?” query.

### 4. Expansion-rule schema

```text
ExpansionRuleV0
  rule_id, version
  edge_type
  allowed_from_kinds[], allowed_to_kinds[]
  traversal_direction
  applicable_issue_classes[]
  action = include_entity | mark_candidate | resolve_membership |
           guidance_only | routing_only | provenance_only | stop
  required_predicates[]
  stale_policy = include | park | stop
  hop_cost
  high_need_effect
  reason_template
```

An edge with no ratified expansion rule is non-expanding. Generic graph reachability is never allowed to decide who receives notice.

### 5. Per-edge expansion table

Directional convention: `A —EDGE→ B`.

| Edge | Allowed shape | Expansion when the incident seed is affected | Stale / doubt behavior |
|---|---|---|---|
| `LOCATED_IN` | asset/entrance/space → space/floor/building/site | **No default expansion.** Supplies localization and routing context only. An elevator’s location does not make the whole building affected. | Missing container parks graph validation; it never broadens silently |
| `SERVES` | asset/service/service_zone → space/route/asset | Traverse forward; include the served target when the provider is affected and the edge is valid in the impact window | Stale-but-not-superseded edge includes target and marks doubt |
| `SUPPLIES` | service/service_zone/circuit → asset/space/service | Traverse forward for the matching utility class | Unknown cutoff or source freshness includes rather than removes |
| `DEPENDS_ON` | asset/space/route/service/activity → asset/service/route | Traverse **reverse** from affected provider to dependent entity | Cycles stop with trace; depth-four truncation parks a clocked task |
| `BACKED_BY` | asset/service → asset/service | Does not expand audience. Creates a backup-verification requirement | If backup status is unknown, dependents remain included; never assume failover |
| `ALTERNATIVE_TO` | entrance/route/space/service → same kind | Guidance candidate only; never removes the affected original audience | Alternative must be ratified usable in-window or be described as unverified |
| `SEGMENT_OF` | route_segment → route | Affected segment marks route candidate; issue rule decides whole-route vs partial-route impact | Missing segment coverage parks route assessment |
| `CONNECTS_TO` | route/segment/entrance → building/space/stop | Does not include all occupants. Enables access-path and scheduled-activity rules | Unknown connection never proves an alternative exists |
| `ACCESS_PATH_TO` | route/entrance → building/space/activity | If the path is affected, include the destination’s route-dependent group and declared dependencies; do not include every destination occupant by default | If no verified alternate exists, doubt expands to all route-dependent members for that destination |
| `ABOVE` / `BELOW` | space/floor → space/floor | Only impact rules for water, smoke, drainage, or vertical service may traverse; direction is rule-specific | Missing adjacency produces a coverage-gap task for applicable issue classes |
| `ADJACENT_TO` | space/route_segment → same kind | No default expansion; one-hop traversal only when an issue-specific doubt rule names it | Never recursively flood-fill the campus |
| `SCHEDULED_AT` | scheduled_activity → space | Traverse reverse from affected space to in-window activities | Stale schedule includes the last valid activity set and marks freshness doubt |
| `PARTICIPATES_IN` | member → scheduled_activity | Resolve reverse only after an affected activity is ratified | Stale membership is inclusion-biased; removals freeze during degraded sync |
| `RESIDES_IN` | member → space | Resolve reverse for affected residential spaces and valid impact window | Stale membership includes; no ad-hoc location query is exposed |
| `HOLDS_ROLE_IN` | member → org/space/activity | Resolve only when the recipient-group rule explicitly names that role | Never infer role audience from a person attribute outside a released rule |
| `DECLARES_DEPENDENCY_ON` | member → asset/route/space/service | Always reverse-resolve when target is affected; mark `high_need` when declaration says continuity is blocking | Survives stale institutional membership until revoked/end-clock rule says otherwise |
| `GROUP_COVERS` | recipient_group_rule → entity/service/activity | Makes the group a candidate; the rule must then resolve current members from its named source | Empty mirror emits `coverage_gap`; it never means zero people |
| `OWNED_BY` | entity/service/rule → duty_seat/org_unit | Routing only; no impact expansion | Missing current occupant routes to backup/exception, never drops ownership |
| `CO_OWNED_BY` | routing_rule/entity → duty_seat/org_unit | Routing/approval only | Absence is visible in release validation |
| `BACKUP_FOR` | duty_seat/org_unit → duty_seat/org_unit | Assignment escalation only | A backup chain must terminate in a staffed or manual path |
| `ESCALATES_TO` | duty_seat/rule → duty_seat/org_unit | Waiting-task escalation only | Cycles are release-invalid |
| `MAINTAINED_BY` | asset → org_unit/external_maintainer | Work-order projection and verification prerequisites only | Contractor status never counts as person-served verification |
| `SOURCED_FROM` | node/edge/group rule → source_system | Provenance/freshness only | Missing source or clock is release-invalid |
| `GOVERNED_BY` | entity/group/routing rule → policy/rule/template | Activates the referenced versioned rule; no direct expansion | Missing or superseded policy blocks release |

### 6. Issue-specific doubt expansions

| Issue class | Seeds and permitted traversal | Required inclusion bias / stop |
|---|---|---|
| `access.vertical_transport` | Lift asset → `SERVES` floors/spaces → reverse `DEPENDS_ON` routes → declared dependencies | Include every declared dependent and route-dependent group. Do not include a whole building solely through `LOCATED_IN`. Unknown service map creates a coverage-gap task and operator expansion proposal |
| `access.entrance` | Entrance → `ACCESS_PATH_TO` destinations; check `ALTERNATIVE_TO` | Until an alternative is verified usable, include destination route-dependent members |
| `access.route` | Segment → `SEGMENT_OF` route → `ACCESS_PATH_TO` destinations → declared dependencies | A closure without precise segment bounds includes the whole named accessible route, not adjacent unrelated routes |
| `access.parking` / `access.transit_boarding` | Parking zone/stop → covered access groups and declared dependencies | Include the accessible-use group and relevant scheduled event window; never expose permit/paratransit rosters |
| `utility.electric_power` | Service zone/circuit → `SUPPLIES` spaces/assets → reverse `DEPENDS_ON` critical services | Unknown backup status cannot remove dependents; cap overflow parks for human expansion |
| `utility.domestic_water` / `utility.hot_water` / `utility.sanitary` | Service zone → supplied spaces; active leak also uses one `BELOW`/`ADJACENT_TO` hop | Outage does not automatically add the floor below; intrusion does. Unknown isolation boundary includes the next ratified service zone |
| `utility.thermal` / `utility.ventilation_air` | Asset/service zone → served spaces; declared dependencies | Include the whole served zone when sensor/source bounds conflict; do not infer medical vulnerability |
| `utility.lighting` | Asset/service zone → specific route/space | Exterior route with uncertain fixture coverage expands one connected route segment; never the whole site |
| `condition.water_intrusion` | Affected space → one floor/space below plus explicit adjacent shaft/mechanical relations | Further expansion requires operator ratification; every hop remains traceable |
| `condition.surface_obstruction` | Specific space/segment plus one applicable adjacent segment | Stop at the first verified clear boundary |
| `condition.security_hardware` | Door/gate → protected space and affected access route | Audience is for continuity guidance, never a suspicion list; active threat goes to emergency handling |
| `condition.life_safety_system` | Impaired system → ratified protected/service zone | Campus emergency policy controls reach; the criteria engine cannot invent an all-campus blast |
| `utility.network_communications` | Service zone → dependent alerting/telephony systems and scheduled activities | Unknown topology includes dependent service candidates and parks broad expansion |
| `service.transit` | Route/stop → opted-in route group, current scheduled users if a ratified source exists, declared dependencies | Paratransit/access impact is an added access class, not inferred identity |
| `service.space_availability` | Space → reverse `SCHEDULED_AT` activities → participants in impact window | Empty or stale schedule is a coverage gap, not proof nobody is affected |
| `service.residential` | Residence space/service → resident and on-duty-role group rules | Use only graph-scoped membership classes; broad building expansion requires a released rule |
| `service.research_critical` | Critical asset → reverse `DEPENDS_ON` research services/groups and declared dependencies | Prefer asset-specific group definitions; do not notify every researcher in a building |
| `service.event` | Event/activity → participants, on-duty roles, venue access dependencies | Event roster is valid only within its event window and named purpose |
| `condition.information` | The audience-of-record for the erroneous guidance | Correction reach follows actual prior dispatch plus ratified harmed-recipient expansion; it never recomputes history away |

### 7. Traversal algorithm

1. Start from operator-ratified affected entities and pin the graph release and impact window.
2. Select rules by issue class, condition, urgency, calendar, and edge type. No selected rule means no traversal.
3. Traverse entity edges only, accumulating hop cost, path, rule version, source, and doubt markers. A repeated node is recorded and not re-entered.
4. At depth four, stop, seal `truncated_at_depth`, and open the existing clocked operator task.
5. Apply issue-specific doubt expansions. If candidate coverage exceeds the ratified 10% tenant ceiling, park for human ratification rather than narrowing.
6. Resolve `GROUP_COVERS`, scheduled activity, membership, role, and declared-dependency relations through their purpose-bound typed joins.
7. Union and deduplicate opaque member refs. Preserve every independent inclusion reason.
8. Apply living-audience rules: additions within the envelope may apply; removals remain proposed and operator-ratified; stale sources freeze removals.
9. Seal the release, rules, membership-as-of times, edge paths, truncations, gaps, and final set in `impact.assessed`.

### 8. Release validator

A graph release is invalid unless it proves:

- every node/edge has one tenant, source, valid-time range, and provenance locator;
- every edge matches an allowed endpoint shape above;
- every routable issue leaf has an owner path, backup/manual exception path, and verification rule;
- every group rule names one purpose, one source class, and one freshness policy;
- no recipient-group node embeds member names, reach handles, or rosters;
- no dynamic person-membership edge is reachable through a general graph browser/API;
- ownership/escalation cycles are absent; dependency cycles are bounded and surfaced;
- every `ALTERNATIVE_TO` edge states how usability is verified;
- every external-maintainer asset has a projection rule and contractor verification prerequisite;
- every referenced membership class has an adapter or an explicit manual-list source;
- every changed edge emits a human-readable diff and replays its impacted routing/recipient fixtures;
- at least one synthetic “coverage gap,” stale-source, cycle, depth-truncation, and mid-incident release case fails before the release can ratify.

## Part III — Verification-class map v0

### 1. Verification plan

The canonical enum remains exactly the three classes already committed:

```text
reporter_ride_back | affected_sample | operator_attestation
```

Each issue leaf maps to a versioned `VerificationPlanV0`:

```text
issue_class
primary_class
scope_override_rules
prerequisite_evidence[]
question_template
sample_policy?
operator_reason_codes?
window = 72h
success_predicate
negative_response_action
no_response_action
```

CMMS `closed`, a contractor invoice, or an operator clicking “done” may satisfy prerequisite evidence. None alone means the condition holds for the person served.

### 2. Class semantics

#### `reporter_ride_back`

- Default for a localized condition reported by a reachable person.
- Ask on a governed, approved, reporter-only verification send.
- Success requires an affirmative response to the condition-specific question after the recorded repair.
- “No,” “partly,” “I cannot tell,” or a newly described barrier keeps/reopens work and creates a named follow-up.
- No response by the window may move to the plan’s affected-sample fallback if an affected audience exists; otherwise the honest terminal is `closed_unverified`.
- On an elevated card, the shield officer path and named backup own the send/response; implicated-chain roles cannot see reporter identity or content.

#### `affected_sample`

- Default for multi-person, multi-space, route, utility-zone, or scheduled-activity impact.
- Sampling is stratified by inclusion reason, affected zone, and high-need declaration without exposing identities to operators.
- Completed-response minimum: **all reachable recipients when `N≤10`; 10 when `11≤N≤99`; 30 when `N≥100`**, with at least one completed response from each nonempty inclusion-reason stratum or a sealed explanation that the stratum was unreachable.
- Invite enough opaque recipients to achieve the completion floor; do not publish who answered.
- Success requires the completion floor and **zero unresolved negative responses**. One credible “not fixed here” keeps/reopens the card for that scope; it is not averaged away.
- If the completion floor is not reached inside 72 hours, use an allowed operator-attestation fallback only with its reason/evidence requirements; otherwise `closed_unverified`.

#### `operator_attestation`

- The floor when the effect cannot safely or meaningfully be verified by a person, or no reachable affected person exists. It is never a convenience override for a slow ride-back.
- Allowed reason codes:

```text
no_affected_person_identified
affected_people_unreachable
person_contact_would_create_safety_or_privacy_risk
effect_requires_instrumented_or_regulated_test
pre_service_condition_no_person_yet_served
reporter_declined_and_no_sample_population
```

- Required evidence: named attestor and authority; entity/location; observed method; before/after result; observation time; artifact/measurement references; limitations; next-check time; and why a person class was unavailable.
- Safety-adjacent or contractor-maintained assets require two evidence legs: the responsible maintainer’s completion record and an institution-side witnessed functional check. Paperwork alone never verifies.
- If the check cannot be completed inside the 72-hour window, `closed_unverified`.

### 3. Issue-to-class map

| Issue leaf | Primary class | Scope override / prerequisites | Condition-specific success question or evidence |
|---|---|---|---|
| `access.vertical_transport` | `reporter_ride_back` | If impact spans multiple floors/groups, use `affected_sample`. Contractor completion + campus witnessed cycle test are prerequisites, not substitutes | “Can you now complete the step-free trip that was blocked?” |
| `access.entrance` | `reporter_ride_back` | Wide public entrance uses `affected_sample`; operator fallback requires repeated powered/manual operation and route check | “Can you enter and leave through the usable accessible entrance?” |
| `access.route` | `affected_sample` | Stratify by route-dependent reason and destination; verify any advertised detour before asking | “Can you complete the stated step-free route now?” |
| `access.parking` | `affected_sample` | Localized reporter-only stall/aisle issue may use ride-back | “Is the accessible parking and its access aisle/path usable as described?” |
| `access.transit_boarding` | `affected_sample` | Include the relevant access/dependency stratum; vehicle/stop functional check prerequisite | “Can you board and complete the affected trip using the stated arrangement?” |
| `access.wayfinding` | `affected_sample` | Localized correction reported by one person may ride back | “Does the current information lead you through a usable accessible route?” |
| `utility.electric_power` | `affected_sample` | Single device/space may ride back; restoration telemetry is prerequisite evidence | “Is power available and stable for the affected use?” |
| `utility.lighting` | `reporter_ride_back` | Route/zone outage uses affected sample; lux/functional observation may support fallback | “Is the affected place or route lit enough to use as stated?” |
| `utility.domestic_water` | `affected_sample` | Single fixture may ride back; pressure/quality check prerequisite where relevant | “Is usable water restored at your affected location?” |
| `utility.hot_water` | `affected_sample` | Single fixture/local report may ride back; temperature check prerequisite | “Is usable hot water restored at your affected location?” |
| `utility.sanitary` | `affected_sample` | Local fixture may ride back; operator fallback includes functional and hygiene check | “Can you use the stated restroom/handwashing arrangement now?” |
| `utility.thermal` | `affected_sample` | Observe through a defined dwell period after repair; stratify declared dependencies without disclosing them | “Is the affected space now usable at the stated temperature?” |
| `utility.ventilation_air` | `affected_sample` | Instrumented/regulated checks are prerequisites; person response does not certify air safety | “Is the space/service usable under the cleared operating condition?” |
| `utility.fuel_gas` | `operator_attestation` | Only after emergency/safety authority clears the condition; regulated test + institution confirmation required | Recorded clearance and restored-service functional result; no AI safety judgment |
| `utility.network_communications` | `affected_sample` | Synthetic monitoring prerequisite; stratify by dependent service | “Can you use the affected communications service for the stated task?” |
| `condition.water_intrusion` | `reporter_ride_back` | Multi-space impact uses affected sample; moisture/source-control evidence prerequisite | “Has active water stopped, and is the affected route/space usable as stated?” |
| `condition.structural_envelope` | `operator_attestation` | Qualified inspection required where safety-relevant; affected sample may verify service usability after clearance | Named qualified clearance, scope, limitations, and next inspection |
| `condition.surface_obstruction` | `reporter_ride_back` | Public route with many users uses affected sample; visual walkthrough prerequisite | “Is the obstruction gone and the route/space usable?” |
| `condition.environmental` | `reporter_ride_back` | Multi-space condition uses affected sample; instrumented checks where applicable | “Is the reported condition no longer present at the affected place?” |
| `condition.security_hardware` | `operator_attestation` | Functional security check required; affected people may verify continuity of entry but never adjudicate threat | Named latch/lock/access-control test with limitation and route result |
| `condition.life_safety_system` | `operator_attestation` | Qualified authority/maintainer test plus institution witness; active emergency handled outside this map | Recorded regulated functional test and restored monitoring state |
| `condition.information` | `affected_sample` | The audience-of-record is the sample frame; correction must be dispatched first | “Did the correction make the current condition and next action clear?” |
| `service.transit` | `affected_sample` | Stratify by route/stop/access dependency; operational service evidence prerequisite | “Can you complete the affected trip under the current service plan?” |
| `service.parking` | `affected_sample` | Permit/system evidence prerequisite; access consequences use access-specific question | “Can you use the parking arrangement described in the current guidance?” |
| `service.space_availability` | `affected_sample` | Sample scheduled activities/groups; room-readiness walkthrough prerequisite | “Can your scheduled activity use the stated space/alternative now?” |
| `service.residential` | `affected_sample` | Stratify resident and on-duty support groups; use narrower utility question where cause known | “Is the affected residential service usable under the current arrangement?” |
| `service.research_critical` | `affected_sample` | Asset telemetry and responsible-owner evidence prerequisite; sample only the asset-specific affected group | “Is the affected research service/material arrangement holding as stated?” |
| `service.event` | `affected_sample` | Sample affected attendee/staff/access strata inside event window | “Can you use the event arrangement described in the current guidance?” |
| `unknown` | none | Cannot pass `work_done → verified_resolved` until a named human selects a supported verification plan | No default attestation; unresolved classification stays reviewable |

### 4. Scope override rules

1. A single reachable reporter with localized impact starts as `reporter_ride_back`.
2. More than one affected space, more than ten affected people, or more than one independent inclusion-reason stratum selects `affected_sample` unless the leaf requires regulated operator evidence.
3. `operator_attestation` leaves may add an affected sample to test lived usability, but the sample cannot replace regulated clearance.
4. A reporter who is also inside a wide affected set is included in the sample unless contact would compromise the shield.
5. Every reachable `high_need` stratum must receive at least one sample completion or be recorded unreachable; the UI shows counts and reasons, not identities.
6. A negative response splits scope when evidence supports a local residual failure; it never gets averaged into a passing majority.
7. A later credible harm report after verification reopens through correction machinery. Verification is evidence at a time, not immunity from revision.

### 5. Verification events

The existing `verification.*` namespace should minimally materialize:

```text
verification.plan_selected
verification.ride_back_approved
verification.ride_back_sent
verification.sample_selected
verification.sample_approved
verification.sample_sent
verification.response_received
verification.negative_received
verification.attestation_recorded
verification.prerequisite_satisfied
verification.confirmed
verification.unobtainable
```

Each event carries the plan version, audience/sample commitment rather than an exposed roster, response class, evidence refs, actor, and time. The response text remains governed content and inherits shield level.

### 6. Verification anti-gaming tests

- CMMS `closed` with no ride-back/sample/attestation cannot become `verified_resolved`.
- A positive majority plus one unresolved negative response cannot become `verified_resolved`.
- Nonresponse cannot be coerced into satisfaction.
- An operator cannot choose attestation solely because the ride-back window is inconvenient.
- A contractor invoice cannot stand alone as elevator, life-safety, or security verification.
- The reporter’s response on an elevated card cannot become visible to the implicated chain.
- Sample selection cannot expose a recipient or declared-dependency roster.
- Changing issue class, affected scope, or graph release invalidates a stale verification plan.
- A correction after terminal state reopens rather than overwriting the original verification.
- `unknown` cannot inherit a generic verification class.

## WITHSTOOD

- **DW-1 — The fixed-taxonomy requirement survives.** A closed, versioned enum with `unknown` is necessary for evals and routing; the proposal makes its dimensions coherent.
- **DW-2 — The graph remains deterministic.** Models may propose entities and radius, but released rules and bitemporal facts compute ownership and people.
- **DW-3 — Declared dependencies remain first-class.** They correct institutional undercount without storing diagnoses or creating a person-location surface.
- **DW-4 — Four-hop bounded traversal survives.** The ontology makes every hop type explicit and preserves the existing truncation/task law.
- **DW-5 — Inclusion bias and removal restraint survive.** Stale inputs broaden or park; they do not silently remove people.
- **DW-6 — The three verification classes are sufficient for v0.** Better prerequisite evidence is needed, but a larger top-level enum is not.
- **DW-7 — Person-served verification remains the default.** CMMS and maintainer records support the question; they do not answer it on the person’s behalf.
- **DW-8 — The sister demo remains a behavioral reference.** Its scenarios map cleanly into the proposal, while its mixed labels are not promoted into platform truth.

## Staked verdict

I would build from these drafts after accountable-hand review. The issue taxonomy fixes the largest conceptual trap in the demo lineage by separating failed capability from setting and owner. The ontology makes every path from condition to audience an explicit, versioned rule instead of generic graph reachability. The verification map turns “handled is measured on the person served” into a concrete plan while preserving honest `closed_unverified`. My strongest caution is that the drafts depend on adjudicating EXAM1’s protect-completion and side-effect-fencing findings: a precise taxonomy cannot save a card that may dispose of its notice duty, and a perfect audience cannot make an unfenced send safe.
