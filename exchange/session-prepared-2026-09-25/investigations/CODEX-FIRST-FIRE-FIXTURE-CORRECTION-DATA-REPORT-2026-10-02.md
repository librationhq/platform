# FIRST-FIRE FIXTURE CORRECTION DATA — 2026-10-02

## 1. Basis and result

This corrects the metadata and context cells in the preserved first-fire cost report. Its original bytes remain historical evidence.

- **Role:** author of corrected fixture data; independent acceptance belongs to another checker.
- **Scope:** T0, off cliff, report-only under founder219/220.
- **Requested execution:** GPT-6.1 Sol High. Served model and reasoning-effort telemetry were not exposed.
- **Read interval:** resumed at `2026-10-01 23:50:41 UTC`; completed at `2026-10-01 23:53:52 UTC`.
- **Verified main:** `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`.
- The complete correction brief and complete independent fixture adjudication were read and authenticated before the interrupted turn resumed.
- Parent reports founder229/230 answered Q31/Q32. Those answers grant no fixture execution or paid act here.

**Result:** the report words remain unchanged. Corrected metadata reproduces a **309-byte REPORT block**. The complete taxonomy input and complete twelve-node graph prompt projection are now bound to existing public source bytes. Actual database state, complete graph admission and a library-entrance resolution remain unproved.

## 2. Literal correction artifact

This is valid JSON. `null` identifies an unresolved or unallocated field; it never means a zero measurement. Source row definitions, prospective fixture choices and observed state have separate fields.

```json
{
  "artifact_type": "first-fire-fixture-correction-data",
  "product_ref": "origin/main",
  "product_commit": "f05c1bc6be77437b03643cf3e9b7aac83a8eb36b",
  "fixture": {
    "proposal_id": "FF-R143-ACCESS-01",
    "status": "CORRECTED_DATA_AWAITING_INDEPENDENT_ADMISSION",
    "purpose": "One natural fictional access-outage rehearsal",
    "report_text": "At example.edu, the accessible entrance to the main library is locked. I cannot enter. I am waiting beside that entrance and need someone to open it.\n",
    "encoding": "UTF-8",
    "report_text_bytes": 150,
    "report_text_sha256": "4b23918cfdb28f97462d655a65869479967a5474d9fc91b32add707ab174e177",
    "final_lf": true,
    "expected_report_count": 1,
    "observed_report_count": null,
    "tenant_binding": {
      "source_seed_tenant_id": "00000000-0000-4000-8000-000000000001",
      "source_seed_slug": "meridian-ridge",
      "source_seed_synthetic": true,
      "source": "db/migrations/0001_tenants_and_rls.sql:53-65",
      "observed_tenant_row": null
    },
    "card_binding": {
      "prospective_alias": "FF-R143-ACCESS-01/card",
      "allocated_card_id": null,
      "required_relation": "Exactly one card in the selected synthetic tenant"
    },
    "stored_report_row": {
      "report_id": null,
      "report_id_allocation": "Schema UUID default; the proposal ID is not a report UUID",
      "tenant_id": "00000000-0000-4000-8000-000000000001",
      "card_id": null,
      "source_channel": "member_web",
      "verification_tier": "authenticated_member",
      "received_at": "2026-10-01T00:00:00Z",
      "received_at_kind": "Explicit fictional fixture timestamp",
      "content_text_equals_report_text": true,
      "provenance": {},
      "intake_priority": "normal",
      "reporter_ref_default": null,
      "occurred_at_default": null,
      "shield_level_default": "default",
      "writer": "packages/spine/tests/corpus_harness.py::seat_the_case",
      "writer_lines": "2486-2522",
      "observed_insert": false
    },
    "rendered_report": {
      "renderer_source": "packages/spine/understand/prompts.py:559-583",
      "reader_source": "packages/spine/understand/prompts.py:716-760",
      "reader_select_lines": "754-759",
      "text": "REPORT\n  received: 2026-10-01T00:00:00Z\n  channel: member_web\n  reporter verification: authenticated_member\n  the report, in their own words:\n  \"\"\"\n  At example.edu, the accessible entrance to the main library is locked. I cannot enter. I am waiting beside that entrance and need someone to open it.\n  \n  \"\"\"\n",
      "utf8_bytes": 309,
      "sha256": "047cabadda7b3962e97958fe6b6f30d5846d2c090f16b6337467fe5f07eebfa2",
      "derivation": "Standard-library literal construction from the inspected renderer algorithm; no product import or execution",
      "full_prompt_or_token_measurement": false
    }
  },
  "taxonomy_context": {
    "selection_kind": "Prospective explicit caller selection of an existing release",
    "release_id": "issue-taxonomy/v0",
    "registry_kind": "taxonomy",
    "registry_ratified_by": "founder (D-058)",
    "registry_ratified_at": "2026-07-28",
    "registry_note": "the 36-leaf merged set",
    "authority": [
      "DECISIONS.md:3024-3032",
      "exchange/MERGED_DRAFTS_PROPOSAL.md:3-7",
      "exchange/MERGED_DRAFTS_PROPOSAL.md:96-120",
      "exchange/MERGED_DRAFTS_PROPOSAL.md:319-329"
    ],
    "seed_source": "db/migrations/0005_releases.sql:19-121",
    "load_validation_source": "packages/spine/understand/taxonomy.py:56-89",
    "load_validation": {
      "explicit_release_argument_required": true,
      "registry_row_must_exist": true,
      "registry_kind_must_equal_taxonomy": true,
      "matching_leaf_set_must_be_nonempty": true,
      "ratified_by_credential_verified_by_loader": false,
      "reply_leaf_must_belong_to_selected_release": true,
      "routing_is_read_from_release_boolean": true
    },
    "leaf_routing": {
      "access.entrance": true,
      "access.parking": true,
      "access.route": true,
      "access.transit_boarding": true,
      "access.vertical_transport": true,
      "access.wayfinding": true,
      "condition.environmental": true,
      "condition.hazardous_material": true,
      "condition.information": true,
      "condition.life_safety_system": true,
      "condition.pest": true,
      "condition.security_hardware": true,
      "condition.structural_envelope": true,
      "condition.surface_obstruction": true,
      "condition.water_intrusion": true,
      "service.custodial": true,
      "service.event": true,
      "service.food_operations": true,
      "service.grounds": true,
      "service.parking": true,
      "service.research_critical": true,
      "service.residential": true,
      "service.space_availability": true,
      "service.transit": true,
      "service.waste": true,
      "unknown": false,
      "utility.building_controls": true,
      "utility.central_distribution": true,
      "utility.domestic_water": true,
      "utility.electric_power": true,
      "utility.fuel_gas": true,
      "utility.hot_water": true,
      "utility.lighting": true,
      "utility.network_communications": true,
      "utility.sanitary": true,
      "utility.thermal": true,
      "utility.ventilation_air": true
    },
    "leaf_count": 37,
    "routing_leaf_count": 36,
    "nonrouting_leaf_count": 1,
    "additional_release_vocabulary": {
      "condition": [
        "unavailable",
        "degraded",
        "intermittent",
        "blocked",
        "damaged",
        "unsafe_suspected",
        "contamination_suspected",
        "information_incorrect",
        "planned_change",
        "restored_pending_verification",
        "unknown"
      ],
      "facet": [
        "general_campus",
        "residential",
        "instructional",
        "research",
        "administrative",
        "library",
        "athletics",
        "event",
        "construction",
        "transportation",
        "parking",
        "public_realm"
      ],
      "impact": [
        "step_free_mobility",
        "basic_needs",
        "residence_habitability",
        "instruction",
        "research_materials",
        "research_operations",
        "transportation",
        "communications",
        "scheduled_activity",
        "safe_egress",
        "hygiene",
        "unknown"
      ]
    },
    "rendered_taxonomy": "access\n  access.entrance\n  access.parking\n  access.route\n  access.transit_boarding\n  access.vertical_transport\n  access.wayfinding\n\ncondition\n  condition.environmental\n  condition.hazardous_material\n  condition.information\n  condition.life_safety_system\n  condition.pest\n  condition.security_hardware\n  condition.structural_envelope\n  condition.surface_obstruction\n  condition.water_intrusion\n\nservice\n  service.custodial\n  service.event\n  service.food_operations\n  service.grounds\n  service.parking\n  service.research_critical\n  service.residential\n  service.space_availability\n  service.transit\n  service.waste\n\nunknown\n  unknown\n\nutility\n  utility.building_controls\n  utility.central_distribution\n  utility.domestic_water\n  utility.electric_power\n  utility.fuel_gas\n  utility.hot_water\n  utility.lighting\n  utility.network_communications\n  utility.sanitary\n  utility.thermal\n  utility.ventilation_air",
    "rendered_utf8_bytes": 903,
    "rendered_sha256": "07e6928f15fd028ae52e6a53af6fcb008e7970d83b5c60cca2b7a7215ed060ce",
    "rendered_final_lf": false,
    "renderer_source": "packages/spine/understand/prompts.py:543-556",
    "observed_database_release": null,
    "fixture_expected_leaf": null
  },
  "graph_context": {
    "selection_kind": "Prospective source-bound fictional context candidate",
    "release_id": "meridian-ridge-graph/v0",
    "ontology_release": "synthetic-campus-ontology/v0",
    "seed_source": "db/migrations/0032_the_synthetic_campus_graph.sql",
    "registry_kind": "graph",
    "registry_ratified_by_attribution": "founder (G-16)",
    "registry_ratified_at": "2026-08-03",
    "registry_note": "the synthetic campus: 5 owned classes, 1 deliberately unowned",
    "compiled_from": {
      "source": "synthetic fixture (G-16 piece 2a)",
      "ingestion_run": "g16-seed-v0",
      "note": "no real campus data; fictional register only"
    },
    "node_and_edge_provenance": {
      "source_document": "meridian-ridge-facilities-plan-v0.pdf",
      "page": 1,
      "ingestion_run": "g16-seed-v0"
    },
    "provenance_kind": "Existing fictional seed attribution; the named document was not independently retrieved",
    "source_node_tuple_count": 22,
    "source_edge_tuple_count": 36,
    "nameable_projection_count": 12,
    "nameable_nodes": [
      ["asset-elev-aspen-3", "asset", "Aspen elevator 3"],
      ["asset-hvac-cedar", "asset", "Cedar air handling"],
      ["asset-lighting-quad", "asset", "Quad path lighting"],
      ["asset-opener-aspen-w", "asset", "Aspen west door opener"],
      ["bldg-aspen", "building", "Aspen Hall"],
      ["bldg-cedar", "building", "Cedar Library"],
      ["campus-meridian", "campus", "Meridian Ridge"],
      ["entr-aspen-west", "entrance", "Aspen west entrance"],
      ["floor-aspen-2", "floor_zone", "Aspen Hall, level 2"],
      ["route-quad-crossing", "route", "Quad crossing"],
      ["space-aspen-lobby", "space", "Aspen Hall lobby"],
      ["zone-north", "site_zone", "North Zone"]
    ],
    "rendered_campus_list": "meridian-ridge-graph/v0\n  asset-elev-aspen-3 · Aspen elevator 3\n  asset-hvac-cedar · Cedar air handling\n  asset-lighting-quad · Quad path lighting\n  asset-opener-aspen-w · Aspen west door opener\n  bldg-aspen · Aspen Hall\n  bldg-cedar · Cedar Library\n  campus-meridian · Meridian Ridge\n  entr-aspen-west · Aspen west entrance\n  floor-aspen-2 · Aspen Hall, level 2\n  route-quad-crossing · Quad crossing\n  space-aspen-lobby · Aspen Hall lobby\n  zone-north · North Zone",
    "rendered_utf8_bytes": 477,
    "rendered_sha256": "895167994c85e9742448858146be478b5871018b7319cfd60d8174a415cceeff",
    "rendered_final_lf": false,
    "projection_and_renderer_source": "packages/spine/understand/prompts.py:478-540",
    "snapshot_rule": "One tenant-scoped in-force release selected once and passed to both prompt construction and pipeline validation",
    "in_force_order": ["ratified_at DESC", "release_id DESC"],
    "observed_database_snapshot": null,
    "complete_release_admission": null,
    "independent_G16_ratification_evidence_beyond_seed_attribution": null,
    "library_entrance_node": null,
    "fixture_entity_resolution": null,
    "specific_limits": [
      "The source names Cedar Library but does not identify it as the report's main library.",
      "The only seeded entrance is Aspen west entrance; it must not be substituted for a library entrance.",
      "The source deliberately includes an escalation cycle and an unowned routing path.",
      "The complete prompt projection does not prove complete routing, recipient or release-validator conformance.",
      "Routing furniture and contact-bearing attributes are excluded from this prompt projection and are not reproduced here."
    ]
  },
  "execution_evidence": {
    "product_imports": 0,
    "product_runs": 0,
    "database_queries": 0,
    "provider_calls": 0,
    "paid_calls": 0,
    "source_or_product_edits": 0,
    "full_prompt_bytes": null,
    "tokens": null,
    "served_model": null,
    "measured_cost": null,
    "fire_authorization": false
  }
}
```

## 3. Exact corrections and source consequences

| Prior cell | Corrected value and consequence |
|---|---|
| `channel: web` | `member_web`; admitted by report schema and natural writer. |
| `verification: unverified` | `authenticated_member`; the existing writer fixes this literal. It changes the model’s stated reporter-verification context. This is a fictional authenticated-member fixture, not evidence that the reporter or incident was actually authenticated. |
| Rendered REPORT:292 bytes |309 bytes, SHA256 `047cab…eebfa2`; same fictional timestamp and unchanged150-byte words. |
| Reader locator | `prompts.py:716–760`, SELECT754–759; reads all reports on the declared tenant/card ordered by timestamp and report UUID. |
| Taxonomy bytes unknown | Existing `issue-taxonomy/v0`:37 exact leaves,36 routing/1 nonrouting;903-byte rendered slot. D-058 establishes the vocabulary authority. Actual DB loading remains unobserved. |
| Graph bytes unknown | Existing fictional graph’s complete twelve-name projection:477 bytes. Its full admission and the report’s entity match remain unresolved. |

The schema permits `unverified`; the correction does **not** falsely classify that old value as schema-invalid. It replaces it because `seat_the_case` writes `authenticated_member`.

`seat_the_case` supplies `{}` provenance and `normal` intake priority. Schema defaults supply report UUID and shield level. The final artifact does not invent generated report/card UUIDs.

The graph is more useful than an empty campus list, but its specific gaps matter: a model can see Cedar Library without being entitled to invent its entrance or resolve “main library” automatically. The cycle explicitly seeded at0032:155–161 also conflicts with the release-validator condition in `MERGED_DRAFTS_PROPOSAL.md:227`. Existing seed attribution alone does not settle that conformance issue.

## 4. Source manifest

All product entries below are **`origin/main:<path>` at the verified commit**, authenticated as whole blobs. Only necessary clauses were used. Current records were read directly.

| Source | Bytes | SHA256 |
|---|---:|---|
| Correction brief |4674|`227a5685b56ce4df0a9db9e58f9196c8696fe8f950efe7949fd5ffeb734a0d33`|
| Independent fixture adjudication |18332|`8553eb7a1eec368f1e424309ee88a1ef423a0847d0311374b3993109ee9d5ddd`|
| Prior cost preparation |42221|`4174443dfb735e7e276fcc26d3b13f21472230843eb4056446b03aa111902983`|
| `packages/spine/understand/prompts.py` |41007|`de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e`|
| `packages/spine/tests/corpus_harness.py` |161356|`36657fe8af7b67c40d4cd826a7a1792b48cadd0bfc4bae62d7a6c65bde3e8f67`|
| `packages/spine/understand/taxonomy.py` |5412|`6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2`|
| `packages/spine/understand/contracts.py` |21827|`679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839`|
| `db/apply_harness.py` |165603|`53676b2300bf59631a53fdad46ae31795af130eac90c8220524106df5ba907a2`|
| `db/migrations/0001_tenants_and_rls.sql` |3540|`f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df`|
| `db/migrations/0004_intake_and_cures.sql` |11447|`ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04`|
| `db/migrations/0005_releases.sql` |18024|`af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80`|
| `db/migrations/0008_intake_read_paths.sql` |5493|`e7ab9fc9f85551f4c9772e31b47c1dede8186f8ac48fda89b93100f9a8b77da0`|
| `db/migrations/0012_burst_deferral.sql` |3508|`93199a753bd759885803fddeca16f7407781f603b073855081a71a8d5dbb8c6e`|
| `db/migrations/0013_triage_floor.sql` |4070|`9f4c4cf97f954af41be201affd275a1be6a335e2c94b3881641677da3933c49f`|
| `db/migrations/0031_the_graph_release.sql` |11411|`3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732`|
| `db/migrations/0032_the_synthetic_campus_graph.sql` |10582|`ad67058ffdedc9c67c31db68bfabcb6970140676591952ee3c722f8e4952f41e`|
| `db/migrations/0039_in_force_means_most_recently_ratified.sql` |3201|`fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840`|
| `exchange/MERGED_DRAFTS_PROPOSAL.md` |21681|`2ff94bf2c3304c4dbcf6f3e8823696abde0fb4b3a21312ccbf6a0342cfa4d63e`|
| `DECISIONS.md` |295869|`c019219bf6b2ff93295db27222681da1a250f307137f3aea8e793705512be0ec`|

**Added-path purposes:**0001 supplies the existing synthetic tenant;0004 the typed report row;0005 taxonomy/ontology data;0013 the writer’s intake-priority column;0031 graph schema/class boundaries;0032 fictional instance data;0039 release ordering.0008/0012 were bounded candidate checks and supplied no new binding.

Mechanical extraction also found36 distinct verification-map leaf rows with12 reporter-ride-back,18 affected-sample and6 operator-attestation defaults. That count does not certify every cross-artifact routing/golden obligation.

## 5. Prerequisites, limits and closure

The different fixture checker must judge this corrected metadata and context, preserving the narrow semantic constraints already accepted: inability to enter, present waiting and a request for help; no invented diagnosis, culpable person, danger finding or graph identifier.

Finite unresolved facts and owners:

1. **Fixture checker:** independent admission of the corrected309-byte REPORT and selected context.
2. **Root/release custodian:** graph authority/conformance disposition for the existing cycle and incomplete routing coverage. No new graph release or ratification is asserted.
3. **Later authorized rehearsal custodian:** actual synthetic tenant, one allocated card, one inserted report and one consistent selected release snapshot; reconcile observed rendering with these bytes.
4. **Pipeline/operator:** entity ambiguity or no-match treatment. No library-entrance ID is supplied by this source.
5. **Cost/dispatch custodian:** complete current dispatch, prompt-policy compatibility, billing/counting and measured-cost evidence remain separate prerequisites. This artifact supplies none of those measurements.

**Read-scope deviation:** the first resumed command mistakenly displayed all of the permitted `db/apply_harness.py` rather than its migration-loading structure. It passed through whole-line redaction but was tool-truncated. I reported and stopped that broad read; unrelated content was not reread or used as fixture authority. No held source, source execution, database access or Docker retry occurred. Two later batched outputs were also truncated; consequential clauses and derived data were subsequently returned in bounded outputs.

No files were written and no fire was performed. **Stop for preservation and different-checker review.**