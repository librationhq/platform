// AN ANSWER THAT IS LOST IS NOT A REFUSAL — issue 941, the forced cure of its
// web mark (`ConsoleSeat.attack.r3.test.tsx`).
//
// A seat holds an act. The request leaves; the answer does not come back (the
// network drops) or comes back a 5xx. The server may have recorded the act.
// On main the console showed the browser's "Failed to fetch" as a refusal and
// left her words armed, and one more hold sealed a second act in her name.
// The cure, for the five acts of the holds panel and the six of the dispatch
// list: such an answer is NOT KNOWN. Her words are kept, the form is disarmed
// as while in flight, the panel reads again at once, and two DRAFT words
// stand where a refusal would: NK1, "No clear answer came back. It is not
// known whether this was recorded.", and NK2, a plain control "Offer this
// again" that arms the form with her words, so that only her next hold sends.
// Every other act form is as on main.
//
// The ways it can fail, each witnessed below (the case names the mode):
//   F1  the table: a control the shell mounts whose route is in no row, or a
//       row the shell does not mount; an in-scope act shown as refused after
//       a drop, or an out-of-scope act not shown exactly as on main; one
//       route's mark showing on another form.
//   F2  a drop (before or after the write: the client cannot tell them
//       apart), a 502 with no body, a 500 with the server's sentence: not
//       known on every in-scope form, the 5xx's sentence shown whole beneath
//       NK1; the panel reads again; one POST; no press of any kind sends; NK2
//       arms her words and one hold sends one POST; accepted, the words go.
//   F3  every refusal the forms can show stays a refusal: a 409's sentence, a
//       422's list (the fallback), a 404 with no body (the fallback), a 401
//       (the seam is asked): her words armed, no NK1.
//   F4  every out-of-scope form after a drop and after a 502: exactly as on
//       main.
//   F5  the mark kept in a component: lost on the remount (the panel's read
//       held, so the rows truly unmount), on a session end and the same
//       seat's sign-in.
//   F6  another seat: never sees it; her words are dropped, the mark is kept
//       and stands over an empty, disabled box when she is back; the assign
//       form, whose route is built from the card she typed, keeps it too.
//   F7  two copies of one act share the mark; another item and another act on
//       the card are untouched.
//   F8  NK2 pressed twice, then a second lost answer: one more POST, and not
//       known again.
//   F9  the panel's re-read after a lost answer fails too: the admission
//       carries "Read again", which reads and sends nothing, and NK2 is then
//       reached without a reload.
//   F10 the in-flight mark cleared before the not-known mark is set: an armed
//       hold between the two.
//   F11 React's StrictMode.
//   F12 the minutes boxes are component state: after the re-read they show
//       30 again, and NK2's hold sends what the box shows.
//   F13 two acts lost in one pass, with different answers: each form shows
//       its own (a 5xx's sentence is never reused for another act).
//
// Not here, and why: a request that never settles (as on main: the form
// stays in flight; nothing times it out), a second tab or a reload (the mark
// lives in the page's memory only), and leaving the console's route inside
// the page (slice 0b moves the memory to the page: until then the mark and
// her words are both lost there, as the in-flight mark is).
//
// Everything drives the PRODUCTION router and shell with `fetch` answered by
// one hand-written world that mounts every act form the console has, as
// `ConsoleDrafts.test.tsx` and `ConsolePending.test.tsx` do. The record
// requests' four acts are not mounted by this world (it serves no read for
// them); they are not on the seat's memory yet and are as on main.
import { StrictMode } from 'react'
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
/** The server's own sentences (fictional). */
const COLLEAGUE = 'a colleague already answered this one a moment ago'
const BROKEN = 'the store could not finish this request'

/** The two DRAFT words (the orchestrator's D5) and the read-again (D8),
 *  whole, and his mark for an unlocked label (ruling 147). */
const NK1 = 'No clear answer came back. It is not known whether this was recorded.'
const NK2 = 'Offer this again'
const READ_AGAIN = 'Read again'
const MARK = 'DRAFT, not locked'
/** What the browser says when the network drops (jsdom's and Chrome's). */
const DROPPED = 'Failed to fetch'

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const LIVE_NOTICE = 'aaaaaaaa-0000-4000-8000-000000000002'
const TASK_A = 'bbbbbbbb-0000-4000-8000-000000000001'
const STALE_A = 'bbbbbbbb-0000-4000-8000-000000000011'
const STALE_B = 'bbbbbbbb-0000-4000-8000-000000000012'
const QID = 'cccccccc-0000-4000-8000-000000000001'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'
const MINE = 'dddddddd-0000-4000-8000-000000000002'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

// ── the world: one card, every act form the console has ─────────────────

const OPEN_POSTURE = {
  sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null,
  at: null, last_beat_at: null, campus_episode: '99999999-0000-4000-8000-0000000000a1',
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
  // one assigned to a seat that is not Dean's (the on-behalf close is
  // offered), one to Dean's own (the plain acknowledgment is offered)
  const theirs: DispatchAssignment = {
    assignment_id: ASSIGNMENT, card_id: CARD, assignee_ref: 'facilities-day',
    assigned_at: '2026-08-11T12:00:00.000Z', ack_deadline: '2026-08-11T12:30:00.000Z',
  }
  const mine: DispatchAssignment = {
    assignment_id: MINE, card_id: CARD, assignee_ref: DEAN.handle,
    assigned_at: '2026-08-11T12:00:00.000Z', ack_deadline: '2026-08-11T12:30:00.000Z',
  }
  return { pages: [page], assignments: [theirs, mine], follow_ups: [] } as OpenDispatch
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

/** How the world answers one POST: an answer, or the network drops. */
type Answer = Response | [unknown, number] | 'drop'

/** The wire. Reads answer from `w.reads`; every POST is logged and answered
 *  by `w.answer`, or HELD while `w.pending` names its route; the seam
 *  answers 401 while `w.ended`. A read named in `w.slow` is held until the
 *  test lets it through (a real network's latency: the panel's rows
 *  unmount meanwhile); a read with a count in `w.fail` answers a 500. */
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
    },
    asked: {} as Record<string, number>,
    answer: (_url: string): Answer => 'drop',
    pending: (_url: string): boolean => false,
    held: [] as Array<{ url: string; settle: (a: Answer) => void }>,
    posts: [] as Array<{ url: string; body: string }>,
    slow: null as string | null,
    slowed: [] as Array<() => void>,
    fail: {} as Record<string, number>,
  }
  const settle = (a: Answer, yes: (r: Response) => void, no: (e: Error) => void) => {
    if (a === 'drop') no(new TypeError(DROPPED))
    else yes(a instanceof Response ? a : json(a[0], a[1]))
  }
  const read = (name: string, body: unknown) => {
    w.asked[name] = (w.asked[name] ?? 0) + 1
    if ((w.fail[name] ?? 0) > 0) {
      w.fail[name] -= 1
      return Promise.resolve(json({ detail: `the ${name} read failed here` }, 500))
    }
    if (w.slow === name) {
      w.slow = null
      return new Promise<Response>((yes) => { w.slowed.push(() => yes(json(body))) })
    }
    return Promise.resolve(json(body))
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
      return Promise.resolve(w.ended ? json({ detail: SEAM }, 401) : json(w.who))
    }
    if (init?.method === 'POST') {
      w.posts.push({ url, body: String(init.body) })
      return new Promise<Response>((yes, no) => {
        if (w.pending(url)) w.held.push({ url, settle: (a) => settle(a, yes, no) })
        else settle(w.answer(url), yes, no)
      })
    }
    if (url.endsWith('/escalations')) return read('escalations', { escalations: w.reads.escalations })
    if (url.endsWith('/quarantine')) return read('quarantine', { quarantined: w.reads.quarantined })
    if (url.endsWith('/dispatch')) return read('dispatch', w.reads.dispatch)
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({ rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }))
    }
    if (url.endsWith('/notices')) return read('notices', { card_id: CARD, notices: w.reads.notices })
    if (url.endsWith('/holds')) return read('holds', w.reads.holds)
    if (url.endsWith('/late-disposition')) return Promise.resolve(json({ detail: 'no such card' }, 404))
    if (url.includes('/ledger')) {
      return Promise.resolve(json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0,
        first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
        unchecked: ['merkle', 'timestamp', 'coverage'] } }))
    }
    if (url.endsWith('/send-posture')) return read('posture', OPEN_POSTURE)
    return Promise.resolve(json({ detail: `this world serves no ${url}` }, 404))
  })
  return w
}
type World = ReturnType<typeof world>

async function open(strict = false) {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(strict
    ? <StrictMode><RouterProvider router={router} /></StrictMode>
    : <RouterProvider router={router} />)
  await panelsStand(view.container)
  return view.container
}

/** Every panel of the world has read and mounted its act forms. */
async function panelsStand(c: HTMLElement) {
  await waitFor(() => {
    for (const id of [`walk-${TASK_A}`, `put-${QID}`, 'assign-card', `why-${NOTICE}`,
                      `hold-attempt-${CARD}`]) {
      expect(c.querySelector(`[id="${id}"]`), id).toBeTruthy()
    }
    expect(c.querySelector('.freezebox .freezecover')).toBeTruthy()
  })
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent

function signIn(handle: string) {
  fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
}

/** The session ends while she works, and `who` signs in again: every panel
 *  unmounts and mounts again from its read. */
async function endAndSignIn(c: HTMLElement, w: World, who = DEAN) {
  w.ended = true
  await act(async () => { window.dispatchEvent(new Event('focus')) })
  await screen.findByRole('alert')
  signIn(who.handle)
  await waitFor(() => expect(masthead(c)).toBe(who.seat))
  await panelsStand(c)
}

type Box = HTMLInputElement | HTMLSelectElement
const box = (c: HTMLElement, id: string) => c.querySelector(`[id="${id}"]`) as Box | null
const set = (el: Box, value: string) => { fireEvent.change(el, { target: { value } }) }

/** Long enough for any hold to have committed, measured off the drawn clock. */
function outlast(ms: number) {
  return new Promise((r) => setTimeout(r, ms === FREEZE_HOLD_MS ? 2 * FREEZE_HOLD_MS : 2 * HOLD_MS))
}

// ── the forms: every act form the world mounts, each a decided row ──────

type Form = {
  name: string
  /** The boxes that carry her words, with what is put in each. */
  words: Array<[string, string]>
  route: string
  ms: number
  uncover?: (c: HTMLElement) => void
  button: (c: HTMLElement) => HTMLButtonElement
  /** The element that holds the form's own sentences and controls. */
  scope: (c: HTMLElement) => Element
  /** The panel read its answer makes again. */
  read: string
  /** Its own refusal fallback, as main spells it. */
  fallback: string
  /** In scope (the orchestrator's D3), or the reason it is as on main. */
  reach: 'not known' | string
}

const lifted = (c: HTMLElement) => {
  const cover = c.querySelector('.freezebox .freezecover') as HTMLElement | null
  if (cover) fireEvent.click(cover)
}
const near = (id: string, form: string) => (c: HTMLElement) => box(c, id)!.closest(form)!
const within = (id: string, form: string) => (c: HTMLElement) =>
  near(id, form)(c).querySelector('.signhold') as HTMLButtonElement
const labelled = (label: string) => (c: HTMLElement) =>
  [...c.querySelectorAll('.signhold')].find((el) => el.textContent!.includes(label)) as HTMLButtonElement
const labelledScope = (label: string) => (c: HTMLElement) => labelled(label)(c).closest('.escact')!

const IN = 'not known'
const FREEZE = 'as on main: the freeze switch (his answer 21; issue 1180)'
const CASE_ROOM = 'as on main: the case room, a ruled surface (no new string without his sitting)'
const LAST_INCH = 'as on main: the last inch, a ruled surface (no new string without his sitting)'
const QUARANTINE = 'as on main: the quarantine, a ruled surface (no new string without his sitting)'

const escactOf = (id: string): Pick<Form, 'button' | 'scope'> =>
  ({ button: within(id, '.escact'), scope: near(id, '.escact') })

const FORMS: Form[] = [
  { name: 'the freeze switch', words: [['freeze-reason', 'a burst main in Cadwell Commons']],
    route: '/api/console/send-posture/freeze', ms: FREEZE_HOLD_MS, uncover: lifted,
    button: within('freeze-reason', '.freezebox'), scope: near('freeze-reason', '.freezebox'),
    read: 'posture', fallback: 'the switch was refused', reach: FREEZE },
  { name: 'the case room signature', words: [[`why-${NOTICE}`, 'the outage is real; the entrance is open']],
    route: `/api/console/notices/${NOTICE}/approve`, ms: HOLD_MS,
    button: within(`why-${NOTICE}`, '.theact'), scope: near(`why-${NOTICE}`, '.theact'),
    read: 'notices', fallback: 'the approval was refused', reach: CASE_ROOM },
  { name: 'the case room refusal', words: [[`no-${NOTICE}`, 'the entrance named is closed too']],
    route: `/api/console/notices/${NOTICE}/reject`, ms: HOLD_MS,
    button: within(`no-${NOTICE}`, '.theact'), scope: near(`no-${NOTICE}`, '.theact'),
    read: 'notices', fallback: 'the refusal was refused', reach: CASE_ROOM },
  { name: 'the last inch close', words: [[`walk-${TASK_A}`, 'walked to the room; she answered the door']],
    route: `/api/console/escalations/${TASK_A}/resolve`, ms: HOLD_MS, ...escactOf(`walk-${TASK_A}`),
    read: 'escalations', fallback: 'the close was refused', reach: LAST_INCH },
  { name: 'the re-admission', words: [[`put-${QID}`, 'the row is a real report; it goes back to intake']],
    route: `/api/console/quarantine/${QID}/readmit`, ms: HOLD_MS, ...escactOf(`put-${QID}`),
    read: 'quarantine', fallback: 'the re-admission was refused', reach: QUARANTINE },
  { name: 'the page acknowledgment', words: [],
    route: `/api/console/pages/${PAGE}/acknowledge`, ms: HOLD_MS,
    button: labelled('Hold to acknowledge the page'), scope: labelledScope('Hold to acknowledge the page'),
    read: 'dispatch', fallback: 'the acknowledgment was refused', reach: IN },
  { name: 'the manual path', words: [[`manual-outcome-${PAGE}`, 'reached'], [`manual-reached-${PAGE}`, 'desk-log-17']],
    route: `/api/console/pages/${PAGE}/manual-fallback`, ms: HOLD_MS, ...escactOf(`manual-outcome-${PAGE}`),
    read: 'dispatch', fallback: 'the manual-path record was refused', reach: IN },
  { name: 'the on-behalf close', words: [[`behalf-${ASSIGNMENT}`, 'the day seat is off shift; I took it']],
    route: `/api/console/assignments/${ASSIGNMENT}/acknowledge-on-behalf`, ms: HOLD_MS,
    ...escactOf(`behalf-${ASSIGNMENT}`), read: 'dispatch', fallback: 'the close was refused', reach: IN },
  { name: 'the reassignment',
    words: [[`reseat-${ASSIGNMENT}`, 'facilities-night'], [`rewhy-${ASSIGNMENT}`, 'the day seat went home']],
    route: `/api/console/assignments/${ASSIGNMENT}/reassign`, ms: HOLD_MS, ...escactOf(`reseat-${ASSIGNMENT}`),
    read: 'dispatch', fallback: 'the reassignment was refused', reach: IN },
  { name: 'the reassignment of her own assignment',
    words: [[`reseat-${MINE}`, 'facilities-day'], [`rewhy-${MINE}`, 'I am called to another hall']],
    route: `/api/console/assignments/${MINE}/reassign`, ms: HOLD_MS, ...escactOf(`reseat-${MINE}`),
    read: 'dispatch', fallback: 'the reassignment was refused', reach: IN },
  { name: 'the assignment acknowledgment', words: [],
    route: `/api/console/assignments/${MINE}/acknowledge`, ms: HOLD_MS,
    button: labelled('Hold to acknowledge the assignment'),
    scope: labelledScope('Hold to acknowledge the assignment'),
    read: 'dispatch', fallback: 'the acknowledgment was refused', reach: IN },
  { name: 'the assign form', words: [['assign-card', CARD], ['assign-seat', 'facilities-night']],
    route: `/api/console/cards/${CARD}/assign`, ms: HOLD_MS, ...escactOf('assign-card'),
    read: 'dispatch', fallback: 'the assignment was refused', reach: IN },
  { name: 'the attempt to reach', words: [[`hold-attempt-${CARD}`, 'rang back from the campus desk; no answer']],
    route: `/api/console/cards/${CARD}/contact-attempted`, ms: HOLD_MS, ...escactOf(`hold-attempt-${CARD}`),
    read: 'holds', fallback: 'the act was refused', reach: IN },
  { name: 'the handoff', words: [[`hold-overlay-${CARD}`, 'she was on the line with the dispatcher']],
    route: `/api/console/cards/${CARD}/handoff-confirmed`, ms: HOLD_MS, ...escactOf(`hold-overlay-${CARD}`),
    read: 'holds', fallback: 'the act was refused', reach: IN },
  { name: 'the discharge', words: [[`hold-aud-${CARD}-0`, 'these residents moved out last week']],
    route: `/api/console/cards/${CARD}/audiences/0/discharge`, ms: HOLD_MS, ...escactOf(`hold-aud-${CARD}-0`),
    read: 'holds', fallback: 'the act was refused', reach: IN },
  { name: 'the notice resolve', words: [[`hold-notice-${LIVE_NOTICE}`, 'the water is back on']],
    route: `/api/console/notices/${LIVE_NOTICE}/resolve`, ms: HOLD_MS, ...escactOf(`hold-notice-${LIVE_NOTICE}`),
    read: 'holds', fallback: 'the act was refused', reach: IN },
  { name: 'the clock answer', words: [[`hold-task-${STALE_A}`, 'called the hall office; on its way']],
    route: `/api/console/stale/${STALE_A}/resolve`, ms: HOLD_MS, ...escactOf(`hold-task-${STALE_A}`),
    read: 'holds', fallback: 'the act was refused', reach: IN },
]
const form = (name: string) => FORMS.find((f) => f.name === name)!
const INSCOPE = FORMS.filter((f) => f.reach === IN)
const ASIDE = FORMS.filter((f) => f.reach !== IN)

function fill(c: HTMLElement, f: Form) {
  f.uncover?.(c)
  for (const [id, value] of f.words) set(box(c, id)!, value)
}
/** Hold the form's control and wait until its request has left. */
async function press(c: HTMLElement, f: Form, w: World) {
  const before = w.posts.length
  const control = f.button(c)
  expect(control.disabled, `${f.name}: the act is not armed`).toBe(false)
  if (f.name === 'the case room signature') signature(control)
  else fireEvent.pointerDown(control)
  await waitFor(() => expect(w.posts.length).toBe(before + 1), { timeout: f.ms * 3 })
  expect(w.posts[before].url).toBe(f.route)
}
/** THE CASE ROOM'S SIGNATURE, ONE SMALL FUNCTION: how it is pressed here. The
 *  world answers its approve as it answers every POST (`w.answer`). Pull
 *  request 1117 adds a required digest to the approve route: its press, and
 *  the world's approve answer, change here and nowhere else. */
function signature(control: HTMLButtonElement) {
  fireEvent.pointerDown(control)
}

/** The form's rows are off the page (its panel is reading). */
const gone = (c: HTMLElement, f: Form) =>
  (f.words.length ? box(c, f.words[0][0]) : f.button(c) ?? null) === null
const held = (c: HTMLElement, f: Form) => f.words.map(([id]) => box(c, id)?.value ?? null)
const typed = (f: Form) => f.words.map(([, value]) => value)
const sent = (w: World, f: Form) => w.posts.filter((p) => p.url === f.route).length

/** The form's sentences where a refusal stands, each whole. */
const said = (s: Element) => [...s.querySelectorAll('.refused')].map((e) => e.textContent)
/** The form's plain controls: every button but the hold ceremony and the
 *  freeze's cover. */
const offers = (s: Element) => [...s.querySelectorAll('button')]
  .filter((b) => !b.classList.contains('signhold') && !b.classList.contains('freezecover'))
const marks = (s: Element) => [...s.querySelectorAll('.exportnote')].map((e) => e.textContent)
/** How many forms on the page say NK1. */
const notKnownCount = (c: HTMLElement) =>
  [...c.querySelectorAll('.refused')].filter((e) => e.textContent === NK1).length

/** Disarmed: her words shown, no box she can edit, the hold disabled, all of
 *  it in the accessibility tree (`disabled`), never a colour alone. */
function expectDisarmed(c: HTMLElement, f: Form, why: string,
                        words: Array<string | null> = typed(f)) {
  expect(held(c, f), `${f.name}: ${why}: her words`).toEqual(words)
  for (const [id] of f.words) {
    // a box the form does not show (the reference, with no outcome chosen)
    // is already held absent by the line above
    const el = box(c, id)
    if (el) expect(el.matches(':disabled'), `${f.name}: ${why}: the box ${id} can be edited`).toBe(true)
  }
  expect(f.button(c).matches(':disabled'), `${f.name}: ${why}: the hold is armed`).toBe(true)
}
function expectArmed(c: HTMLElement, f: Form, why: string) {
  expect(held(c, f), `${f.name}: ${why}: her words are lost`).toEqual(typed(f))
  for (const [id] of f.words) {
    expect(box(c, id)!.matches(':disabled'), `${f.name}: ${why}: the box ${id} is dead`).toBe(false)
  }
  expect(f.button(c).disabled, `${f.name}: ${why}: the hold is dead`).toBe(false)
}
/** NOT KNOWN, whole: NK1 where a refusal would stand (and a 5xx's own
 *  sentence beneath it), NK2 the one plain control, enabled, his mark once,
 *  and the form disarmed with her words. */
function expectNotKnown(c: HTMLElement, f: Form, why: string, detail: string | null = null,
                        words: Array<string | null> = typed(f)) {
  const s = f.scope(c)
  expect(said(s), `${f.name}: ${why}: what stands where a refusal would`)
    .toEqual(detail === null ? [NK1] : [NK1, detail])
  expect(offers(s).map((b) => b.textContent), `${f.name}: ${why}: its plain controls`).toEqual([NK2])
  expect(offers(s)[0].disabled, `${f.name}: ${why}: NK2 is dead`).toBe(false)
  expect(marks(s), `${f.name}: ${why}: the DRAFT mark`).toEqual([MARK])
  expectDisarmed(c, f, why, words)
}
/** A refusal, exactly as on main: its one sentence, no NK2, no mark, armed. */
function expectRefused(c: HTMLElement, f: Form, sentence: string, why: string, elsewhere = 0) {
  const s = f.scope(c)
  expect(said(s), `${f.name}: ${why}: the refusal`).toEqual([sentence])
  expect(offers(s).map((b) => b.textContent), `${f.name}: ${why}: a plain control appeared`).toEqual([])
  expect(marks(s), `${f.name}: ${why}: a DRAFT mark appeared`).toEqual([])
  expect(notKnownCount(c), `${f.name}: ${why}: NK1 somewhere`).toBe(elsewhere)
  expectArmed(c, f, why)
}
/** Every way a seat could try the act again. */
async function tryAgain(c: HTMLElement, f: Form) {
  const control = f.button(c)
  fireEvent.keyDown(control, { key: 'Enter' })
  fireEvent.click(control)
  fireEvent.keyDown(control, { key: ' ' })
  fireEvent.pointerDown(control)
  await act(async () => { await outlast(f.ms) })
  fireEvent.pointerUp(control)
  fireEvent.keyUp(control, { key: ' ' })
}
function offerAgain(c: HTMLElement, f: Form) {
  const [control] = offers(f.scope(c))
  fireEvent.click(control)
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

// ── F1: the table, derived from what the shell mounts ────────────────────

/** Every box in the room, filled: the drivers' values where a row names the
 *  box, a number for a number, the last choice for a choice, words else. */
function fillEverything(c: HTMLElement) {
  lifted(c)
  const drivers = FORMS.flatMap((f) => f.words)
  for (let round = 0; round < 4; round += 1) {
    for (const el of [...c.querySelectorAll('.room input, .room select')] as Box[]) {
      if (el.closest('.signin') || el.closest('form.ledger-cutoff') || el.value) continue
      const driven = drivers.find(([id]) => id === el.id)
      set(el, driven ? driven[1]
        : el instanceof HTMLSelectElement ? [...el.options].map((o) => o.value).filter(Boolean).pop()!
        : el.type === 'number' ? '45' : `words typed into ${el.id}`)
    }
  }
}

describe('issue 941 — F1: every hold control the shell mounts, pressed with a dropped answer', () => {
  it('each route is a decided row; in scope it is not known, else exactly as on main; '
     + 'no other form shows it', async () => {
    let w = world()
    let c = await open()
    fillEverything(c)
    const count = c.querySelectorAll('.signhold').length
    expect(count, 'the world mounts no hold control').toBeGreaterThan(0)
    const pressed = new Map<string, number>()
    for (let i = 0; i < count; i += 1) {
      if (i > 0) {
        cleanup()
        vi.restoreAllMocks()
        w = world()
        c = await open()
        fillEverything(c)
      }
      const control = [...c.querySelectorAll('.signhold')][i] as HTMLButtonElement
      expect(control.disabled, `control ${i} (${control.textContent}) is not armed by its words`).toBe(false)
      const ms = control.closest('.freezebox') ? FREEZE_HOLD_MS : HOLD_MS
      if (control.closest('.theact') && control.textContent!.startsWith('Hold to sign')) signature(control)
      else fireEvent.pointerDown(control)
      await waitFor(() => expect(w.posts.length).toBe(1), { timeout: ms * 3 })
      const route = w.posts[0].url
      pressed.set(route, (pressed.get(route) ?? 0) + 1)
      const f = FORMS.find((row) => row.route === route)
      expect(f, `a hold control posts to ${route}, which no row of the table decides`).toBeTruthy()
      if (f!.reach === IN) {
        await waitFor(() => expect(said(f!.scope(c))).toEqual([NK1]))
        expectNotKnown(c, f!, 'after a dropped answer', null, held(c, f!).map(String))
        expect(notKnownCount(c), `${f!.name}: another form says NK1 too`).toBe(1)
        expect(c.querySelectorAll('.room .signhold:disabled').length,
          `${f!.name}: another form is disarmed by it`).toBe(1)
      } else {
        await waitFor(() => expect(said(f!.scope(c))).toEqual([DROPPED]))
        expect(notKnownCount(c), `${f!.name}: NK1 shown for an act ${f!.reach}`).toBe(0)
        expect(f!.button(c).disabled, `${f!.name}: not armed as on main`).toBe(false)
        expect(offers(f!.scope(c)).map((b) => b.textContent)).toEqual([])
      }
      expect(w.posts, `control ${i}: one press, one request`).toHaveLength(1)
    }
    expect(FORMS.map((f) => [f.route, pressed.get(f.route) ?? 0]),
      'a row the shell does not mount, or a route two controls post to')
      .toEqual(FORMS.map((f) => [f.route, 1]))
  }, 120000)
})

// ── F2: every in-scope form, by every lost answer ────────────────────────

const LOSSES: Array<[string, () => Answer, string | null]> = [
  ['the network drops (before or after the write: the same to her)', () => 'drop', null],
  ['a 502 with no body', () => new Response('', { status: 502 }), null],
  ['a 500 carrying the server\'s sentence', () => [{ detail: BROKEN }, 500], BROKEN],
  ['a 503 whose detail is a list', () => [{ detail: [{ msg: 'x' }] }, 503], null],
]

describe('issue 941 — F2, F5: an in-scope act whose answer is lost', () => {
  it.each(INSCOPE.flatMap((f) => LOSSES.map(([how, a, detail]) => [f.name, how, f, a, detail] as const)))(
    '%s, %s: not known, the panel read again with its rows truly remounted, no press sends; '
    + 'NK2 arms her words, one hold sends one request, and its acceptance empties them',
    async (_n, _how, f, answer, detail) => {
      const w = world()
      const c = await open()
      fill(c, f)
      const readsBefore = w.asked[f.read] ?? 0
      // the panel's re-read is held, so its rows unmount and remount (a read
      // answered at once is batched by jsdom and remounts nothing)
      w.slow = f.read
      w.answer = answer
      await press(c, f, w)
      await waitFor(() => expect(w.slowed).toHaveLength(1))
      expect(w.asked[f.read], `${f.name}: the panel did not read again`).toBe(readsBefore + 1)
      await waitFor(() => expect(gone(c, f), `${f.name}: its rows did not unmount`).toBe(true))
      await act(async () => { w.slowed[0]() })
      await waitFor(() => expect(said(f.scope(c))[0]).toBe(NK1))
      expectNotKnown(c, f, 'remounted after the read', detail)
      await tryAgain(c, f)
      expect(sent(w, f), `${f.name}: sent again, though she said nothing`).toBe(1)
      expectNotKnown(c, f, 'after every kind of press', detail)
      // her own choice: offered again, then held, then accepted
      offerAgain(c, f)
      await waitFor(() => expectArmed(c, f, 'offered again'))
      expect(said(f.scope(c)), `${f.name}: NK1 stands over the armed form`).toEqual([])
      expect(offers(f.scope(c)), `${f.name}: NK2 stands over the armed form`).toEqual([])
      w.answer = () => [{}, 200]
      await press(c, f, w)
      expect(sent(w, f)).toBe(2)
      await waitFor(() => expect(held(c, f).filter((v) => v !== null && v !== ''))
        .toEqual([]))
      expect(notKnownCount(c), `${f.name}: an accepted act left the mark`).toBe(0)
    }, 30000)
})

// ── F3: a refusal is still a refusal ────────────────────────────────────

const REFUSALS: Array<[string, (f: Form) => [unknown, number], (f: Form) => string]> = [
  ['a 409 naming who and when', () => [{ detail: COLLEAGUE }, 409], () => COLLEAGUE],
  ['a 422 whose detail is a list', () => [{ detail: [{ msg: 'x' }] }, 422], (f) => `${f.fallback} (422)`],
  ['a 404 with no sentence', () => [{}, 404], (f) => `${f.fallback} (404)`],
]

describe('issue 941 — F3: every refusal an in-scope form shows stays a refusal', () => {
  it.each(INSCOPE.flatMap((f) => REFUSALS.map(([how, a, s]) => [f.name, how, f, a, s] as const)))(
    '%s, %s: its whole sentence, her words armed, no NK1, no NK2', async (_n, _how, f, answer, sentence) => {
      const w = world()
      const c = await open()
      fill(c, f)
      w.answer = () => answer(f)
      await press(c, f, w)
      await waitFor(() => expect(said(f.scope(c))).toEqual([sentence(f)]))
      expectRefused(c, f, sentence(f), 'refused')
      await press(c, f, w)
      expect(sent(w, f), 'armed means armed: her next hold is sent').toBe(2)
    }, 30000)

  it.each(INSCOPE.map((f) => [f.name, f] as const))(
    '%s, a 401: the seam is asked; after the same seat signs in her words are armed and '
    + 'nothing says not known', async (_n, f) => {
      const w = world()
      const c = await open()
      fill(c, f)
      w.answer = () => { w.ended = true; return [{ detail: SEAM }, 401] }
      await press(c, f, w)
      await screen.findByRole('alert')
      signIn(DEAN.handle)
      await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
      await panelsStand(c)
      f.uncover?.(c)
      await waitFor(() => expectArmed(c, f, 'after the sign-in'))
      expect(notKnownCount(c)).toBe(0)
      expect(sent(w, f)).toBe(1)
    }, 30000)
})

// ── F4: every other form, exactly as on main ────────────────────────────

describe('issue 941 — F4: every out-of-scope form after a lost answer, as on main', () => {
  it.each(ASIDE.flatMap((f) => [
    [f.name, 'a drop', f, 'drop' as Answer, DROPPED] as const,
    [f.name, 'a 502 with no body', f, new Response('', { status: 502 }) as Answer, `${f.fallback} (502)`] as const,
  ]))('%s after %s: the refusal main shows, whole, her words armed', async (_n, _how, f, answer, sentence) => {
    const w = world()
    const c = await open()
    fill(c, f)
    w.answer = () => (answer instanceof Response ? answer.clone() : answer)
    await press(c, f, w)
    await waitFor(() => expect(said(f.scope(c))).toEqual([sentence]))
    expect(notKnownCount(c)).toBe(0)
    expect(held(c, f)).toEqual(typed(f))
    expect(f.button(c).disabled, `${f.name}: ${f.reach}, yet not armed`).toBe(false)
    expect(offers(f.scope(c)).map((b) => b.textContent)).toEqual([])
  }, 30000)
})

// ── F5, F6: the seat's memory ───────────────────────────────────────────

describe('issue 941 — F5, F6: the mark is the seat\'s, beside her words', () => {
  it.each(INSCOPE.map((f) => [f.name, f] as const))(
    '%s: it survives a session end and the same seat\'s sign-in; another seat never sees it '
    + 'and does not clear it; back, she finds it over a box emptied for the other seat',
    async (_n, f) => {
      const w = world()
      const c = await open()
      fill(c, f)
      await press(c, f, w)
      await waitFor(() => expectNotKnown(c, f, 'the form that sent it'))
      await endAndSignIn(c, w)
      expectNotKnown(c, f, 'after the same seat signed in')
      // the page's memory only: nothing of it in browser storage (where this
      // jsdom offers none, a write to it would have thrown)
      expect([window.localStorage?.length ?? 0, window.sessionStorage?.length ?? 0],
        'the mark or her words written to browser storage').toEqual([0, 0])
      await endAndSignIn(c, w, LEAD)
      expect(notKnownCount(c), 'the other seat sees her mark').toBe(0)
      expect([...c.querySelectorAll('button')].filter((b) => b.textContent === NK2),
        'the other seat is offered her act again').toEqual([])
      const theirs = f.words.length === 0 ? f.button(c) : null
      if (theirs) expect(theirs.disabled, 'the other seat inherits her disarm').toBe(false)
      for (const [id] of f.words) expect(box(c, id)?.value ?? '', 'her words before another seat').toBe('')
      await endAndSignIn(c, w, DEAN)
      // her words were dropped for the other seat (as main drops them); the
      // mark was not
      const back = held(c, f)
      expect(back.every((v) => v === '' || v === null), 'her words came back after another seat').toBe(true)
      expectNotKnown(c, f, 'back after another seat', null, back)
      offerAgain(c, f)
      await waitFor(() => expect(offers(f.scope(c))).toEqual([]))
      expect(said(f.scope(c))).toEqual([])
      fill(c, f)
      expectArmed(c, f, 'offered again and typed again')
      w.answer = () => [{}, 200]
      await press(c, f, w)
      expect(sent(w, f)).toBe(2)
    }, 30000)
})

// ── F7: two copies, another item, another act ───────────────────────────

describe('issue 941 — F7: what the mark does not touch, and what it does', () => {
  it('another item\'s same act and another act on the same card stay armed and send; '
     + 'a second copy of the same act shows the mark too', async () => {
    const w = world()
    w.reads.holds = cardHolds([STALE_A, STALE_B])
    const c = await open()
    const clockA = form('the clock answer')
    const clockB: Form = { ...clockA, name: 'the other clock',
      words: [[`hold-task-${STALE_B}`, 'the porter walked the floor']],
      route: `/api/console/stale/${STALE_B}/resolve`, ...escactOf(`hold-task-${STALE_B}`) }
    const attempt = form('the attempt to reach')
    const handoff = form('the handoff')
    fill(c, attempt)
    await press(c, attempt, w)
    await waitFor(() => expectNotKnown(c, attempt, 'dropped'))
    fill(c, handoff)
    fill(c, clockA)
    fill(c, clockB)
    expectArmed(c, handoff, 'another act on the same card')
    expectArmed(c, clockA, 'another item')
    expectArmed(c, clockB, 'another item')
    w.answer = () => [{ detail: COLLEAGUE }, 409]
    await press(c, clockB, w)
    // the attempt's NK1 stands on the page; nothing else's
    await waitFor(() => expectRefused(c, clockB, COLLEAGUE, 'another item refused', 1))
    expectNotKnown(c, attempt, 'beside another item\'s refusal')

    // a second copy of one act: the same clock listed twice
    w.reads.holds = cardHolds([STALE_A, STALE_A])
    w.answer = () => 'drop'
    fill(c, clockA)
    await press(c, clockA, w)
    await waitFor(() => expect(c.querySelectorAll(`[id="hold-task-${STALE_A}"]`)).toHaveLength(2))
    await waitFor(() => expect(notKnownCount(c)).toBe(3))
    for (const el of [...c.querySelectorAll(`[id="hold-task-${STALE_A}"]`)] as HTMLInputElement[]) {
      const s = el.closest('.escact')!
      expect(said(s)).toEqual([NK1])
      expect(el.value).toBe(typed(clockA)[0])
      expect(el.disabled).toBe(true)
      expect((s.querySelector('.signhold') as HTMLButtonElement).disabled).toBe(true)
    }
  }, 30000)
})

// ── F8: NK2 twice, then a second lost answer ────────────────────────────

describe('issue 941 — F8: NK2 pressed twice, then another lost answer', () => {
  it('one more request, not known again; and only her NK2 clears it', async () => {
    const w = world()
    const f = form('the attempt to reach')
    const c = await open()
    fill(c, f)
    await press(c, f, w)
    await waitFor(() => expectNotKnown(c, f, 'the first lost answer'))
    const [control] = offers(f.scope(c))
    fireEvent.click(control)
    fireEvent.click(control)
    await waitFor(() => expectArmed(c, f, 'offered again'))
    expect(sent(w, f), 'NK2 sent the act itself').toBe(1)
    await press(c, f, w)
    await waitFor(() => expectNotKnown(c, f, 'the second lost answer'))
    expect(sent(w, f)).toBe(2)
    // another act's acceptance on the same panel clears nothing
    const clock = form('the clock answer')
    fill(c, clock)
    w.answer = () => [{}, 200]
    await press(c, clock, w)
    await waitFor(() => expect(box(c, `hold-task-${STALE_A}`)!.value).toBe(''))
    expectNotKnown(c, f, 'after another act was accepted')
  }, 30000)
})

// ── F9: the read after a lost answer fails too ──────────────────────────

describe('issue 941 — F9: no dead end when the read after a lost answer fails', () => {
  it.each([
    ['the holds panel', form('the attempt to reach'), 'what holds this card open could not be read'],
    ['the dispatch list', form('the on-behalf close'), 'the dispatch lane could not be read'],
  ] as const)('%s: its admission carries "Read again", which reads and sends nothing; NK2 is '
    + 'then reached', async (_n, f, lead) => {
    const w = world()
    const c = await open()
    fill(c, f)
    w.fail[f.read] = 1
    await press(c, f, w)
    const section = () => c.querySelector(f.read === 'holds'
      ? 'section[aria-label="What holds this card open"]'
      : 'section[aria-label="Dispatch — pages, assignments and follow-ups"]')!
    await waitFor(() => expect(section().querySelector('.escrefused')?.textContent)
      .toBe(`${lead} — the ${f.read} read failed here`))
    const plain = [...section().querySelectorAll('button')]
    expect(plain.map((b) => b.textContent), 'the admission\'s one control').toEqual([READ_AGAIN])
    expect([...section().querySelectorAll('.exportnote')].map((e) => e.textContent)).toEqual([MARK])
    const reads = w.asked[f.read]
    fireEvent.click(plain[0])
    await waitFor(() => expect(said(f.scope(c))[0]).toBe(NK1))
    expect(w.asked[f.read], 'Read again did not read').toBe(reads + 1)
    expect(sent(w, f), 'Read again sent an act').toBe(1)
    expectNotKnown(c, f, 'after Read again')
    offerAgain(c, f)
    await waitFor(() => expectArmed(c, f, 'offered again'))
  }, 30000)
})

// ── F10: no armed moment between the two marks ──────────────────────────

describe('issue 941 — F10: the not-known mark is set before the in-flight mark clears', () => {
  it.each(INSCOPE.map((f) => [f.name, f] as const))(
    '%s: from the press to NK1 its hold is never armed', async (_n, f) => {
      const w = world()
      const c = await open()
      fill(c, f)
      // her request is held; while it is out, every change to the page is
      // watched for her hold standing armed
      w.pending = (url) => url === f.route
      await press(c, f, w)
      const armed: string[] = []
      const look = () => {
        const b = (() => { try { return f.button(c) } catch { return null } })()
        if (b && !b.disabled) armed.push(b.textContent ?? '')
      }
      const seen = new MutationObserver(look)
      seen.observe(c, { subtree: true, childList: true, attributes: true, attributeFilter: ['disabled'] })
      await act(async () => { w.held[0].settle('drop') })
      await waitFor(() => expect(said(f.scope(c))[0]).toBe(NK1))
      await act(async () => { await outlast(HOLD_MS) })
      seen.disconnect()
      expect(armed, `${f.name}: armed between the in-flight mark and the not-known mark`).toEqual([])
    }, 30000)
})

// ── F11: StrictMode ─────────────────────────────────────────────────────

describe('issue 941 — F11: under React\'s development double renders and effects', () => {
  it.each([form('the attempt to reach'), form('the assign form'), form('the page acknowledgment')]
    .map((f) => [f.name, f] as const))('%s: not known, then offered again, then one hold, one request',
    async (_n, f) => {
      const w = world()
      const c = await open(true)
      fill(c, f)
      await press(c, f, w)
      await waitFor(() => expectNotKnown(c, f, 'dropped'))
      offerAgain(c, f)
      await waitFor(() => expectArmed(c, f, 'offered again'))
      w.answer = () => [{}, 200]
      await press(c, f, w)
      expect(sent(w, f)).toBe(2)
    }, 30000)
})

// ── F12: the minutes boxes ──────────────────────────────────────────────

describe('issue 941 — F12: the minutes boxes are the form\'s own and go back to 30', () => {
  it.each([
    ['the assign form', form('the assign form'), 'assign-mins'],
    ['the reassignment', form('the reassignment'), `remins-${ASSIGNMENT}`],
  ] as const)('%s: disabled while not known, 30 after the re-read, and NK2\'s hold sends what '
    + 'the box shows', async (_n, f, mins) => {
    const w = world()
    const c = await open()
    fill(c, f)
    set(box(c, mins)!, '45')
    await press(c, f, w)
    expect(JSON.parse(w.posts[0].body).ack_minutes).toBe(45)
    await waitFor(() => expectNotKnown(c, f, 'dropped'))
    expect(box(c, mins)!.value).toBe('30')
    expect(box(c, mins)!.matches(':disabled'), 'the minutes box can be edited').toBe(true)
    offerAgain(c, f)
    await waitFor(() => expectArmed(c, f, 'offered again'))
    expect(box(c, mins)!.matches(':disabled')).toBe(false)
    w.answer = () => [{}, 200]
    await press(c, f, w)
    expect(box(c, mins)?.value ?? '30', 'the box showed').toBe('30')
    expect(JSON.parse(w.posts[1].body).ack_minutes).toBe(30)
  }, 30000)
})

// ── F13: two lost answers in one pass, each its own ─────────────────────

describe('issue 941 — F13: two acts lost with different answers, each shows its own', () => {
  it('the attempt answered a 500 with its sentence, the on-behalf close dropped, the '
     + 'clock answered a 502: each form says exactly what its own answer left', async () => {
    const w = world()
    const c = await open()
    const attempt = form('the attempt to reach')
    const behalf = form('the on-behalf close')
    const clock = form('the clock answer')
    const answers: Record<string, Answer> = {
      [attempt.route]: [{ detail: BROKEN }, 500],
      [behalf.route]: 'drop',
      [clock.route]: [{ detail: COLLEAGUE }, 502],
    }
    w.answer = (url) => answers[url]
    for (const f of [attempt, behalf, clock]) {
      fill(c, f)
      await press(c, f, w)
      await waitFor(() => expect(said(f.scope(c))[0]).toBe(NK1))
    }
    expectNotKnown(c, attempt, 'its own 500', BROKEN)
    expectNotKnown(c, behalf, 'its own drop', null)
    expectNotKnown(c, clock, 'its own 502', COLLEAGUE)
    expect(notKnownCount(c)).toBe(3)
  }, 30000)
})
