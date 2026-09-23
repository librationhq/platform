-- 0032_the_synthetic_campus_graph.sql — G-16 piece 2a: MERIDIAN RIDGE as
-- a ratified graph release. Every person, building, seat and number here
-- is fictional; the register is `@example.edu` / `555-01xx` and nothing
-- else.
--
-- **THE ONTOLOGY ALREADY DESIGNED THIS AND I ONLY HAD TO READ IT.** The
-- ratified entity types include `duty_seat`, `escalation_policy` and
-- `calendar_window` — the exact vocabulary §5.2's routing needs — and the
-- edge types include the four the ontology marks `expands:
-- routing_never`: `route_to`, `backup_to`, `escalates_to`, `governed_by`.
-- The migration comment in 0005 explains why they carry that mark:
-- "routing/policy never traversed for impact". The same field partitions
-- both traversals, so routing takes exactly the four impact must never
-- walk. **Nothing here enumerates those four names**; the resolver
-- derives them, and `test_graph_release.py` pins the partition.
--
-- **SEATS, NOT PEOPLE.** Ownership resolves to a `duty_seat` — a role
-- with a rota — never to a named individual. That is §10's minimization
-- doing real work rather than being cited: routing needs to know which
-- desk answers at 2 a.m., and it does not need to know who is sitting at
-- it. When a card is later assigned, the seat resolves to a person; the
-- GRAPH holds the seat.
--
-- **ONE CLASS DELIBERATELY HAS NO OWNER.** `condition.pest` routes
-- nowhere in this release. That is not an oversight to be tidied later —
-- §5.2 requires `routing_exception` to be a real, reachable, tested path
-- with the PARTIAL PATH shown to an operator, and a fixture in which
-- everything resolves cannot exercise it. A graph that always succeeds
-- would make the exception branch untestable, which is how a branch
-- becomes decorative.

BEGIN;

INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note)
VALUES ('meridian-ridge-graph/v0', 'graph', 'founder (G-16)', '2026-08-03',
        'the synthetic campus: 5 owned classes, 1 deliberately unowned');

INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release,
                                  compiled_from)
SELECT t.tenant_id, 'meridian-ridge-graph/v0', 'synthetic-campus-ontology/v0',
       '{"source": "synthetic fixture (G-16 piece 2a)",
         "ingestion_run": "g16-seed-v0",
         "note": "no real campus data; fictional register only"}'::jsonb
FROM spine.tenants t WHERE t.slug = 'meridian-ridge';

-- Provenance is NOT NULL on every node and edge (§6.1), so the seed
-- carries a real one rather than `{}`: a fixture that skips provenance
-- teaches the next writer that provenance is optional.
--
-- It was a `CREATE TEMP TABLE … AS SELECT` until F-3's counting tripwire
-- refused it: a CTAS is a table-creating shape the migration lint's
-- strict parser cannot classify, so it cannot tell whether the RLS and
-- tenancy laws apply to it. The lint was right — a shape no law can see
-- is exactly what those laws exist to prevent — and the literal below is
-- both simpler and visible.

INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release,
                               node_id, node_type, label, epistemic_class,
                               provenance, attrs)
SELECT t.tenant_id, 'meridian-ridge-graph/v0',
       'synthetic-campus-ontology/v0', n.node_id, n.node_type, n.label,
       n.klass, '{"source_document": "meridian-ridge-facilities-plan-v0.pdf", "page": 1, "ingestion_run": "g16-seed-v0"}'::jsonb, n.attrs::jsonb
FROM spine.tenants t
CROSS JOIN (VALUES
  -- places
  ('campus-meridian','campus','Meridian Ridge','asserted_fact','{}'),
  ('zone-north','site_zone','North Zone','asserted_fact','{}'),
  ('bldg-aspen','building','Aspen Hall','asserted_fact','{}'),
  ('bldg-cedar','building','Cedar Library','asserted_fact','{}'),
  ('floor-aspen-2','floor_zone','Aspen Hall, level 2','asserted_fact','{}'),
  ('space-aspen-lobby','space','Aspen Hall lobby','asserted_fact','{}'),
  ('entr-aspen-west','entrance','Aspen west entrance','asserted_fact','{}'),
  ('route-quad-crossing','route','Quad crossing','asserted_fact','{}'),
  -- things that break
  ('asset-elev-aspen-3','asset','Aspen elevator 3','asserted_fact','{}'),
  ('asset-opener-aspen-w','asset','Aspen west door opener','asserted_fact','{}'),
  ('asset-lighting-quad','asset','Quad path lighting','asserted_fact','{}'),
  ('asset-hvac-cedar','asset','Cedar air handling','asserted_fact','{}'),
  -- **SEATS, NOT PEOPLE** — a rota, never a named individual.
  ('seat-vertical-transport','duty_seat','Vertical transport duty desk',
   'asserted_fact','{"contact": "vt-desk@example.edu", "phone": "555-0141"}'),
  ('seat-doors-access','duty_seat','Doors and access duty desk',
   'asserted_fact','{"contact": "doors-desk@example.edu", "phone": "555-0142"}'),
  ('seat-grounds-lighting','duty_seat','Grounds and lighting duty desk',
   'asserted_fact','{"contact": "grounds-desk@example.edu", "phone": "555-0143"}'),
  ('seat-mech-utilities','duty_seat','Mechanical utilities duty desk',
   'asserted_fact','{"contact": "mech-desk@example.edu", "phone": "555-0144"}'),
  ('seat-facilities-oncall','duty_seat','Facilities on-call (after hours)',
   'asserted_fact','{"contact": "oncall@example.edu", "phone": "555-0145"}'),
  ('seat-access-coordinator','duty_seat','Campus access coordinator',
   'asserted_fact','{"contact": "access-coord@example.edu", "phone": "555-0146"}'),
  -- policies: SLA by urgency, in minutes.
  ('policy-access-critical','escalation_policy','Access — critical path',
   'asserted_fact',
   '{"ack_minutes": {"emergency": 5, "urgent": 15, "normal": 120},
     "sla_minutes": {"emergency": 30, "urgent": 240, "normal": 1440}}'),
  ('policy-standard','escalation_policy','Standard facilities',
   'asserted_fact',
   '{"ack_minutes": {"emergency": 10, "urgent": 30, "normal": 240},
     "sla_minutes": {"emergency": 60, "urgent": 480, "normal": 2880}}'),
  -- calendar: which seat is answering when.
  ('cal-business-hours','calendar_window','Weekdays 08:00-17:00',
   'asserted_fact','{"window": "business_hours"}'),
  ('cal-after-hours','calendar_window','Nights and weekends',
   'asserted_fact','{"window": "after_hours"}')
) AS n(node_id, node_type, label, klass, attrs)
WHERE t.slug = 'meridian-ridge';

INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release,
                               edge_type, src_node, dst_node,
                               epistemic_class, provenance, attrs)
SELECT t.tenant_id, 'meridian-ridge-graph/v0',
       'synthetic-campus-ontology/v0', e.edge_type, e.src, e.dst,
       'asserted_fact', '{"source_document": "meridian-ridge-facilities-plan-v0.pdf", "page": 1, "ingestion_run": "g16-seed-v0"}'::jsonb, e.attrs::jsonb
FROM spine.tenants t
CROSS JOIN (VALUES
  -- containment (impact's business, not routing's — present so the
  -- partition is exercised by real rows rather than asserted in prose)
  ('contains','campus-meridian','zone-north','{}'),
  ('contains','zone-north','bldg-aspen','{}'),
  ('contains','zone-north','bldg-cedar','{}'),
  ('contains','bldg-aspen','floor-aspen-2','{}'),
  ('contains','floor-aspen-2','space-aspen-lobby','{}'),
  ('part_of','entr-aspen-west','bldg-aspen','{}'),
  ('located_in','asset-elev-aspen-3','bldg-aspen','{}'),
  ('located_in','asset-opener-aspen-w','entr-aspen-west','{}'),
  ('located_in','asset-lighting-quad','route-quad-crossing','{}'),
  ('located_in','asset-hvac-cedar','bldg-cedar','{}'),
  -- ROUTING. `issue_class` on the edge is what makes resolution depend
  -- on (class, entity) rather than entity alone: one elevator can be a
  -- vertical-transport problem for one desk and an electrical problem
  -- for another, and §5.2's inputs say so.
  ('route_to','asset-elev-aspen-3','seat-vertical-transport',
   '{"issue_class": "access.vertical_transport"}'),
  ('route_to','asset-elev-aspen-3','seat-mech-utilities',
   '{"issue_class": "utility.electric_power"}'),
  ('route_to','asset-opener-aspen-w','seat-doors-access',
   '{"issue_class": "access.entrance"}'),
  ('route_to','asset-lighting-quad','seat-grounds-lighting',
   '{"issue_class": "utility.lighting"}'),
  ('route_to','entr-aspen-west','seat-doors-access',
   '{"issue_class": "access.entrance"}'),
  ('route_to','route-quad-crossing','seat-grounds-lighting',
   '{"issue_class": "access.route"}'),
  -- **`asset-hvac-cedar` HAS NO `route_to` AT ALL.** A condition report
  -- against it must reach `routing_exception` with its partial path.
  -- backups and escalation
  ('backup_to','seat-vertical-transport','seat-mech-utilities','{}'),
  ('backup_to','seat-doors-access','seat-access-coordinator','{}'),
  ('backup_to','seat-grounds-lighting','seat-facilities-oncall','{}'),
  ('backup_to','seat-mech-utilities','seat-facilities-oncall','{}'),
  ('escalates_to','seat-vertical-transport','seat-access-coordinator','{}'),
  ('escalates_to','seat-doors-access','seat-access-coordinator','{}'),
  ('escalates_to','seat-grounds-lighting','seat-facilities-oncall','{}'),
  -- **AN ESCALATION CYCLE, ON PURPOSE.** These two escalate to each
  -- other. A traversal without cycle detection hangs or overflows here,
  -- and a depth bound invented by an author would merely hide it. The
  -- resolver must terminate because it tracks visited nodes, and this
  -- pair is the witness that it does.
  ('escalates_to','seat-access-coordinator','seat-facilities-oncall','{}'),
  ('escalates_to','seat-facilities-oncall','seat-access-coordinator','{}'),
  -- governance: which policy sets the clocks
  ('governed_by','seat-vertical-transport','policy-access-critical','{}'),
  ('governed_by','seat-doors-access','policy-access-critical','{}'),
  ('governed_by','seat-grounds-lighting','policy-standard','{}'),
  ('governed_by','seat-mech-utilities','policy-standard','{}'),
  ('governed_by','seat-access-coordinator','policy-access-critical','{}'),
  ('governed_by','seat-facilities-oncall','policy-standard','{}'),
  -- calendar: which seat answers in which window
  ('scheduled_at','seat-vertical-transport','cal-business-hours','{}'),
  ('scheduled_at','seat-doors-access','cal-business-hours','{}'),
  ('scheduled_at','seat-grounds-lighting','cal-business-hours','{}'),
  ('scheduled_at','seat-mech-utilities','cal-business-hours','{}'),
  ('scheduled_at','seat-facilities-oncall','cal-after-hours','{}')
) AS e(edge_type, src, dst, attrs)
WHERE t.slug = 'meridian-ridge';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0032', '(computed by the apply harness at apply time)');

COMMIT;
