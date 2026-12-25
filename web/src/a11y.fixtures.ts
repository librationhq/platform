export const CONSOLE_READS: Record<string, unknown> = {
  '/api/console/session/whoami': {
    operator_id: 'op-1', handle: 'dean-rivera', display_name: 'Dean Rivera',
    tenant_id: 't-1', seat: 'dean',
  },
  '/api/console/send-posture/serious-event': {
    active: false, campus_wide_active: false, automation_suspended: false,
    episodes: [],
    this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
  },
  '/api/console/send-posture': {
    sends_open: true, frozen_for_campus: false, thrown_by: null,
    reason: null, at: null, last_beat_at: null,
  },
  '/api/console/beat-alarm': {
    page_id: null, raised_at: null, delivery: null, seat_ref: null,
    hold_scope: null, acknowledged_by: null, acknowledged_at: null,
    observer_looked_at: null,
  },
  '/api/console/queue': {
    rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
               waiting_deferred: 0 },
  },
  '/api/console/escalations': { escalations: [] },
  '/api/console/quarantine': { quarantined: [] },
  '/api/console/dispatch': { pages: [], assignments: [], follow_ups: [] },
  '/api/console/record-requests': {
    requests: [], floods: [], second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  },
  '/api/console/appeals': { appeals: [] },
  '/api/console/oncall/roster': { revision: null, primary: null, backup: null },
  '/api/console/pages/manual-required': { pages: [], prompt: 'No manual path needed.' },
  '/api/console/emergency-handoffs?scope=open&limit=50': { items: [], next_cursor: null },
  '/api/console/health': {
    db_reachable: true,
    last_beat_at: null,
    last_beat_age_seconds: null,
    provider_breaker_open: false,
    spend_ceiling_reached: false,
    spend_this_month_usd: 0,
    mind: 'configured',
  },
  '/api/console/stale': { tasks: [] },
  '/api/console/retention?clocks_after=': {
    active_policy: null, policy_history: [], pending_proposals: [],
    legal_holds: [], clocks: [], can_manage_policy: true, can_manage_holds: true,
    can_manage_person_holds: true,
  },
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

export const CARD = '20000000-0000-4000-8000-000000000055'
const NOTICE = '20000000-0000-4000-8000-000000000056'
export const CARD_REPORT = 'The fictional service door needs repair.'
export const CARD_NOTICE = 'The fictional service door is closed.'
const AT = '2026-08-12T20:12:03.000Z'
const holds = {
  card_id: CARD, overlay: 'engaged', live_overlays: ['engaged'],
  unserved: [{ audience_idx: 0, status: 'unserved' }], in_flight: [], open_tasks: [],
  correction_holds: [], rest_holds: [],
}
export const SELECTED_CONSOLE_READS: Record<string, unknown> = {
  '/api/console/queue': {
    ...(CONSOLE_READS['/api/console/queue'] as object),
    total: 1, rows: [{
      card_id: CARD, base: 'triage_review', resolve: 'none', protect: 'none',
      overlay: 'none', stale_pending: false, report_id: 'fictional-report',
      source_channel: 'member_web', verification_tier: 'unverified', intake_priority: 'normal',
      intake_rank: 3, received_at: AT, occurred_at: null, content_withheld: false,
      content_text: CARD_REPORT, assist_state: 'understood', floored: false,
      card_created_at: AT, content_shredded: false, report_count: 1,
    }],
  },
  [`/api/console/cards/${CARD}/notices`]: {
    card_id: CARD, notices: [{
      notice_id: NOTICE, state: 'pending_approval', owner_ref: 'Fictional facilities desk',
      urgency: 'urgent', harm_correction: false, expiry: null, approval: null,
      recipient_count: 7, deliveries: [], confession: null,
      words: { source: 'notice_columns', body: CARD_NOTICE, refusal: null, instruction: null },
    }],
  },
  [`/api/console/cards/${CARD}/holds`]: holds,
  [`/api/console/cards/${CARD}/emergency-handoff`]: {
    card_id: CARD,
    overlay: 'engaged',
    episode: null,
    eligibility: 'ineligible',
    reason_code: 'not_emergency',
  },
  [`/api/console/cards/${CARD}/late-disposition`]: {
    card_id: CARD, base: 'triage_review', applicable: false, holds,
    audiences: [], work_orders: [], last_inch: [],
    capabilities: {
      finalizer: 'unavailable', reporter_return: 'unavailable', appeal: 'report_door',
      late_proof: 'not_evaluated', acceptance_transfer: 'unavailable',
      same_human_evaluation: 'not_evaluated',
    },
  },
  [`/api/console/cards/${CARD}/ledger`]: {
    card_id: CARD, entries: [{
      event_id: NOTICE, seq: 1, literal: 'notice.drafted',
      actor_type: 'system_job', actor_ref: 'notify.compose', actor_kind: 'machine', recorded_at: AT,
    }],
    chain: {
      entries: 1, breaks: 0, first_break: null, at: AT, checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'],
    },
  },
  '/api/console/escalations': {
    escalations: [{
      task_id: '20000000-0000-4000-8000-000000000057',
      member_ref: 'fictional-member-a1',
      notice_id: NOTICE,
      reason: 'dispatch_expired',
      high_need: true,
      opened_at: AT,
      notice_owner_ref: 'Fictional facilities desk',
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: '20000000-0000-4000-8000-000000000058',
      held_by: 'dean-rivera',
      holder_basis: 'on_call_contact',
      held_since: AT,
      ack_due: AT,
    }],
  },
}
