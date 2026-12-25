// HER TYPED WORDS AND THE ACTS THEY WERE TYPED FOR — issue 534, round three.
//
// Round two kept a draft in the page's memory so a session that ends does not
// lose it. The rule this file holds: a draft exists to survive a REFUSAL (any
// answer that leaves the act undone, a 401 and the sign-in after it included);
// it never survives the act it was typed for. Failure modes 26 to 34 of the
// change's list, each case named after the mode it witnesses.
//
// Everything drives the PRODUCTION router and shell, with `fetch` answered by
// one hand-written world that mounts every act form the console has at once.
//
// WHICH FORMS, AND WHERE THIS IS A LIST. The census case below DERIVES the
// forms that keep a draft from what the shell mounts: it types into every box
// in the room, ends the session, signs the same seat in again, and reads which
// boxes came back. The table `FORMS` is the list of drivers (how to press each
// form's act); the census fails when a box the shell mounts is in no entry,
// when a box that keeps her words has no driver, or when a driver names a box
// that does not keep them. What the census cannot see is a form the world
// below does not mount (a panel added with a read this world does not serve);
// for that, `test_console_design.py` fails when a console surface gains a
// `useDraft` whose setter is not handed to that component's `useAct`.
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { CardNotice } from './CaseRoom'
import { FREEZE_HOLD_MS } from './ConsoleShell'
import type { DispatchAssignment, DispatchPage, OpenDispatch } from './Dispatch'
import type { Escalation } from './Escalations'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import type { Quarantined } from './Quarantine'
import { router } from '../router'
import { fullHold, testClock } from '../testClock.fixture'

testClock()

const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const LEAD = {
  operator_id: '00000000-0000-4000-8000-0000000000bb',
  handle: 'ops-lead',
  display_name: 'Ops Lead',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Ops Lead',
}
const SEAM = 'this seat has no witnessed session — an operator must sign in. '
  + 'This refusal does not say whether a session was absent, expired, or forged, deliberately.'
/** A refusal that is not a session end: the server's own sentence (fictional). */
const COLLEAGUE = 'a colleague already answered this one a moment ago'

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const WO_LINKED = 'eeeeeeee-0000-4000-8000-000000000077'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const LIVE_NOTICE = 'aaaaaaaa-0000-4000-8000-000000000002'
const TASK_A = 'bbbbbbbb-0000-4000-8000-000000000001'
const TASK_C = 'bbbbbbbb-0000-4000-8000-000000000003'
const STALE_A = 'bbbbbbbb-0000-4000-8000-000000000011'
const STALE_B = 'bbbbbbbb-0000-4000-8000-000000000012'
const QID = 'cccccccc-0000-4000-8000-000000000001'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

// ── the world: one card, every act form the console has ─────────────────

const OPEN_POSTURE = {
  sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null,
  at: null, last_beat_at: null,
}
const FROZEN_POSTURE = {
  sends_open: false, frozen_for_campus: true, thrown_by: 'ops-lead',
  reason: 'a burst main in Cadwell Commons', at: '2026-09-28T00:00:00Z',
  last_beat_at: null,
}

function escalation(task_id: string, member_ref: string): Escalation {
  return {
    task_id, member_ref, notice_id: NOTICE, reason: 'unreached_timeout',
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
  // assigned to a seat that is not Dean's, so the on-behalf close is offered
  const assignment: DispatchAssignment = {
    assignment_id: ASSIGNMENT, card_id: CARD, assignee_ref: 'facilities-day',
    assigned_at: '2026-08-11T12:00:00.000Z', ack_deadline: '2026-08-11T12:30:00.000Z',
  }
  return {
    pages: [page], assignments: [assignment], follow_ups: [],
  } as OpenDispatch
}
/** A notice awaiting its signature: both the sign and the refuse are offered. */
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
/** A texted emergency card at `contact_attempted`: the attempt is offered
 *  again beside the handoff; one audience still owed (slot 0), one with a
 *  live notice (slot 1), and open clocks. */
function cardHolds(tasks: string[] = [STALE_A]): CardHolds {
  return {
    card_id: CARD, overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' },
               { audience_idx: 1, status: 'unserved' }],
    in_flight: [{ notice_id: LIVE_NOTICE, audience_idx: 1, state: 'notice_active' }],
    open_tasks: tasks.map((task_id) => ({
      task_id, kind: 'waiting_card', opened_at: '2026-08-11T12:00:00.000Z' })),
    correction_holds: [], rest_holds: [], sms_only: true, attempt_open: true,
  } as CardHolds
}

type Answer = Response | [unknown, number]

/** The wire. Reads answer from `w.reads` (mutable mid-test); every POST is
 *  logged and answered by `w.answer`; the seam answers 401 while `w.ended`. */
function world() {
  const w = {
    who: DEAN,
    ended: false,
    reads: {
      escalations: [escalation(TASK_A, 'esc-plain')],
      quarantined: [quarantined()],
      dispatch: lane(),
      notices: [draftNotice()],
      holds: cardHolds(),
      holdsFail: 0,
      posture: OPEN_POSTURE as typeof OPEN_POSTURE | typeof FROZEN_POSTURE,
    },
    answer: (_url: string): Answer => [{}, 200],
    posts: [] as Array<{ url: string; body: string }>,
    /** When set, the seam's answer comes from here (a test may hold it). */
    seam: null as null | (() => Promise<Response>),
    /** When true, the next holds read is held here until the test answers it. */
    holdHolds: false,
    heldHolds: [] as Array<(r: Response) => void>,
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/login')) {
      const { handle } = JSON.parse(String(init?.body)) as { handle: string }
      w.ended = false
      w.who = handle === LEAD.handle ? LEAD : DEAN
      return Promise.resolve(json(w.who))
    }
    if (url.endsWith('/session/whoami')) {
      if (w.seam) return w.seam()
      return Promise.resolve(w.ended ? json({ detail: SEAM }, 401) : json(w.who))
    }
    if (init?.method === 'POST') {
      w.posts.push({ url, body: String(init.body) })
      const a = w.answer(url)
      return Promise.resolve(a instanceof Response ? a : json(a[0], a[1]))
    }
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: w.reads.escalations }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: w.reads.quarantined }))
    if (url.endsWith('/dispatch')) return Promise.resolve(json(w.reads.dispatch))
    if (url.endsWith('/oncall/roster')) return Promise.resolve(json({ revision: null, primary: null, backup: null }))
    if (url.endsWith('/pages/manual-required')) return Promise.resolve(json({ pages: [], prompt: 'No manual path needed.' }))
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({ rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }))
    }
    if (url.endsWith('/notices')) return Promise.resolve(json({ card_id: CARD, notices: w.reads.notices }))
    if (url.endsWith('/holds')) {
      if (w.holdHolds) {
        w.holdHolds = false
        return new Promise<Response>((yes) => { w.heldHolds.push(yes) })
      }
      if (w.reads.holdsFail > 0) {
        w.reads.holdsFail -= 1
        return Promise.resolve(json({ detail: 'the holds read failed' }, 500))
      }
      return Promise.resolve(json(w.reads.holds))
    }
    if (url.endsWith('/late-disposition')) {
      return Promise.resolve(json({
        card_id: CARD,
        base: 'active',
        applicable: true,
        holds: w.reads.holds,
        audiences: [],
        work_orders: [{
          wo_id: WO_LINKED,
          state: 'linked',
          created_at: '2026-09-28T00:00:00Z',
          local_close_causes: [],
          abandoned: false,
          foreign_provenance: 'unknown',
        }],
        last_inch: [],
        capabilities: {
          finalizer: 'unavailable',
          reporter_return: 'unavailable',
          appeal: 'report_door',
          late_proof: 'not_evaluated',
          acceptance_transfer: 'unavailable',
          same_human_evaluation: 'not_evaluated',
        },
      }))
    }
    if (url.includes('/ledger')) {
      return Promise.resolve(json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0,
        first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
        unchecked: ['merkle', 'timestamp', 'coverage'] } }))
    }
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(json({
        active: false, campus_wide_active: false, automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      }))
    }
    if (url.endsWith('/send-posture')) return Promise.resolve(json(w.reads.posture))
    return Promise.resolve(json({ detail: `this world serves no ${url}` }, 404))
  })
  return w
}

async function open() {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(<RouterProvider router={router} />)
  await panelsStand(view.container)
  return view
}

/** Every panel of the world has read and mounted its act forms. */
async function panelsStand(c: HTMLElement) {
  await waitFor(() => {
    for (const id of [`walk-${TASK_A}`, `put-${QID}`, 'assign-card', `why-${NOTICE}`,
                      `hold-attempt-${CARD}`]) {
      expect(c.querySelector(`[id="${id}"]`), id).toBeTruthy()
    }
    expect(c.querySelector('[id$="-cwa-wo-select"]'), 'cwa-wo-select').toBeTruthy()
    expect(c.querySelector('.freezebox .freezecover')).toBeTruthy()
  })
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent

function signIn(handle: string) {
  fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
}

/** The session ends while she works (found by the tab's look), and `who`
 *  signs in again; the room stands again under that seat. */
async function endAndSignIn(c: HTMLElement, w: ReturnType<typeof world>, who = DEAN) {
  w.ended = true
  await act(async () => { window.dispatchEvent(new Event('focus')) })
  await screen.findByRole('alert')
  signIn(who.handle)
  await waitFor(() => expect(masthead(c)).toBe(who.seat))
  await panelsStand(c)
}

type Box = HTMLInputElement | HTMLSelectElement
const box = (c: HTMLElement, id: string) =>
  (id.startsWith('cwa-')
    ? c.querySelector(`[id$="-${id}"]`)
    : c.querySelector(`[id="${id}"]`)) as Box | null
/** Every box in the room that a person types into or chooses in. */
const boxes = (c: HTMLElement) =>
  [...c.querySelectorAll('.room input, .room select, .room textarea')]
    .filter((el) => !el.closest('.signin')) as Box[]

function set(el: Box, value: string) {
  fireEvent.change(el, { target: { value } })
}

// ── the drivers: how each form that keeps a draft is filled and pressed ──

type Form = {
  name: string
  /** Its boxes that keep her words, in the order they are filled, with what
   *  is put in each. The first one is always on screen while the form is. */
  words: Array<[string, string]>
  /** The act's route, as the POST is logged. */
  route: string
  ms: number
  /** Whatever must be done before its boxes are on screen. */
  uncover?: (c: HTMLElement) => void
  /** The form's own element, found from its first box. */
  scope: (first: Element) => Element
}

const lifted = (c: HTMLElement) => {
  const cover = c.querySelector('.freezebox .freezecover') as HTMLElement | null
  if (cover) fireEvent.click(cover)
}
const escact = (el: Element) => el.closest('.escact')!
const theact = (el: Element) => el.closest('.theact')!

const FORMS: Form[] = [
  { name: 'the freeze switch', words: [['freeze-reason', 'a burst main in Cadwell Commons']],
    route: '/api/console/send-posture/freeze', ms: FREEZE_HOLD_MS, uncover: lifted,
    scope: (el) => el.closest('.freezebox')! },
  { name: 'the case room signature', words: [[`why-${NOTICE}`, 'the outage is real; the entrance is open']],
    route: `/api/console/notices/${NOTICE}/approve`, ms: HOLD_MS, scope: theact },
  { name: 'the case room refusal', words: [[`no-${NOTICE}`, 'the entrance named is closed too']],
    route: `/api/console/notices/${NOTICE}/reject`, ms: HOLD_MS, scope: theact },
  { name: 'the last inch close', words: [[`walk-${TASK_A}`, 'walked to the room; she answered the door']],
    route: `/api/console/escalations/${TASK_A}/resolve`, ms: HOLD_MS, scope: escact },
  { name: 'the re-admission', words: [[`put-${QID}`, 'the row is a real report; it goes back to intake']],
    route: `/api/console/quarantine/${QID}/readmit`, ms: HOLD_MS, scope: escact },
  { name: 'the manual path', words: [[`manual-outcome-${PAGE}`, 'reached'], [`manual-reached-${PAGE}`, 'desk-log-17']],
    route: `/api/console/pages/${PAGE}/manual-fallback`, ms: HOLD_MS, scope: escact },
  { name: 'the on-behalf close', words: [[`behalf-${ASSIGNMENT}`, 'the day seat is off shift; I took it']],
    route: `/api/console/assignments/${ASSIGNMENT}/acknowledge-on-behalf`, ms: HOLD_MS, scope: escact },
  { name: 'the reassignment',
    words: [[`reseat-${ASSIGNMENT}`, 'facilities-night'], [`rewhy-${ASSIGNMENT}`, 'the day seat went home']],
    route: `/api/console/assignments/${ASSIGNMENT}/reassign`, ms: HOLD_MS, scope: escact },
  { name: 'the assign form', words: [['assign-card', CARD], ['assign-seat', 'facilities-night']],
    route: `/api/console/cards/${CARD}/assign`, ms: HOLD_MS, scope: escact },
  { name: 'the attempt to reach', words: [[`hold-attempt-${CARD}`, 'rang back from the campus desk; no answer']],
    route: `/api/console/cards/${CARD}/contact-attempted`, ms: HOLD_MS, scope: escact },
  { name: 'the handoff', words: [[`hold-overlay-${CARD}`, 'she was on the line with the dispatcher']],
    route: `/api/console/cards/${CARD}/handoff-confirmed`, ms: HOLD_MS, scope: escact },
  { name: 'the discharge', words: [[`hold-aud-${CARD}-0`, 'these residents moved out last week']],
    route: `/api/console/cards/${CARD}/audiences/0/discharge`, ms: HOLD_MS, scope: escact },
  { name: 'the notice resolve', words: [[`hold-notice-${LIVE_NOTICE}`, 'the water is back on']],
    route: `/api/console/notices/${LIVE_NOTICE}/resolve`, ms: HOLD_MS, scope: escact },
  { name: 'the clock answer', words: [[`hold-task-${STALE_A}`, 'called the hall office; on its way']],
    route: `/api/console/stale/${STALE_A}/resolve`, ms: HOLD_MS, scope: escact },
  { name: 'triage ratification',
    words: [
      ['cwa-ratify-class', 'access.vertical_transport'],
      ['cwa-ratify-entity', 'bldg-aspen-hall'],
      ['cwa-ratify-urgency', 'urgent'],
      ['cwa-ratify-safety', 'yes'],
      ['cwa-ratify-reason', 'confirmed elevator outage on site'],
    ],
    route: `/api/console/cards/${CARD}/ratify`, ms: HOLD_MS, scope: escact },
  { name: 'manual route override',
    words: [
      ['cwa-route-owner', 'facilities-night'],
      ['cwa-route-reason', 'rota gap covered by night desk'],
    ],
    route: `/api/console/cards/${CARD}/route`, ms: HOLD_MS, scope: escact },
  { name: 'not-campus disposition',
    words: [['cwa-not-campus-reason', 'municipal sidewalk outside campus']],
    route: `/api/console/cards/${CARD}/not-campus`, ms: HOLD_MS, scope: escact },
  { name: 'verification attestation',
    words: [
      ['cwa-attest-code', 'pre_service_no_person_yet'],
      ['cwa-attest-evidence', 'door latch tested with maintenance'],
      ['cwa-attest-override', 'no reporter reachable in 72h'],
    ],
    route: `/api/console/cards/${CARD}/attest-verification`, ms: HOLD_MS, scope: escact },
  { name: 'reporter ride-back approval',
    words: [['cwa-ride-back-reason', 'repair done; ask reporter to confirm']],
    route: `/api/console/cards/${CARD}/ride-back`, ms: HOLD_MS, scope: escact },
  { name: 'work-order closure',
    words: [
      ['cwa-wo-select', WO_LINKED],
      ['cwa-wo-cause', 'done'],
      ['cwa-wo-note', 'work verified complete on site'],
    ],
    route: `/api/console/work-orders/${WO_LINKED}/close`, ms: HOLD_MS, scope: escact },
]

/** Boxes the shell mounts that hold no words of hers for an act: numbers
 *  with a ruled default, which go back to that default, and the ledger's
 *  as-recorded cutoff, which asks a read and takes no act. Named, so the
 *  census can tell a box nobody classified from one deliberately not kept. */
const NOT_KEPT = [`remins-${ASSIGNMENT}`, 'assign-mins', 'the ledger cutoff']

/** A box's name in the census: its id, except the ledger's cutoff and
 *  useId-scoped CardWorkActions controls. */
const named = (el: Box) => {
  if (el.closest('form.ledger-cutoff')) return 'the ledger cutoff'
  const cwaMatch = el.id.match(/-(cwa-[a-z-]+)$/)
  return cwaMatch ? cwaMatch[1] : el.id
}

function fill(c: HTMLElement, f: Form) {
  f.uncover?.(c)
  for (const [id, value] of f.words) set(box(c, id)!, value)
}
function button(c: HTMLElement, f: Form) {
  return f.scope(box(c, f.words[0][0])!).querySelector('.signhold') as HTMLButtonElement
}
async function press(c: HTMLElement, f: Form, w: ReturnType<typeof world>) {
  const before = w.posts.length
  fireEvent.pointerDown(button(c, f))
  await fullHold(f.ms)
  await waitFor(() => expect(w.posts.length).toBe(before + 1))
  expect(w.posts[before].url).toBe(f.route)
}
/** What each of the form's boxes holds now (absent: null). */
const held = (c: HTMLElement, f: Form) => f.words.map(([id]) => box(c, id)?.value ?? null)
const typed = (f: Form) => f.words.map(([, value]) => value)

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 534 r3 — which forms keep her words (derived from the shell)', () => {
  it('every box the shell mounts is classified, and the boxes that come back '
     + 'after a sign-in are exactly the boxes the drivers below press', async () => {
    const w = world()
    const view = await open()
    const c = view.container
    lifted(c)
    // Type into every box the room shows. Choosing an outcome mounts a
    // further box, so go round until nothing new appears.
    const filled = new Map<string, string>()
    for (let round = 0; round < 4; round += 1) {
      for (const el of boxes(c)) {
        if (filled.has(named(el))) continue
        expect(named(el), 'a box with no id cannot be classified').not.toBe('')
        const value = el instanceof HTMLSelectElement
          ? [...el.options].map((o) => o.value).filter(Boolean).pop()!
          : el.type === 'number' ? '45'
          : `words typed into ${el.id}`
        // a choice the driver table names is made the way the driver makes it
        const driven = FORMS.flatMap((f) => f.words).find(([id]) => id === el.id)
        set(el, driven ? driven[1] : value)
        filled.set(named(el), driven ? driven[1] : value)
      }
    }
    const classified = [...FORMS.flatMap((f) => f.words.map(([id]) => id)), ...NOT_KEPT]
    expect([...filled.keys()].filter((id) => !classified.includes(id)),
      'a box the shell mounts that no driver presses and nothing names as not kept').toEqual([])
    expect(classified.filter((id) => !filled.has(id)),
      'a driver names a box the shell does not mount').toEqual([])

    await endAndSignIn(c, w)
    lifted(c)
    const now = new Map(boxes(c).map((el) => [named(el), el.value]))
    const kept = [...filled].filter(([id, value]) => now.get(id) === value).map(([id]) => id)
    expect(kept.sort(), 'the boxes that keep her words across a session end are not the ones '
      + 'the drivers press').toEqual(FORMS.flatMap((f) => f.words.map(([id]) => id)).sort())
    expect(w.posts).toEqual([])
  }, 30000)
})

describe('issue 534 r3 — a draft never survives the act it was typed for (modes 26, 27)', () => {
  it.each(FORMS.map((f) => [f.name, f] as const))(
    '%s: after its act succeeds and the panel has read again, its boxes are empty '
    + 'and its button is not armed, and they stay empty after a sign-in', async (_n, f) => {
      const w = world()
      // The world keeps offering the act after it lands (as a texted card
      // offers the attempt again): whatever the next read says, the words
      // just sealed must not come back as unsent.
      w.answer = (url) => url.endsWith('/readmit') ? [{ disposition: 'admitted' }, 200]
        : url.endsWith('/freeze') ? [OPEN_POSTURE, 200] : [{}, 200]
      const view = await open()
      const c = view.container
      fill(c, f)
      expect(held(c, f)).toEqual(typed(f))
      await press(c, f, w)
      await panelsStand(c)
      f.uncover?.(c)
      await waitFor(() => expect(held(c, f)[0], `${f.name}: the words just sealed are back in its box`)
        .toBe(''))
      expect(held(c, f).filter((v) => v !== null && v !== ''), `${f.name}: a box still holds sealed words`)
        .toEqual([])
      expect(button(c, f).disabled, `${f.name}: the act is armed with nothing typed`).toBe(true)
      // the store itself was emptied, not only the box on screen
      await endAndSignIn(c, w)
      f.uncover?.(c)
      expect(held(c, f).filter((v) => v !== null && v !== ''),
        `${f.name}: sealed words come back from the page's memory after a sign-in`).toEqual([])
      expect(w.posts).toHaveLength(1)
    }, 30000)

  it.each(FORMS.map((f) => [f.name, f] as const))(
    '%s: refused 401, the same seat signs in again and her words are back, armed, '
    + 'and the act was sent once', async (_n, f) => {
      const w = world()
      w.answer = () => { w.ended = true; return [{ detail: SEAM }, 401] }
      const view = await open()
      const c = view.container
      fill(c, f)
      fireEvent.pointerDown(button(c, f))
      await fullHold(f.ms)
      await screen.findByRole('alert')
      signIn(DEAN.handle)
      await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
      await panelsStand(c)
      f.uncover?.(c)
      await waitFor(() => expect(held(c, f), `${f.name}: her words were lost to a refusal`)
        .toEqual(typed(f)))
      expect(button(c, f).disabled).toBe(false)
      expect(w.posts.map((p) => p.url)).toEqual([f.route])
    }, 30000)

  it.each(FORMS.map((f) => [f.name, f] as const))(
    '%s: refused for another reason (409), her words stay beside the server\'s '
    + 'sentence, and survive a later session end', async (_n, f) => {
      const w = world()
      w.answer = () => [{ detail: COLLEAGUE }, 409]
      const view = await open()
      const c = view.container
      fill(c, f)
      await press(c, f, w)
      await waitFor(() => expect(f.scope(box(c, f.words[0][0])!).textContent).toContain(COLLEAGUE))
      expect(held(c, f), `${f.name}: a refusal emptied her words`).toEqual(typed(f))
      await endAndSignIn(c, w)
      f.uncover?.(c)
      await waitFor(() => expect(held(c, f)).toEqual(typed(f)))
    }, 30000)
})

describe('issue 534 r3 — keys, partial answers and items that go (modes 28 to 31)', () => {
  it('mode 28: one clock answered does not empty the words typed for another '
     + 'clock on the same card', async () => {
    const w = world()
    w.reads.holds = cardHolds([STALE_A, STALE_B])
    const view = await open()
    const c = view.container
    await waitFor(() => expect(box(c, `hold-task-${STALE_B}`)).toBeTruthy())
    set(box(c, `hold-task-${STALE_B}`)!, 'left a message with the hall office')
    const answered = FORMS.find((f) => f.name === 'the clock answer')!
    fill(c, answered)
    // the read after the act is held, so every row unmounts while it reads
    // again and the other clock's box is mounted afresh from the store
    w.holdHolds = true
    await press(c, answered, w)
    await waitFor(() => expect(w.heldHolds).toHaveLength(1))
    await waitFor(() => expect(box(c, `hold-task-${STALE_B}`)).toBeNull())
    await act(async () => { w.heldHolds[0](json(w.reads.holds)) })
    await waitFor(() => expect(box(c, `hold-task-${STALE_A}`)?.value).toBe(''))
    expect(box(c, `hold-task-${STALE_B}`)!.value, 'the other clock lost her words')
      .toBe('left a message with the hall office')
  }, 30000)

  it('mode 29: words typed to stop every send, refused, do not come back under '
     + 'the lift when the campus was frozen meanwhile', async () => {
    const w = world()
    w.answer = () => { w.ended = true; return [{ detail: SEAM }, 401] }
    const view = await open()
    const c = view.container
    fill(c, FORMS[0])
    fireEvent.pointerDown(button(c, FORMS[0]))
    await fullHold(FREEZE_HOLD_MS)
    await screen.findByRole('alert')
    w.reads.posture = FROZEN_POSTURE
    signIn(DEAN.handle)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    lifted(c)
    expect(box(c, 'freeze-reason')!.value, 'the words to throw the switch stand under its lift')
      .toBe('')
    expect(button(c, FORMS[0]).disabled).toBe(true)
  }, 30000)

  it('mode 30: an attempt the server accepted, whose read after it failed, is '
     + 'not offered again as unsent', async () => {
    const w = world()
    const attempt = FORMS.find((f) => f.name === 'the attempt to reach')!
    const view = await open()
    const c = view.container
    fill(c, attempt)
    w.reads.holdsFail = 1
    await press(c, attempt, w)
    await waitFor(() => expect(c.textContent).toContain('the holds read failed'))
    await endAndSignIn(c, w)
    expect(box(c, `hold-attempt-${CARD}`)!.value, 'the accepted attempt is back in its box')
      .toBe('')
  }, 30000)

  it('mode 30: a freeze the server accepted, whose answer did not parse, leaves '
     + 'no words armed in the switch', async () => {
    const w = world()
    w.answer = () => new Response('not a posture', { status: 200 })
    const view = await open()
    const c = view.container
    fill(c, FORMS[0])
    await press(c, FORMS[0], w)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')).toBeTruthy())
    lifted(c)
    expect(box(c, 'freeze-reason')!.value, 'the accepted reason waits in the switch').toBe('')
    expect(button(c, FORMS[0]).disabled).toBe(true)
  }, 30000)

  it('mode 31: words for an item a colleague closed never stand beside another item', async () => {
    const w = world()
    const view = await open()
    const c = view.container
    set(box(c, `walk-${TASK_A}`)!, 'walked to the room; she answered the door')
    // a colleague closes that one; the next read lists a different person
    w.reads.escalations = [escalation(TASK_C, 'esc-other')]
    w.ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    signIn(DEAN.handle)
    await waitFor(() => expect(box(c, `walk-${TASK_C}`)).toBeTruthy())
    expect(box(c, `walk-${TASK_C}`)!.value, 'her words for a closed item stand beside another').toBe('')
    expect(c.textContent).not.toContain('walked to the room; she answered the door')
    expect(box(c, `walk-${TASK_A}`)).toBeNull()
  }, 30000)
})

describe('issue 534 r3 — the reviewer\'s round-two guards, adopted (modes 32, 33)', () => {
  function held401() {
    let resolve!: (r: Response) => void
    const promise = new Promise<Response>((yes) => { resolve = yes })
    return { promise, resolve }
  }

  it('K-pending: an act refused 401, while the seam is still being asked, shows '
     + 'its own refusal and never a thrown state', async () => {
    const w = world()
    const seam: Array<ReturnType<typeof held401>> = []
    const view = await open()
    const c = view.container
    // from here the seam's answer is held: the window between the act's 401
    // and the seam's word
    w.seam = () => { const h = held401(); seam.push(h); return h.promise }
    w.answer = () => [{ detail: SEAM }, 401]
    fill(c, FORMS[0])
    fireEvent.pointerDown(button(c, FORMS[0]))
    await fullHold(FREEZE_HOLD_MS)
    await waitFor(() => expect(seam).toHaveLength(1))
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent).toContain(SEAM))
    expect(c.querySelector('.rail .kv .v')?.textContent).toBe('open')
    expect(c.textContent).not.toContain('Thrown by')
    await act(async () => { seam[0].resolve(json({ detail: SEAM }, 401)) })
    await screen.findByRole('alert')
    expect(w.posts).toHaveLength(1)
  }, 30000)

  it('K-drop: a different seat sitting in between drops the first seat\'s words', async () => {
    const w = world()
    const view = await open()
    const c = view.container
    lifted(c)
    set(box(c, 'freeze-reason')!, 'a burst main in Cadwell Commons')
    await endAndSignIn(c, w, LEAD)
    await endAndSignIn(c, w, DEAN)
    lifted(c)
    expect(box(c, 'freeze-reason')!.value, 'her words survived another seat sitting at the console')
      .toBe('')
  }, 30000)
})

describe('issue 534 r3 — focus when the seat changes under her (mode 34)', () => {
  it('another tab\'s seat found while she types moves focus to the masthead\'s '
     + 'seat name, which is announced, and does not trap it', async () => {
    const w = world()
    const view = await open()
    const c = view.container
    const typing = box(c, `walk-${TASK_A}`) as HTMLInputElement
    typing.focus()
    set(typing, 'walked to the room')
    expect(document.activeElement).toBe(typing)
    w.who = LEAD
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(masthead(c)).toBe(LEAD.seat))
    const meta = c.querySelector('.console .mast .meta') as HTMLElement
    await waitFor(() => expect(document.activeElement, 'focus fell to the page body').toBe(meta))
    expect(meta.getAttribute('aria-live')).toBe('polite')
    // reachable by script only: Tab moves on from it, it is never a stop of its own
    expect(meta.tabIndex).toBe(-1)
  }, 30000)
})
