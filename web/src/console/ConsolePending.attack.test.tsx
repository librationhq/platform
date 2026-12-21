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
// Round two found that a reason typed to lift one freeze stood, armed, beside
// the lift of a later one. Round three found that keying a lift by the
// episode the read names fails while the PLATFORM switch stands. In part one
// of issue 941 slice 0 the keys are main's again (`freeze:throw`,
// `freeze:lift`). Its first rule (an accepted act of hers empties both of her
// unsent reasons) emptied words she typed AFTER her act was sent: round four,
// its own section, last. In its place, a mounted box whose key changes starts
// empty, as on main (`session.ts::useDraft`). Slice 0b-1 then gave the read
// the campus's own episode (`campus_episode`, an id never shown) and keyed her
// freeze reasons by it, and the cases below are fitted to that: every posture
// names its episode, one id per real episode, so two freezes, or two open
// periods, differ as they would on the wire.
//
// A BLOCKING defect fails plainly. An OPEN defect is `it.fails` (vitest's
// expected-failure form: the case passes only while its assertion fails, and
// fails the day the defect is cured), with its mark lines in the comment
// above it. A case that passes carries no mark.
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
import { Drafts, SeatMemoryScope, useDraft, useInFlight, useSeatMemory } from './session'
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
  return {
    pages: [page], assignments: [theirs], follow_ups: [],
  } as OpenDispatch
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

/** The send posture the rail reads: open, or one freeze standing. */
type Posture = {
  sends_open: boolean; frozen_for_campus: boolean; thrown_by: string | null
  reason: string | null; at: string | null; last_beat_at: string | null
  frozen_globally?: boolean; scope?: 'global' | 'tenant'
  /** The episode in which the campus's own switch took its present position
   *  (`console/posture.py`, slice 0b-1): an id, never shown. */
  campus_episode: string | null
}
/** One id per real episode of this campus's switch (fictional). */
const EPISODE = {
  open: '77777777-0000-4000-8000-0000000000a0',
  openAfterOne: '77777777-0000-4000-8000-0000000000a1',
  openAfterHerLift: '77777777-0000-4000-8000-0000000000a2',
  freezeOne: '77777777-0000-4000-8000-0000000000f1',
  freezeTwo: '77777777-0000-4000-8000-0000000000f2',
  hers: '77777777-0000-4000-8000-0000000000f3',
}
/** The campus open, in the open period the world starts in. */
const OPEN: Posture = { sends_open: true, frozen_for_campus: false, thrown_by: null,
  reason: null, at: null, last_beat_at: null, campus_episode: EPISODE.open }
/** The campus open again after a colleague lifted freeze one: a new open period. */
const OPEN_AFTER_ONE: Posture = { ...OPEN, campus_episode: EPISODE.openAfterOne }
/** The campus open again after her own lift: a new open period. */
const OPEN_AFTER_HER_LIFT: Posture = { ...OPEN, campus_episode: EPISODE.openAfterHerLift }

/** The wire: every read answers at once; every POST is logged and HELD
 *  open (her request is still out) for the rest of the case, unless
 *  `w.answer` answers it. The seam answers 401 while `w.ended`. */
function world() {
  const w = {
    posts: [] as string[],
    /** Each held POST's answer, in the order sent: the case answers it later. */
    held: [] as Array<(r: Response) => void>,
    posture: OPEN,
    ended: false,
    seat: DEAN,
    answer: (_url: string): Response | null => null,
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/login')) { w.ended = false; return Promise.resolve(json(w.seat)) }
    if (url.endsWith('/session/whoami')) {
      return Promise.resolve(w.ended ? json({ detail: 'no witnessed session' }, 401) : json(w.seat))
    }
    if (init?.method === 'POST') {
      w.posts.push(url)
      const answered = w.answer(url)
      return answered ? Promise.resolve(answered)
        : new Promise<Response>((yes) => { w.held.push(yes) })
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
    if (url.endsWith('/send-posture/serious-event')) {
      return Promise.resolve(json({
        active: false, campus_wide_active: false, automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      }))
    }
    if (url.endsWith('/send-posture')) return Promise.resolve(json(w.posture))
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
  // Cured in issue 941: `SeatMemoryScope` at the router root keeps the marks
  // and words alive across leaving the console's route and returning inside
  // the same page.
  it('her page acknowledgment held and in flight, she opens the emergency guidance '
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

  // Cured with the above, for a form that keeps her words: back at the
  // console her words stand, disarmed, while her act is still on the wire.
  it('her attempt to reach held and in flight, she opens the emergency guidance '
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

  it('her attempt in flight across emergency guidance, the POST settles 200 after '
     + 'returning: her draft empties and the form re-arms', async () => {
    const w = world()
    const c = await open()
    fireEvent.change(attemptBox(c), { target: { value: TRIED } })
    await holdUntilSent(attemptHold(c), w, ATTEMPT)
    await toTheGuidanceAndBack(c)
    expect(attemptBox(c).value === TRIED, 'her words did not survive the return').toBe(true)
    expect(attemptBox(c).matches(':disabled'), 'her box is not disarmed on return').toBe(true)
    expect(attemptHold(c).disabled, 'the hold is armed on return').toBe(true)
    await act(async () => { w.held[0](json({ ok: true })) })
    await waitFor(() => {
      expect(attemptBox(c).value, 'her draft did not empty when the act settled 200').toBe('')
      expect(attemptBox(c).matches(':disabled'), 'her box stayed disabled after 200').toBe(false)
    })
    fireEvent.change(attemptBox(c), { target: { value: 'called the campus desk a second time' } })
    expect(attemptHold(c).disabled, 'the form did not re-arm after 200').toBe(false)
  }, 30000)

  it('her attempt in flight, the POST settles 200 while she is on emergency guidance: '
     + 'returning shows an emptied draft and an armed form', async () => {
    const w = world()
    const c = await open()
    fireEvent.change(attemptBox(c), { target: { value: TRIED } })
    await holdUntilSent(attemptHold(c), w, ATTEMPT)
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    expect(c.querySelector('.console'), 'the console is still mounted').toBeNull()
    await act(async () => { w.held[0](json({ ok: true })) })
    await act(async () => { await Promise.resolve() })
    await act(async () => { router.history.back() })
    await panelsStand(c)
    expect(attemptBox(c).value, 'her draft was not emptied while she was away').toBe('')
    expect(attemptBox(c).matches(':disabled'), 'her box stayed disabled on return').toBe(false)
    fireEvent.change(attemptBox(c), { target: { value: 'called the campus desk a second time' } })
    expect(attemptHold(c).disabled, 'the form did not re-arm on return').toBe(false)
  }, 30000)

  it('a different seat signs in after returning from emergency guidance: the first seat\'s '
     + 'words are wiped while her in-flight mark stays scoped to the first seat', async () => {
    const w = world()
    const c = await open()
    fireEvent.change(attemptBox(c), { target: { value: TRIED } })
    await holdUntilSent(attemptHold(c), w, ATTEMPT)
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    // session ends while away; a different seat signs in on returning to the console
    w.ended = true
    w.seat = LEAD
    await act(async () => { router.history.back() })
    await screen.findByLabelText('Operator handle')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: LEAD.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(c.querySelector('.console .mast .meta')!.textContent).toBe(LEAD.seat))
    await panelsStand(c)
    expect(attemptBox(c).value, 'the first seat\'s words were shown to another seat').toBe('')
    expect(attemptBox(c).matches(':disabled'), 'another seat inherited the first seat\'s mark').toBe(false)
    fireEvent.change(attemptBox(c), { target: { value: 'second seat check' } })
    expect(attemptHold(c).disabled, 'another seat cannot arm her own form').toBe(false)
    // first seat returns while her POST is still in flight: her words are gone, mark holds
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    w.ended = true
    w.seat = DEAN
    await act(async () => { router.history.back() })
    await screen.findByLabelText('Operator handle')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(c.querySelector('.console .mast .meta')!.textContent).toBe(DEAN.seat))
    await panelsStand(c)
    expect(attemptBox(c).value, 'the first seat\'s words survived another seat signing in').toBe('')
    expect(attemptBox(c).matches(':disabled'), 'the first seat\'s mark was cleared by another seat').toBe(true)
    expect(attemptHold(c).disabled, 'the first seat\'s hold re-armed while still in flight').toBe(true)
  }, 30000)

  it('two independent SeatMemoryScope trees share nothing', async () => {
    const sent: string[] = []
    let releaseA: (() => void) | null = null
    function Probe({ label }: { label: string }) {
      const store = useSeatMemory(DEAN.handle)
      return (
        <Drafts.Provider value={store}>
          <ProbeForm label={label} />
        </Drafts.Provider>
      )
    }
    function ProbeForm({ label }: { label: string }) {
      const [words, setWords] = useDraft(`release:attempt-${CARD}`)
      const [sending, once] = useInFlight(ATTEMPT)
      return (
        <div>
          <input
            aria-label={`words-${label}`}
            value={words}
            disabled={sending}
            onChange={(ev) => setWords(ev.target.value)}
          />
          <button
            type="button"
            disabled={sending}
            onClick={() => void once(() => new Promise<void>((done) => {
              sent.push(label)
              if (label === 'A') releaseA = done
              else done()
            }))}
          >
            {`send-${label}`}
          </button>
        </div>
      )
    }
    render(
      <>
        <SeatMemoryScope><Probe label="A" /></SeatMemoryScope>
        <SeatMemoryScope><Probe label="B" /></SeatMemoryScope>
      </>,
    )
    const inputA = screen.getByLabelText('words-A') as HTMLInputElement
    const inputB = screen.getByLabelText('words-B') as HTMLInputElement
    const sendA = screen.getByRole('button', { name: 'send-A' }) as HTMLButtonElement
    const sendB = screen.getByRole('button', { name: 'send-B' }) as HTMLButtonElement
    fireEvent.change(inputA, { target: { value: TRIED } })
    fireEvent.click(sendA)
    await waitFor(() => expect(sendA.disabled).toBe(true))
    expect(inputA.value === TRIED).toBe(true)
    expect(inputA.disabled).toBe(true)
    expect(inputB.value, 'scope B saw scope A\'s words').toBe('')
    expect(inputB.disabled, 'scope B saw scope A\'s in-flight mark').toBe(false)
    expect(sendB.disabled, 'scope B was disarmed by scope A').toBe(false)
    fireEvent.click(sendB)
    await waitFor(() => expect(sent).toEqual(['A', 'B']))
    await act(async () => { releaseA?.() })
  })
})

// ── round two: the freeze switch's words, and which freeze they are for ──
//
// Until slice 0b-1 the freeze switch kept her words under `freeze:throw` and
// `freeze:lift` (`ConsoleShell.tsx::FreezeSwitch`): the key named the
// direction, never the freeze the act would end. `session.ts`'s own law is that a key names one act
// on ONE ITEM, so words are shown only beside the act they were typed for; a
// lift of one freeze and the lift of a later one are two acts (§5.8, as
// `console_api.py::console_lift_freeze` quotes it: a lift "is a new episode,
// never an erasure", with its own required reason). A
// reason she typed to lift the first and never sent (a colleague lifted it)
// stands, armed, under the lift of the next, which may have another cause
// altogether. One three-second hold seals it as her reason for ending a
// freeze it was not written for.

/** Two freezes of one campus, each its own episode (fictional). */
const FREEZE_ONE: Posture = { sends_open: false, frozen_for_campus: true, thrown_by: 'ops-lead',
  reason: 'a burst main in Cadwell Commons', at: '2026-09-28T00:00:00Z', last_beat_at: null,
  campus_episode: EPISODE.freezeOne }
const FREEZE_TWO: Posture = { sends_open: false, frozen_for_campus: true, thrown_by: 'ops-lead',
  reason: 'a gas smell at Hargrove Hall', at: '2026-09-29T08:00:00Z', last_beat_at: null,
  campus_episode: EPISODE.freezeTwo }
/** Her own campus freeze, thrown for the gas smell: its own episode. */
const HERS: Posture = { ...FREEZE_TWO, thrown_by: DEAN.handle, campus_episode: EPISODE.hers }
/** Her reason for lifting freeze one, typed and never sent (fictional). */
const LIFT_ONE = 'the main is repaired; sends may resume'

const freezeBox = (c: HTMLElement) => c.querySelector('[id="freeze-reason"]') as HTMLInputElement
const freezeHold = (c: HTMLElement) =>
  freezeBox(c).closest('.freezebox')!.querySelector('.signhold') as HTMLButtonElement
const coverSays = (c: HTMLElement) => c.querySelector('.freezebox .freezecover')?.textContent
function uncover(c: HTMLElement) {
  const cover = c.querySelector('.freezebox .freezecover') as HTMLElement | null
  if (cover) fireEvent.click(cover)
}

/** Her session ends while she works (found by the tab's look) and she signs
 *  in again: every panel, the rail's switch with them, mounts afresh. */
async function endAndSignIn(c: HTMLElement, w: World) {
  w.ended = true
  await act(async () => { window.dispatchEvent(new Event('focus')) })
  await screen.findByRole('alert')
  fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
  await waitFor(() => expect(c.querySelector('.console .mast .meta')!.textContent).toBe(DEAN.seat))
  await panelsStand(c)
}

describe('issue 941 slice 0, attack round two: a lift reason belongs to one freeze', () => {
  // Round two's finding at the switch's next mount (on main the key named the
  // direction alone, and her reason for freeze one came back, armed, beside
  // the lift of freeze two). Cured in slice 0b-1: her words are keyed by the
  // campus episode the read names, and this case holds it.
  it('a lift reason typed while one freeze stood is not offered, armed, beside the '
     + 'lift of a later freeze when she signs in again', async () => {
    const w = world()
    w.posture = FREEZE_ONE
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    // a colleague lifts freeze one and another throws freeze two while her session ends
    w.posture = FREEZE_TWO
    await endAndSignIn(c, w)
    await waitFor(() => expect(c.querySelector('.rail')!.textContent).toContain(FREEZE_TWO.reason!))
    uncover(c)
    expect(freezeBox(c).value === LIFT_ONE,
      'her reason for lifting freeze one stands beside the lift of freeze two').toBe(false)
    expect(freezeHold(c).disabled,
      'the lift of freeze two is armed with a reason typed for freeze one').toBe(true)
  }, 30000)

  // The same finding, by the road this change had opened: the switch follows
  // its key on the same mount (`session.ts::useDraft`), so right after HER
  // OWN throw the lift beside it showed the reason she typed for an earlier
  // freeze, armed, where main showed an empty box until the next mount.
  // In part one the box her own act flips to starts empty, as on main
  // (`session.ts::useDraft`), and this case holds it.
  it('a lift reason typed while one freeze stood is not offered, armed, beside the '
     + 'lift of the freeze she throws later on the same mount', async () => {
    const w = world()
    w.posture = FREEZE_ONE
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    // a colleague lifts freeze one; she signs in again and finds the campus open
    w.posture = OPEN_AFTER_ONE
    await endAndSignIn(c, w)
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover'))
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: FREEZE_TWO.reason! } })
    // her throw is accepted: its answer is the rail's own read, her own freeze
    w.answer = (url) => (url.endsWith('/send-posture/freeze') ? json(HERS) : null)
    fireEvent.pointerDown(freezeHold(c))
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover to thaw'),
      { timeout: FREEZE_HOLD_MS * 3 })
    uncover(c)
    expect(freezeBox(c).value === LIFT_ONE,
      'her reason for lifting freeze one stands beside the lift of her own freeze two').toBe(false)
    expect(freezeHold(c).disabled,
      'the lift of freeze two is armed with a reason typed for freeze one').toBe(true)
  }, 30000)
})

// ── round three: the platform switch, and which freeze `at` names ────────
//
// Round three judged a lift keyed by `posture.at`. The read names the
// PLATFORM's episode whenever the platform switch stands
// (`console/posture.py::read_send_posture`: `scope = "global" if
// posture.frozen_globally`; `test_console_freeze::test_a_CAMPUS_LIFT_never_
// claims_OPEN_while_the_PLATFORM_stands` reads `scope` "global" and the
// platform's thrower back), while the campus switch still offers the campus
// lift (it reads `frozen_for_campus`). Slice 0b-1's `campus_episode` is the
// campus's OWN episode whatever the platform's switch says, so under one
// platform freeze two campus freezes are two episodes, and the platform's
// switch thrown over a campus freeze that still stands moves nothing.

/** One platform freeze (fictional), and the read while it stands: the
 *  platform's episode, whether or not the campus is frozen beneath it. */
const PLATFORM = { frozen_globally: true, scope: 'global' as const, thrown_by: 'platform-ops',
  reason: 'a platform-wide incident', at: '2026-10-01T09:00:00Z' }
/** Campus freeze one standing under the platform's. */
const PLATFORM_AND_CAMPUS: Posture = { sends_open: false, frozen_for_campus: true,
  last_beat_at: null, ...PLATFORM, campus_episode: EPISODE.freezeOne }
/** A later campus freeze, freeze two, under the same platform freeze. */
const PLATFORM_AND_CAMPUS_TWO: Posture = { ...PLATFORM_AND_CAMPUS, campus_episode: EPISODE.freezeTwo }
/** Her own campus freeze under the platform's. */
const PLATFORM_AND_HERS: Posture = { ...PLATFORM_AND_CAMPUS, campus_episode: EPISODE.hers }
/** The campus open under the platform's, after a colleague lifted freeze one. */
const PLATFORM_ONLY: Posture = { sends_open: false, frozen_for_campus: false,
  last_beat_at: null, ...PLATFORM, campus_episode: EPISODE.openAfterOne }
/** Campus freeze one with no platform freeze: the read names the campus's own episode. */
const CAMPUS_ONLY: Posture = { ...FREEZE_ONE, frozen_globally: false, scope: 'tenant' }

describe('issue 941 slice 0, attack round three: a lift reason under the platform switch', () => {
  // Round three's blocking same-mount road, under a standing platform freeze:
  // right after her own throw, the lift must not offer, armed, a reason she
  // typed to lift an earlier campus freeze (main showed an empty box). The
  // box her own act flips to starts empty, whichever episode the read names.
  it('under a standing platform freeze, a lift reason typed while one campus freeze stood is '
     + 'not offered, armed, beside the lift of the campus freeze she throws later on the same '
     + 'mount', async () => {
    const w = world()
    w.posture = PLATFORM_AND_CAMPUS
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    // a colleague lifts the campus freeze; the platform's stands; she signs in again
    w.posture = PLATFORM_ONLY
    await endAndSignIn(c, w)
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover'))
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: FREEZE_TWO.reason! } })
    // her campus throw is accepted; the answer is the read, which still names the platform
    w.answer = (url) => (url.endsWith('/send-posture/freeze') ? json(PLATFORM_AND_HERS) : null)
    fireEvent.pointerDown(freezeHold(c))
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover to thaw'),
      { timeout: FREEZE_HOLD_MS * 3 })
    uncover(c)
    expect(freezeBox(c).value === LIFT_ONE,
      'her reason for lifting an earlier campus freeze stands beside the lift of her own').toBe(false)
    expect(freezeHold(c).disabled,
      'the lift of her own campus freeze is armed with a reason typed for another').toBe(true)
  }, 30000)

  // Round three's next-mount road: one platform freeze spans two campus
  // freezes and no act of hers came in between. On main her reason for the
  // first came back, armed, beside the lift of the second. Cured in slice
  // 0b-1 (the read names the campus's own episode), and this case holds it.
  it('under a standing platform freeze, a lift reason typed while one campus freeze stood is '
     + 'not offered, armed, beside the lift of a later campus freeze when she signs in '
     + 'again', async () => {
    const w = world()
    w.posture = PLATFORM_AND_CAMPUS
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    // a colleague lifts the campus freeze and another throws a new one; the platform's stands
    w.posture = PLATFORM_AND_CAMPUS_TWO
    await endAndSignIn(c, w)
    uncover(c)
    expect(freezeBox(c).value === LIFT_ONE,
      'her reason for lifting one campus freeze stands beside the lift of another').toBe(false)
    expect(freezeHold(c).disabled,
      'the lift of a later campus freeze is armed with a reason typed for an earlier one').toBe(true)
  }, 30000)

  // Her reason for lifting the campus freeze that STILL stands must survive
  // the platform switch being thrown: a colleague's act empties nothing.
  // Round three found it hidden under a key taken from the platform's episode;
  // main keeps it, and slice 0b-1, keyed by the campus's own episode, keeps it.
  it('her reason for lifting the campus freeze that still stands comes back after a '
     + 'sign-in, though the platform switch was thrown meanwhile', async () => {
    const w = world()
    w.posture = CAMPUS_ONLY
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    // the platform switch is thrown while her session ends; her campus freeze still stands
    w.posture = PLATFORM_AND_CAMPUS
    await endAndSignIn(c, w)
    uncover(c)
    expect(freezeBox(c).value === LIFT_ONE,
      'her reason for lifting the campus freeze that still stands is gone').toBe(true)
    expect(freezeHold(c).disabled, 'the lift of her campus freeze is not armed').toBe(false)
  }, 30000)
})

// ── round four: words she typed after her act was sent ──────────────────
//
// Part one's first rule (round one of pull request 982, BLOCKED): an act of
// hers that the switch accepted emptied both of her unsent reasons. The lift
// IS offered while her throw is out, once the switch mounts again and its
// read shows her freeze recorded (her session ended and she signed in, her
// throw's answer still on the wire): the two directions keep their own
// marks, so the lift is armed beside her throw in flight. Words she typed
// there, for the freeze her own throw made, were emptied when the throw's
// answer arrived; the lift's side was the mirror. On main each act empties
// only its own direction's words. The rule is gone (each act's answer
// empties only the reason it sent); these two cases pass, on main as here,
// and hold that nothing empties words typed after the act was sent.

/** Her lift reason for the freeze her own throw made (fictional). */
const LIFT_MINE = 'thrown on the wrong card; sends may resume'
/** A new hazard she types a throw reason for while her lift is out (fictional). */
const THROW_NEW = 'smoke in the Hargrove Hall stairwell'

describe('issue 941 slice 0, attack round four: words typed after the act was sent', () => {
  // Round four's finding, cured in part one: the throw's answer, accepted,
  // leaves the lift reason she typed after the throw was sent.
  it('her throw out and recorded, she signs in again and types a lift reason for her own '
     + 'freeze: her throw\'s answer, accepted, leaves those words', async () => {
    const w = world()
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: FREEZE_TWO.reason! } })
    fireEvent.pointerDown(freezeHold(c))
    await waitFor(() => expect(w.posts).toEqual(['/api/console/send-posture/freeze']),
      { timeout: FREEZE_HOLD_MS * 3 })
    // her session ends while her throw is out; the server has recorded it
    w.posture = HERS
    await endAndSignIn(c, w)
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover to thaw'))
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_MINE } })
    expect(freezeHold(c).disabled, 'the lift is not armed with her words').toBe(false)
    // her throw's answer arrives: accepted
    await act(async () => { w.held[0](json(HERS)) })
    // long enough for the answer's emptying to land, measured off the drawn clock
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS)) })
    expect(freezeBox(c).value === LIFT_MINE,
      'the lift reason she typed after her throw was sent is gone').toBe(true)
    expect(freezeHold(c).disabled, 'the lift of her own freeze is no longer armed').toBe(false)
  }, 30000)

  // The mirror, cured with it: her lift out and recorded, she signs in to an
  // open campus and types a throw reason for a new hazard; the lift's answer,
  // accepted, leaves it.
  it('her lift out and recorded, she signs in again and types a throw reason for a new '
     + 'hazard: her lift\'s answer, accepted, leaves those words', async () => {
    const w = world()
    w.posture = FREEZE_ONE
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: LIFT_ONE } })
    fireEvent.pointerDown(freezeHold(c))
    await waitFor(() => expect(w.posts).toEqual(['/api/console/send-posture/freeze/lift']),
      { timeout: FREEZE_HOLD_MS * 3 })
    // her session ends while her lift is out; the server has recorded it
    w.posture = OPEN_AFTER_HER_LIFT
    await endAndSignIn(c, w)
    await waitFor(() => expect(coverSays(c)).toBe('Lift the cover'))
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: THROW_NEW } })
    expect(freezeHold(c).disabled, 'the throw is not armed with her words').toBe(false)
    // her lift's answer arrives: accepted
    await act(async () => { w.held[0](json(OPEN_AFTER_HER_LIFT)) })
    // long enough for the answer's emptying to land, measured off the drawn clock
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS)) })
    expect(freezeBox(c).value === THROW_NEW,
      'the throw reason she typed after her lift was sent is gone').toBe(true)
    expect(freezeHold(c).disabled, 'the throw is no longer armed').toBe(false)
  }, 30000)
})

// ── round five: the freeze switch's own mount, the throw's side ─────────
//
// Slice 0b-1 keys her reasons by the campus episode the read names, and the
// switch reads at its mount only. Its stated limit and its expected failure
// (`ConsolePending.test.tsx`, P11) name the lift's side of that: on one
// mount, a lift reason typed for one freeze is sent once another stands. The
// throw's side is the same road: on one mount, a throw reason typed in one
// open period is sent after a colleague's freeze and lift have opened
// another. On main it is sent the same way.

describe('issue 1180 (founder ruling 2026-12-01): one mount, the throw\'s side — never refuse a stop', () => {
  // CURED under founder ruling 2026-12-01 ("Refuse the lift, never the stop"):
  // a stop is NEVER refused for staleness. Even when a colleague froze and
  // lifted since her screen mounted, her throw freezes at once carrying her
  // seen_episode, the record marks situation_changed, and her screen asks her
  // to confirm or replace the reason afterwards without unfreezing.
  it('on one mount after a colleague\'s freeze and lift, a stop still freezes at once, marks '
     + 'the situation changed, and asks her to confirm or replace the reason afterwards', async () => {
    const w = world()
    const staleStop = {
      ...HERS,
      reason: THROW_NEW,
      situation_changed: true,
      reason_confirmation_pending: true,
      situation_notice: 'The situation changed since your reason was typed; '
        + 'sending is stopped. Confirm your reason or replace it.',
    }
    const replacedReason = 'smoke still present in Hargrove Hall after earlier thaw'
    const replacedPosture = {
      ...staleStop,
      reason: replacedReason,
      reason_confirmation_pending: false,
      situation_notice: null,
    }
    const bodies: Array<{ url: string; body: Record<string, unknown> }> = []
    const c = await open()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: THROW_NEW } })
    // a colleague freezes the campus and lifts it while her screen stays mounted
    w.posture = OPEN_AFTER_ONE
    const prevFetch = vi.mocked(globalThis.fetch)
    const origImpl = prevFetch.getMockImplementation()!
    prevFetch.mockImplementation((input, init) => {
      const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
      if (init?.method === 'POST' && init.body) {
        bodies.push({ url, body: JSON.parse(String(init.body)) as Record<string, unknown> })
      }
      return origImpl(input, init)
    })
    w.answer = (url) => {
      if (url.endsWith('/send-posture/freeze')) return json(staleStop)
      if (url.endsWith('/send-posture/freeze/reason')) return json(replacedPosture)
      return null
    }
    fireEvent.pointerDown(freezeHold(c))
    await waitFor(() => expect(w.posts.filter((u) => u.endsWith('/send-posture/freeze')).length,
      'a stale stop must NEVER be refused: it must freeze at once').toBe(1),
      { timeout: FREEZE_HOLD_MS * 3 })
    expect(bodies.find((b) => b.url.endsWith('/send-posture/freeze'))?.body).toEqual({
      reason: THROW_NEW,
      seen_episode: OPEN.campus_episode,
    })
    // the rail flipped to frozen AND her screen asks her to confirm or replace
    await waitFor(() => expect(c.querySelector('.freezereview')?.textContent)
      .toContain('situation changed'))
    expect(c.querySelector('.rail')!.textContent).toContain('frozen')
    expect(screen.getByRole('button', { name: 'Confirm reason' })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Replace reason' }))
    const replaceInput = c.querySelector('#freeze-replace-reason') as HTMLInputElement
    expect(replaceInput).toBeTruthy()
    fireEvent.change(replaceInput, { target: { value: replacedReason } })
    fireEvent.click(screen.getByRole('button', { name: 'Replace reason' }))
    await waitFor(() => expect(c.querySelector('.freezereview')).toBeNull())
    expect(bodies.find((b) => b.url.endsWith('/send-posture/freeze/reason'))?.body).toEqual({
      freeze_episode: HERS.campus_episode,
      decision: 'replaced',
      reason: replacedReason,
    })
    // sending stays stopped with the replacement reason shown on the rail
    expect(c.querySelector('.rail')!.textContent).toContain('frozen')
    expect(c.querySelector('.rail')!.textContent).toContain(replacedReason)
  }, 30000)
})
