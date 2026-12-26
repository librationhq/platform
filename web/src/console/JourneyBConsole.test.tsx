/** JOURNEY B — CONSOLE OPERATOR SURFACE UI WITNESS (TEST 1, zero-DB, S4-1).
 *
 *  Journey B: A notice expires during dispatch; the operator distinguishes
 *  attempted send from confirmed reach and sees who owes follow-up.
 *
 *  Drives the real `<ConsoleShell />` end-to-end across its Journey B operator
 *  surfaces (`CaseRoom`, `Dispatch`, `Escalations`) with mocked HTTP responses
 *  matching the production backend read models in:
 *    - `packages/spine/console/notice_read.py` (`CardNotices`, `DeliveryRung`)
 *    - `packages/spine/console/dispatch_read.py` (`OpenDispatch`,
 *      `DispatchPage` + `DispatchAttempt`, `DispatchFollowUp`)
 *    - `packages/spine/console/escalation_read.py` (`OpenEscalations`,
 *      `Escalation`)
 *    - plus sibling shell reads (`whoami`, `send-posture`, `beat-alarm`,
 *      `queue`, `quarantine`, `record-requests`, `holds`, `late-disposition`,
 *      `ledger`) so every panel mounted by `<ConsoleShell />` answers cleanly
 *      with zero error admissions.
 *
 *  DECLARED LIMITS (honest scope):
 *    1. This is a Vitest + jsdom UI-layer witness using mocked fetch responses
 *       strictly matching production API schemas. It is complementary to the
 *       backend live-PostgreSQL Journey B E2E witness (PR 1736), NOT a live
 *       server+PostgreSQL integration test and NOT standalone closure of all
 *       Journey B backend, worker, or browser-rendering legs.
 *    2. Under jsdom, `axe-core` cannot measure layout, reflow, or computed
 *       color contrast (those rules report `incomplete` and are logged rather
 *       than counted as passes). Real-browser layout/reflow and human screen-
 *       reader walkthroughs remain outside jsdom's ceiling.
 *    3. Observed production UI vs backend wire nuances (recorded honestly):
 *       - `dispatch_read.py` serves `page.attempts` (`DispatchAttempt[]`),
 *         while `Dispatch.tsx` currently renders page-level send age,
 *         `unanswered` / `stale` status, `ack due` / `ack overdue`,
 *         `AckPageAct`, and `ManualFallbackAct` without per-attempt sub-rows;
 *         the UI still never conflates a sent/accepted page attempt with human
 *         acknowledgment.
 *       - `escalation_read.py` serves follow-up holder fields (`holding_id`,
 *         `held_by`, `holder_basis`, `held_since`, `ack_due`) alongside
 *         `notice_owner_ref`; `Escalations.tsx` now surfaces both directly on
 *         each row (never conflating `notice_owner_ref` with `held_by`) beside
 *         the sibling `<Dispatch />` lane inside `<ConsoleShell />`.
 *
 *  FAILURE-MODE / KILL TABLE:
 *    JB-1  CaseRoom conflates attempted send (`gateway_accepted`, `dispatched`,
 *          `outcome_ambiguous`) with confirmed reach (`confirmed_read`), drops
 *          any of the 3 presumption signals, or mislabels a `dispatch_expired`
 *          withheld fate as a STOP opt-out or confirmed read.
 *    JB-2  CaseRoom hides `dispatch_expired` state (or borrows `expired`'s
 *          "ended on its clock") or offers sign/refuse acts on an already
 *          `dispatch_expired` notice.
 *    JB-3  Dispatch hides or misattributes `held_by` across all production
 *          follow-up states (`held` by this seat, `held` by another seat,
 *          `unheld`, `unwritten`), claims a seat was told/acknowledged, or
 *          silently accepts a malformed follow-up contract.
 *    JB-4  Dispatch conflates an unanswered page carrying an `accepted`
 *          delivery attempt with human acknowledgment, drops the manual-path
 *          obligation (`manual_required_at`), or commits ack on Enter / early
 *          release.
 *    JB-5  Escalations hides a `dispatch_expired` unreached person, loses the
 *          issue 483 ratified sentence, drops `high_need` loudness distinction,
 *          hides missing notice context, or lets resolve claim wire delivery.
 *    JB-6  Cross-surface Journey B linkage breaks inside `<ConsoleShell />`
 *          (sibling panel admissions appear, or `task_id` / `notice_id` /
 *          `card_id` stop tying CaseRoom, Dispatch `held_by`, and Escalations).
 *    JB-7  WCAG 2.2 AA violations appear on the populated Journey B console or
 *          controls lose row-scoped accessible names / expose hidden holders.
 *    JB-8  Assertion vacuity — negative controls verify our invariant checks
 *          and `axe-core` WCAG 2.2 AA gate genuinely fail on injected defects.
 *
 *  Fictional data only. Clock is fixed via fake Date timers (never wall clock).
 */
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { CardNotice, CardNotices, DeliveryRung } from './CaseRoom'
import { DRAFT_MARK, WITHHELD_WHY_LABELS } from './WithheldWhy'
import { ConsoleShell } from './ConsoleShell'
import { HOLD_MS } from './Dispatch'
import type { DispatchFollowUp, DispatchPage, OpenDispatch } from './Dispatch'
import type { Escalation } from './Escalations'
import type { CardHolds } from './Holds'
import type { CardLedger } from './Ledger'
import { hangLimitsOnly } from '../testClock.fixture'

hangLimitsOnly()

const NOW = new Date('2026-11-30T14:00:00Z')
const ago = (minutes: number) => new Date(NOW.getTime() - minutes * 60000).toISOString()
const ahead = (minutes: number) => new Date(NOW.getTime() + minutes * 60000).toISOString()

const SEAT = {
  operator_id: 'op-seat-a1',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: 'campus-meridian-ridge',
  seat: 'Meridian Ridge · Dean Rivera',
}
const OTHER_SEAT = 'r-okafor'
const NOTICE_OWNER = 'duty-safety-lead'

const CARD_ID = 'c1a2b3c4-d5e6-4f7a-8b9c-0d1e2f3a4b5c'
const NOTICE_ID = 'a1b2c3d4-e5f6-4a7b-8c9d-1e2f3a4b5c6d'

const TASK_MINE = 'f1e2d3c4-b5a6-4c7d-8e9f-1a2b3c4d5e6f'
const TASK_OTHER = 'f2e3d4c5-b6a7-4c8d-8e9f-2a3b4c5d6e7a'
const TASK_UNHELD = 'f3e4d5c6-b7a8-4c9d-8e9f-3a4b5c6d7e8b'
const TASK_UNWRITTEN = 'f4e5d6c7-b8a9-4cad-8e9f-4a5b6c7d8e9c'

const HOLDING_MINE = 'b1c2d3e4-f5a6-4b7c-8d9e-1f2a3b4c5d6e'
const HOLDING_OTHER = 'b2c3d4e5-f6a7-4b8c-8d9e-2f3a4b5c6d7f'
const HOLDING_UNHELD = 'b3c4d5e6-f7a8-4b9c-8d9e-3f4a5b6c7d8a'

const PAGE_FRESH = 'd1e2f3a4-b5c6-4d7e-8f9a-1b2c3d4e5f6a'
const PAGE_STALE = 'd2e3f4a5-b6c7-4d8e-8f9a-2b3c4d5e6f7b'

const EVENT_1 = 'e1f2a3b4-c5d6-4e7f-8a9b-1c2d3e4f5a6b'
const EVENT_2 = 'e2f3a4b5-c6d7-4e8f-8a9b-2c3d4e5f6a7c'

const ISSUE_483_SENTENCE =
  'The notice expired before dispatch finished. The record does not confirm '
  + 'reach for this person. A human must check the last inch.'

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

/** Production `DispatchAttempt` shape from `packages/spine/console/dispatch_read.py`. */
type WireDispatchAttempt = {
  slot: 'primary' | 'backup'
  try_no: 1 | 2
  state: 'submitting' | 'accepted' | 'refused' | 'unknown'
  seat_ref: string
  created_at: string
  observed_at: string | null
}

/** Production `DispatchPage` wire shape (includes `attempts` served by `dispatch_read.py`). */
type WireDispatchPage = DispatchPage & {
  attempts: WireDispatchAttempt[]
}

/** Production `Escalation` wire shape (includes holder fields served by `escalation_read.py`). */
type WireEscalation = Escalation & {
  holding_id: string | null
  held_by: string | null
  holder_basis: string | null
  held_since: string | null
  ack_due: string | null
}

/** Production `DeliveryRung` wire shape (includes `refused` served by `notice_read.py`). */
type WireDeliveryRung = DeliveryRung & {
  refused: string | null
}

type WireCardNotice = Omit<CardNotice, 'deliveries'> & {
  deliveries: WireDeliveryRung[]
}

type WireCardNotices = Omit<CardNotices, 'notices'> & {
  notices: WireCardNotice[]
}

type WireOpenDispatch = Omit<OpenDispatch, 'pages'> & {
  pages: WireDispatchPage[]
}

/** Production `LedgerEntry` wire shape (includes `payload_keys` served by `ledger.py`). */
type WireLedgerEntry = CardLedger['entries'][number] & {
  payload_keys: string[]
}

type WireCardLedger = Omit<CardLedger, 'entries'> & {
  entries: WireLedgerEntry[]
}

function journeyBNotice(over: Partial<WireCardNotice> = {}): WireCardNotice {
  return {
    notice_id: NOTICE_ID,
    state: 'dispatch_expired',
    owner_ref: NOTICE_OWNER,
    urgency: 'urgent',
    harm_correction: false,
    expiry: ago(12),
    approval: {
      approver_ref: SEAT.handle,
      reason: 'Steam valve inspection in North Hall requires stairwell avoidance.',
      approved_at: ago(45),
    },
    recipient_count: 17,
    // Ordered strictly by (channel, state, why) per `notice_read.py::_by_why`
    deliveries: [
      {
        channel: 'email',
        state: 'dispatched',
        count: 3,
        honesty: 'presumed',
        claims_read: false,
        why: null,
        refused: null,
      },
      {
        channel: 'in_app',
        state: 'confirmed_read',
        count: 2,
        honesty: 'confirmed',
        claims_read: true,
        why: null,
        refused: null,
      },
      {
        channel: 'sms',
        state: 'endpoint_suppressed',
        count: 4,
        honesty: 'did_not_go',
        claims_read: false,
        why: 'notice_dispatch_expired',
        refused: null,
      },
      {
        channel: 'sms',
        state: 'failed',
        count: 2,
        honesty: 'did_not_go',
        claims_read: false,
        why: null,
        refused: null,
      },
      {
        channel: 'sms',
        state: 'gateway_accepted',
        count: 5,
        honesty: 'presumed',
        claims_read: false,
        why: null,
        refused: null,
      },
      {
        channel: 'sms',
        state: 'outcome_ambiguous',
        count: 1,
        honesty: 'presumed',
        claims_read: false,
        why: null,
        refused: null,
      },
    ],
    confession: null,
    words: {
      source: 'signed_artifact',
      body: 'Fictional campus drill notice: avoid North Hall east stairwell while facilities inspects a steam valve.',
      refusal: null,
      instruction: 'Avoid North Hall east stairwell until cleared.',
    },
    ...over,
  }
}

function journeyBPages(): WireDispatchPage[] {
  // Ordered stale-first per `dispatch_read.py::_PAGES`
  // (`ORDER BY p.stale_sealed_at IS NULL, p.sent_at ASC, p.page_id`)
  return [
    {
      page_id: PAGE_STALE,
      subject_kind: 'restore_reach_high_need',
      subject_id: TASK_UNHELD,
      card_id: CARD_ID,
      contact_ref: 'oncall-night',
      channel: 'seam',
      sent_at: ago(38),
      ack_deadline: ago(18),
      stale_sealed_at: ago(17),
      manual_required_at: ago(10),
      attempts: [
        {
          slot: 'primary',
          try_no: 1,
          state: 'unknown',
          seat_ref: 'oncall-night',
          created_at: ago(38),
          observed_at: ago(34),
        },
        {
          slot: 'backup',
          try_no: 1,
          state: 'refused',
          seat_ref: 'oncall-backup',
          created_at: ago(26),
          observed_at: ago(25),
        },
      ],
    },
    {
      page_id: PAGE_FRESH,
      subject_kind: 'restore_reach_high_need',
      subject_id: TASK_MINE,
      card_id: CARD_ID,
      // Addressed to the signed-in seat so POST /pages/{id}/acknowledge is authorized
      // under `console_api.py` + `paging.py::page_addressed_to`.
      contact_ref: SEAT.handle,
      channel: 'seam',
      sent_at: ago(8),
      ack_deadline: ahead(12),
      stale_sealed_at: null,
      manual_required_at: null,
      attempts: [
        {
          slot: 'primary',
          try_no: 1,
          state: 'accepted',
          seat_ref: SEAT.handle,
          created_at: ago(8),
          observed_at: ago(8),
        },
      ],
    },
  ]
}

function journeyBFollowUps(): DispatchFollowUp[] {
  // Ordered per `dispatch_read.py::_FOLLOW_UPS`
  // (`ORDER BY t.high_need DESC, t.opened_at, t.task_id`), matching `journeyBEscalations()`.
  return [
    {
      task_id: TASK_MINE,
      notice_id: NOTICE_ID,
      card_id: CARD_ID,
      holding_id: HOLDING_MINE,
      held_by: SEAT.handle,
      held_since: ago(20),
      ack_due: ahead(10),
    },
    {
      task_id: TASK_UNHELD,
      notice_id: NOTICE_ID,
      card_id: CARD_ID,
      holding_id: HOLDING_UNHELD,
      held_by: null,
      held_since: ago(12),
      ack_due: ago(2),
    },
    {
      task_id: TASK_OTHER,
      notice_id: NOTICE_ID,
      card_id: CARD_ID,
      holding_id: HOLDING_OTHER,
      held_by: OTHER_SEAT,
      held_since: ago(15),
      ack_due: ahead(15),
    },
    {
      task_id: TASK_UNWRITTEN,
      notice_id: NOTICE_ID,
      card_id: CARD_ID,
      holding_id: null,
      held_by: null,
      held_since: null,
      ack_due: null,
    },
  ]
}

function journeyBEscalations(): WireEscalation[] {
  // All 4 open restore-reach tasks consistent with `journeyBFollowUps()`, ordered per
  // `escalation_read.py::_OPEN` (`ORDER BY t.high_need DESC, t.opened_at ASC, t.member_ref`).
  return [
    {
      task_id: TASK_MINE,
      member_ref: 'member-north-hall-a1',
      notice_id: NOTICE_ID,
      reason: 'dispatch_expired',
      high_need: true,
      opened_at: ago(38),
      notice_owner_ref: NOTICE_OWNER,
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: HOLDING_MINE,
      held_by: SEAT.handle,
      holder_basis: 'on_call_contact',
      held_since: ago(20),
      ack_due: ahead(10),
    },
    {
      task_id: TASK_UNHELD,
      member_ref: 'member-north-hall-b2',
      notice_id: NOTICE_ID,
      reason: 'dispatch_expired',
      high_need: true,
      opened_at: ago(30),
      notice_owner_ref: NOTICE_OWNER,
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: HOLDING_UNHELD,
      held_by: null,
      holder_basis: null,
      held_since: ago(12),
      ack_due: ago(2),
    },
    {
      task_id: TASK_OTHER,
      member_ref: 'member-north-hall-c3',
      notice_id: NOTICE_ID,
      reason: 'dispatch_expired',
      high_need: false,
      opened_at: ago(22),
      notice_owner_ref: NOTICE_OWNER,
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: HOLDING_OTHER,
      held_by: OTHER_SEAT,
      holder_basis: 'card_assignee',
      held_since: ago(15),
      ack_due: ahead(15),
    },
    {
      task_id: TASK_UNWRITTEN,
      member_ref: 'member-north-hall-d4',
      notice_id: NOTICE_ID,
      reason: 'dispatch_expired',
      high_need: false,
      opened_at: ago(14),
      notice_owner_ref: NOTICE_OWNER,
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: null,
      held_by: null,
      holder_basis: null,
      held_since: null,
      ack_due: null,
    },
  ]
}

function cleanHolds(): CardHolds {
  return {
    card_id: CARD_ID,
    overlay: 'none',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [],
    in_flight: [],
    open_tasks: [],
    correction_holds: [],
    rest_holds: [],
    ride_back: [],
    alarm_waiting: false,
    sms_only: false,
    attempt_open: false,
    rendered_after_attempt: false,
    unrendered_web: false,
    unrendered_minutes: 5,
  }
}

function cleanLateDisposition() {
  return {
    card_id: CARD_ID,
    base: 'active',
    applicable: true,
    holds: cleanHolds(),
    audiences: [],
    work_orders: [],
    last_inch: [],
    capabilities: {
      finalizer: 'unavailable',
      reporter_return: 'unavailable',
      appeal: 'report_door',
      late_proof: 'not_evaluated',
      acceptance_transfer: 'unavailable',
      same_human_evaluation: 'not_evaluated',
    },
  }
}

function cleanLedger(): WireCardLedger {
  return {
    card_id: CARD_ID,
    entries: [
      {
        event_id: EVENT_1,
        seq: 1,
        literal: 'notice.approved',
        actor_type: 'human',
        actor_ref: SEAT.handle,
        actor_kind: 'seat',
        payload_keys: ['approver_ref', 'notice_id', 'reason'],
        recorded_at: ago(45),
      },
      {
        event_id: EVENT_2,
        seq: 2,
        literal: 'notice.expired',
        actor_type: 'system_job',
        actor_ref: 'notify.sweep',
        actor_kind: 'machine',
        payload_keys: ['notice_id', 'reason'],
        recorded_at: ago(12),
      },
    ],
    chain: {
      entries: 2,
      breaks: 0,
      first_break: null,
      at: ago(5),
      checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'],
    },
  }
}

type ConsoleFixture = {
  notices: WireCardNotices
  dispatch: WireOpenDispatch | Record<string, unknown>
  escalations: { escalations: WireEscalation[] }
}

type RecordedCall = { url: string; method: string; body: string | null }

function mockJourneyBWire(
  over: Partial<ConsoleFixture> = {},
  onPost?: (url: string, body: unknown, state: ConsoleFixture) => [unknown, number] | void,
) {
  const state: ConsoleFixture = {
    notices: { card_id: CARD_ID, notices: [journeyBNotice()] },
    dispatch: {
      pages: journeyBPages(),
      assignments: [],
      follow_ups: journeyBFollowUps(),
    },
    escalations: { escalations: journeyBEscalations() },
    ...over,
  }

  const calls: RecordedCall[] = []
  const json = (payload: unknown, status = 200) =>
    new Response(JSON.stringify(payload), {
      status,
      headers: { 'Content-Type': 'application/json' },
    })

  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : input instanceof URL
        ? input.toString()
        : input.url
    const method = (init?.method ?? 'GET').toUpperCase()
    const rawBody = typeof init?.body === 'string' ? init.body : null
    calls.push({ url, method, body: rawBody })

    if (method === 'POST') {
      const parsed = rawBody ? JSON.parse(rawBody) : null
      const handled = onPost?.(url, parsed, state)
      if (handled) return json(handled[0], handled[1])
      return json({}, 200)
    }

    if (url === '/api/console/session/whoami') return json(SEAT)
    if (url === '/api/console/send-posture') {
      return json({
        sends_open: true,
        frozen_globally: false,
        frozen_for_campus: false,
        thrown_by: null,
        reason: null,
        at: null,
        scope: null,
        last_beat_at: ago(3),
        campus_episode: null,
      })
    }
    if (url === '/api/console/send-posture/serious-event') {
      return json({
        active: false,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      })
    }
    if (url === '/api/console/beat-alarm') {
      return json({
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
    if (url === '/api/console/queue') {
      return json({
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
    if (url === '/api/console/quarantine') return json({ quarantined: [] })
    if (url === '/api/console/record-requests') {
      return json({
        requests: [],
        floods: [],
        second_seat: true,
        reference_is: 'a reference for finding the request, never proof of identity',
      })
    }
    if (url === '/api/console/appeals') return json({ appeals: [] })
    if (url === '/api/console/oncall/roster') return json({ revision: null, primary: null, backup: null })
    if (url === '/api/console/pages/manual-required') return json({ pages: [], prompt: 'No manual path needed.' })
    if (url === '/api/console/retention') {
      return json({
        active_policy: null,
        policy_history: [],
        pending_proposals: [],
        legal_holds: [],
        clocks: [],
        can_manage_policy: true,
        can_manage_holds: true,
        can_manage_person_holds: true,
      })
    }
    if (url === `/api/console/cards/${CARD_ID}/notices`) return json(state.notices)
    if (url === `/api/console/cards/${CARD_ID}/holds`) return json(cleanHolds())
    if (url === `/api/console/cards/${CARD_ID}/late-disposition`) return json(cleanLateDisposition())
    if (url === `/api/console/cards/${CARD_ID}/ledger`) return json(cleanLedger())
    if (url === '/api/console/dispatch') return json(state.dispatch)
    if (url === '/api/console/escalations') return json(state.escalations)

    throw new Error(`Unexpected console fetch in Journey B witness: ${method} ${url}`)
  })

  return { calls, state }
}

async function mountConsoleShell(
  over: Partial<ConsoleFixture> = {},
  onPost?: (url: string, body: unknown, state: ConsoleFixture) => [unknown, number] | void,
) {
  window.history.replaceState({}, '', `/console?card=${CARD_ID}`)
  const wire = mockJourneyBWire(over, onPost)
  const view = render(<ConsoleShell />)
  // Wait for EVERY panel mounted by `<ConsoleShell />` to finish reading and render
  await waitFor(() => {
    expect(view.container.querySelector('section.escalations')).toBeTruthy()
    expect(view.container.querySelector('section.quarantine')).toBeTruthy()
    expect(view.container.querySelector('section.storm')).toBeTruthy()
    expect(view.container.querySelector('section.dispatch')).toBeTruthy()
    expect(view.container.querySelector('section[aria-label="Record requests"]')).toBeTruthy()
    expect(view.container.querySelector('section.caseroom')).toBeTruthy()
    expect(view.container.querySelector('section[aria-label="What holds this card open"]')).toBeTruthy()
    expect(view.container.querySelector('section[aria-label="Late disposition facts"]')).toBeTruthy()
    expect(view.container.querySelector('section.ledgrid')).toBeTruthy()
    expect(view.container.querySelector('aside.rail .kv')).toBeTruthy()
  })
  return { ...view, ...wire }
}

/** Asserts that no sibling surface in `<ConsoleShell />` fell back to a read failure admission.
 *  Checks structured refusal classes AND full container text (never leaf-only). */
function assertNoPanelAdmissions(container: HTMLElement) {
  expect(container.querySelectorAll('.escrefused')).toHaveLength(0)
  expect(container.querySelectorAll('.refused')).toHaveLength(0)
  const fullText = container.textContent ?? ''
  expect(fullText).not.toMatch(
    /could not read|could not be read|the read failed|answered with no record|✕ no case|✕ no ledger|Read unavailable|The response was incomplete/i,
  )
  const railText = container.querySelector('aside.rail')?.textContent ?? ''
  expect(railText).toContain('Sends')
  expect(railText).toContain('open')
}

/** Invariant checker for JB-1: confirmed reach is strictly separated from attempted/presumed sends. */
function assertDeliveryHonestyDistinction(
  caseroom: HTMLElement,
  expected: { confirmedStates: string[]; presumedStates: string[] },
) {
  const confirmed = [...caseroom.querySelectorAll('.entry.confirmed')]
  const presumed = [...caseroom.querySelectorAll('.entry.presumed')]

  expect(confirmed).toHaveLength(expected.confirmedStates.length)
  expect(presumed).toHaveLength(expected.presumedStates.length)

  for (const state of expected.confirmedStates) {
    const match = confirmed.find((el) => (el.textContent ?? '').includes(state))
    expect(match, `missing confirmed entry for ${state}`).toBeTruthy()
    expect(match!.classList.contains('presumed')).toBe(false)
    expect(match!.textContent).toContain('a first-party receipt · the one rung that is a read')
    expect(match!.textContent).not.toContain('no human has confirmed it')
  }

  for (const state of expected.presumedStates) {
    const match = presumed.find((el) => (el.textContent ?? '').includes(state))
    expect(match, `missing presumed entry for ${state}`).toBeTruthy()
    expect(match!.classList.contains('confirmed')).toBe(false)
    const boldMarks = [...match!.querySelectorAll('.prov b')].map((b) => b.textContent)
    expect(boldMarks).toContain('presumed')
    expect(boldMarks).toContain('no human has confirmed it')
    expect(match!.textContent).toContain(`the wire proves ${state}, no more — never a read`)
    expect(match!.textContent).not.toContain('a first-party receipt')
    expect(match!.textContent).not.toContain('the one rung that is a read')
  }
}

/** Invariant checker for JB-3: every follow-up row accurately expresses its `held_by` state. */
function assertFollowUpHolderState(
  row: Element,
  spec: { kicker: string; holder: string | null; taskId: string },
) {
  const kicker = row.querySelector('.esckick')?.textContent ?? ''
  const text = row.textContent ?? ''
  expect(kicker).toBe(spec.kicker)
  expect(text).toContain(spec.taskId)
  expect(text).toContain('closed from the escalations list')
  if (spec.holder !== null) {
    expect(text).toContain(`→ ${spec.holder}`)
    expect(text).not.toContain('listed here until a seat holds it')
  } else {
    expect(text).toContain('listed here until a seat holds it')
    expect(text).not.toContain('→')
  }
  expect(text).not.toMatch(/\b(told|paged|acknowledged|ack\b|overdue)\b/i)
  expect(row.querySelector('button')).toBeNull()
}

async function assertWcag22AaClean(root: HTMLElement, label: string) {
  const result = await axe.run(root, {
    runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
    resultTypes: ['violations', 'incomplete', 'passes'],
  })
  if (result.incomplete.length > 0) {
    console.log(
      `axe WCAG 2.2 AA (${label}): ${result.incomplete.length} rule(s) incomplete `
        + `(not passes under jsdom): ${result.incomplete.map((r) => r.id).join(', ')}`,
    )
  }
  expect(result.passes.length, `axe evaluated zero passing rules for ${label}`).toBeGreaterThan(0)
  expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
}

const followUpRows = (dispatch: Element) =>
  [...dispatch.querySelectorAll('.esc')].filter((r) =>
    (r.querySelector('.esckick')?.textContent ?? '').startsWith('follow-up'),
  )

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('JB-1 & JB-2 · CaseRoom via <ConsoleShell />: dispatch_expired notice honesty', () => {
  it('distinguishes confirmed reach from attempted sends and expired did-not-go fates', async () => {
    const { container } = await mountConsoleShell()
    assertNoPanelAdmissions(container)

    const caseroom = container.querySelector('section.caseroom') as HTMLElement
    // JB-2: dispatch_expired stays raw per lexicon.ts (not collapsed to "ended on its clock" or "live")
    const kicker = caseroom.querySelector('.notekick')!
    expect(kicker.textContent).toBe('dispatch_expired · urgent')
    expect(kicker.classList.contains('attn')).toBe(true)
    expect(kicker.textContent).not.toContain('ended on its clock')
    expect(kicker.textContent).not.toContain('live')

    // Triad carries owner, named approver, approval reason, and expiry clock
    expect(caseroom.textContent).toContain(NOTICE_OWNER)
    expect(caseroom.textContent).toContain(SEAT.handle)
    expect(caseroom.textContent).toContain('Steam valve inspection')
    const expectedExpiryClock = new Date(ago(12)).toTimeString().slice(0, 5)
    expect(caseroom.textContent).toContain(expectedExpiryClock)

    // JB-2: no sign or refuse ceremony is offered on a dispatch_expired notice
    expect(caseroom.querySelector('.theact')).toBeNull()
    expect(caseroom.textContent).not.toContain('Hold to sign')
    expect(caseroom.textContent).not.toContain('Hold to refuse')

    // JB-1: confirmed_read vs presumed attempted sends (gateway_accepted, dispatched, outcome_ambiguous)
    assertDeliveryHonestyDistinction(caseroom, {
      confirmedStates: ['confirmed_read'],
      presumedStates: ['gateway_accepted', 'dispatched', 'outcome_ambiguous'],
    })
    expect(caseroom.querySelector('.entry.confirmed .said')?.textContent).toBe('2 on in_app')

    // JB-1: did-not-go fates — dispatch_expired withholding must NEVER claim STOP opt-out
    const heldFate = caseroom.querySelector('.fate.held')!
    expect(heldFate.textContent).toContain('◦')
    expect(heldFate.textContent).toContain(
      `4 SMS · ${WITHHELD_WHY_LABELS.notice_dispatch_expired} · ${DRAFT_MARK}`,
    )
    expect(heldFate.textContent).not.toContain('they texted STOP')
    expect(heldFate.textContent).not.toContain('STOP')

    const failedFate = caseroom.querySelector('.fate.gone')!
    expect(failedFate.textContent).toContain('✕')
    expect(failedFate.textContent).toContain('2 SMS · the carrier failed it — nothing reached them')

    // Audience privacy withholding stands beside the delivery ladder
    const withheld = caseroom.querySelector('.entry.withheld')!
    expect(withheld.textContent).toContain('Recipient identities are withheld from this seat')
    expect(withheld.textContent).toContain('withheld · you act on the audience, not the person')
  })

  it('renders zero confirmed entries when a dispatch_expired notice has only attempted sends', async () => {
    const onlyAttempted = journeyBNotice({
      deliveries: [
        {
          channel: 'sms',
          state: 'endpoint_suppressed',
          count: 3,
          honesty: 'did_not_go',
          claims_read: false,
          why: 'notice_dispatch_expired',
          refused: null,
        },
        {
          channel: 'sms',
          state: 'gateway_accepted',
          count: 6,
          honesty: 'presumed',
          claims_read: false,
          why: null,
          refused: null,
        },
      ],
    })
    const { container } = await mountConsoleShell({
      notices: { card_id: CARD_ID, notices: [onlyAttempted] },
    })
    assertNoPanelAdmissions(container)

    const caseroom = container.querySelector('section.caseroom') as HTMLElement
    assertDeliveryHonestyDistinction(caseroom, {
      confirmedStates: [],
      presumedStates: ['gateway_accepted'],
    })
    expect(caseroom.textContent).not.toContain('a first-party receipt')
  })
})

describe('JB-3 & JB-4 · Dispatch via <ConsoleShell />: held_by states and page attempts vs ack', () => {
  it('renders held_by across all production follow-up states (held by you, other seat, unheld, unwritten)', async () => {
    const { container } = await mountConsoleShell()
    assertNoPanelAdmissions(container)

    const dispatch = container.querySelector('section.dispatch') as HTMLElement
    expect(dispatch.querySelector('.esccalm')).toBeNull()
    expect(dispatch.textContent).toContain('4 follow-ups open')

    const rows = followUpRows(dispatch)
    expect(rows).toHaveLength(4)

    // 1. held by signed-in seat (high_need, opened earliest)
    assertFollowUpHolderState(rows[0], {
      kicker: 'follow-up · held by you',
      holder: SEAT.handle,
      taskId: TASK_MINE,
    })
    expect(rows[0].textContent).toContain('held 20m')

    // 2. unheld (high_need, holding_id set, held_by null — seat left / shield seat / unnamed)
    assertFollowUpHolderState(rows[1], {
      kicker: 'follow-up · nobody holds it now',
      holder: null,
      taskId: TASK_UNHELD,
    })

    // 3. held by another seat (must NOT say "held by you")
    assertFollowUpHolderState(rows[2], {
      kicker: 'follow-up',
      holder: OTHER_SEAT,
      taskId: TASK_OTHER,
    })
    expect(rows[2].textContent).toContain('held 15m')
    expect(rows[2].textContent).not.toContain('held by you')

    // 4. unwritten (holding_id null, held_by null — awaiting next beat)
    assertFollowUpHolderState(rows[3], {
      kicker: 'follow-up · nobody holds it now',
      holder: null,
      taskId: TASK_UNWRITTEN,
    })
  })

  it('refuses the dispatch lane whole on malformed follow-up holder state instead of guessing', async () => {
    const broken: DispatchFollowUp = {
      task_id: TASK_UNWRITTEN,
      notice_id: NOTICE_ID,
      card_id: CARD_ID,
      holding_id: null,
      held_by: OTHER_SEAT, // illegal combination: held_by without holding_id
      held_since: null,
      ack_due: null,
    }
    const { container } = await mountConsoleShell({
      dispatch: { pages: [], assignments: [], follow_ups: [broken] },
    })

    const dispatch = container.querySelector('section.dispatch') as HTMLElement
    expect(dispatch.querySelector('.escrefused')?.textContent).toBe(
      'the dispatch lane could not be read — the read answered with no record',
    )
    expect(dispatch.querySelector('.esccalm')).toBeNull()
    expect(followUpRows(dispatch)).toHaveLength(0)
    expect(dispatch.textContent).not.toContain('nobody holds it now')
  })

  it('distinguishes page delivery attempts from human ack and enforces the hold ceremony', async () => {
    const { container, calls } = await mountConsoleShell({}, (url, _body, state) => {
      if (url === `/api/console/pages/${PAGE_FRESH}/acknowledge`) {
        const current = state.dispatch as WireOpenDispatch
        state.dispatch = {
          ...current,
          pages: current.pages.filter((p) => p.page_id !== PAGE_FRESH),
        }
        return [{ page_id: PAGE_FRESH, acknowledged_by: SEAT.handle }, 200]
      }
      return undefined
    })
    assertNoPanelAdmissions(container)

    const dispatch = container.querySelector('section.dispatch') as HTMLElement
    expect(dispatch.textContent).toContain('2 pages unanswered · a named answer is owed')

    // Backend stale-first order is preserved: PAGE_STALE renders before PAGE_FRESH
    const pageSubjectIds = [...dispatch.querySelectorAll('[id^="page-subject-"]')]
      .map((el) => el.id)
    expect(pageSubjectIds).toEqual([`page-subject-${PAGE_STALE}`, `page-subject-${PAGE_FRESH}`])

    // Stale page with manual_required_at: loud amber + manual-path act distinct from ack
    const staleRow = dispatch.querySelector(`#page-subject-${PAGE_STALE}`)!.closest('.esc') as HTMLElement
    expect(staleRow.classList.contains('high')).toBe(true)
    expect(staleRow.querySelector('.esckick')?.textContent).toBe(
      'stale — its ack clock ran out · unanswered',
    )
    expect(staleRow.textContent).toContain('ack overdue')
    expect(staleRow.textContent).toContain('Manual path required.')
    expect(staleRow.textContent).toContain('This page remains unacknowledged.')
    expect(staleRow.textContent).toContain('a witnessed account of the manual act — not proof of reach')
    const outcomeSelect = staleRow.querySelector(`#manual-outcome-${PAGE_STALE}`) as HTMLSelectElement
    expect([...outcomeSelect.options].map((o) => o.value)).toEqual([
      '',
      'attempted',
      'reached',
      'unreachable',
    ])

    // Fresh page addressed to SEAT has an `accepted` wire attempt, yet MUST remain unanswered
    const freshRow = dispatch.querySelector(`#page-subject-${PAGE_FRESH}`)!.closest('.esc') as HTMLElement
    expect(freshRow.classList.contains('high')).toBe(false)
    expect(freshRow.querySelector('.esckick')?.textContent).toBe('unanswered')
    expect(freshRow.textContent).toContain(SEAT.handle)
    expect(freshRow.textContent).toContain('ack due')
    expect(freshRow.textContent).toContain('an answer by name — never the breach beneath it closed')

    // Drive the real hold-to-acknowledge ceremony deterministically (no wall-clock sleep)
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const ackBtn = freshRow.querySelector(`#ack-page-${PAGE_FRESH}`) as HTMLButtonElement
    const postCalls = () => calls.filter((c) => c.method === 'POST')

    // Enter must never commit an acknowledgment
    fireEvent.keyDown(ackBtn, { key: 'Enter' })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    expect(postCalls()).toHaveLength(0)

    // Early pointer release before HOLD_MS commits nothing
    fireEvent.pointerDown(ackBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS - 100)
    })
    fireEvent.pointerUp(ackBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    expect(postCalls()).toHaveLength(0)

    // Full HOLD_MS hold commits {} (no actor in body) and re-reads dispatch
    fireEvent.pointerDown(ackBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    expect(postCalls()).toHaveLength(1)
    expect(postCalls()[0].url).toBe(`/api/console/pages/${PAGE_FRESH}/acknowledge`)
    expect(JSON.parse(postCalls()[0].body!)).toEqual({})
    expect(postCalls()[0].body!).not.toContain(SEAT.handle)

    // After re-read: fresh page is cleared, while stale page, follow-ups, and Escalations remain open
    expect(dispatch.querySelector(`#page-subject-${PAGE_FRESH}`)).toBeNull()
    expect(dispatch.querySelector(`#page-subject-${PAGE_STALE}`)).toBeTruthy()
    expect(dispatch.textContent).toContain('1 page unanswered · a named answer is owed')
    expect(followUpRows(dispatch)).toHaveLength(4)
    expect(container.querySelector(`#esc-who-${TASK_MINE}`)).toBeTruthy()
  })
})

describe('JB-5 & JB-6 · Escalations and cross-surface Journey B coherence via <ConsoleShell />', () => {
  it('surfaces dispatch_expired unreached people with notice owner, links to Dispatch held_by, and closes via ceremony', async () => {
    const { container, calls } = await mountConsoleShell({}, (url, _body, state) => {
      if (url === `/api/console/escalations/${TASK_MINE}/resolve`) {
        const closed = state.escalations.escalations.find((e) => e.task_id === TASK_MINE)!
        state.escalations = {
          escalations: state.escalations.escalations.filter((e) => e.task_id !== TASK_MINE),
        }
        return [
          {
            task_id: closed.task_id,
            notice_id: closed.notice_id,
            member_ref: closed.member_ref,
            reason: closed.reason,
            high_need: closed.high_need,
            resolved_by: SEAT.handle,
            resolved_at: NOW.toISOString(),
          },
          200,
        ]
      }
      return undefined
    })
    assertNoPanelAdmissions(container)

    const escalations = container.querySelector('section.escalations') as HTMLElement
    expect(escalations.textContent).toContain('4 unreached · a named human is owed')

    const escRows = [...escalations.querySelectorAll('.esc')]
    expect(escRows).toHaveLength(4)

    // High-need rows (TASK_MINE, TASK_UNHELD) are loud; ordinary rows (TASK_OTHER, TASK_UNWRITTEN) stay quiet
    expect(escRows[0].classList.contains('high')).toBe(true)
    expect(escRows[0].querySelector('.esckick')?.textContent).toBe('high need · unreached')
    expect(escRows[0].querySelector('.escwho')?.textContent).toBe('member-north-hall-a1')
    expect(escRows[0].querySelector('.escwhy')?.textContent).toBe(ISSUE_483_SENTENCE)
    expect(escRows[0].textContent).toContain(`notice owned by ${NOTICE_OWNER}`)
    expect(escRows[0].textContent).toContain('waiting 38m')
    const holder0 = escRows[0].querySelector('.escholder')?.textContent ?? ''
    expect(holder0).toContain(`follow-up held by you · ${SEAT.handle}`)
    expect(holder0).toContain('basis on_call_contact')
    expect(holder0).toContain('held 20m')
    expect(holder0).toContain('ack due in 10m')
    expect(escRows[0].textContent).toContain(
      'your claim to have reached them — never a delivery the wire proved',
    )

    expect(escRows[1].classList.contains('high')).toBe(true)
    expect(escRows[1].querySelector('.esckick')?.textContent).toBe('high need · unreached')
    expect(escRows[1].querySelector('.escwho')?.textContent).toBe('member-north-hall-b2')
    expect(escRows[1].querySelector('.escwhy')?.textContent).toBe(ISSUE_483_SENTENCE)
    expect(escRows[1].textContent).toContain('waiting 30m')
    const holder1 = escRows[1].querySelector('.escholder')?.textContent ?? ''
    expect(holder1).toContain('nobody holds this follow-up now')
    expect(holder1).toContain('ack overdue by 2m')
    expect(holder1).not.toContain(NOTICE_OWNER)

    expect(escRows[2].classList.contains('high')).toBe(false)
    expect(escRows[2].querySelector('.esckick')?.textContent).toBe('unreached')
    expect(escRows[2].querySelector('.escwho')?.textContent).toBe('member-north-hall-c3')
    expect(escRows[2].querySelector('.escwhy')?.textContent).toBe(ISSUE_483_SENTENCE)
    expect(escRows[2].textContent).toContain('waiting 22m')
    const holder2 = escRows[2].querySelector('.escholder')?.textContent ?? ''
    expect(holder2).toContain(`follow-up held by ${OTHER_SEAT}`)
    expect(holder2).not.toContain('held by you')
    expect(holder2).toContain('basis card_assignee')
    expect(holder2).toContain('held 15m')
    expect(holder2).toContain('ack due in 15m')

    expect(escRows[3].classList.contains('high')).toBe(false)
    expect(escRows[3].querySelector('.esckick')?.textContent).toBe('unreached')
    expect(escRows[3].querySelector('.escwho')?.textContent).toBe('member-north-hall-d4')
    expect(escRows[3].querySelector('.escwhy')?.textContent).toBe(ISSUE_483_SENTENCE)
    expect(escRows[3].textContent).toContain('waiting 14m')
    const holder3 = escRows[3].querySelector('.escholder')?.textContent ?? ''
    expect(holder3).toBe('nobody holds this follow-up now')
    expect(holder3).not.toContain(NOTICE_OWNER)

    // JB-6: Cross-surface linkage — all 4 Escalations tasks match Dispatch follow_ups in order
    const dispatch = container.querySelector('section.dispatch') as HTMLElement
    const [myFollowUp, unheldFollowUp, otherFollowUp, unwrittenFollowUp] = followUpRows(dispatch)
    expect(myFollowUp.textContent).toContain(TASK_MINE)
    expect(myFollowUp.textContent).toContain(NOTICE_ID)
    expect(myFollowUp.textContent).toContain(`→ ${SEAT.handle}`)
    expect(unheldFollowUp.textContent).toContain(TASK_UNHELD)
    expect(unheldFollowUp.textContent).toContain('nobody holds it now')
    expect(otherFollowUp.textContent).toContain(TASK_OTHER)
    expect(otherFollowUp.textContent).toContain(`→ ${OTHER_SEAT}`)
    expect(unwrittenFollowUp.textContent).toContain(TASK_UNWRITTEN)
    expect(unwrittenFollowUp.textContent).toContain('nobody holds it now')

    // Drive the real ResolveAct ceremony on TASK_MINE through <ConsoleShell />
    const reasonInput = escalations.querySelector(`#walk-${TASK_MINE}`) as HTMLInputElement
    const closeBtn = escalations.querySelector(`#close-${TASK_MINE}`) as HTMLButtonElement
    expect(closeBtn.disabled).toBe(true)

    fireEvent.change(reasonInput, {
      target: { value: 'Spoke in person at North Hall desk and confirmed stairwell detour.' },
    })
    expect(closeBtn.disabled).toBe(false)

    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    fireEvent.pointerDown(closeBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })

    const resolvePosts = calls.filter((c) => c.method === 'POST')
    expect(resolvePosts).toHaveLength(1)
    expect(resolvePosts[0].url).toBe(`/api/console/escalations/${TASK_MINE}/resolve`)
    expect(JSON.parse(resolvePosts[0].body!)).toEqual({
      reason: 'Spoke in person at North Hall desk and confirmed stairwell detour.',
    })
    expect(resolvePosts[0].body!).not.toContain(SEAT.handle)

    // Re-read removed TASK_MINE while leaving the other 3 tasks open
    expect(escalations.querySelector(`#esc-who-${TASK_MINE}`)).toBeNull()
    expect(escalations.textContent).toContain('3 unreached · a named human is owed')
    expect(escalations.querySelector(`#esc-who-${TASK_UNHELD}`)).toBeTruthy()
    expect(escalations.querySelector(`#esc-who-${TASK_OTHER}`)).toBeTruthy()
    expect(escalations.querySelector(`#esc-who-${TASK_UNWRITTEN}`)).toBeTruthy()
  })

  it('surfaces an unreached person honestly when notice context is unreadable (notice_owner_ref null)', async () => {
    const noContext: WireEscalation = {
      ...journeyBEscalations()[0],
      notice_owner_ref: null,
      notice_urgency: null,
      notice_harm_correction: null,
      notice_state: null,
    }
    const { container } = await mountConsoleShell({
      escalations: { escalations: [noContext] },
    })
    assertNoPanelAdmissions(container)

    const escalations = container.querySelector('section.escalations') as HTMLElement
    expect(escalations.querySelector('.escwho')?.textContent).toBe('member-north-hall-a1')
    expect(escalations.querySelector('.escwhy')?.textContent).toBe(ISSUE_483_SENTENCE)
    expect(escalations.textContent).toContain('this notice’s context is not readable from this seat')
    expect(escalations.textContent).not.toContain('notice owned by')
  })
})

describe('JB-7 · Accessibility (axe-core WCAG 2.2 AA) on populated Journey B <ConsoleShell />', () => {
  it('passes WCAG 2.2 AA with zero violations across CaseRoom, Dispatch, and Escalations', async () => {
    const { container } = await mountConsoleShell()
    assertNoPanelAdmissions(container)

    // Prove axe is scanning a populated interactive surface (non-vacuous)
    expect(container.querySelectorAll('button, input, select').length).toBeGreaterThan(5)

    // Full shell WCAG 2.2 AA check (includes CaseRoom, Dispatch, Escalations, rail, masthead)
    await assertWcag22AaClean(container, 'JourneyB ConsoleShell')

    // Per-surface WCAG 2.2 AA checks on interactive Journey B surfaces (each asserts passes > 0)
    const caseroom = container.querySelector('section.caseroom') as HTMLElement
    const dispatch = container.querySelector('section.dispatch') as HTMLElement
    const escalations = container.querySelector('section.escalations') as HTMLElement
    await assertWcag22AaClean(dispatch, 'Dispatch')
    await assertWcag22AaClean(escalations, 'Escalations')

    // Read-only `dispatch_expired` CaseRoom has no form controls by JB-2 (so under jsdom
    // only `color-contrast` applies under WCAG 2.2 AA tags and reports incomplete); verify
    // zero violations plus semantic structure and unhidden delivery honesty text.
    const caseroomAxe = await axe.run(caseroom, {
      runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
      resultTypes: ['violations', 'incomplete', 'passes'],
    })
    expect(caseroomAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    expect(caseroom.querySelector('article h3')?.textContent).toBe('Notice')
    expect(caseroom.querySelectorAll('[aria-hidden="true"], [hidden]')).toHaveLength(0)

    // Follow-up rows keep every holder fact exposed to assistive technology
    for (const row of followUpRows(dispatch)) {
      expect(row.querySelectorAll('[aria-hidden="true"], [hidden]')).toHaveLength(0)
      const kickerText = row.querySelector('.esckick')?.textContent ?? ''
      expect(within(row as HTMLElement).getByText(kickerText)).toBeTruthy()
    }

    // Row-scoped accessible naming on Escalations and Dispatch controls
    const walkInput = escalations.querySelector(`#walk-${TASK_MINE}`)!
    expect(walkInput.getAttribute('aria-labelledby')).toContain(`esc-who-${TASK_MINE}`)
    expect(walkInput.getAttribute('aria-describedby')).toContain(`esc-meta-${TASK_MINE}`)

    const ackButton = dispatch.querySelector(`#ack-page-${PAGE_FRESH}`)!
    expect(ackButton.getAttribute('aria-labelledby')).toContain(`page-who-${PAGE_FRESH}`)
    expect(ackButton.getAttribute('aria-labelledby')).toContain(`page-subject-${PAGE_FRESH}`)
  })
})

describe('JB-8 · Adversarial negative controls (kill-table verification)', () => {
  it('fails if attempted send (gateway_accepted) is conflated with confirmed reach', () => {
    const conflated = document.createElement('section')
    conflated.innerHTML = `
      <div class="entry confirmed">
        <span class="said">5 on SMS</span>
        <span class="prov">gateway_accepted · a first-party receipt · the one rung that is a read</span>
      </div>
    `
    expect(() =>
      assertDeliveryHonestyDistinction(conflated, {
        confirmedStates: ['confirmed_read'],
        presumedStates: ['gateway_accepted'],
      }),
    ).toThrow()

    const missingSignal = document.createElement('section')
    missingSignal.innerHTML = `
      <div class="entry presumed">
        <span class="said">5 on SMS</span>
        <span class="prov"><b>presumed</b> · the wire proves gateway_accepted, no more — never a read</span>
      </div>
    `
    expect(() =>
      assertDeliveryHonestyDistinction(missingSignal, {
        confirmedStates: [],
        presumedStates: ['gateway_accepted'],
      }),
    ).toThrow()
  })

  it('fails if Dispatch hides held_by or misattributes an unheld follow-up', () => {
    const hiddenHolder = document.createElement('div')
    hiddenHolder.className = 'esc'
    hiddenHolder.innerHTML = `
      <div class="esckick">follow-up · held by you</div>
      <div class="escmeta">notice ${NOTICE_ID} · task ${TASK_OTHER} → ${OTHER_SEAT} · closed from the escalations list</div>
    `
    expect(() =>
      assertFollowUpHolderState(hiddenHolder, {
        kicker: 'follow-up',
        holder: OTHER_SEAT,
        taskId: TASK_OTHER,
      }),
    ).toThrow()

    const phantomHolder = document.createElement('div')
    phantomHolder.className = 'esc'
    phantomHolder.innerHTML = `
      <div class="esckick">follow-up · nobody holds it now</div>
      <div class="escmeta">notice ${NOTICE_ID} · task ${TASK_UNHELD} → phantom-seat · listed here until a seat holds it · closed from the escalations list</div>
    `
    expect(() =>
      assertFollowUpHolderState(phantomHolder, {
        kicker: 'follow-up · nobody holds it now',
        holder: null,
        taskId: TASK_UNHELD,
      }),
    ).toThrow()
  })

  it('fails assertNoPanelAdmissions on multi-child panel refusals and rail read failures', () => {
    const withEscRefused = document.createElement('main')
    withEscRefused.innerHTML = `
      <aside class="rail"><div class="kv"><span class="k">Sends</span><span class="v seal">open</span></div></aside>
      <p class="escrefused" role="status"><b>the dispatch lane could not be read</b> — the read failed (500)</p>
    `
    expect(() => assertNoPanelAdmissions(withEscRefused)).toThrow()

    const withNoCase = document.createElement('main')
    withNoCase.innerHTML = `
      <aside class="rail"><div class="kv"><span class="k">Sends</span><span class="v seal">open</span></div></aside>
      <div class="who"><b>✕ no case</b> — the read failed (404)</div>
    `
    expect(() => assertNoPanelAdmissions(withNoCase)).toThrow()

    const withUnreadRail = document.createElement('main')
    withUnreadRail.innerHTML = `
      <aside class="rail"><div class="kv"><span class="k">Sends</span><span class="v warn">could not read</span></div></aside>
    `
    expect(() => assertNoPanelAdmissions(withUnreadRail)).toThrow()
  })

  it('fails the WCAG 2.2 AA gate when accessibility defects are injected', async () => {
    const broken = document.createElement('main')
    broken.innerHTML = `
      <section aria-label="Broken control">
        <input type="text" />
        <button type="button"></button>
      </section>
    `
    document.body.appendChild(broken)
    try {
      const result = await axe.run(broken, {
        runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
        resultTypes: ['violations'],
      })
      const ids = result.violations.map((v) => v.id)
      expect(ids).toContain('label')
      expect(ids).toContain('button-name')
    } finally {
      broken.remove()
    }
  })
})
