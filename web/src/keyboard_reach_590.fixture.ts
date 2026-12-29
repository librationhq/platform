import { createMemoryHistory } from '@tanstack/react-router'
import { router } from './router'

// Fictional IDs and payloads for the #590 real-Chromium keyboard-only reach
// and #961 accessible-route verification harness. Every datum is fictional
// (`example.edu`, `555-01xx`, synthetic UUIDs) and stays strictly in memory.
export const KEYBOARD_REACH_IDS = {
  tenantId: '20000000-0000-4000-8000-000000000590',
  operatorId: '20000000-0000-4000-8000-000000000599',
  reportId: '20000000-0000-4000-8000-000000000591',
  receipt: 'fictional-keyboard-reach-receipt-590',
  renderToken: 'fictional-keyboard-render-capability-590',
  appealId: '20000000-0000-4000-8000-000000000592',
  appealCardId: '20000000-0000-4000-8000-000000000593',
  appealReportId: '20000000-0000-4000-8000-000000000594',
  recordRequestId: '20000000-0000-4000-8000-000000000595',
  recordRequestRef: 'RR-590-01',
  seriousEventModeId: '20000000-0000-4000-8000-000000000596',
  operatorHandle: 'fictional-duty-operator',
  operatorDisplayName: 'Fictional Duty Operator',
  operatorPassword: 'fictional-keyboard-passphrase',
} as const

export type RecordedFetch = {
  method: string
  url: string
  body: unknown
}

export type KeyboardReachHarness = {
  fetch: typeof window.fetch
  getRequests: () => RecordedFetch[]
  getReadErrors: () => string[]
  isSignedIn: () => boolean
  getSummary: () => {
    signedIn: boolean
    reportSubmissions: number
    deflectionSeals: number
    appealAnswered: boolean
    recordRequestAnswered: boolean
    seriousEventActive: boolean
    readErrors: string[]
    requests: RecordedFetch[]
  }
}

type SeriousEventEpisodeFixture = {
  mode_id: string
  activated_by: string
  reason: string
  scope_zone: string | null
  activated_at: string
  ttl_minutes: number
  expires_at: string
  supersedes_mode_id: string | null
}

type SeriousEventPostureFixture = {
  active: boolean
  campus_wide_active: boolean
  automation_suspended: boolean
  episodes: SeriousEventEpisodeFixture[]
  this_seat: {
    posture_scope: 'campus_wide'
    may_activate_campus_wide: true
    allowed_zones: string[]
  }
}

const FICTIONAL_OPENED_AT = '2026-12-20T12:00:00.000Z'

function parseJsonBody(raw: BodyInit | null | undefined): unknown {
  if (typeof raw !== 'string' || !raw.trim()) return null
  try {
    return JSON.parse(raw) as unknown
  } catch {
    return raw
  }
}

export function createKeyboardReachHarness(
  { initialSignedIn = false }: { initialSignedIn?: boolean } = {},
): KeyboardReachHarness {
  let signedIn = initialSignedIn
  let reportSubmissions = 0
  let deflectionSeals = 0
  let appealAnswered = false
  let recordRequestAnswered = false
  let seriousEventPosture: SeriousEventPostureFixture = {
    active: false,
    campus_wide_active: false,
    automation_suspended: false,
    episodes: [],
    this_seat: {
      posture_scope: 'campus_wide',
      may_activate_campus_wide: true,
      allowed_zones: [],
    },
  }

  const requests: RecordedFetch[] = []
  const readErrors: string[] = []

  const whoamiPayload = {
    operator_id: KEYBOARD_REACH_IDS.operatorId,
    handle: KEYBOARD_REACH_IDS.operatorHandle,
    display_name: KEYBOARD_REACH_IDS.operatorDisplayName,
    tenant_id: KEYBOARD_REACH_IDS.tenantId,
    seat: 'duty-operator',
  }

  const mockFetch: typeof window.fetch = async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : input instanceof URL
        ? input.href
        : input.url
    const method = (init?.method || 'GET').toUpperCase()
    const body = parseJsonBody(init?.body)

    if (method !== 'GET') {
      requests.push({ method, url, body })
    }

    // Journey 1: Member intake, receipt, contest, and urgent deflection seal.
    if (url === '/api/intake/safety-posture' && method === 'GET') {
      return Response.json({ elevate_safety_line: false })
    }

    if (url === '/api/reports' && method === 'POST') {
      reportSubmissions += 1
      const payload = (body && typeof body === 'object' && !Array.isArray(body))
        ? (body as Record<string, unknown>)
        : {}
      if (payload.appeal && typeof payload.appeal === 'object') {
        return Response.json({
          disposition: 'appealed',
          report_id: KEYBOARD_REACH_IDS.reportId,
          words: 'A person will look at this fictional appeal.',
          emergency_redirect: true,
          emergency_report: {
            report_id: KEYBOARD_REACH_IDS.reportId,
            render_token: KEYBOARD_REACH_IDS.renderToken,
          },
        })
      }
      return Response.json({
        disposition: 'admitted',
        report_id: KEYBOARD_REACH_IDS.reportId,
        card_id: KEYBOARD_REACH_IDS.reportId,
        receipt: KEYBOARD_REACH_IDS.receipt,
        render_token: KEYBOARD_REACH_IDS.renderToken,
        emergency_redirect: false,
      })
    }

    if (url === `/api/reports/${KEYBOARD_REACH_IDS.reportId}/deflection-rendered` && method === 'POST') {
      deflectionSeals += 1
      return Response.json({ sealed: true, already_sealed: deflectionSeals > 1 })
    }

    // Journey 2: Operator console sign-in and #961 keyboard-only panels.
    if (url === '/api/console/session/login' && method === 'POST') {
      const creds = (body && typeof body === 'object' && !Array.isArray(body))
        ? (body as Record<string, unknown>)
        : {}
      if (
        creds.handle === KEYBOARD_REACH_IDS.operatorHandle
        && creds.password === KEYBOARD_REACH_IDS.operatorPassword
      ) {
        signedIn = true
        return Response.json(whoamiPayload)
      }
      return Response.json({}, { status: 401 })
    }

    if (url === '/api/console/session/whoami' && method === 'GET') {
      return signedIn
        ? Response.json(whoamiPayload)
        : Response.json({}, { status: 401 })
    }

    if (url === '/api/console/send-posture' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        sends_open: true,
        frozen_for_campus: false,
        thrown_by: null,
        reason: null,
        at: null,
        last_beat_at: null,
        campus_episode: null,
      })
    }

    if (url === '/api/console/beat-alarm' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        page_id: null,
        raised_at: null,
        delivery: null,
        seat_ref: null,
        hold_scope: null,
        acknowledged_by: null,
        acknowledged_at: null,
        observer_looked_at: null,
      })
    }

    if (url === '/api/console/queue' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        rows: [],
        total: 0,
        assist_banner: null,
        backlog: {
          waiting: 0,
          waiting_tripwire: 0,
          oldest_enqueued_at: null,
          waiting_deferred: 0,
        },
      })
    }

    if (url === '/api/console/escalations' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({ escalations: [] })
    }

    if (url === '/api/console/quarantine' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({ quarantined: [] })
    }

    if (url === '/api/console/dispatch' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({ pages: [], assignments: [], follow_ups: [] })
    }

    if (url === '/api/console/oncall/roster' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({ revision: null, primary: null, backup: null })
    }

    if (url === '/api/console/pages/manual-required' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        pages: [],
        prompt: 'Use your campus runbook manual path and record what happened.',
      })
    }

    if (url === '/api/console/appeals' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        appeals: appealAnswered
          ? []
          : [
              {
                appeal_id: KEYBOARD_REACH_IDS.appealId,
                card_id: KEYBOARD_REACH_IDS.appealCardId,
                state: 'open',
                held_by: KEYBOARD_REACH_IDS.operatorHandle,
                concerns: {
                  report_id: KEYBOARD_REACH_IDS.appealReportId,
                  description: 'Fictional north ramp lighting handling question for example.edu.',
                },
                opened_at: FICTIONAL_OPENED_AT,
                overlay: 'none',
                emergency: false,
                this_seat: {
                  may_answer: true,
                  may_take_over: false,
                  code: null,
                  message: null,
                },
              },
            ],
      })
    }

    if (
      url === `/api/console/appeals/${encodeURIComponent(KEYBOARD_REACH_IDS.appealId)}/answer`
      && method === 'POST'
    ) {
      if (!signedIn) return Response.json({}, { status: 401 })
      appealAnswered = true
      return Response.json({ answered: true, appeal_id: KEYBOARD_REACH_IDS.appealId })
    }

    if (url === '/api/console/record-requests' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({
        requests: recordRequestAnswered
          ? []
          : [
              {
                request_id: KEYBOARD_REACH_IDS.recordRequestId,
                reference: KEYBOARD_REACH_IDS.recordRequestRef,
                state: 'waiting',
                age_minutes: 14,
                final_class: null,
                passed_by: null,
                words: 'Fictional member record question for north ramp at example.edu.',
              },
            ],
        floods: [],
        second_seat: false,
        reference_is: 'a reference for finding the request, never proof of identity',
      })
    }

    if (
      url === `/api/console/record-requests/${KEYBOARD_REACH_IDS.recordRequestId}/answer`
      && method === 'POST'
    ) {
      if (!signedIn) return Response.json({}, { status: 401 })
      recordRequestAnswered = true
      return Response.json({ answered: true, request_id: KEYBOARD_REACH_IDS.recordRequestId })
    }

    if (url === '/api/console/send-posture/serious-event' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json(seriousEventPosture)
    }

    if (url === '/api/console/retention?clocks_after=' && method === 'GET') {
      if (!signedIn) return Response.json({}, { status: 401 })
      return Response.json({}, { status: 403 })
    }

    if (url === '/api/console/send-posture/serious-event/activate' && method === 'POST') {
      if (!signedIn) return Response.json({}, { status: 401 })
      const payload = (body && typeof body === 'object' && !Array.isArray(body))
        ? (body as Record<string, unknown>)
        : {}
      const reason = typeof payload.reason === 'string' && payload.reason.trim()
        ? payload.reason
        : 'Fictional severe weather drill'
      const ttlMinutes = typeof payload.ttl_minutes === 'number' && Number.isInteger(payload.ttl_minutes)
        ? payload.ttl_minutes
        : 60
      const scopeZone = typeof payload.scope_zone === 'string' && payload.scope_zone.length > 0
        ? payload.scope_zone
        : null
      const campusWide = scopeZone === null
      seriousEventPosture = {
        active: true,
        campus_wide_active: campusWide,
        automation_suspended: campusWide,
        episodes: [
          {
            mode_id: KEYBOARD_REACH_IDS.seriousEventModeId,
            activated_by: KEYBOARD_REACH_IDS.operatorHandle,
            reason,
            scope_zone: scopeZone,
            activated_at: FICTIONAL_OPENED_AT,
            ttl_minutes: ttlMinutes,
            expires_at: new Date(Date.now() + 3600_000).toISOString(),
            supersedes_mode_id: null,
          },
        ],
        this_seat: {
          posture_scope: 'campus_wide',
          may_activate_campus_wide: true,
          allowed_zones: [],
        },
      }
      return Response.json(seriousEventPosture)
    }

    readErrors.push(`${method} ${url}`)
    return Response.json({}, { status: 404 })
  }

  return {
    fetch: mockFetch,
    getRequests: () => requests.map((entry) => ({ ...entry })),
    getReadErrors: () => [...readErrors],
    isSignedIn: () => signedIn,
    getSummary: () => ({
      signedIn,
      reportSubmissions,
      deflectionSeals,
      appealAnswered,
      recordRequestAnswered,
      seriousEventActive: seriousEventPosture.active,
      readErrors: [...readErrors],
      requests: requests.map((entry) => ({ ...entry })),
    }),
  }
}

export async function bootKeyboardReachApp(initialPath = '/') {
  const harness = createKeyboardReachHarness({ initialSignedIn: false })
  window.fetch = harness.fetch
  router.update({ history: createMemoryHistory({ initialEntries: [initialPath] }) })
  await router.load()
  await import('./main')
  const bridge = {
    ready: true,
    initialPath,
    ids: KEYBOARD_REACH_IDS,
    getSummary: harness.getSummary,
    getRequests: harness.getRequests,
    getReadErrors: harness.getReadErrors,
  }
  Object.assign(window, { __keyboardReach590: bridge })
  return bridge
}

if (typeof document !== 'undefined') {
  const autorun = document.querySelector<HTMLMetaElement>('meta[name="keyboard-reach-autorun"]')
  if (autorun?.content === '1') {
    const pathMeta = document.querySelector<HTMLMetaElement>('meta[name="keyboard-reach-initial-path"]')
    const initialPath = pathMeta?.content || '/'
    void bootKeyboardReachApp(initialPath).catch((error: unknown) => {
      Object.assign(window, {
        __keyboardReach590: {
          ready: false,
          error: error instanceof Error ? error.message : String(error),
        },
      })
    })
  }
}
