// Fictional domain documents in the parser's explicit JSON format. These are
// inventories, service-level rows and shop assignments, never graph primitives.
export const graphSourceExample = {
  ontology_release: 'synthetic-campus-ontology/v0',
  documents: [
    { key: 'facilities', revision: '1', kind: 'space_asset_inventory', valid_until: '2030-01-01T00:00:00Z', sections: [
      { name: 'buildings', page: 1, rows: [{ id: 'bldg-aspen', name: 'Aspen Hall' }] },
      { name: 'spaces', page: 2, rows: [{ id: 'space-lobby', name: 'Lobby', building_id: 'bldg-aspen' }] },
      { name: 'assets', page: 3, rows: [{ id: 'asset-lift', name: 'Lift', space_id: 'space-lobby' }] },
    ] },
    { key: 'organization', revision: '1', kind: 'org_chart', valid_until: '2030-01-01T00:00:00Z', sections: [
      { name: 'units', page: 1, rows: [{ id: 'unit-access', name: 'Access' }] },
      { name: 'desks', page: 2, rows: [
        { id: 'desk-access', name: 'Access desk', unit_id: 'unit-access' },
        { id: 'desk-backup', name: 'Backup desk', unit_id: 'unit-access' },
      ] },
    ] },
    { key: 'response', revision: '1', kind: 'sla', valid_until: '2030-01-01T00:00:00Z', sections: [
      { name: 'service_levels', page: 4, rows: [{ id: 'policy-access', name: 'Access response',
        ack_minutes: { emergency: 5, urgent: 15, normal: 120 },
        sla_minutes: { emergency: 30, urgent: 240, normal: 1440 },
      }] },
      { name: 'duty_schedule', page: 5, rows: [
        { desk_id: 'desk-access', policy_id: 'policy-access', window: 'business_hours' },
        { desk_id: 'desk-backup', policy_id: 'policy-access', window: 'business_hours' },
      ] },
    ] },
    { key: 'shops', revision: '1', kind: 'shop_assignments', valid_until: '2030-01-01T00:00:00Z', sections: [
      { name: 'responsibilities', page: 6, rows: [{ asset_id: 'asset-lift', desk_id: 'desk-access',
        issue_class: 'access.vertical_transport', backup_desk_id: 'desk-backup', escalation_desk_id: 'desk-backup',
      }] },
    ] },
    { key: 'access-plan', revision: '1', kind: 'ada_transition_plan', valid_until: '2030-01-01T00:00:00Z', sections: [
      { name: 'accessible_routes', page: 7, rows: [{ id: 'route-lobby', name: 'Lobby route', from_space: 'space-lobby', to_space: 'space-lobby' }] },
    ] },
  ],
}
