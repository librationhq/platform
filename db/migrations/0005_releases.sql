-- 0005_releases.sql — the build-start contracts as RATIFIED VERSIONED DATA
-- (G-5 slice 5). Source of record: exchange/MERGED_DRAFTS_PROPOSAL.md,
-- RATIFIED BY THE FOUNDER 2026-07-28 (D-058) — issue-taxonomy/v0 (36 leaves
-- + unknown) · synthetic-campus-ontology/v0 (24 entities / 24 edges;
-- sealed-lane base enumeration + the merged name-reconciliations, founder-
-- lane names winning where equated) · verification-map/v0 (12/18/6 defaults,
-- completion floors, the 6 attestation reason codes, the 72h window).
--
-- THE TENANCY DECISION, recorded: v0 releases are PLATFORM VOCABULARY —
-- GLOBAL tables like event_literals (taxonomy law 7: tenant tags map to
-- base leaves and cannot fork semantics). Tenant-scoped RELEASE PINNING
-- (which release a tenant runs) lands with tenant activation; per-campus
-- ADDITIONS (AC-14's "activation adds lanes") land as new release versions,
-- never row edits. Changes are releases (law 8): new version + migration
-- map + coverage + eval cases — never repurposed strings.

BEGIN;

CREATE TABLE spine.releases (
    release_id  text PRIMARY KEY,
    kind        text NOT NULL CHECK (kind IN ('taxonomy','ontology','verification')),
    ratified_by text NOT NULL,
    ratified_at date NOT NULL,
    note        text
);

INSERT INTO spine.releases VALUES
  ('issue-taxonomy/v0','taxonomy','founder (D-058)','2026-07-28','the 36-leaf merged set'),
  ('synthetic-campus-ontology/v0','ontology','founder (D-058)','2026-07-28','24 entities / 24 attributed edges'),
  ('verification-map/v0','verification','founder (D-058)','2026-07-28','localized defaults + mandatory promotion');

CREATE TABLE spine.taxonomy_leaves (
    release_id text NOT NULL REFERENCES spine.releases (release_id),
    leaf       text NOT NULL,
    family     text NOT NULL CHECK (family IN ('access','utility','condition','service','unknown')),
    routing    boolean NOT NULL,
    PRIMARY KEY (release_id, leaf)
);

INSERT INTO spine.taxonomy_leaves (release_id, leaf, family, routing) VALUES
  ('issue-taxonomy/v0','access.vertical_transport','access',true),
  ('issue-taxonomy/v0','access.entrance','access',true),
  ('issue-taxonomy/v0','access.route','access',true),
  ('issue-taxonomy/v0','access.parking','access',true),
  ('issue-taxonomy/v0','access.transit_boarding','access',true),
  ('issue-taxonomy/v0','access.wayfinding','access',true),
  ('issue-taxonomy/v0','utility.electric_power','utility',true),
  ('issue-taxonomy/v0','utility.lighting','utility',true),
  ('issue-taxonomy/v0','utility.domestic_water','utility',true),
  ('issue-taxonomy/v0','utility.hot_water','utility',true),
  ('issue-taxonomy/v0','utility.sanitary','utility',true),
  ('issue-taxonomy/v0','utility.thermal','utility',true),
  ('issue-taxonomy/v0','utility.ventilation_air','utility',true),
  ('issue-taxonomy/v0','utility.fuel_gas','utility',true),
  ('issue-taxonomy/v0','utility.network_communications','utility',true),
  ('issue-taxonomy/v0','utility.building_controls','utility',true),
  ('issue-taxonomy/v0','utility.central_distribution','utility',true),
  ('issue-taxonomy/v0','condition.water_intrusion','condition',true),
  ('issue-taxonomy/v0','condition.structural_envelope','condition',true),
  ('issue-taxonomy/v0','condition.surface_obstruction','condition',true),
  ('issue-taxonomy/v0','condition.environmental','condition',true),
  ('issue-taxonomy/v0','condition.security_hardware','condition',true),
  ('issue-taxonomy/v0','condition.life_safety_system','condition',true),
  ('issue-taxonomy/v0','condition.information','condition',true),
  ('issue-taxonomy/v0','condition.pest','condition',true),
  ('issue-taxonomy/v0','condition.hazardous_material','condition',true),
  ('issue-taxonomy/v0','service.transit','service',true),
  ('issue-taxonomy/v0','service.parking','service',true),
  ('issue-taxonomy/v0','service.space_availability','service',true),
  ('issue-taxonomy/v0','service.residential','service',true),
  ('issue-taxonomy/v0','service.research_critical','service',true),
  ('issue-taxonomy/v0','service.event','service',true),
  ('issue-taxonomy/v0','service.custodial','service',true),
  ('issue-taxonomy/v0','service.waste','service',true),
  ('issue-taxonomy/v0','service.grounds','service',true),
  ('issue-taxonomy/v0','service.food_operations','service',true),
  ('issue-taxonomy/v0','unknown','unknown',false);

CREATE TABLE spine.taxonomy_vocab (
    release_id text NOT NULL REFERENCES spine.releases (release_id),
    kind       text NOT NULL CHECK (kind IN ('condition','facet','impact')),
    value      text NOT NULL,
    PRIMARY KEY (release_id, kind, value)
);

INSERT INTO spine.taxonomy_vocab (release_id, kind, value) VALUES
  ('issue-taxonomy/v0','condition','unavailable'),
  ('issue-taxonomy/v0','condition','degraded'),
  ('issue-taxonomy/v0','condition','intermittent'),
  ('issue-taxonomy/v0','condition','blocked'),
  ('issue-taxonomy/v0','condition','damaged'),
  ('issue-taxonomy/v0','condition','unsafe_suspected'),
  ('issue-taxonomy/v0','condition','contamination_suspected'),
  ('issue-taxonomy/v0','condition','information_incorrect'),
  ('issue-taxonomy/v0','condition','planned_change'),
  ('issue-taxonomy/v0','condition','restored_pending_verification'),
  ('issue-taxonomy/v0','condition','unknown'),
  ('issue-taxonomy/v0','facet','general_campus'),
  ('issue-taxonomy/v0','facet','residential'),
  ('issue-taxonomy/v0','facet','instructional'),
  ('issue-taxonomy/v0','facet','research'),
  ('issue-taxonomy/v0','facet','administrative'),
  ('issue-taxonomy/v0','facet','library'),
  ('issue-taxonomy/v0','facet','athletics'),
  ('issue-taxonomy/v0','facet','event'),
  ('issue-taxonomy/v0','facet','construction'),
  ('issue-taxonomy/v0','facet','transportation'),
  ('issue-taxonomy/v0','facet','parking'),
  ('issue-taxonomy/v0','facet','public_realm'),
  ('issue-taxonomy/v0','impact','step_free_mobility'),
  ('issue-taxonomy/v0','impact','basic_needs'),
  ('issue-taxonomy/v0','impact','residence_habitability'),
  ('issue-taxonomy/v0','impact','instruction'),
  ('issue-taxonomy/v0','impact','research_materials'),
  ('issue-taxonomy/v0','impact','research_operations'),
  ('issue-taxonomy/v0','impact','transportation'),
  ('issue-taxonomy/v0','impact','communications'),
  ('issue-taxonomy/v0','impact','scheduled_activity'),
  ('issue-taxonomy/v0','impact','safe_egress'),
  ('issue-taxonomy/v0','impact','hygiene'),
  ('issue-taxonomy/v0','impact','unknown');

CREATE TABLE spine.ontology_types (
    release_id text NOT NULL REFERENCES spine.releases (release_id),
    kind       text NOT NULL CHECK (kind IN ('entity','edge')),
    name       text NOT NULL,
    meta       jsonb NOT NULL DEFAULT '{}',
    PRIMARY KEY (release_id, kind, name)
);

-- entities: sealed 22 with the merged reconciliations (founder names win) +
-- scheduled_activity + source_system = 24
INSERT INTO spine.ontology_types (release_id, kind, name, meta) VALUES
  ('synthetic-campus-ontology/v0','entity','campus','{}'),
  ('synthetic-campus-ontology/v0','entity','site_zone','{}'),
  ('synthetic-campus-ontology/v0','entity','building','{}'),
  ('synthetic-campus-ontology/v0','entity','floor_zone','{}'),
  ('synthetic-campus-ontology/v0','entity','space','{}'),
  ('synthetic-campus-ontology/v0','entity','entrance','{}'),
  ('synthetic-campus-ontology/v0','entity','route','{}'),
  ('synthetic-campus-ontology/v0','entity','route_segment','{}'),
  ('synthetic-campus-ontology/v0','entity','outdoor_area','{}'),
  ('synthetic-campus-ontology/v0','entity','mobility_area','{}'),
  ('synthetic-campus-ontology/v0','entity','asset','{}'),
  ('synthetic-campus-ontology/v0','entity','asset_system','{}'),
  ('synthetic-campus-ontology/v0','entity','utility_segment','{}'),
  ('synthetic-campus-ontology/v0','entity','service','{}'),
  ('synthetic-campus-ontology/v0','entity','org_unit','{}'),
  ('synthetic-campus-ontology/v0','entity','response_team','{}'),
  ('synthetic-campus-ontology/v0','entity','external_maintainer','{}'),
  ('synthetic-campus-ontology/v0','entity','duty_seat','{}'),
  ('synthetic-campus-ontology/v0','entity','escalation_policy','{}'),
  ('synthetic-campus-ontology/v0','entity','calendar_window','{}'),
  ('synthetic-campus-ontology/v0','entity','recipient_group_rule','{}'),
  ('synthetic-campus-ontology/v0','entity','member_ref','{"lifecycle": "runtime_only", "opaque": true}'),
  ('synthetic-campus-ontology/v0','entity','scheduled_activity','{}'),
  ('synthetic-campus-ontology/v0','entity','source_system','{"provenance_node": true}');

-- edges: sealed 18 + founder 6 = 24; meta carries each edge's expansion law
-- (expands: fwd/rev/none · doubt_only · terminal member resolution ·
-- routing/policy never traversed for impact) per the merged core laws.
INSERT INTO spine.ontology_types (release_id, kind, name, meta) VALUES
  ('synthetic-campus-ontology/v0','edge','contains','{"expands": "fwd"}'),
  ('synthetic-campus-ontology/v0','edge','located_in','{"expands": "none"}'),
  ('synthetic-campus-ontology/v0','edge','adjacent_to','{"expands": "doubt_only", "relations": ["below","above","shares_wall","shares_chase","same_surface"]}'),
  ('synthetic-campus-ontology/v0','edge','part_of','{"expands": "none"}'),
  ('synthetic-campus-ontology/v0','edge','depends_on','{"expands": "rev"}'),
  ('synthetic-campus-ontology/v0','edge','segment_of_route','{"expands": "fwd"}'),
  ('synthetic-campus-ontology/v0','edge','connects_to','{"expands": "none"}'),
  ('synthetic-campus-ontology/v0','edge','alternate_for','{"expands": "none", "never_subtracts": true, "usability_proof_required": true}'),
  ('synthetic-campus-ontology/v0','edge','group_covers','{"expands": "rev"}'),
  ('synthetic-campus-ontology/v0','edge','route_to','{"expands": "routing_never"}'),
  ('synthetic-campus-ontology/v0','edge','backup_to','{"expands": "routing_never"}'),
  ('synthetic-campus-ontology/v0','edge','escalates_to','{"expands": "routing_never"}'),
  ('synthetic-campus-ontology/v0','edge','governed_by','{"expands": "routing_never"}'),
  ('synthetic-campus-ontology/v0','edge','member_of','{"expands": "terminal"}'),
  ('synthetic-campus-ontology/v0','edge','occupies','{"expands": "terminal", "source_kinds": ["residence","registration","schedule","role"]}'),
  ('synthetic-campus-ontology/v0','edge','uses_route','{"expands": "terminal"}'),
  ('synthetic-campus-ontology/v0','edge','uses_service','{"expands": "terminal"}'),
  ('synthetic-campus-ontology/v0','edge','declared_depends_on','{"expands": "terminal", "high_need_on_blocks": true, "member_visible_revocable": true}'),
  ('synthetic-campus-ontology/v0','edge','serves','{"expands": "fwd"}'),
  ('synthetic-campus-ontology/v0','edge','supplies','{"expands": "fwd"}'),
  ('synthetic-campus-ontology/v0','edge','backed_by','{"expands": "none", "backup_verification_required": true}'),
  ('synthetic-campus-ontology/v0','edge','scheduled_at','{"expands": "rev"}'),
  ('synthetic-campus-ontology/v0','edge','sourced_from','{"expands": "none", "provenance": true}'),
  ('synthetic-campus-ontology/v0','edge','maintained_by','{"expands": "none", "workorder_projection": true}');

-- Release-attribution note (slice-5 door F3): per-leaf verification rows
-- carry the TAXONOMY release id — forced by the composite FK, which is the
-- cross-artifact assertion's strongest encoding; the verification-map/v0
-- release row anchors the params (floors · window · reasons) alone.
CREATE TABLE spine.verification_map (
    release_id    text NOT NULL,
    leaf          text NOT NULL,
    default_class text NOT NULL CHECK (default_class IN
                  ('reporter_ride_back','affected_sample','operator_attestation')),
    PRIMARY KEY (release_id, leaf),
    FOREIGN KEY (release_id, leaf)
        REFERENCES spine.taxonomy_leaves (release_id, leaf)
);

INSERT INTO spine.verification_map (release_id, leaf, default_class) VALUES
  ('issue-taxonomy/v0','access.entrance','reporter_ride_back'),
  ('issue-taxonomy/v0','access.wayfinding','reporter_ride_back'),
  ('issue-taxonomy/v0','utility.lighting','reporter_ride_back'),
  ('issue-taxonomy/v0','utility.hot_water','reporter_ride_back'),
  ('issue-taxonomy/v0','condition.water_intrusion','reporter_ride_back'),
  ('issue-taxonomy/v0','condition.surface_obstruction','reporter_ride_back'),
  ('issue-taxonomy/v0','condition.environmental','reporter_ride_back'),
  ('issue-taxonomy/v0','condition.pest','reporter_ride_back'),
  ('issue-taxonomy/v0','service.custodial','reporter_ride_back'),
  ('issue-taxonomy/v0','service.waste','reporter_ride_back'),
  ('issue-taxonomy/v0','service.grounds','reporter_ride_back'),
  ('issue-taxonomy/v0','service.food_operations','reporter_ride_back'),
  ('issue-taxonomy/v0','access.vertical_transport','affected_sample'),
  ('issue-taxonomy/v0','access.route','affected_sample'),
  ('issue-taxonomy/v0','access.parking','affected_sample'),
  ('issue-taxonomy/v0','access.transit_boarding','affected_sample'),
  ('issue-taxonomy/v0','utility.electric_power','affected_sample'),
  ('issue-taxonomy/v0','utility.domestic_water','affected_sample'),
  ('issue-taxonomy/v0','utility.sanitary','affected_sample'),
  ('issue-taxonomy/v0','utility.thermal','affected_sample'),
  ('issue-taxonomy/v0','utility.ventilation_air','affected_sample'),
  ('issue-taxonomy/v0','utility.network_communications','affected_sample'),
  ('issue-taxonomy/v0','utility.central_distribution','affected_sample'),
  ('issue-taxonomy/v0','condition.information','affected_sample'),
  ('issue-taxonomy/v0','service.transit','affected_sample'),
  ('issue-taxonomy/v0','service.parking','affected_sample'),
  ('issue-taxonomy/v0','service.space_availability','affected_sample'),
  ('issue-taxonomy/v0','service.residential','affected_sample'),
  ('issue-taxonomy/v0','service.research_critical','affected_sample'),
  ('issue-taxonomy/v0','service.event','affected_sample'),
  ('issue-taxonomy/v0','condition.life_safety_system','operator_attestation'),
  ('issue-taxonomy/v0','condition.structural_envelope','operator_attestation'),
  ('issue-taxonomy/v0','condition.security_hardware','operator_attestation'),
  ('issue-taxonomy/v0','condition.hazardous_material','operator_attestation'),
  ('issue-taxonomy/v0','utility.fuel_gas','operator_attestation'),
  ('issue-taxonomy/v0','utility.building_controls','operator_attestation');

CREATE TABLE spine.verification_params (
    release_id text NOT NULL REFERENCES spine.releases (release_id),
    kind       text NOT NULL CHECK (kind IN ('floor','reason','window')),
    key        text NOT NULL,
    value      text NOT NULL,
    PRIMARY KEY (release_id, kind, key)
);

INSERT INTO spine.verification_params (release_id, kind, key, value) VALUES
  ('verification-map/v0','floor','n_lte_10','all_reachable'),
  ('verification-map/v0','floor','n_11_to_99','10'),
  ('verification-map/v0','floor','n_gte_100','30'),
  ('verification-map/v0','floor','stratum_rule','ge_1_per_nonempty_inclusion_reason_stratum_or_sealed_unreachable'),
  ('verification-map/v0','floor','negative_rule','zero_unresolved_negative_responses'),
  ('verification-map/v0','floor','high_need_rule','ge_1_completion_per_reachable_high_need_stratum_or_recorded_unreachable'),
  ('verification-map/v0','window','nonresponse_hours','72'),
  ('verification-map/v0','reason','no_affected_person_identified','attestation_lawful'),
  ('verification-map/v0','reason','affected_people_unreachable','attestation_lawful'),
  ('verification-map/v0','reason','contact_would_create_safety_or_privacy_risk','attestation_lawful'),
  ('verification-map/v0','reason','effect_requires_instrumented_or_regulated_test','attestation_lawful'),
  ('verification-map/v0','reason','pre_service_no_person_yet','attestation_lawful'),
  ('verification-map/v0','reason','reporter_declined_and_no_sample_population','attestation_lawful');

-- Law 8 ENFORCED, not declared (slice-5 door F4): ratified release rows are
-- immutable — changes are new releases, never row edits. The house pattern
-- from spine.events, applied to all six vocabulary tables, ENABLE ALWAYS.
CREATE FUNCTION spine.forbid_release_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'release tables are INSERT-only (changes are releases, never row edits — taxonomy law 8, D-058)';
END
$$;

CREATE TRIGGER releases_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.releases
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.releases ENABLE ALWAYS TRIGGER releases_insert_only;
CREATE TRIGGER taxonomy_leaves_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.taxonomy_leaves
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.taxonomy_leaves ENABLE ALWAYS TRIGGER taxonomy_leaves_insert_only;
CREATE TRIGGER taxonomy_vocab_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.taxonomy_vocab
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.taxonomy_vocab ENABLE ALWAYS TRIGGER taxonomy_vocab_insert_only;
CREATE TRIGGER ontology_types_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.ontology_types
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.ontology_types ENABLE ALWAYS TRIGGER ontology_types_insert_only;
CREATE TRIGGER verification_map_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.verification_map
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.verification_map ENABLE ALWAYS TRIGGER verification_map_insert_only;
CREATE TRIGGER verification_params_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.verification_params
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.verification_params ENABLE ALWAYS TRIGGER verification_params_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0005', '(computed by the apply harness at apply time)');

COMMIT;
