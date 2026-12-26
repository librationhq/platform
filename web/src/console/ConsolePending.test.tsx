// A PENDING ACT SURVIVES A PANEL'S RE-READ — issue 941, slice 0.
//
// A seat holds an act (her attempt to reach a person, with her words). While
// its request is still pending, something else makes the panel read again:
// she answers the clock on the same card, or another act's answer arrives,
// or her session ends and she signs in again. The form remounts. When "in
// flight" lived in the form's own state, the remounted form came back ARMED
// with her words, and one more hold sent a second request while the first
// was still on the wire: two acts sealed in her name, though she made one
// (measured on main by the attacker's probe OWN-3).
//
// "In flight" now lives in the seat's memory in the console's shell, beside
// her words (`session.ts`), keyed by the act's route. It lives as long as the
// shell is mounted: leaving the console's route inside the page and coming
// back loses it (`ConsolePending.attack.test.tsx`, slice 0b). The failure modes, each case
// named after the mode it witnesses:
//
//   P1  the measured defect (OWN-3): on the holds panel, a re-read while the
//       attempt is pending remounts the form armed, and a second hold sends
//       a second request.
//   P2  the same, through each other acting panel's own re-read: the last
//       inch, the quarantine, the dispatch lane, the case room.
//   P3  every act form the console has (the freeze switch and the two acts
//       that keep no words among them): after a remount (the session ends,
//       the same seat signs in) the form shows her words and is disarmed for
//       pointer, Space, Enter and click, its boxes cannot be edited, and the
//       disarming is in the accessibility tree (`disabled`), not in a colour.
//   P4  no dead control: a request that fails with no answer (the network
//       drops) arms the form again, with her words.
//   P5  the answer arrives after the re-read: accepted empties her words in
//       the remounted form and leaves it as after any accepted act; refused
//       keeps them and arms it; a session that ended keeps them (as issue
//       534 built it). And for every form that keeps her words: accepted
//       after a remount whose panel is not the one that sent the act (so
//       nothing re-reads it), the form on screen is emptied all the same.
//   P6  a second copy of the same form on the page is disarmed too, and two
//       holds started on two copies before either was sent send ONE request.
//   P7  two different acts at once (another item; another act on the same
//       card) do not disarm each other.
//   P7  (continued) for the page's acknowledgment and its manual path, each
//       direction. At the server both stand only if the manual record lands
//       first: an acknowledgment that lands first makes the record refused
//       (`page_delivery.py::record_manual_fallback`). Three other pairs of
//       acts on one item are not held here either way. A notice's signature
//       and refusal, and a reassignment and an on-behalf close, exclude one
//       another at the server, which takes whichever arrives first. The
//       freeze's throw and lift do not: each is refused only when it would
//       move nothing, so a throw and then a lift are both accepted, and from
//       one seat both are out at once only after a read shows the first
//       recorded, so her order decides.
//   P8  another seat signing in on the same page does not inherit the first
//       seat's mark, and the first seat's late answer neither arms nor empties
//       anything of the second's; and the other seat sitting in between does
//       not clear the first seat's mark, so she cannot send her act again
//       when she comes back while it is still out.
//
//   P9  the freeze switch, whose direction flips on a mounted form when the
//       posture its own act returns says so. Her lift reason stays while she
//       types elsewhere. When her own accepted act flips the switch, the box
//       it flips to starts empty, as on main: after her own throw, words she
//       typed to lift an earlier freeze are not offered beside the lift;
//       after her own lift, a throw reason typed before a colleague's freeze
//       is not offered beside the throw; both with the platform's switch
//       standing too (its read names the platform's episode), and under
//       React's StrictMode. Nothing is emptied from the memory: a reason she
//       types after the flip is kept across a sign-in; what she types now
//       survives a sign-in and her refused act; a colleague's act empties
//       nothing; and words she typed after her act was sent survive its
//       acceptance (the attacker's round four, in its own file). Each
//       world gives every episode its own fixture: her own throw's answer
//       is a new frozen episode, her own lift's a new open period.
//
//   P11 the switch's NEXT mount (issue 941, slice 0b): the read names, as an
//       id never shown, the campus episode in which this campus's own switch
//       took its present position, and her unsent reasons are keyed by it. A
//       throw reason typed in one open period is not offered, armed, after a
//       colleague's freeze and lift; it survives the platform's switch thrown
//       and lifted while her campus stayed open; the id is never shown and
//       never sent. (The lift side is the attacker's, in its own file.) On
//       ONE mount a lift still sends the reason she typed after another
//       freeze has replaced hers: an expected failure, its cure the
//       founder's. The throw's side of that road (a throw reason sent, on
//       one mount, after a colleague's freeze and lift) is the attacker's
//       expected failure, in its own file.
//
// Not tested here, and why: a reload of the page (the memory is gone by
// design, as her words are; nothing would ever clear a mark that survived
// one); a request that never settles at all (this slice has no timeout. On
// main a remount armed the act again; here every mount of that act under the
// shell stays disarmed until the request settles or the page reloads (or
// she leaves the console's route, the open finding above), through a session
// end and while another seat sits in between, and nothing on screen says the
// act is pending); an answer lost AFTER the server
// recorded the act (issue 941's main question, slices 1 and 2;
// `ConsoleSeat.attack.r3.test.tsx` keeps it as an expected failure).
//
// Everything drives the PRODUCTION router and shell, with `fetch` answered by
// one hand-written world, as `ConsoleDrafts.test.tsx` does.
import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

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
/** A refusal that is not a session end: the server's own sentence (fictional). */
const COLLEAGUE = 'a colleague already answered this one a moment ago'

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const LIVE_NOTICE = 'aaaaaaaa-0000-4000-8000-000000000002'
const OTHER_NOTICE = 'aaaaaaaa-0000-4000-8000-000000000003'
const TASK_A = 'bbbbbbbb-0000-4000-8000-000000000001'
const TASK_C = 'bbbbbbbb-0000-4000-8000-000000000003'
const STALE_A = 'bbbbbbbb-0000-4000-8000-000000000011'
const QID = 'cccccccc-0000-4000-8000-000000000001'
const QID_2 = 'cccccccc-0000-4000-8000-000000000002'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'
/** An assignment to Dean's own seat: the one the plain acknowledgment is offered on. */
const MINE = 'dddddddd-0000-4000-8000-000000000002'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

// ── the world: one card, every act form the console has ─────────────────

/** Each fixture names the campus episode in which the campus's own switch
 *  took its present position (`campus_episode`, never shown): one fixture
 *  per episode, so no world plays two episodes with one id. */
const OPEN_POSTURE = {
  sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null,
  at: null, last_beat_at: null, campus_episode: '99999999-0000-4000-8000-0000000000a1',
}
/** The campus open again by HER OWN lift: a new open period. */
const OPEN_AFTER_HER_LIFT = { ...OPEN_POSTURE, campus_episode: '99999999-0000-4000-8000-0000000000a2' }
/** The campus open again by a colleague's freeze and lift: a new open period. */
const OPEN_AFTER_A_COLLEAGUE = { ...OPEN_POSTURE, campus_episode: '99999999-0000-4000-8000-0000000000a3' }
/** The campus frozen by HER OWN throw: its own episode. */
const FROZEN_POSTURE = {
  sends_open: false, frozen_for_campus: true, thrown_by: 'dean-rivera',
  reason: 'a burst main in Cadwell Commons', at: '2026-09-28T00:00:00Z',
  last_beat_at: null, campus_episode: '99999999-0000-4000-8000-0000000000f0',
}
/** A campus freeze thrown by a colleague: its own episode. */
const FREEZE_ONE = { ...FROZEN_POSTURE, thrown_by: 'ops-lead',
  campus_episode: '99999999-0000-4000-8000-0000000000f1' }
/** A later campus freeze, thrown by a colleague after freeze one was lifted. */
const FREEZE_TWO = { ...FREEZE_ONE, reason: 'a gas smell at Hargrove Hall',
  at: '2026-09-29T08:00:00Z', campus_episode: '99999999-0000-4000-8000-0000000000f2' }
/** While the PLATFORM's switch stands, the read names the platform's
 *  episode (`console/posture.py`, scope global), whatever the campus does:
 *  the campus switch still offers its throw or its lift. */
const PLATFORM = {
  frozen_globally: true, scope: 'global', thrown_by: 'platform-ops',
  reason: 'a carrier outage across every campus', at: '2026-09-27T22:00:00Z',
}
/** Freeze one standing under the platform's. */
const PLATFORM_CAMPUS_FROZEN = { ...FREEZE_ONE, ...PLATFORM }
/** Her own campus throw under the platform's. */
const PLATFORM_CAMPUS_MINE = { ...FROZEN_POSTURE, ...PLATFORM }
const PLATFORM_CAMPUS_OPEN = {
  ...FROZEN_POSTURE, ...PLATFORM, frozen_for_campus: false,
  campus_episode: OPEN_POSTURE.campus_episode,
} as typeof FROZEN_POSTURE
/** The campus open again by her own lift, under the platform's. */
const PLATFORM_CAMPUS_REOPENED = {
  ...PLATFORM_CAMPUS_OPEN, campus_episode: OPEN_AFTER_HER_LIFT.campus_episode,
}

function escalation(task_id: string, member_ref: string, notice_id = NOTICE): Escalation {
  return {
    task_id, member_ref, notice_id, reason: 'unreached_timeout',
    high_need: false, opened_at: '2026-08-11T14:31:00.000Z',
    notice_owner_ref: 'ops-lead', notice_urgency: 'urgent',
    notice_harm_correction: false, notice_state: 'notice_active',
  }
}
function quarantined(quarantine_id = QID): Quarantined {
  return {
    quarantine_id, reason: 'undrainable intake_overflow row: ValueError',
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
  return {
    pages: [page], assignments: [theirs, mine], follow_ups: [],
  } as OpenDispatch
}
/** A notice awaiting its signature: both the sign and the refuse are offered. */
function draftNotice(notice_id = NOTICE): CardNotice {
  return {
    notice_id, state: 'draft', owner_ref: 'ops-lead', urgency: 'urgent',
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
 *  live notice (slot 1), and an open clock. */
function cardHolds(): CardHolds {
  return {
    card_id: CARD, overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' },
               { audience_idx: 1, status: 'unserved' }],
    in_flight: [{ notice_id: LIVE_NOTICE, audience_idx: 1, state: 'notice_active' }],
    open_tasks: [{ task_id: STALE_A, kind: 'waiting_card', opened_at: '2026-08-11T12:00:00.000Z' }],
    correction_holds: [], rest_holds: [], sms_only: true, attempt_open: true,
  } as CardHolds
}

type Answer = Response | [unknown, number]
const response = (a: Answer) => (a instanceof Response ? a : json(a[0], a[1]))

/** One POST the world is holding: its answer has not come back yet. */
type Held = {
  url: string
  /** The answer arrives. */
  answer: (a: Answer) => void
  /** The request fails with no answer at all (the network dropped). */
  drop: () => void
}

/** The wire. Reads answer from `w.reads`; every POST is logged; a POST whose
 *  route `w.pending` names is HELD until the test answers it, every other
 *  one is answered at once by `w.answer`; the seam answers 401 while
 *  `w.ended`. */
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
      posture: OPEN_POSTURE as typeof OPEN_POSTURE | typeof FROZEN_POSTURE,
    },
    /** How many times each read was asked: a re-read is one more. */
    asked: {} as Record<string, number>,
    answer: (_url: string): Answer => [{}, 200],
    pending: (_url: string): boolean => false,
    posts: [] as Array<{ url: string; body: string }>,
    held: [] as Held[],
    /** When set, the next read of that name is held until the test lets it
     *  through: a real network's latency, during which the panel shows
     *  nothing and its rows unmount. */
    slow: null as string | null,
    slowed: [] as Array<() => void>,
  }
  const read = (name: string, body: unknown) => {
    w.asked[name] = (w.asked[name] ?? 0) + 1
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
      if (w.pending(url)) {
        return new Promise<Response>((yes, no) => {
          w.held.push({
            url,
            answer: (a) => yes(response(a)),
            drop: () => no(new TypeError('Failed to fetch')),
          })
        })
      }
      return Promise.resolve(response(w.answer(url)))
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
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(json({
        active: false, campus_wide_active: false, automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      }))
    }
    if (url.endsWith('/send-posture')) return read('posture', w.reads.posture)
    return Promise.resolve(json({ detail: `this world serves no ${url}` }, 404))
  })
  return w
}
type World = ReturnType<typeof world>

async function open(strict = false) {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  // `strict`: as `main.tsx` mounts it, React's development double renders
  // and double effects included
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

/** The session ends while she works (found by the tab's look), and `who`
 *  signs in again: every panel unmounts and mounts again from its read. */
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

function set(el: Box, value: string) {
  fireEvent.change(el, { target: { value } })
}

/** Long enough for any hold to have committed, measured off the drawn clock
 *  and spent on the case's one clock at once (see beforeEach). */
function outlast(ms: number) {
  return vi.advanceTimersByTimeAsync(ms === FREEZE_HOLD_MS ? 2 * FREEZE_HOLD_MS : 2 * HOLD_MS)
}

// ── the drivers: every act form the console has ─────────────────────────

type Form = {
  name: string
  /** The boxes that carry her words for this act, in the order they are
   *  filled, with what is put in each (none for the two acknowledgments). */
  words: Array<[string, string]>
  /** The act's route, as the POST is logged. */
  route: string
  ms: number
  /** Whatever must be done before its boxes are on screen. */
  uncover?: (c: HTMLElement) => void
  /** The form's hold control. */
  button: (c: HTMLElement) => HTMLButtonElement
}

const lifted = (c: HTMLElement) => {
  const cover = c.querySelector('.freezebox .freezecover') as HTMLElement | null
  if (cover) fireEvent.click(cover)
}
/** The hold control in the form that holds box `id`. */
const within = (id: string, form: string) => (c: HTMLElement) =>
  box(c, id)!.closest(form)!.querySelector('.signhold') as HTMLButtonElement
/** The hold control whose label names `act`. */
const labelled = (act: string) => (c: HTMLElement) =>
  [...c.querySelectorAll('.signhold')]
    .find((el) => el.textContent!.includes(act)) as HTMLButtonElement

const FORMS: Form[] = [
  { name: 'the freeze switch', words: [['freeze-reason', 'a burst main in Cadwell Commons']],
    route: '/api/console/send-posture/freeze', ms: FREEZE_HOLD_MS, uncover: lifted,
    button: within('freeze-reason', '.freezebox') },
  { name: 'the case room signature', words: [[`why-${NOTICE}`, 'the outage is real; the entrance is open']],
    route: `/api/console/notices/${NOTICE}/approve`, ms: HOLD_MS, button: within(`why-${NOTICE}`, '.theact') },
  { name: 'the case room refusal', words: [[`no-${NOTICE}`, 'the entrance named is closed too']],
    route: `/api/console/notices/${NOTICE}/reject`, ms: HOLD_MS, button: within(`no-${NOTICE}`, '.theact') },
  { name: 'the last inch close', words: [[`walk-${TASK_A}`, 'walked to the room; she answered the door']],
    route: `/api/console/escalations/${TASK_A}/resolve`, ms: HOLD_MS, button: within(`walk-${TASK_A}`, '.escact') },
  { name: 'the re-admission', words: [[`put-${QID}`, 'the row is a real report; it goes back to intake']],
    route: `/api/console/quarantine/${QID}/readmit`, ms: HOLD_MS, button: within(`put-${QID}`, '.escact') },
  { name: 'the page acknowledgment', words: [],
    route: `/api/console/pages/${PAGE}/acknowledge`, ms: HOLD_MS,
    button: labelled('Hold to acknowledge the page') },
  { name: 'the manual path', words: [[`manual-outcome-${PAGE}`, 'reached'], [`manual-reached-${PAGE}`, 'desk-log-17']],
    route: `/api/console/pages/${PAGE}/manual-fallback`, ms: HOLD_MS,
    button: within(`manual-outcome-${PAGE}`, '.escact') },
  { name: 'the on-behalf close', words: [[`behalf-${ASSIGNMENT}`, 'the day seat is off shift; I took it']],
    route: `/api/console/assignments/${ASSIGNMENT}/acknowledge-on-behalf`, ms: HOLD_MS,
    button: within(`behalf-${ASSIGNMENT}`, '.escact') },
  { name: 'the reassignment',
    words: [[`reseat-${ASSIGNMENT}`, 'facilities-night'], [`rewhy-${ASSIGNMENT}`, 'the day seat went home']],
    route: `/api/console/assignments/${ASSIGNMENT}/reassign`, ms: HOLD_MS,
    button: within(`reseat-${ASSIGNMENT}`, '.escact') },
  { name: 'the assignment acknowledgment', words: [],
    route: `/api/console/assignments/${MINE}/acknowledge`, ms: HOLD_MS,
    button: labelled('Hold to acknowledge the assignment') },
  { name: 'the assign form', words: [['assign-card', CARD], ['assign-seat', 'facilities-night']],
    route: `/api/console/cards/${CARD}/assign`, ms: HOLD_MS, button: within('assign-card', '.escact') },
  { name: 'the attempt to reach', words: [[`hold-attempt-${CARD}`, 'rang back from the campus desk; no answer']],
    route: `/api/console/cards/${CARD}/contact-attempted`, ms: HOLD_MS,
    button: within(`hold-attempt-${CARD}`, '.escact') },
  { name: 'the handoff', words: [[`hold-overlay-${CARD}`, 'she was on the line with the dispatcher']],
    route: `/api/console/cards/${CARD}/handoff-confirmed`, ms: HOLD_MS,
    button: within(`hold-overlay-${CARD}`, '.escact') },
  { name: 'the discharge', words: [[`hold-aud-${CARD}-0`, 'these residents moved out last week']],
    route: `/api/console/cards/${CARD}/audiences/0/discharge`, ms: HOLD_MS,
    button: within(`hold-aud-${CARD}-0`, '.escact') },
  { name: 'the notice resolve', words: [[`hold-notice-${LIVE_NOTICE}`, 'the water is back on']],
    route: `/api/console/notices/${LIVE_NOTICE}/resolve`, ms: HOLD_MS,
    button: within(`hold-notice-${LIVE_NOTICE}`, '.escact') },
  { name: 'the clock answer', words: [[`hold-task-${STALE_A}`, 'called the hall office; on its way']],
    route: `/api/console/stale/${STALE_A}/resolve`, ms: HOLD_MS,
    button: within(`hold-task-${STALE_A}`, '.escact') },
]
const form = (name: string) => FORMS.find((f) => f.name === name)!

function fill(c: HTMLElement, f: Form) {
  f.uncover?.(c)
  for (const [id, value] of f.words) set(box(c, id)!, value)
}
/** Hold the form's control and wait until its request has left. */
async function press(c: HTMLElement, f: Form, w: World) {
  const before = w.posts.length
  const control = f.button(c)
  expect(control.disabled, `${f.name}: the act is not armed`).toBe(false)
  fireEvent.pointerDown(control)
  // three drawn holds in all for the request to leave, the first spent at once
  const due = Date.now() + f.ms * 3
  await act(async () => { await vi.advanceTimersByTimeAsync(f.ms) })
  await waitFor(() => expect(w.posts.length).toBe(before + 1), { timeout: due - Date.now() })
  expect(w.posts[before].url).toBe(f.route)
}
/** What each of the form's boxes holds now (absent: null). */
const held = (c: HTMLElement, f: Form) => f.words.map(([id]) => box(c, id)?.value ?? null)
const typed = (f: Form) => f.words.map(([, value]) => value)
const sent = (w: World, f: Form) => w.posts.filter((p) => p.url === f.route).length

/** The form stands disarmed: her words shown, no box she can edit, and the
 *  hold control disabled, all of it in the accessibility tree (`disabled`
 *  is what an assistive technology reads), never a colour alone. */
function expectDisarmed(c: HTMLElement, f: Form, why: string) {
  expect(held(c, f), `${f.name}: ${why}: her words are not shown`).toEqual(typed(f))
  for (const [id] of f.words) {
    expect(box(c, id)!.matches(':disabled'), `${f.name}: ${why}: the box ${id} can be edited`)
      .toBe(true)
  }
  expect(f.button(c).matches(':disabled'), `${f.name}: ${why}: the hold is armed`).toBe(true)
}
/** The form stands armed with her words, every box editable. */
function expectArmed(c: HTMLElement, f: Form, why: string) {
  expect(held(c, f), `${f.name}: ${why}: her words are lost`).toEqual(typed(f))
  for (const [id] of f.words) {
    expect(box(c, id)!.matches(':disabled'), `${f.name}: ${why}: the box ${id} is dead`).toBe(false)
  }
  expect(f.button(c).disabled, `${f.name}: ${why}: the hold is dead`).toBe(false)
}
/** Every way a seat could try the act again: a pointer hold, a Space hold,
 *  Enter, a click. Each is held past the act's own clock. */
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

// One fake clock for the whole case, assertions included. It also moves with
// the real clock, so waitFor still ends; press and outlast spend a hold on it
// at once. It carries every timer vitest fakes by default (timeouts,
// intervals, animation frames, performance and Date among them), so a hold
// control measures a held press on it and every clock the console starts
// earlier in the case moves on with it. queueMicrotask and nextTick stay real,
// as vitest leaves them. So does AbortSignal.timeout, which a hold spent at once
// would not move: the console starts none today, and a case in which it does
// fails (see afterEach) instead of passing without having seen it run out.
beforeEach(() => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  vi.spyOn(AbortSignal, 'timeout')
})

afterEach(() => {
  cleanup()
  const unmoved = vi.mocked(AbortSignal.timeout).mock.calls.length
  vi.restoreAllMocks() // before the real timers return: a case may have spied on a fake one
  vi.useRealTimers()
  window.history.replaceState({}, '', '/')
  expect(unmoved, 'the console started an AbortSignal.timeout, which the fake clock of these '
    + 'cases does not move: put it on that clock before relying on them').toBe(0)
})

// ── P1, P5, P7: the measured defect, on the holds panel ──────────────────

/** OWN-3's road: the attempt held and pending, the clock on the same card
 *  answered, the holds panel reads again and the attempt's form remounts. */
async function attemptPendingThroughAReread(w: World) {
  const attempt = form('the attempt to reach')
  const clock = form('the clock answer')
  const handoff = form('the handoff')
  w.pending = (url) => url === attempt.route
  const c = await open()
  fill(c, attempt)
  await press(c, attempt, w)
  // P7: other acts on the same card are not disarmed by this one
  fill(c, clock)
  fill(c, handoff)
  expectArmed(c, handoff, 'another act on the same card, while the attempt is in flight')
  expectDisarmed(c, attempt, 'the form that sent it, while its request is in flight')
  // the clock's answer comes back: the holds panel reads again, and while
  // that read is on the wire every row is gone; then every row remounts
  w.slow = 'holds'
  await press(c, clock, w)
  await waitFor(() => expect(w.slowed).toHaveLength(1))
  await waitFor(() => expect(box(c, `hold-attempt-${CARD}`), 'the rows did not unmount').toBeNull())
  await act(async () => { w.slowed[0]() })
  await waitFor(() => expect(box(c, `hold-attempt-${CARD}`)).toBeTruthy())
  return { c, attempt }
}

describe('issue 941 slice 0 — P1: the measured defect (OWN-3), on the holds panel', () => {
  it('the attempt held and pending, the clock answered on the same card: after the '
     + 'panel reads again her words are shown, the form is disarmed, and a second hold '
     + 'sends nothing; accepted, the remounted form is emptied (P5)', async () => {
    const w = world()
    const { c, attempt } = await attemptPendingThroughAReread(w)
    await tryAgain(c, attempt)
    expect(sent(w, attempt), 'two attempts sent in her name, though she made one').toBe(1)
    expectDisarmed(c, attempt, 'remounted by the re-read, its request still in flight')

    // P5, accepted: her words are emptied in the form now on screen, and it
    // is as after any accepted act (empty, editable, nothing armed)
    await act(async () => { w.held[0].answer([{}, 200]) })
    await waitFor(() => expect(box(c, `hold-attempt-${CARD}`)?.value).toBe(''))
    expect(box(c, `hold-attempt-${CARD}`)!.matches(':disabled')).toBe(false)
    expect(attempt.button(c).disabled, 'the act is armed with nothing typed').toBe(true)
    expect(sent(w, attempt)).toBe(1)
  }, 30000)

  it('P5, refused: the answer arrives after the re-read; her words stay and the '
     + 'remounted form is armed again', async () => {
    const w = world()
    const { c, attempt } = await attemptPendingThroughAReread(w)
    expectDisarmed(c, attempt, 'remounted by the re-read, its request still in flight')
    await act(async () => { w.held[0].answer([{ detail: COLLEAGUE }, 409]) })
    await waitFor(() => expectArmed(c, attempt, 'refused'))
    // armed means armed: one more hold is a new act, and it is sent
    await press(c, attempt, w)
    expect(sent(w, attempt)).toBe(2)
  }, 30000)

  it('P5, the session ended: the answer is a 401 after the re-read; the same seat '
     + 'signs in again and finds her words, armed, the act sent once', async () => {
    const w = world()
    const { c, attempt } = await attemptPendingThroughAReread(w)
    expectDisarmed(c, attempt, 'remounted by the re-read, its request still in flight')
    w.ended = true
    await act(async () => { w.held[0].answer([{ detail: SEAM }, 401]) })
    await screen.findByRole('alert')
    signIn(DEAN.handle)
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await panelsStand(c)
    await waitFor(() => expectArmed(c, attempt, 'after the sign-in'))
    expect(sent(w, attempt)).toBe(1)
  }, 30000)
})

// ── P2, P7: each other acting panel, through its own re-read ─────────────

type Reread = {
  panel: string
  /** The act held while its request is pending. */
  held: Form
  /** Another act on the same panel, answered at once: the panel reads again. */
  other: Form
  read: string
  setup: (w: World) => void
}
const REREADS: Reread[] = [
  { panel: 'the last inch', read: 'escalations', held: form('the last inch close'),
    other: { ...form('the last inch close'), name: 'the other close',
             words: [[`walk-${TASK_C}`, 'she called back from the library']],
             route: `/api/console/escalations/${TASK_C}/resolve`, button: within(`walk-${TASK_C}`, '.escact') },
    setup: (w) => { w.reads.escalations = [escalation(TASK_A, 'esc-plain'), escalation(TASK_C, 'esc-other')] } },
  { panel: 'the quarantine', read: 'quarantine', held: form('the re-admission'),
    other: { ...form('the re-admission'), name: 'the other re-admission',
             words: [[`put-${QID_2}`, 'a second real report, destroyed by the same fault']],
             route: `/api/console/quarantine/${QID_2}/readmit`, button: within(`put-${QID_2}`, '.escact') },
    setup: (w) => { w.reads.quarantined = [quarantined(QID), quarantined(QID_2)] } },
  { panel: 'the dispatch lane', read: 'dispatch', held: form('the on-behalf close'),
    other: form('the page acknowledgment'), setup: () => {} },
  { panel: 'the case room', read: 'notices', held: form('the case room signature'),
    other: { ...form('the case room refusal'), name: 'the other notice\'s refusal',
             words: [[`no-${OTHER_NOTICE}`, 'this one names the wrong building']],
             route: `/api/console/notices/${OTHER_NOTICE}/reject`,
             button: within(`no-${OTHER_NOTICE}`, '.theact') },
    setup: (w) => { w.reads.notices = [draftNotice(NOTICE), draftNotice(OTHER_NOTICE)] } },
]

describe('issue 941 slice 0 — P2: each acting panel\'s own re-read', () => {
  it.each(REREADS.map((r) => [r.panel, r] as const))(
    '%s: one act held and pending, another answered on the same panel; after the '
    + 'panel reads again the first is shown disarmed, a second hold sends nothing, '
    + 'and its answer, when it comes, empties it', async (_n, r) => {
      const w = world()
      r.setup(w)
      w.pending = (url) => url === r.held.route
      const c = await open()
      fill(c, r.held)
      await press(c, r.held, w)
      // P7: another item's act on the same panel is not disarmed by this one
      fill(c, r.other)
      if (r.other.words.length) expectArmed(c, r.other, 'another act, while the first is in flight')
      // the other act's answer comes back: the panel reads again, its rows
      // are gone while that read is on the wire, then they remount
      w.slow = r.read
      await press(c, r.other, w)
      await waitFor(() => expect(w.slowed).toHaveLength(1))
      await waitFor(() => expect(box(c, r.held.words[0][0]), 'the rows did not unmount').toBeNull())
      await act(async () => { w.slowed[0]() })
      await waitFor(() => expect(box(c, r.held.words[0][0])).toBeTruthy())
      await tryAgain(c, r.held)
      expect(sent(w, r.held), `two of ${r.held.name} sent in her name, though she made one`).toBe(1)
      expectDisarmed(c, r.held, 'remounted by the re-read, its request still in flight')
      await act(async () => { w.held[0].answer([{}, 200]) })
      await waitFor(() => expect(held(c, r.held)[0]).toBe(''))
      expect(r.held.button(c).disabled, 'the act is armed with nothing typed').toBe(true)
    }, 30000)
})

// ── P3, P4: every act form, across a remount ─────────────────────────────

describe('issue 941 slice 0 — P3, P4: every act form, remounted while its act is in flight', () => {
  it.each(FORMS.map((f) => [f.name, f] as const))(
    '%s: held and pending, the session ends and the same seat signs in: disarmed with '
    + 'her words for every kind of press; the request then fails with no answer, and '
    + 'the form is armed again with her words', async (_n, f) => {
      const w = world()
      w.pending = (url) => url === f.route
      const c = await open()
      fill(c, f)
      await press(c, f, w)
      expectDisarmed(c, f, 'the form that sent it, while its request is in flight')
      await endAndSignIn(c, w)
      f.uncover?.(c)
      await tryAgain(c, f)
      expect(sent(w, f), `two of ${f.name} sent in her name, though she made one`).toBe(1)
      expectDisarmed(c, f, 'remounted after the sign-in, its request still in flight')
      // P4: the request fails without an answer: no dead control
      await act(async () => { w.held[0].drop() })
      await waitFor(() => expectArmed(c, f, 'after a request that failed with no answer'))
    }, 30000)
})

describe('issue 941 slice 0 — P5: accepted after a remount, every form that keeps her words', () => {
  it.each(FORMS.filter((f) => f.words.length > 0).map((f) => [f.name, f] as const))(
    '%s: held and pending, the session ends and the same seat signs in; accepted, '
    + 'the form now on screen is emptied, and no sealed words stand armed', async (_n, f) => {
      const w = world()
      w.pending = (url) => url === f.route
      const c = await open()
      fill(c, f)
      await press(c, f, w)
      await endAndSignIn(c, w)
      f.uncover?.(c)
      // the answer reaches the form that sent it, which is gone; the form on
      // screen is another mount, and must show what the answer did
      await act(async () => { w.held[0].answer([{}, 200]) })
      await waitFor(() => expect(held(c, f).filter((v) => v !== null && v !== ''),
        `${f.name}: the words just sealed stand in the form on screen`).toEqual([]))
      expect(f.button(c).disabled, `${f.name}: the act is armed with nothing typed`).toBe(true)
      for (const [id] of f.words) {
        const el = box(c, id)
        if (el) expect(el.matches(':disabled'), `${f.name}: the box ${id} is dead`).toBe(false)
      }
      expect(sent(w, f)).toBe(1)
    }, 30000)
})

// ── the clock the cases spend ────────────────────────────────────────────

describe('issue 941 slice 0 — the clock a case spends is the clock the console runs on', () => {
  it.each([
    ['a timeout of one and a half drawn holds', (ends: () => void) => { setTimeout(ends, 1.5 * HOLD_MS) }],
    ['an interval of one and a half drawn holds', (ends: () => void) => { const id = setInterval(() => { clearInterval(id); ends() }, 1.5 * HOLD_MS) }],
    ['a drain of one and a half drawn holds, drawn frame by frame, as the hold controls draw theirs,', (ends: () => void) => {
      const from = performance.now()
      const step = () => { if (performance.now() - from < 1.5 * HOLD_MS) requestAnimationFrame(step); else ends() }
      requestAnimationFrame(step)
    }],
  ] as const)('%s that starts as her request leaves has run out after she tries again, '
     + 'while that request is still out', async (_clock, start) => {
    const w = world()
    const attempt = form('the attempt to reach')
    let ranOut = false
    // The wire starts the clock at the instant the console sends her attempt,
    // as a lapse of the mark or a resend of an unanswered request would. Her
    // attempt then stays out for the two drawn holds that tryAgain spends.
    w.pending = (url) => {
      if (url !== attempt.route) return false
      start(() => { ranOut = true })
      return true
    }
    const c = await open()
    fill(c, attempt)
    await press(c, attempt, w)
    await endAndSignIn(c, w)
    await tryAgain(c, attempt)
    expect(ranOut, 'a clock of one and a half holds, started when her request left, was cut off: nothing that '
      + 'takes longer than the hold can be seen by any case here').toBe(true)
  }, 30000)
})

// ── P6: a second copy of the same form ───────────────────────────────────

describe('issue 941 slice 0 — P6: a second copy of the same act on the page', () => {
  it('two copies of one close: a hold on each, started before either is sent, '
     + 'sends one request; while it is in flight both copies are disarmed; '
     + 'refused, both are armed again', async () => {
    const w = world()
    // the same task listed twice (two rows, one act): a constructed read,
    // standing for any page that shows one act in two places
    w.reads.escalations = [escalation(TASK_A, 'esc-plain'), escalation(TASK_A, 'esc-again', LIVE_NOTICE)]
    const close = form('the last inch close')
    w.pending = (url) => url === close.route
    const c = await open()
    await waitFor(() => expect(c.querySelectorAll(`[id="walk-${TASK_A}"]`)).toHaveLength(2))
    const copies = () => [...c.querySelectorAll(`[id="walk-${TASK_A}"]`)] as HTMLInputElement[]
    const holds = () => copies().map((el) => el.closest('.escact')!.querySelector('.signhold') as HTMLButtonElement)
    const words = 'walked to the room; she answered the door'
    for (const el of copies()) set(el, words)
    for (const b of holds()) expect(b.disabled).toBe(false)
    for (const b of holds()) fireEvent.pointerDown(b)
    await act(async () => { await outlast(HOLD_MS) })
    expect(sent(w, close), 'one act, held in two places, sent twice').toBe(1)
    for (const [i, el] of copies().entries()) {
      expect(el.value, `copy ${i}: her words`).toBe(words)
      expect(el.matches(':disabled'), `copy ${i}: the box can be edited`).toBe(true)
      expect(holds()[i].matches(':disabled'), `copy ${i}: the hold is armed`).toBe(true)
    }
    await act(async () => { w.held[0].answer([{ detail: COLLEAGUE }, 409]) })
    await waitFor(() => { for (const b of holds()) expect(b.disabled).toBe(false) })
    for (const el of copies()) expect(el.value).toBe(words)
  }, 30000)
})

// ── P8: another seat on the same page ───────────────────────────────────

describe('issue 941 slice 0 — P8: another seat signs in on the same page', () => {
  it('the second seat does not inherit the first seat\'s mark; the first seat\'s '
     + 'late answer neither arms nor empties anything of the second\'s', async () => {
    const w = world()
    const attempt = form('the attempt to reach')
    w.pending = (url) => url === attempt.route
    const c = await open()
    fill(c, attempt)
    await press(c, attempt, w)
    // Dean's session ends while her attempt is on the wire; Lead sits down
    await endAndSignIn(c, w, LEAD)
    expect(box(c, `hold-attempt-${CARD}`)!.value, 'Dean\'s words stand before Lead').toBe('')
    expect(box(c, `hold-attempt-${CARD}`)!.matches(':disabled'),
      'Lead inherited Dean\'s act in flight').toBe(false)
    // Lead makes her own attempt, with her own words, and it is on the wire too
    const leads = { ...attempt, words: [[`hold-attempt-${CARD}`, 'walked to the hall; nobody at the door']] as Array<[string, string]> }
    fill(c, leads)
    await press(c, leads, w)
    // Dean's answer comes back late: accepted
    await act(async () => { w.held[0].answer([{}, 200]) })
    expectDisarmed(c, leads, 'after the other seat\'s late answer')
    // Lead's room remounts (her session ends, she signs in again): still hers, still in flight
    await endAndSignIn(c, w, LEAD)
    await tryAgain(c, leads)
    expect(sent(w, attempt), 'one attempt each, and no more').toBe(2)
    expectDisarmed(c, leads, 'remounted, her own request still in flight')
    await act(async () => { w.held[1].answer([{ detail: COLLEAGUE }, 409]) })
    await waitFor(() => expectArmed(c, leads, 'her own act refused'))
  }, 30000)

  it('the first seat, back at the page while her act is still out, finds it '
     + 'disarmed: another seat sitting in between did not clear her mark', async () => {
    // an act that keeps no words: nothing else would disarm it once her
    // words are dropped for the other seat
    const w = world()
    const ack = form('the page acknowledgment')
    w.pending = (url) => url === ack.route
    const c = await open()
    await press(c, ack, w)
    await endAndSignIn(c, w, LEAD)
    await endAndSignIn(c, w, DEAN)
    await tryAgain(c, ack)
    expect(sent(w, ack), 'her acknowledgment sent twice, though she made one').toBe(1)
    expectDisarmed(c, ack, 'back at the page, her request still out')
    await act(async () => { w.held[0].drop() })
    await waitFor(() => expectArmed(c, ack, 'after a request that failed with no answer'))
  }, 30000)
})

// ── P7 continued: the page's acknowledgment and its manual path ─────────

describe('issue 941 slice 0 — P7: the page acknowledgment and the manual path, each out while the other is sent', () => {
  it.each([
    ['the page acknowledgment', 'the manual path'],
    ['the manual path', 'the page acknowledgment'],
  ] as const)('%s in flight: %s is armed and sends its own request', async (first, second) => {
    const w = world()
    const out = form(first)
    const next = form(second)
    w.pending = (url) => url === out.route
    const c = await open()
    fill(c, out)
    await press(c, out, w)
    expectDisarmed(c, out, 'its request in flight')
    fill(c, next)
    expectArmed(c, next, `while ${first} is in flight`)
    await press(c, next, w)
    expect(sent(w, out)).toBe(1)
    expect(sent(w, next)).toBe(1)
  }, 30000)
})

// ── P9: a draft key that changes on a mounted form ───────────────────────

describe('issue 941 slice 0 — P9: the freeze switch\'s direction flips on the same mount', () => {
  it('after her throw is accepted, the lift reason she types stays in its box and the '
     + 'lift stays armed while she types in another box', async () => {
    const w = world()
    w.answer = (url) => url.endsWith('/send-posture/freeze') ? [FROZEN_POSTURE, 200] : [{}, 200]
    const c = await open()
    const thrown = form('the freeze switch')
    fill(c, thrown)
    await press(c, thrown, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    lifted(c)
    const lift = { ...thrown, name: 'the lift', route: '/api/console/send-posture/freeze/lift',
                   words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }
    fill(c, lift)
    expectArmed(c, lift, 'her lift reason typed')
    // she types in any other box: every keystroke is a write to the memory
    set(box(c, `walk-${TASK_A}`)!, 'walked to the room')
    set(box(c, `put-${QID}`)!, 'the row is a real report')
    expectArmed(c, lift, 'after she typed in other boxes')
  }, 30000)

  // (Until part one of the split of pull request 974 this case asserted the
  // opposite: that the words she typed to lift an earlier freeze come back
  // beside the lift after her own throw. They were typed for a freeze that
  // is over. On the mount her own throw flips, the lift box starts empty,
  // as on main, and the case says so.)
  it.each([
    ['a campus freeze alone', FREEZE_ONE, OPEN_POSTURE, FROZEN_POSTURE],
    ['the platform freeze standing', PLATFORM_CAMPUS_FROZEN, PLATFORM_CAMPUS_OPEN, PLATFORM_CAMPUS_MINE],
  ] as const)('%s: words she typed to lift an earlier freeze are not offered, armed, beside the '
     + 'lift after her own throw is accepted on this mount', async (_n, before, between, after) => {
    const w = world()
    w.reads.posture = before
    const c = await open()
    lifted(c)
    const earlier = 'the main is repaired; sends may resume'
    set(box(c, 'freeze-reason')!, earlier)
    // a colleague lifts that campus freeze while her session ends; she signs in again
    w.reads.posture = between
    await endAndSignIn(c, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover'))
    lifted(c)
    expect(box(c, 'freeze-reason')!.value, 'her lift words stand beside the throw').toBe('')
    w.answer = (url) => url.endsWith('/send-posture/freeze') ? [after, 200] : [{}, 200]
    const thrown = form('the freeze switch')
    fill(c, thrown)
    await press(c, thrown, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    lifted(c)
    expect(box(c, 'freeze-reason')!.value === earlier,
      'her reason for lifting an earlier freeze stands beside the lift of her own').toBe(false)
    expect(thrown.button(c).disabled, 'the lift is armed with a reason typed for an earlier freeze')
      .toBe(true)
  }, 30000)

  it.each([
    ['a campus freeze alone', OPEN_POSTURE, FREEZE_ONE, OPEN_AFTER_HER_LIFT],
    ['the platform freeze standing', PLATFORM_CAMPUS_OPEN, PLATFORM_CAMPUS_FROZEN, PLATFORM_CAMPUS_REOPENED],
  ] as const)('%s: a throw reason she typed before a colleague\'s freeze is not offered, armed, '
     + 'beside the throw after her own lift is accepted on this mount', async (_n, before, between, after) => {
    const w = world()
    w.reads.posture = before
    const c = await open()
    lifted(c)
    const unsent = 'a smell of smoke near the dining hall'
    set(box(c, 'freeze-reason')!, unsent)
    // a colleague throws while her session ends; she signs in to a frozen campus
    w.reads.posture = between
    await endAndSignIn(c, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    const lift = { ...form('the freeze switch'), name: 'the lift',
                   route: '/api/console/send-posture/freeze/lift',
                   words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }
    fill(c, lift)
    w.answer = (url) => url.endsWith('/freeze/lift') ? [after, 200] : [{}, 200]
    await press(c, lift, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover'))
    lifted(c)
    expect(box(c, 'freeze-reason')!.value === unsent,
      'her throw reason from before the freeze stands beside the throw of the campus she just opened')
      .toBe(false)
    expect(form('the freeze switch').button(c).disabled,
      'the throw is armed with a reason typed before a freeze that is over').toBe(true)
  }, 30000)

  it('words she types to lift the freeze that stands come back, armed, after a sign-in, '
     + 'and survive her refused lift', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    const lift = { ...form('the freeze switch'), name: 'the lift',
                   route: '/api/console/send-posture/freeze/lift',
                   words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }
    const c = await open()
    fill(c, lift)
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, lift, 'back at the switch, the same freeze standing')
    w.answer = () => [{ detail: COLLEAGUE }, 409]
    await press(c, lift, w)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent).toContain(COLLEAGUE))
    expectArmed(c, lift, 'her lift refused')
  }, 30000)

  it('a throw reason she types now, the campus open, survives a sign-in and her refused '
     + 'throw, armed', async () => {
    const w = world()
    const c = await open()
    const thrown = form('the freeze switch')
    fill(c, thrown)
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, thrown, 'back after a sign-in, the campus still open')
    w.answer = () => [{ detail: COLLEAGUE }, 409]
    await press(c, thrown, w)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent).toContain(COLLEAGUE))
    expectArmed(c, thrown, 'her throw refused')
  }, 30000)

  it('under React\'s development double renders and effects: words she typed to lift an '
     + 'earlier freeze are not offered beside the lift after her own throw', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    const c = await open(true)
    lifted(c)
    const earlier = 'the main is repaired; sends may resume'
    set(box(c, 'freeze-reason')!, earlier)
    w.reads.posture = OPEN_POSTURE
    await endAndSignIn(c, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover'))
    w.answer = (url) => url.endsWith('/send-posture/freeze') ? [FROZEN_POSTURE, 200] : [{}, 200]
    const thrown = form('the freeze switch')
    fill(c, thrown)
    await press(c, thrown, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    lifted(c)
    // any write to the memory elsewhere must not bring the old words back
    set(box(c, `walk-${TASK_A}`)!, 'walked to the room')
    expect(box(c, 'freeze-reason')!.value === earlier,
      'her reason for lifting an earlier freeze stands beside the lift of her own').toBe(false)
    expect(thrown.button(c).disabled, 'the lift is armed with a reason typed for an earlier freeze')
      .toBe(true)
  }, 30000)

  it('after her own throw flips the switch, the lift reason she then types is kept: it '
     + 'survives her session ending and comes back, armed, beside the lift of her freeze', async () => {
    const w = world()
    w.answer = (url) => url.endsWith('/send-posture/freeze') ? [FROZEN_POSTURE, 200] : [{}, 200]
    const c = await open()
    const thrown = form('the freeze switch')
    fill(c, thrown)
    await press(c, thrown, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover to thaw'))
    lifted(c)
    const lift = { ...thrown, name: 'the lift', route: '/api/console/send-posture/freeze/lift',
                   words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }
    fill(c, lift)
    w.reads.posture = FROZEN_POSTURE
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, lift, 'back at the switch, her freeze standing')
  }, 30000)

  it('a colleague\'s act empties nothing: her words to lift the campus freeze that still stands '
     + 'are shown, armed, after the platform\'s switch is thrown and she signs in again', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    const lift = { ...form('the freeze switch'), name: 'the lift',
                   route: '/api/console/send-posture/freeze/lift',
                   words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }
    const c = await open()
    fill(c, lift)
    // a colleague throws the platform's switch; the campus freeze still stands
    w.reads.posture = PLATFORM_CAMPUS_FROZEN
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, lift, 'the campus freeze she typed for still standing')
  }, 30000)
})

// ── P11: a freeze reason belongs to its freeze, at the switch's next mount ──

describe('issue 941 slice 0b — P11: a freeze reason belongs to the episode it was typed in', () => {
  const throwing = form('the freeze switch')
  const lifting = { ...throwing, name: 'the lift', route: '/api/console/send-posture/freeze/lift',
                    words: [['freeze-reason', 'the main is repaired; sends may resume']] as Array<[string, string]> }

  it('a throw reason typed while the campus was open is not offered, armed, after a '
     + 'colleague\'s freeze and lift when she signs in again', async () => {
    const w = world()
    w.reads.posture = OPEN_POSTURE
    const c = await open()
    fill(c, throwing)
    // a colleague freezes the campus and lifts it while her session ends
    w.reads.posture = OPEN_AFTER_A_COLLEAGUE
    await endAndSignIn(c, w)
    lifted(c)
    expect(box(c, 'freeze-reason')!.value === typed(throwing)[0],
      'her throw reason from an open period that is over stands beside the throw').toBe(false)
    expect(throwing.button(c).disabled,
      'the throw is armed with a reason typed before a colleague\'s freeze and lift').toBe(true)
  }, 30000)

  it('a throw reason survives the platform\'s switch thrown and lifted while the campus '
     + 'stayed open, armed', async () => {
    const w = world()
    w.reads.posture = OPEN_POSTURE
    const c = await open()
    fill(c, throwing)
    // the platform's switch is thrown while her session ends; her campus stays open
    w.reads.posture = PLATFORM_CAMPUS_OPEN
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, throwing, 'the platform frozen, her campus still in the same open period')
    // the platform's switch is lifted while her session ends again
    w.reads.posture = OPEN_POSTURE
    await endAndSignIn(c, w)
    lifted(c)
    expectArmed(c, throwing, 'every switch open, her campus still in the same open period')
  }, 30000)

  it('the campus episode is never shown to her, and is named on her lift so another freeze '
     + 'cannot be lifted by mistake', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    w.answer = (url) => url.endsWith('/freeze/lift') ? [OPEN_AFTER_HER_LIFT, 200] : [{}, 200]
    const c = await open()
    const ids = [FREEZE_ONE.campus_episode, OPEN_AFTER_HER_LIFT.campus_episode]
    const shown = () => ids.filter((id) => document.body.textContent!.includes(id))
    fill(c, lifting)
    expect(shown(), 'the campus episode is shown beside the lift').toEqual([])
    await press(c, lifting, w)
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')?.textContent)
      .toBe('Lift the cover'))
    lifted(c)
    expect(shown(), 'the campus episode is shown beside the throw').toEqual([])
    expect(JSON.parse(w.posts[0].body), 'her lift must name the freeze episode it was typed for')
      .toEqual({ reason: typed(lifting)[0], freeze_episode: FREEZE_ONE.campus_episode })
  }, 30000)

  // Issue 1180 (founder ruling 2026-12-01, "Refuse the lift, never the stop"):
  // on one mount, a lift typed while freeze one stood is never sent once
  // freeze two stands in its place — the switch refreshes to freeze two and
  // leaves sending stopped.
  it('on one mount, a lift reason typed while freeze one stood is not sent once freeze '
     + 'two stands in its place', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    w.answer = (url) => url.endsWith('/freeze/lift') ? [OPEN_AFTER_HER_LIFT, 200] : [{}, 200]
    const c = await open()
    fill(c, lifting)
    // a colleague lifts freeze one and another throws freeze two
    w.reads.posture = FREEZE_TWO
    fireEvent.pointerDown(lifting.button(c))
    await act(async () => { await outlast(FREEZE_HOLD_MS) })
    expect(sent(w, lifting),
      'her reason for lifting freeze one was sent as the lift of freeze two').toBe(0)
    await waitFor(() => expect(c.querySelector('.rail')!.textContent)
      .toContain(FREEZE_TWO.reason!))
  }, 30000)

  it('on one mount, if a colleague already lifted the freeze, holding the lift says sends '
     + 'are already open and never claims another freeze stands', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    w.answer = (url) => url.endsWith('/freeze/lift') ? [OPEN_AFTER_HER_LIFT, 200] : [{}, 200]
    const c = await open()
    fill(c, lifting)
    // a colleague already lifted freeze one before she completes her hold
    w.reads.posture = OPEN_AFTER_HER_LIFT
    fireEvent.pointerDown(lifting.button(c))
    await act(async () => { await outlast(FREEZE_HOLD_MS) })
    expect(sent(w, lifting),
      'her lift was sent even though sends were already open').toBe(0)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent)
      .toContain('already open'))
    const refused = c.querySelector('.freezebox .refused')!.textContent!
    expect(refused).not.toContain('Another freeze now stands')
    expect(refused).not.toContain('sending stays stopped')
    expect(c.querySelector('.rail')!.textContent).toContain('open')
  }, 30000)

  it('on one mount under a standing platform freeze, if a colleague already lifted the campus '
     + 'freeze, holding the lift says the campus freeze is already lifted and never says sends are open', async () => {
    const w = world()
    w.reads.posture = PLATFORM_CAMPUS_FROZEN
    w.answer = (url) => url.endsWith('/freeze/lift') ? [PLATFORM_CAMPUS_OPEN, 200] : [{}, 200]
    const c = await open()
    fill(c, lifting)
    w.reads.posture = PLATFORM_CAMPUS_OPEN
    fireEvent.pointerDown(lifting.button(c))
    await act(async () => { await outlast(FREEZE_HOLD_MS) })
    expect(sent(w, lifting),
      'her lift was sent even though the campus freeze was already lifted').toBe(0)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent)
      .toContain('campus freeze is already lifted'))
    const refused = c.querySelector('.freezebox .refused')!.textContent!
    expect(refused).not.toContain('Sends are already open')
    expect(c.querySelector('.rail')!.textContent).toContain('frozen')
  }, 30000)

  it('on a raced lift, a server 409 naming freeze two refreshes the rail and shows the newer '
     + 'freeze and its reason', async () => {
    const w = world()
    w.reads.posture = FREEZE_ONE
    const detail = `another freeze now stands — '${FREEZE_TWO.thrown_by}' stopped this campus `
      + `for the recorded reason '${FREEZE_TWO.reason}'`
    w.answer = (url) => url.endsWith('/freeze/lift')
      ? [{ detail, posture: FREEZE_TWO }, 409]
      : [{}, 200]
    const c = await open()
    fill(c, lifting)
    await press(c, lifting, w)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent)
      .toContain(FREEZE_TWO.reason!))
    expect(c.querySelector('.rail')!.textContent).toContain(FREEZE_TWO.reason!)
    // Cover closes over the newer freeze on 409 carrying refreshed posture
    expect(c.querySelector('.freezebox .signhold')).toBeNull()
  }, 30000)

  it('D5: under an active platform freeze, a stale campus lift lets POST /freeze/lift judge '
     + 'and displays the colleague\'s campus freeze two reason (never platform-ops\'s reason)', async () => {
    const w = world()
    const PLATFORM_CAMPUS_TWO = { ...FREEZE_TWO, ...PLATFORM }
    w.reads.posture = PLATFORM_CAMPUS_FROZEN
    const detail = `another freeze now stands — '${FREEZE_TWO.thrown_by}' stopped this campus `
      + `for the recorded reason '${FREEZE_TWO.reason}'. Nothing moved and sending stays stopped.`
    w.answer = (url) => url.endsWith('/freeze/lift')
      ? [{
          detail,
          standing_freeze: {
            episode_id: FREEZE_TWO.campus_episode,
            thrown_by: FREEZE_TWO.thrown_by,
            reason: FREEZE_TWO.reason,
            at: FREEZE_TWO.at,
          },
          posture: PLATFORM_CAMPUS_TWO,
        }, 409]
      : [{}, 200]
    const c = await open()
    fill(c, lifting)
    // Colleague lifts campus freeze 1 and throws campus freeze 2 while platform freeze stands:
    // GET /send-posture still reports platform-ops's wider reason!
    w.reads.posture = PLATFORM_CAMPUS_TWO
    await press(c, lifting, w)
    expect(sent(w, lifting),
      'under an active platform freeze, stale lift must ask POST /freeze/lift under FOR UPDATE').toBe(1)
    await waitFor(() => expect(c.querySelector('.freezebox .refused')?.textContent)
      .toContain(FREEZE_TWO.reason!))
    const refused = c.querySelector('.freezebox .refused')!.textContent!
    expect(refused).toContain(FREEZE_TWO.thrown_by!)
    expect(refused).not.toContain(PLATFORM.reason)
    expect(refused).not.toContain(PLATFORM.thrown_by)
    expect(c.querySelector('.freezebox .signhold')).toBeNull()
  }, 30000)

  it('D6: replacement reason text survives a 401 re-auth via useDraft and Cancel returns to Confirm reason', async () => {
    const w = world()
    const staleMine = {
      ...FROZEN_POSTURE,
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; sending is stopped. Confirm your reason or replace it.',
    }
    w.reads.posture = staleMine
    const c = await open()
    fireEvent.click(screen.getByRole('button', { name: 'Replace reason' }))
    const draftText = 'draft replacement reason that must survive 401 re-auth'
    const input = c.querySelector('#freeze-replace-reason') as HTMLInputElement
    expect(input).toBeTruthy()
    fireEvent.change(input, { target: { value: draftText } })
    // Session ends and same operator signs back in
    await endAndSignIn(c, w, DEAN)
    const afterInput = c.querySelector('#freeze-replace-reason') as HTMLInputElement
    expect(afterInput, 'replacement input should stay open with preserved draft').toBeTruthy()
    expect(afterInput.value).toBe(draftText)
    // Cancel returns cleanly to Confirm reason / Replace reason
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(c.querySelector('#freeze-replace-reason')).toBeNull()
    expect(screen.getByRole('button', { name: 'Confirm reason' })).toBeTruthy()
  }, 30000)
})

// ── how long press waits for a hold ──────────────────────────────────────

describe('issue 941 slice 0 — a hold much longer than the one drawn is not taken for a press', () => {
  it('a request that leaves three and a half drawn holds after the press fails the case', async () => {
    const w = world()
    const attempt = form('the attempt to reach')
    w.pending = (url) => url === attempt.route
    const c = await open()
    fill(c, attempt)
    const later = globalThis.setTimeout
    vi.spyOn(globalThis, 'setTimeout').mockImplementation(((run: () => void, ms?: number) =>
      later(run, ms === HOLD_MS ? 3.5 * HOLD_MS : ms)) as typeof setTimeout)
    await expect(press(c, attempt, w), 'press waited past three drawn holds')
      .rejects.toThrow('expected +0 to be 1')
  }, 30000)
})
