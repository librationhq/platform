// THE ATTACKER'S CASE AGAINST issue 941, SLICE 0, ROUND ONE — "a pending act
// survives a panel's re-read: one hold sends one request".
//
// The change keeps which of her acts are in flight (and, as before, her typed
// words) in `session.ts::useSeatMemory`, which its comments and description
// call the seat's PAGE memory, lost on a reload. It is held in a `useRef` of
// the console's shell, so it lives as long as the SHELL is mounted, not as
// long as the page. Inside one page the shell unmounts whenever she leaves the
// console's route: the standing safety line's own link ("Is this an
// emergency?") does exactly that, by `router.navigate({ to: '/emergency-help' })`
// (`SafetyLine.tsx::StandingHelpEnhancement`), and the browser's Back brings
// the console back as a new shell. Her request is still on the wire (nothing
// was reloaded), and the new shell knows nothing of it.
//
// It drives the PRODUCTION router and shell, as `ConsolePending.test.tsx`
// does, with `fetch` answered by hand: an act's POST is held open until the
// case answers it, so the state is held by construction, never by speed.
//
// An OPEN defect is `it.fails` (vitest's expected-failure form: the case
// passes only while its assertion fails, and fails the day the defect is
// cured), with the two mark lines in the comment above it.
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { CardNotice } from './CaseRoom'
import type { DispatchAssignment, DispatchPage, OpenDispatch } from './Dispatch'
import type { Escalation } from './Escalations'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import type { Quarantined } from './Quarantine'
import { router } from '../router'

const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const LIVE_NOTICE = 'aaaaaaaa-0000-4000-8000-000000000002'
const TASK_A = 'bbbbbbbb-0000-4000-8000-000000000001'
const STALE_A = 'bbbbbbbb-0000-4000-8000-000000000011'
const QID = 'cccccccc-0000-4000-8000-000000000001'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'

const ACK = `/api/console/pages/${PAGE}/acknowledge`
const ATTEMPT = `/api/console/cards/${CARD}/contact-attempted`
/** What a named human tried, in her words (fictional). */
const TRIED = 'rang back from the campus desk; no answer'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

// ── the world: one card, every acting panel standing ────────────────────

function escalation(): Escalation {
  return {
    task_id: TASK_A, member_ref: 'esc-plain', notice_id: NOTICE, reason: 'unreached_timeout',
    high_need: false, opened_at: '2026-08-11T14:31:00.000Z',
    notice_owner_ref: 'ops-lead', notice_urgency: 'urgent',
    notice_harm_correction: false, notice_state: 'notice_active',
  }
}
function quarantined(): Quarantined {
  return {
    quarantine_id: QID, reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-08-14T09:00:00.000Z', source: 'spine.intake_overflow',
    readmittable: true, claimed_channel: 'member_sms', claimed_tier: 'unverified',
    claimed_lane: 'normal',
  }
}
function lane(): OpenDispatch {
  const page: DispatchPage = {
    page_id: PAGE, subject_kind: 'escalation_task',
    subject_id: 'ffffffff-0000-4000-8000-000000000001', card_id: CARD,
    contact_ref: 'oncall-night', channel: 'seam',
    sent_at: '2026-08-11T12:00:00.000Z', ack_deadline: '2026-08-11T12:30:00.000Z',
    stale_sealed_at: null, manual_required_at: '2026-08-11T12:30:00.000Z',
  }
  const theirs: DispatchAssignment = {
    assignment_id: ASSIGNMENT, card_id: CARD, assignee_ref: 'facilities-day',
    assigned_at: '2026-08-11T12:00:00.000Z', ack_deadline: '2026-08-11T12:30:00.000Z',
  }
  return { pages: [page], assignments: [theirs] } as OpenDispatch
}
function draftNotice(): CardNotice {
  return {
    notice_id: NOTICE, state: 'draft', owner_ref: 'ops-lead', urgency: 'urgent',
    harm_correction: false, expiry: '2026-08-14T20:00:00.000Z', approval: null,
    recipient_count: 143, deliveries: [], confession: null,
    words: {
      source: 'notice_columns',
      body: 'Campus notice about Cadwell Commons. Use the Hargrove Hall entrance '
        + 'until this is cleared. If this is an emergency, call 911. — Meridian Ridge College',
      refusal: null,
      instruction: 'Use the Hargrove Hall entrance until this is cleared.',
    },
  }
}
/** A texted emergency card at `contact_attempted`: the attempt is offered. */
function cardHolds(): CardHolds {
  return {
    card_id: CARD, overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' }],
    in_flight: [{ notice_id: LIVE_NOTICE, audience_idx: 1, state: 'notice_active' }],
    open_tasks: [{ task_id: STALE_A, kind: 'waiting_card', opened_at: '2026-08-11T12:00:00.000Z' }],
    correction_holds: [], rest_holds: [], sms_only: true, attempt_open: true,
  } as CardHolds
}

/** The wire: every read answers at once; every POST is logged and HELD
 *  open (her request is still out) for the rest of the case. */
function world() {
  const w = { posts: [] as string[] }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/whoami')) return Promise.resolve(json(DEAN))
    if (init?.method === 'POST') {
      w.posts.push(url)
      return new Promise<Response>(() => {})
    }
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [escalation()] }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [quarantined()] }))
    if (url.endsWith('/dispatch')) return Promise.resolve(json(lane()))
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({ rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }))
    }
    if (url.endsWith('/notices')) return Promise.resolve(json({ card_id: CARD, notices: [draftNotice()] }))
    if (url.endsWith('/holds')) return Promise.resolve(json(cardHolds()))
    if (url.endsWith('/late-disposition')) return Promise.resolve(json({ detail: 'no such card' }, 404))
    if (url.includes('/ledger')) {
      return Promise.resolve(json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0,
        first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
        unchecked: ['merkle', 'timestamp', 'coverage'] } }))
    }
    if (url.endsWith('/send-posture')) {
      return Promise.resolve(json({ sends_open: true, frozen_for_campus: false, thrown_by: null,
        reason: null, at: null, last_beat_at: null }))
    }
    return Promise.resolve(json({ detail: `this world serves no ${url}` }, 404))
  })
  return w
}
type World = ReturnType<typeof world>

async function open() {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(<RouterProvider router={router} />)
  await panelsStand(view.container)
  return view.container
}

/** Every acting panel has read and mounted its act forms. */
async function panelsStand(c: HTMLElement) {
  await waitFor(() => {
    for (const id of [`walk-${TASK_A}`, `put-${QID}`, 'assign-card', `why-${NOTICE}`,
                      `hold-attempt-${CARD}`]) {
      expect(c.querySelector(`[id="${id}"]`), id).toBeTruthy()
    }
    expect(c.querySelector('.freezebox .freezecover')).toBeTruthy()
  })
}

/** She leaves the console for the emergency guidance, by the navigation the
 *  standing safety line's link makes in the product, and comes back with the
 *  browser's Back. Nothing is reloaded: her request is still on the wire. */
async function toTheGuidanceAndBack(c: HTMLElement) {
  await act(async () => { await router.navigate({ to: '/emergency-help' }) })
  await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
  expect(c.querySelector('.console'), 'the console is still mounted').toBeNull()
  await act(async () => { router.history.back() })
  await panelsStand(c)
}

const ackHold = (c: HTMLElement) => [...c.querySelectorAll('.signhold')]
  .find((el) => el.textContent!.includes('Hold to acknowledge the page')) as HTMLButtonElement
const attemptBox = (c: HTMLElement) => c.querySelector(`[id="hold-attempt-${CARD}"]`) as HTMLInputElement
const attemptHold = (c: HTMLElement) =>
  attemptBox(c).closest('.escact')!.querySelector('.signhold') as HTMLButtonElement

/** Hold the control until its request has left. */
async function holdUntilSent(control: HTMLButtonElement, w: World, route: string) {
  const before = w.posts.length
  expect(control.disabled, 'the act is not armed').toBe(false)
  fireEvent.pointerDown(control)
  await waitFor(() => expect(w.posts.length).toBe(before + 1), { timeout: HOLD_MS * 3 })
  expect(w.posts[before]).toBe(route)
}

/** Every way she could try again: Enter, a click, a Space hold and a
 *  pointer hold, each held past the act's own clock. */
async function tryAgain(control: HTMLButtonElement) {
  fireEvent.keyDown(control, { key: 'Enter' })
  fireEvent.click(control)
  fireEvent.keyDown(control, { key: ' ' })
  fireEvent.pointerDown(control)
  await act(async () => { await new Promise((r) => setTimeout(r, 2 * HOLD_MS)) })
  fireEvent.pointerUp(control)
  fireEvent.keyUp(control, { key: ' ' })
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 941 slice 0, attack round one: the shell is not the page', () => {
  // FINDING OPEN. Fault: `web/src/console/session.ts::useSeatMemory` keeps the
  // marks in a `useRef` of `ConsoleShell`; a shell that unmounts and mounts
  // again inside the same page starts with none. Leaving the console's route
  // and coming back is such a remount, reached from the standing safety line.
  // OPEN, not blocking: main loses the same (each form's own `sending` and the
  // shell's words), so this change neither made it nor made it reachable; and
  // the server refuses a second acknowledgment of one page
  // (`paging.py::acknowledge_page`, `acked_at IS NULL`), so the second request
  // is refused, not sealed. Its description names a reload, and not this.
  // EXPECTED_FAILURE: #TBD-console-pending-act-outlives-the-shell (an act in flight, and her words, survive the console's shell unmounting and mounting again inside the same page)
  // EXPECTED_FAILURE_PATH: web/src/console/session.ts
  // EXPECTED_FAILURE_PATH: web/src/console/ConsoleShell.tsx
  it.fails('her page acknowledgment held and in flight, she opens the emergency guidance '
           + 'and comes back: the form is disarmed, and one more hold sends nothing', async () => {
    const w = world()
    const c = await open()
    await holdUntilSent(ackHold(c), w, ACK)
    expect(ackHold(c).disabled, 'the form that sent it is armed').toBe(true)
    await toTheGuidanceAndBack(c)
    await tryAgain(ackHold(c))
    expect(w.posts.filter((p) => p === ACK).length,
      'her acknowledgment sent twice in her name, though she made one').toBe(1)
    expect(ackHold(c).disabled, 'back at the console, her act still out: the hold is armed').toBe(true)
  }, 30000)

  // FINDING OPEN, the same fault, for a form that keeps her words: back at the
  // console her words are gone while the act they were typed for is still on
  // the wire. Retyped, they stand armed beside an act whose answer will never
  // reach this shell. Main loses them the same way.
  // EXPECTED_FAILURE: #TBD-console-pending-act-outlives-the-shell (an act in flight, and her words, survive the console's shell unmounting and mounting again inside the same page)
  // EXPECTED_FAILURE_PATH: web/src/console/session.ts
  // EXPECTED_FAILURE_PATH: web/src/console/ConsoleShell.tsx
  it.fails('her attempt to reach held and in flight, she opens the emergency guidance '
           + 'and comes back: her words are shown, disarmed', async () => {
    const w = world()
    const c = await open()
    fireEvent.change(attemptBox(c), { target: { value: TRIED } })
    await holdUntilSent(attemptHold(c), w, ATTEMPT)
    await toTheGuidanceAndBack(c)
    // never her words themselves in a failure message: only whether they stand
    expect(attemptBox(c).value === TRIED, 'her words for the act in flight are gone').toBe(true)
    expect(attemptBox(c).matches(':disabled'), 'her box can be edited while her act is out').toBe(true)
    expect(attemptHold(c).disabled, 'the hold is armed while her act is out').toBe(true)
  }, 30000)
})
