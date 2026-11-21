export const CONSOLE_READS: Record<string, unknown> = {
  '/api/console/session/whoami': {
    operator_id: 'op-1', handle: 'dean-rivera', display_name: 'Dean Rivera',
    tenant_id: 't-1', seat: 'dean',
  },
  '/api/console/send-posture': {
    sends_open: true, frozen_for_campus: false, thrown_by: null,
    reason: null, at: null, last_beat_at: null,
  },
  '/api/console/queue': {
    rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
               waiting_deferred: 0 },
  },
  '/api/console/escalations': { escalations: [] },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': { pages: [], assignments: [] },
}

export function declaredRoutes(router: {
  routesById: Record<string, { fullPath?: string }>
}): string[] {
  // This flat index includes nested routes. The root has no visitable path.
  return [...new Set(Object.entries(router.routesById)
    .filter(([id]) => id !== '__root__')
    .map(([, route]) => route.fullPath)
    .filter((path): path is string => typeof path === 'string' && path.startsWith('/')))]
    .sort()
}
