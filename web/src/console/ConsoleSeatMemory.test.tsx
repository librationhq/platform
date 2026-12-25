// Regression witnesses for issue 941 Round 2 (PR 2452):
//   - PROBE-1 (D1): 2nd+ contact attempt at `contact_attempted` whose answer is
//     lost must not re-present already-sealed words armed once `attempt_count`
//     advances.
//   - PROBE-2 (D1): `overlay_reengage` back to `engaged` after an earlier
//     lost-answer attempt must not resurface stale words from the prior episode.
//   - PROBE-3 (D2): Freeze switch 200 OK settling after `/console ->
//     /emergency-help -> Back` refreshes live Mount #2's `/send-posture` rail.
//   - PROBE-4 (D2): Holds attempt 200 OK settling after `/console ->
//     /emergency-help -> Back` refreshes live Mount #2's `/holds` panel.
//   - PROBE-5 (D2): 401 Unauthorized settling after `/console ->
//     /emergency-help -> Back` invokes live Mount #2's `askSeam` (Ruling 213).
//   - PROBE-6 (D2): 409/422 refusal settling after `/console ->
//     /emergency-help -> Back` renders `<p className="refused" role="status">`
//     on live Mount #2 and clears on edit, next submit, or seat switch.
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { CardNotice } from './CaseRoom'
import { ConsoleShell, FREEZE_HOLD_MS } from './ConsoleShell'
import type { DispatchPage, OpenDispatch } from './Dispatch'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import type { Quarantined } from './Quarantine'
import { RecordRequests } from './RecordRequests'
import { SeatMemoryScope, useSeatSession } from './session'
import { router } from '../router'
import { fullHold, pass, testClock } from '../testClock.fixture'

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
  + 'This refusal does not say whether a session was absent, expired, or '
  + 'forged, deliberately.'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const QID = 'cccccccc-0000-4000-8000-000000000001'
const QID_2 = 'cccccccc-0000-4000-8000-000000000002'
const REQ = 'dddddddd-0000-4000-8000-000000000077'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ATTEMPT_URL = `/api/console/cards/${CARD}/contact-attempted`
const FREEZE_URL = '/api/console/send-posture/freeze'
const ACK_URL = `/api/console/pages/${PAGE}/acknowledge`
const APPROVE_URL = `/api/console/notices/${NOTICE}/approve`
const REJECT_URL = `/api/console/notices/${NOTICE}/reject`
const READMIT_URL = `/api/console/quarantine/${QID}/readmit`
const READMIT_URL_2 = `/api/console/quarantine/${QID_2}/readmit`
const REQ_ANSWER_URL = `/api/console/record-requests/${REQ}/answer`

const EPISODE = {
  open: '77777777-0000-4000-8000-0000000000a0',
  openAfter: '77777777-0000-4000-8000-0000000000a1',
  frozen: '77777777-0000-4000-8000-0000000000f1',
}

type Posture = {
  sends_open: boolean
  frozen_for_campus: boolean
  thrown_by: string | null
  reason: string | null
  at: string | null
  last_beat_at: string | null
  campus_episode: string | null
}

const OPEN: Posture = {
  sends_open: true,
  frozen_for_campus: false,
  thrown_by: null,
  reason: null,
  at: null,
  last_beat_at: null,
  campus_episode: EPISODE.open,
}

const OPEN_AFTER: Posture = {
  ...OPEN,
  campus_episode: EPISODE.openAfter,
}

const FROZEN: Posture = {
  sends_open: false,
  frozen_for_campus: true,
  thrown_by: DEAN.handle,
  reason: 'a gas smell at Hargrove Hall',
  at: '2026-09-29T08:00:00Z',
  last_beat_at: null,
  campus_episode: EPISODE.frozen,
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function texted(overlay: string, attemptCount: number): CardHolds {
  return {
    card_id: CARD,
    overlay,
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [],
    in_flight: [],
    open_tasks: [],
    correction_holds: [],
    rest_holds: [],
    sms_only: true,
    attempt_open: true,
    attempt_count: attemptCount,
  } as CardHolds
}

function openPage(): DispatchPage {
  return {
    page_id: PAGE,
    subject_kind: 'escalation_task',
    subject_id: 'ffffffff-0000-4000-8000-000000000001',
    card_id: CARD,
    contact_ref: 'oncall-night',
    channel: 'seam',
    sent_at: '2026-08-11T12:00:00.000Z',
    ack_deadline: '2026-08-11T12:30:00.000Z',
    stale_sealed_at: null,
    manual_required_at: '2026-08-11T12:30:00.000Z',
  }
}

function notice(state: string = 'draft'): CardNotice {
  return {
    notice_id: NOTICE,
    state,
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-08-14T20:00:00.000Z',
    approval: state === 'approved'
      ? { approver_ref: DEAN.handle, reason: 'confirmed on site', approved_at: '2026-08-14T10:00:00.000Z' }
      : null,
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: {
      source: 'notice_columns',
      body: 'Campus notice about Cadwell Commons. Use the Hargrove Hall entrance until this is cleared. If this is an emergency, call 911. — Meridian Ridge College',
      refusal: null,
      instruction: 'Use the Hargrove Hall entrance until this is cleared.',
    },
  }
}

function quarantinedRow(id: string = QID): Quarantined {
  return {
    quarantine_id: id,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-08-14T09:00:00.000Z',
    source: 'spine.intake_overflow',
    readmittable: true,
    claimed_channel: 'member_sms',
    claimed_tier: 'unverified',
    claimed_lane: 'normal',
  }
}

function world(initialHolds: CardHolds) {
  const w = {
    posts: [] as string[],
    gets: [] as string[],
    held: [] as Array<{ resolve: (r: Response) => void; reject: (e: unknown) => void }>,
    holds: initialHolds,
    posture: OPEN,
    dispatch: { pages: [openPage()], assignments: [], follow_ups: [] } as OpenDispatch,
    notices: [] as CardNotice[],
    quarantined: [] as Quarantined[],
    recordRequests: null as null | {
      requests: Array<Record<string, unknown>>
      floods: Array<Record<string, unknown>>
      reference_is: string
      second_seat?: boolean
    },
    ended: false,
    seat: DEAN,
    onWhoami: null as null | (() => Promise<Response> | null),
    onPost: null as null | ((url: string) => Promise<Response> | null),
    onGet: null as null | ((url: string) => Promise<Response> | null),
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/login')) {
      w.ended = false
      return Promise.resolve(json(w.seat))
    }
    if (url.endsWith('/session/whoami')) {
      w.gets.push(url)
      if (w.onWhoami) {
        const custom = w.onWhoami()
        if (custom) return custom
      }
      return Promise.resolve(w.ended ? json({ detail: SEAM }, 401) : json(w.seat))
    }
    if (init?.method === 'POST') {
      w.posts.push(url)
      if (w.onPost) {
        const immediate = w.onPost(url)
        if (immediate) return immediate
      }
      return new Promise<Response>((resolve, reject) => {
        w.held.push({ resolve, reject })
      })
    }
    w.gets.push(url)
    if (w.onGet) {
      const customGet = w.onGet(url)
      if (customGet) return customGet
    }
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: w.quarantined }))
    if (url.endsWith('/dispatch')) return Promise.resolve(json(w.dispatch))
    if (url.endsWith('/record-requests')) {
      return Promise.resolve(w.recordRequests
        ? json(w.recordRequests)
        : json({ detail: 'not a shield seat' }, 403))
    }
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    if (url.endsWith('/notices')) return Promise.resolve(json({ card_id: CARD, notices: w.notices }))
    if (url.endsWith('/holds')) return Promise.resolve(json(w.holds))
    if (url.endsWith('/late-disposition')) return Promise.resolve(json({ detail: 'no such card' }, 404))
    if (url.includes('/ledger')) {
      return Promise.resolve(json({
        card_id: CARD, entries: [],
        chain: {
          entries: 0, breaks: 0, first_break: null, at: '2026-09-28T00:00:00Z',
          checked: ['canonical', 'chain'], unchecked: ['merkle', 'timestamp', 'coverage'],
        },
      }))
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

async function openConsole() {
  window.history.replaceState({}, '', `/console?card=${CARD}`)
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => {
    expect(view.container.querySelector(`#hold-attempt-${CARD}`)).toBeTruthy()
    expect(view.container.querySelector('.freezebox .freezecover')).toBeTruthy()
  })
  return view.container
}

async function toEmergencyHelpAndBack(c: HTMLElement) {
  await act(async () => { await router.navigate({ to: '/emergency-help' }) })
  await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
  expect(c.querySelector('.console'), 'console stayed mounted on /emergency-help').toBeNull()
  await act(async () => { router.history.back() })
  await waitFor(() => {
    expect(c.querySelector(`#hold-attempt-${CARD}`)).toBeTruthy()
    expect(c.querySelector('.freezebox .freezecover')).toBeTruthy()
  })
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent
const attemptBox = (c: HTMLElement) => c.querySelector(`#hold-attempt-${CARD}`) as HTMLInputElement
const attemptHold = (c: HTMLElement) =>
  attemptBox(c).closest('.escact')!.querySelector('.signhold') as HTMLButtonElement
const confirmHold = (c: HTMLElement) => [...c.querySelectorAll('.signhold')]
  .find((el) => el.textContent!.includes('Hold to confirm the handoff')) as HTMLButtonElement | undefined
const ackHold = (c: HTMLElement) => [...c.querySelectorAll('.signhold')]
  .find((el) => el.textContent!.includes('Hold to acknowledge the page')) as HTMLButtonElement | undefined
const freezeBox = (c: HTMLElement) => c.querySelector('#freeze-reason') as HTMLInputElement
const freezeHold = (c: HTMLElement) =>
  freezeBox(c).closest('.freezebox')!.querySelector('.signhold') as HTMLButtonElement
const coverSays = (c: HTMLElement) => c.querySelector('.freezebox .freezecover')?.textContent

function uncover(c: HTMLElement) {
  const cover = c.querySelector('.freezebox .freezecover') as HTMLElement | null
  if (cover) fireEvent.click(cover)
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('PR 2452 Round 2 — D1: monotonic attempt_count draft keying (PROBE-1, PROBE-2)', () => {
  it('PROBE-1: a 2nd contact attempt at contact_attempted whose answer is lost is not '
     + 're-presented armed once the next read increments attempt_count', async () => {
    const SECOND_WORDS = 'called the hall desk a second time; still no answer'
    const w = world(texted('contact_attempted', 1))
    w.onPost = (url) => {
      if (url === ATTEMPT_URL) {
        // Server writes attempt #2 (overlay stays contact_attempted, attempt_count 1 -> 2),
        // then response is lost on the wire.
        w.holds = texted('contact_attempted', 2)
        return Promise.reject(new TypeError('Failed to fetch'))
      }
      return null
    }
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: SECOND_WORDS } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))
    await waitFor(() => expect(c.textContent).toContain('Failed to fetch'))

    await toEmergencyHelpAndBack(c)
    expect(attemptBox(c).value,
      'attempt #2 words already sealed on the server resurfaced at attempt_count 2').toBe('')
    expect(attemptHold(c).disabled,
      'attempt #2 hold re-armed with already-sealed words').toBe(true)
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'stale Failed to fetch refusal leaked onto attempt_count 2').toBeNull()
  }, 30000)

  it('PROBE-2: after a lost-answer attempt at engaged, a later overlay_reengage back '
     + 'to engaged does not resurface the prior episode\'s stale words armed', async () => {
    const FIRST_WORDS = 'phoned campus security during first emergency; busy'
    const w = world(texted('engaged', 0))
    w.onPost = (url) => {
      if (url === ATTEMPT_URL) {
        // Server records attempt #1 (attempt_count 0 -> 1), then answer is lost.
        w.holds = texted('contact_attempted', 1)
        return Promise.reject(new TypeError('Failed to fetch'))
      }
      return null
    }
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: FIRST_WORDS } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))
    await waitFor(() => expect(c.textContent).toContain('Failed to fetch'))

    // Later, handoff confirmed and a new emergency re-engages the card (overlay_reengage -> engaged),
    // with monotonic attempt_count still 1.
    w.holds = texted('engaged', 1)
    await toEmergencyHelpAndBack(c)
    expect(attemptBox(c).value,
      'stale attempt #1 words from prior engaged episode resurfaced on overlay_reengage').toBe('')
    expect(attemptHold(c).disabled,
      'attempt hold armed with stale words from a prior emergency episode').toBe(true)
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'stale Failed to fetch refusal from engaged:0 leaked onto engaged:1').toBeNull()
  }, 30000)
})

describe('PR 2452 Round 2 — D2: cross-route in-flight settlement across SeatMemoryScope (PROBE-3..PROBE-6)', () => {
  it('PROBE-3: freeze switch 200 OK settling after /console -> /emergency-help -> Back '
     + 'refreshes Mount #2\'s send-posture rail instead of dropping into dead Mount #1', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: FROZEN.reason! } })
    fireEvent.pointerDown(freezeHold(c))
    await fullHold(FREEZE_HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([FREEZE_URL]))

    await toEmergencyHelpAndBack(c)
    expect(c.querySelector('.rail')!.textContent).toContain('open')
    expect(coverSays(c)).toBe('Lift the cover')

    // Server records the freeze and Mount #1's in-flight POST now settles 200 OK.
    w.posture = FROZEN
    await act(async () => { w.held[0].resolve(json(FROZEN)) })

    await waitFor(() => {
      expect(c.querySelector('.rail')!.textContent,
        'Mount #2 rail stayed stale at open after freeze settled 200').toContain('frozen')
      expect(c.querySelector('.rail')!.textContent).toContain(FROZEN.reason!)
      expect(coverSays(c)).toBe('Lift the cover to thaw')
    })
  }, 30000)

  it('PROBE-4: holds contact-attempted 200 OK settling after /console -> /emergency-help -> Back '
     + 'refreshes Mount #2\'s holds panel and renders Hold to confirm the handoff', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    expect(confirmHold(c), 'confirm handoff button should not exist at engaged').toBeUndefined()
    fireEvent.change(attemptBox(c), { target: { value: 'rang campus desk; left message' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    await toEmergencyHelpAndBack(c)
    expect(confirmHold(c), 'confirm handoff button appeared before POST settled').toBeUndefined()
    expect(attemptBox(c).matches(':disabled')).toBe(true)

    // Server moves overlay -> contact_attempted (attempt_count 1) and Mount #1 POST settles 200.
    w.holds = texted('contact_attempted', 1)
    await act(async () => { w.held[0].resolve(json({ ok: true })) })

    await waitFor(() => {
      expect(c.textContent,
        'Mount #2 holds stayed stale at engaged after attempt settled 200')
        .toContain('A named human recorded an attempt to reach this person.')
      expect(confirmHold(c),
        'Mount #2 never rendered Hold to confirm the handoff after attempt settled 200')
        .toBeTruthy()
      expect(attemptBox(c).value).toBe('')
      expect(attemptBox(c).matches(':disabled')).toBe(false)
    })
  }, 30000)

  it('PROBE-5: 401 Unauthorized settling after /console -> /emergency-help -> Back '
     + 'invokes live Mount #2\'s askSeam and transitions to sign-in (Ruling 213)', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang campus desk; no answer' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    await toEmergencyHelpAndBack(c)
    expect(masthead(c)).toBe(DEAN.seat)

    // Session expires on server; Mount #1's in-flight POST returns 401.
    w.ended = true
    const whoamiBefore = w.gets.filter((u) => u.endsWith('/session/whoami')).length
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })

    await screen.findByRole('alert')
    expect(w.gets.filter((u) => u.endsWith('/session/whoami')).length,
      'live Mount #2 never re-checked whoami on 401').toBeGreaterThan(whoamiBefore)
    expect(masthead(c)).toBe('no operator signed in')
  }, 30000)

  it('PROBE-6: 409/422 refusal settling after /console -> /emergency-help -> Back '
     + 'renders role="status" on live Mount #2 and clears on edit or seat switch', async () => {
    const CONFLICT = 'another operator already confirmed this handoff'
    const w = world(texted('contact_attempted', 1))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'phoned dorm desk; no answer' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    await toEmergencyHelpAndBack(c)
    expect(attemptBox(c).matches(':disabled')).toBe(true)

    // Mount #1's POST settles 409 Conflict after returning to Mount #2.
    await act(async () => { w.held[0].resolve(json({ detail: CONFLICT }, 409)) })

    await waitFor(() => {
      const status = attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')
      expect(status, 'Mount #2 swallowed the 409 refusal').toBeTruthy()
      expect(status!.textContent).toContain(CONFLICT)
      expect(attemptBox(c).matches(':disabled')).toBe(false)
      expect(attemptHold(c).disabled).toBe(false)
    })

    // Editing the input clears the refusal message.
    fireEvent.change(attemptBox(c), { target: { value: 'phoned dorm desk again; confirmed' } })
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()

    // Freeze switch 422 settling across route unmount renders role="status" even while cover closed.
    const INVALID = 'reason must contain a visible character'
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: 'gas smell in boiler room' } })
    fireEvent.pointerDown(freezeHold(c))
    await fullHold(FREEZE_HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, FREEZE_URL]))
    await toEmergencyHelpAndBack(c)
    await act(async () => { w.held[1].resolve(json({ detail: INVALID }, 422)) })
    await waitFor(() => {
      const status = c.querySelector('.freezebox p.refused[role="status"]')
      expect(status, 'Mount #2 FreezeSwitch swallowed the 422 refusal').toBeTruthy()
      expect(status!.textContent).toContain(INVALID)
    })

    // Another seat signing in never sees Seat 1's refusal.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    w.ended = true
    w.seat = LEAD
    await act(async () => { router.history.back() })
    await screen.findByLabelText('Operator handle')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: LEAD.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(LEAD.seat))
    await waitFor(() => expect(c.querySelector('.freezebox .freezecover')).toBeTruthy())
    expect(c.querySelector('.freezebox p.refused[role="status"]'),
      'another seat inherited the first seat\'s refusal').toBeNull()
  }, 30000)

  it('sibling dispatch ack 200 OK settling after /console -> /emergency-help -> Back '
     + 'refreshes Mount #2\'s dispatch panel', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    await waitFor(() => expect(ackHold(c)).toBeTruthy())
    fireEvent.pointerDown(ackHold(c)!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ACK_URL]))

    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(ackHold(c)?.disabled).toBe(true))

    w.dispatch = { pages: [], assignments: [], follow_ups: [] }
    await act(async () => { w.held[0].resolve(json({ ok: true })) })
    await waitFor(() => expect(ackHold(c),
      'Mount #2 dispatch panel stayed stale after page ack settled 200').toBeUndefined())
  }, 30000)

  it('D2-R2-1 (CaseRoom SignPanel): 409 refusal and 200 OK settling after /console -> '
     + '/emergency-help -> Back surface on live Mount #2 and refresh notices', async () => {
    const CONFLICT = 'notice was already approved by another operator'
    const w = world(texted('engaged', 0))
    w.notices = [notice('draft')]
    const c = await openConsole()
    const signBox = () => c.querySelector(`#why-${NOTICE}`) as HTMLInputElement | null
    const signHold = () => signBox()!.closest('.theact')!.querySelector('.signhold') as HTMLButtonElement
    await waitFor(() => expect(signBox()).toBeTruthy())

    // Leg 1: 409 refusal settles after route round-trip -> Mount #2 renders status, clears on edit.
    fireEvent.change(signBox()!, { target: { value: 'confirmed hallway closure with facilities' } })
    fireEvent.pointerDown(signHold())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([APPROVE_URL]))
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(signBox()!.matches(':disabled')).toBe(true))

    await act(async () => { w.held[0].resolve(json({ detail: CONFLICT }, 409)) })
    await waitFor(() => {
      const status = signBox()!.closest('.theact')!.querySelector('p.refused[role="status"]')
      expect(status, 'Mount #2 SignPanel swallowed the 409 refusal').toBeTruthy()
      expect(status!.textContent).toContain(CONFLICT)
      expect(signBox()!.matches(':disabled')).toBe(false)
      expect(signHold().disabled).toBe(false)
    })
    fireEvent.change(signBox()!, { target: { value: 're-confirmed hallway closure with facilities' } })
    expect(signBox()!.closest('.theact')!.querySelector('p.refused[role="status"]')).toBeNull()

    // Leg 2: 200 OK settles after route round-trip -> Mount #2 re-reads /notices and hides SignPanel.
    fireEvent.pointerDown(signHold())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([APPROVE_URL, APPROVE_URL]))
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(signBox()!.matches(':disabled')).toBe(true))

    w.notices = [notice('approved')]
    await act(async () => { w.held[1].resolve(json({ ok: true })) })
    await waitFor(() => {
      expect(signBox(), 'Mount #2 CaseRoom stayed stale at draft after SignPanel 200 OK').toBeNull()
      expect(c.querySelector('section.caseroom')!.textContent).toContain('confirmed on site')
    })
  }, 30000)

  it('D2-R2-1 (CaseRoom RefusePanel): 409 refusal and 200 OK settling after /console -> '
     + '/emergency-help -> Back surface on live Mount #2 and refresh notices', async () => {
    const CONFLICT = 'notice was signed while you were typing'
    const w = world(texted('engaged', 0))
    w.notices = [notice('draft')]
    const c = await openConsole()
    const refuseBox = () => c.querySelector(`#no-${NOTICE}`) as HTMLInputElement | null
    const refuseHold = () => refuseBox()!.closest('.refuseact')!.querySelector('.signhold') as HTMLButtonElement
    await waitFor(() => expect(refuseBox()).toBeTruthy())

    // Leg 1: 409 refusal settles after route round-trip -> Mount #2 renders status, clears on edit.
    fireEvent.change(refuseBox()!, { target: { value: 'wrong building named in draft' } })
    fireEvent.pointerDown(refuseHold())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([REJECT_URL]))
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(refuseBox()!.matches(':disabled')).toBe(true))

    await act(async () => { w.held[0].resolve(json({ detail: CONFLICT }, 409)) })
    await waitFor(() => {
      const status = refuseBox()!.closest('.refuseact')!.querySelector('p.refused[role="status"]')
      expect(status, 'Mount #2 RefusePanel swallowed the 409 refusal').toBeTruthy()
      expect(status!.textContent).toContain(CONFLICT)
      expect(refuseBox()!.matches(':disabled')).toBe(false)
      expect(refuseHold().disabled).toBe(false)
    })
    fireEvent.change(refuseBox()!, { target: { value: 'still wrong building named in draft' } })
    expect(refuseBox()!.closest('.refuseact')!.querySelector('p.refused[role="status"]')).toBeNull()

    // Leg 2: 200 OK settles after route round-trip -> Mount #2 re-reads /notices and hides RefusePanel.
    fireEvent.pointerDown(refuseHold())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([REJECT_URL, REJECT_URL]))
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(refuseBox()!.matches(':disabled')).toBe(true))

    w.notices = [notice('rejected')]
    await act(async () => { w.held[1].resolve(json({ ok: true })) })
    await waitFor(() => {
      expect(refuseBox(), 'Mount #2 CaseRoom stayed stale at draft after RefusePanel 200 OK').toBeNull()
    })
  }, 30000)

  it('D2-R2-2 (Quarantine overflowed): disposition=overflowed settling after /console -> '
     + '/emergency-help -> Back renders .qqueued on Mount #2 and clears on next submit or seat switch', async () => {
    const w = world(texted('engaged', 0))
    w.quarantined = [quarantinedRow(QID), quarantinedRow(QID_2)]
    const c = await openConsole()
    const putBox = (id: string) => c.querySelector(`#put-${id}`) as HTMLInputElement | null
    const putHold = (id: string) => c.querySelector(`#readmit-${id}`) as HTMLButtonElement | null
    await waitFor(() => expect(putBox(QID)).toBeTruthy())

    fireEvent.change(putBox(QID)!, { target: { value: 'real report rejected by transient parser fault' } })
    fireEvent.pointerDown(putHold(QID)!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL]))

    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(putBox(QID)!.matches(':disabled')).toBe(true))

    // Server removes QID (leaving QID_2) and answers disposition=overflowed.
    w.quarantined = [quarantinedRow(QID_2)]
    await act(async () => {
      w.held[0].resolve(json({ disposition: 'overflowed', overflow_id: 'o-1' }))
    })

    await waitFor(() => {
      const queuedNote = c.querySelector('section.quarantine p.escrefused.qqueued[role="status"]')
      expect(queuedNote, 'Mount #2 Quarantine dropped the overflowed disposition notice').toBeTruthy()
      expect(queuedNote!.textContent).toContain('it went back into the queue, not onto the desk')
      expect(putBox(QID)).toBeNull()
    })

    // Starting the next readmit clears the previous overflow note.
    fireEvent.change(putBox(QID_2)!, { target: { value: 'second report from same fault' } })
    fireEvent.pointerDown(putHold(QID_2)!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL, READMIT_URL_2]))
    await waitFor(() => expect(c.querySelector('section.quarantine .qqueued'),
      'previous overflow note stayed visible after next readmit submitted').toBeNull())

    // Non-overflowed readmit keeps .qqueued absent and empties the list cleanly.
    w.quarantined = []
    await act(async () => { w.held[1].resolve(json({ disposition: 'admitted' })) })
    await waitFor(() => {
      expect(c.querySelector('section.quarantine .esccalm')).toBeTruthy()
      expect(c.querySelector('section.quarantine .qqueued')).toBeNull()
    })
  }, 30000)

  it('D2-R2-3 (FreezeSwitch episode-scoped refusal): refusal from open episode ep1 '
     + 'does not leak onto a later open episode ep3', async () => {
    const CONFLICT = 'a colleague already stopped sends in ep1'
    const w = world(texted('engaged', 0))
    w.posture = OPEN
    const c = await openConsole()
    uncover(c)
    fireEvent.change(freezeBox(c), { target: { value: 'smoke in Cadwell Commons' } })
    fireEvent.pointerDown(freezeHold(c))
    await fullHold(FREEZE_HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([FREEZE_URL]))

    // Refusal lands in ep1.
    await act(async () => { w.held[0].resolve(json({ detail: CONFLICT }, 409)) })
    await waitFor(() => {
      expect(c.querySelector('.freezebox p.refused[role="status"]')?.textContent).toContain(CONFLICT)
    })

    // Colleague freezes (ep2) and lifts (ep3 = OPEN_AFTER); operator leaves and returns to ep3.
    w.posture = OPEN_AFTER
    await toEmergencyHelpAndBack(c)
    expect(c.querySelector('.freezebox p.refused[role="status"]'),
      'stale freeze refusal from ep1 leaked onto new open episode ep3').toBeNull()
  }, 30000)
})

describe('PR 2452 Round 3 — sessionGen (D1), RecordRequests (D2), pendingSessionCheck (D3), standalone clear (D4)', () => {
  it('ADV-1 & ADV-2 (D1): stale Session 1 401 never kills Session 2 on /whoami 500 '
     + 'and never poisons live Session 2 DOM with a stale refusal', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in session 1' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    // Session 1 ends; Dean signs back in as Session 2.
    w.ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())

    // Now /whoami would fail with 500 if asked, and Session 1's stale POST settles 401.
    const whoamiBefore = w.gets.filter((u) => u.endsWith('/session/whoami')).length
    w.onWhoami = () => Promise.resolve(new Response('seam unavailable', { status: 500 }))
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // ADV-1: Session 2 is NOT kicked out and /whoami was not even re-asked for stale Session 1.
    expect(w.gets.filter((u) => u.endsWith('/session/whoami')).length,
      'stale Session 1 401 triggered a /whoami check on Session 2').toBe(whoamiBefore)
    expect(masthead(c),
      'stale Session 1 401 kicked Dean out of fresh Session 2').toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // ADV-2: Live Session 2 DOM has zero stale "no witnessed session" refusal, and form re-arms.
    await waitFor(() => expect(attemptBox(c).matches(':disabled')).toBe(false))
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'stale Session 1 401 poisoned live Session 2 DOM with a refusal').toBeNull()
  }, 30000)

  it('ADV-3A & ADV-3B (D2 RecordRequests): in-flight answer stays disarmed across '
     + '/emergency-help -> Back (no duplicate POST) and settles 409 / 200 on Mount 2', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0041',
        state: 'waiting',
        age_minutes: 12,
        final_class: null,
        passed_by: null,
        words: 'what records does this campus hold?',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement | null
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    // Select choice and hold until POST #1 leaves.
    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn()!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([REQ_ANSWER_URL]))

    // ADV-3A: Leave to /emergency-help and return while POST #1 is in flight.
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(answerBtn()).toBeTruthy())
    expect(answerSelect().value).toBe('not_proved')
    expect(answerSelect().disabled, 'RecordRequests select remained editable while in flight').toBe(true)
    expect(answerBtn()!.disabled, 'RecordRequests hold re-armed across route round-trip').toBe(true)

    // Attempt both hold and Enter/click confirm-step routes: zero duplicate POSTs!
    fireEvent.click(answerBtn()!)
    fireEvent.keyDown(answerBtn()!, { key: 'Enter' })
    fireEvent.pointerDown(answerBtn()!)
    await pass(2 * HOLD_MS)
    fireEvent.pointerUp(answerBtn()!)
    expect(w.posts.filter((u) => u === REQ_ANSWER_URL),
      'RecordRequests fired a duplicate POST across route round-trip').toHaveLength(1)

    // ADV-3B Leg 1: 409 refusal settles on Mount 2 -> status line renders refusal and form re-arms.
    await act(async () => { w.held[0].resolve(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
      expect(answerSelect().disabled).toBe(false)
      expect(answerBtn()!.disabled).toBe(false)
    })

    // ADV-3B Leg 2: Submit again, route round-trip, settle 200 OK -> Mount 2 re-reads and shows Answered.
    fireEvent.pointerDown(answerBtn()!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([REQ_ANSWER_URL, REQ_ANSWER_URL]))
    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(answerBtn()!.disabled).toBe(true))

    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0041',
        state: 'answered',
        age_minutes: 12,
        final_class: 'not_proved',
        final_by: DEAN.handle,
        passed_by: null,
        words: 'what records does this campus hold?',
      }],
    }
    await act(async () => { w.held[1].resolve(json({ ok: true })) })
    await waitFor(() => {
      expect(answerBtn(), 'Mount 2 RecordRequests stayed stale after 200 OK').toBeNull()
      expect(rrSection().textContent).toContain('Answered: not_proved')
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Answer recorded for RR-0041.')
    })
  }, 30000)

  it('ADV-4A (D3): 401 settling while unmounted on /emergency-help routes Mount 2 '
     + 'to sign-in on /whoami 500 instead of stranding on seat error', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk before leaving' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    // Navigate away to /emergency-help (ConsoleShell unmounts).
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    expect(c.querySelector('.console')).toBeNull()

    // While unmounted, POST settles 401.
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Return to /console while /whoami returns 500: must show SignIn alert, NEVER "the seat could not be read".
    w.onWhoami = () => Promise.resolve(new Response('seam failed', { status: 500 }))
    await act(async () => { router.history.back() })

    await screen.findByRole('alert')
    expect(masthead(c),
      'Mount 2 stranded on seat error instead of routing refusal-preceded failure to sign-in')
      .toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 30000)

  it('ADV-4B (D3): 401 settling during Mount 2 loading flushes latched re-check '
     + 'once Mount 2 resolves and clears stale 401 refusal if fresh whoami confirms session', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk before loading window' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Hold Mount 2's initial /whoami so Mount 2 sits in seat.at === 'loading'.
    let resolveInitialWhoami!: (r: Response) => void
    let mount2WhoamiCalls = 0
    w.onWhoami = () => {
      mount2WhoamiCalls += 1
      if (mount2WhoamiCalls === 1) {
        return new Promise<Response>((yes) => { resolveInitialWhoami = yes })
      }
      return Promise.resolve(json(DEAN))
    }
    await act(async () => { router.history.back() })
    await waitFor(() => expect(mount2WhoamiCalls).toBe(1))

    // While Mount 2 is in loading, Mount 1's POST settles 401.
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Now Mount 2's initial /whoami resolves 200 OK DEAN.
    await act(async () => { resolveInitialWhoami(json(DEAN)) })

    // Mount 2 MUST flush the latched check (whoami #2) and clear the stale 401 refusal once confirmed!
    await waitFor(() => {
      expect(mount2WhoamiCalls,
        'Mount 2 never re-checked /whoami after 401 settled during loading').toBeGreaterThanOrEqual(2)
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c)).toBeTruthy()
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
        'stale 401 refusal lingered on live signed-in form after fresh whoami confirmed session')
        .toBeNull()
    })
  }, 30000)

  it('ADV-5 (D4): standalone ConsoleShell outside SeatMemoryScope clears stale 401 refusal on sign-in', async () => {
    const w = world(texted('engaged', 0))
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    const view = render(<ConsoleShell />)
    const c = view.container
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'rang desk on standalone shell' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    // Hold re-check whoami briefly so the 401 refusal lands in own.current.refusals, then resolve 401.
    w.ended = true
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await screen.findByRole('alert')

    // Sign back in on the standalone ConsoleShell.
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())

    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'standalone ConsoleShell kept stale 401 refusal after re-signing in').toBeNull()
  }, 30000)
})

describe('PR 2452 Round 3 pass 2 — F1/F2/F3 concurrency and flag-lifecycle witnesses', () => {
  it('RT-D3-1 (F1): concurrent Holds 401 (slow r.json) + RecordRequests 409 (sync status) '
     + 'clears Holds 401 on whoami 200 OK without wiping RecordRequests 409', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0091',
        state: 'waiting',
        age_minutes: 5,
        final_class: null,
        passed_by: null,
        words: 'what records do you hold?',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    // Fire BOTH Holds attempt POST and RecordRequests answer POST concurrently.
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in RT-D3-1' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    // Hold /whoami re-check so we control exact ordering.
    let resolveWhoami!: (r: Response) => void
    w.onWhoami = () => new Promise<Response>((yes) => { resolveWhoami = yes })

    // Holds 401 resolves with a DELAYED r.json(), so answer(r) fires before setRefused.
    let resolveHoldsJson!: (v: unknown) => void
    const slow401 = new Response(null, { status: 401 })
    slow401.json = () => new Promise((yes) => { resolveHoldsJson = yes })
    await act(async () => { w.held[0].resolve(slow401) })

    // While Holds 401 is still awaiting r.json(), RecordRequests 409 settles synchronously!
    await act(async () => { w.held[1].resolve(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
    })

    // Now Holds 401 r.json() finishes, then /whoami confirms 200 OK DEAN.
    await act(async () => { resolveHoldsJson({ detail: SEAM }) })
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')?.textContent)
        .toContain(SEAM)
    })
    await act(async () => { resolveWhoami(json(DEAN)) })

    // Holds 401 MUST be cleared AND RecordRequests 409 MUST survive intact!
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
        'Holds 401 stayed stuck after whoami 200 OK').toBeNull()
    })
    expect(rrSection().querySelector('[role="status"]')!.textContent,
      'RecordRequests 409 was wiped by Holds 401 whoami confirmation')
      .toContain('Refused: it already has that answer')
  }, 30000)

  it('RT-D3-2 (F1): Holds 401 whose r.json() resolves AFTER /whoami 200 OK is dropped '
     + 'and never paints a stale 401 refusal on the live signed-in form', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in RT-D3-2' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    let resolveWhoami!: (r: Response) => void
    w.onWhoami = () => new Promise<Response>((yes) => { resolveWhoami = yes })

    let resolveHoldsJson!: (v: unknown) => void
    const slow401 = new Response(null, { status: 401 })
    slow401.json = () => new Promise((yes) => { resolveHoldsJson = yes })
    await act(async () => { w.held[0].resolve(slow401) })

    // /whoami confirms 200 OK DEAN BEFORE Holds's r.json() finishes!
    await act(async () => { resolveWhoami(json(DEAN)) })
    await act(async () => { resolveHoldsJson({ detail: SEAM }) })
    await act(async () => { await Promise.resolve() })

    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'slow 401 r.json() painted stale refusal after whoami 200 OK already confirmed session')
      .toBeNull()
  }, 30000)

  it('RT-D3-5 (F1): stale Session 1 recheck(200) settling during Session 2 never wipes '
     + 'Session 2\'s active K-pending 401 refusal', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()

    // Session 1: fire Holds attempt and resolve 401 with a HELD /whoami recheck #1.
    fireEvent.change(attemptBox(c), { target: { value: 'session 1 attempt' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    let whoamiSeq = 0
    let resolveSession1Recheck!: (r: Response) => void
    let resolveSession2Recheck!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) {
        return new Promise<Response>((yes) => { resolveSession1Recheck = yes })
      }
      if (whoamiSeq === 2) {
        // Focus look ends Session 1 cleanly.
        return Promise.resolve(json({ detail: SEAM }, 401))
      }
      if (whoamiSeq === 3) {
        // Fresh Session 2 login refresh succeeds as DEAN.
        return Promise.resolve(json(DEAN))
      }
      // Session 2's own K-pending recheck stays held.
      return new Promise<Response>((yes) => { resolveSession2Recheck = yes })
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))

    // Session 1 ends via focus look; Dean signs back in as Session 2.
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())

    // Session 2 fires a new attempt -> gets 401 while Session 2's own recheck (#4) is held.
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, ATTEMPT_URL]))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(4))
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')?.textContent)
        .toContain(SEAM)
    })

    // Now Session 1's stale recheck (#1) finally returns 200 OK DEAN!
    await act(async () => { resolveSession1Recheck(json(DEAN)) })
    await act(async () => { await Promise.resolve() })

    // Session 2's active K-pending 401 refusal MUST still stand!
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')?.textContent,
      'stale Session 1 recheck(200) wiped Session 2\'s active 401 refusal').toContain(SEAM)

    // Clean up held Session 2 recheck.
    await act(async () => { resolveSession2Recheck(json({ detail: SEAM }, 401)) })
  }, 30000)

  it('RT-D3-3 (F2): 401 settling AFTER Mount 2 already entered seat.at === error '
     + 'immediately routes Mount 2 to sign-in instead of stranding on seat error', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in RT-D3-3' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    // Leave to /emergency-help, then return while /whoami fails 500 BEFORE POST settles.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    w.onWhoami = () => Promise.resolve(new Response('seam down', { status: 500 }))
    await act(async () => { router.history.back() })
    await waitFor(() => expect(masthead(c)).toBe('the seat could not be read'))

    // NOW Mount 1's in-flight POST settles 401 while Mount 2 is already in seat.at === 'error'.
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })

    await screen.findByRole('alert')
    expect(masthead(c),
      'Mount 2 stayed stranded on seat error after in-flight POST returned 401')
      .toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 30000)

  it('RT-D1-2a (F3): stale Session 1 Quarantine overflowed POST settling during Session 2 '
     + 'does not paint a phantom .qqueued banner in Session 2', async () => {
    const w = world(texted('engaged', 0))
    w.quarantined = [quarantinedRow(QID)]
    const c = await openConsole()
    const putBox = () => c.querySelector(`#put-${QID}`) as HTMLInputElement | null
    const putHold = () => c.querySelector(`#readmit-${QID}`) as HTMLButtonElement | null
    await waitFor(() => expect(putBox()).toBeTruthy())

    fireEvent.change(putBox()!, { target: { value: 'session 1 readmit' } })
    fireEvent.pointerDown(putHold()!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL]))

    // Session 1 ends; Dean signs back in as Session 2 (quarantine already empty).
    w.ended = true
    w.quarantined = []
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(c.querySelector('section.quarantine .esccalm')).toBeTruthy())

    // Stale Session 1 POST settles 200 OK disposition=overflowed.
    await act(async () => {
      w.held[0].resolve(json({ disposition: 'overflowed', overflow_id: 'o-stale' }))
    })
    await act(async () => { await Promise.resolve() })

    expect(c.querySelector('section.quarantine .qqueued'),
      'stale Session 1 overflowed POST painted phantom .qqueued banner in Session 2').toBeNull()
  }, 30000)

  it('RT-D1-2b (F3): Quarantine .qqueued flag set in Session 1 is cleared when Dean '
     + 're-signs in to Session 2', async () => {
    const w = world(texted('engaged', 0))
    w.quarantined = [quarantinedRow(QID)]
    const c = await openConsole()
    const putBox = () => c.querySelector(`#put-${QID}`) as HTMLInputElement | null
    const putHold = () => c.querySelector(`#readmit-${QID}`) as HTMLButtonElement | null
    await waitFor(() => expect(putBox()).toBeTruthy())

    fireEvent.change(putBox()!, { target: { value: 'session 1 readmit overflow' } })
    fireEvent.pointerDown(putHold()!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL]))

    w.quarantined = []
    await act(async () => {
      w.held[0].resolve(json({ disposition: 'overflowed', overflow_id: 'o-1' }))
    })
    await waitFor(() => expect(c.querySelector('section.quarantine .qqueued')).toBeTruthy())

    // Session 1 ends; Dean signs back in as Session 2 -> stale .qqueued flag must be cleared.
    w.ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(c.querySelector('section.quarantine .esccalm')).toBeTruthy())

    expect(c.querySelector('section.quarantine .qqueued'),
      'Session 1 .qqueued banner leaked into fresh Session 2 after sign-in').toBeNull()
  }, 30000)
})

describe('PR 2452 v2 — R3-1/R3-2/R3-3 regression witnesses', () => {
  it('R3-A1: 401 recheck settling 500 after unmount still routes Mount 2 /whoami 500 '
     + 'to SignIn alert instead of stranding on seat error', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in R3-A1' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    // Hold Mount 1's 401-triggered /whoami recheck.
    let resolveRecheck!: (r: Response) => void
    w.onWhoami = () => new Promise<Response>((yes) => { resolveRecheck = yes })
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(resolveRecheck).toBeTypeOf('function'))

    // Leave to /emergency-help (Mount 1 unmounts) before recheck settles.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Mount 1's recheck settles 500 while unmounted.
    await act(async () => { resolveRecheck(new Response('seam failed', { status: 500 })) })
    await act(async () => { await Promise.resolve() })

    // Return to /console (Mount 2) where /whoami also returns 500.
    w.onWhoami = () => Promise.resolve(new Response('seam still failing', { status: 500 }))
    await act(async () => { router.history.back() })

    await screen.findByRole('alert')
    expect(masthead(c),
      'R3-A1: Mount 2 stranded on seat error instead of routing to SignIn')
      .toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 30000)

  it('R3-A2: 401 recheck settling 500 after unmount clears stale 401 SEAM refusal '
     + 'once Mount 2 /whoami confirms healthy 200 OK', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in R3-A2' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    let resolveRecheck!: (r: Response) => void
    w.onWhoami = () => new Promise<Response>((yes) => { resolveRecheck = yes })
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(resolveRecheck).toBeTypeOf('function'))
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')?.textContent)
        .toContain(SEAM)
    })

    // Unmount Mount 1 before recheck settles, then settle recheck with 500.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { resolveRecheck(new Response('seam blip', { status: 500 })) })
    await act(async () => { await Promise.resolve() })

    // Return to /console (Mount 2) with healthy 200 OK /whoami.
    w.onWhoami = () => Promise.resolve(json(DEAN))
    await act(async () => { router.history.back() })

    await waitFor(() => expect(attemptBox(c)).toBeTruthy())
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
        'R3-A2: stale 401 SEAM refusal stayed painted on live signed-in console')
        .toBeNull()
    })
  }, 30000)

  it('R3-A3: 401 recheck settling 401 after unmount preserves Ruling 213 role="alert" '
     + 'when Mount 2 /whoami also returns 401', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in R3-A3' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    let resolveRecheck!: (r: Response) => void
    w.onWhoami = () => new Promise<Response>((yes) => { resolveRecheck = yes })
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(resolveRecheck).toBeTypeOf('function'))

    // Unmount Mount 1 before recheck settles, then settle recheck with 401.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { resolveRecheck(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Return to /console (Mount 2) where /whoami also returns 401.
    w.onWhoami = () => Promise.resolve(json({ detail: SEAM }, 401))
    await act(async () => { router.history.back() })

    const alert = await screen.findByRole('alert')
    expect(alert.textContent,
      'R3-A3: Ruling 213 role="alert" session-ended announcement lost on Mount 2')
      .toContain('no operator signed in')
    expect(masthead(c)).toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 30000)

  it('R3-A4: Mount 2 mounting 200 OK before Mount 1 recheck settles 401 routes Mount 2 '
     + 'to SignIn alert when Mount 1 recheck settles 401', async () => {
    const w = world(texted('engaged', 0))
    const c = await openConsole()
    fireEvent.change(attemptBox(c), { target: { value: 'rang desk in R3-A4' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    let resolveMount1Recheck!: (r: Response) => void
    let whoamiCount = 0
    w.onWhoami = () => {
      whoamiCount += 1
      if (whoamiCount === 1) {
        return new Promise<Response>((yes) => { resolveMount1Recheck = yes })
      }
      return Promise.resolve(json(DEAN))
    }
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiCount).toBe(1))

    // Unmount Mount 1 and return to /console (Mount 2 mounts 200 OK) BEFORE recheck #1 settles.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())
    expect(masthead(c)).toBe(DEAN.seat)

    // NOW Mount 1's recheck settles 401 -> live Mount 2 MUST transition to SignIn alert!
    await act(async () => { resolveMount1Recheck(json({ detail: SEAM }, 401)) })

    await screen.findByRole('alert')
    expect(masthead(c),
      'R3-A4: Mount 2 stayed signed in with stuck stale 401 refusal after Mount 1 recheck settled 401')
      .toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 30000)

  it('R3-B1: accepted interim RecordRequests answer via Confirm does not yank focus '
     + 'out of <select> on the next choice (WCAG 3.2.2 On Input)', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0301',
        state: 'waiting',
        age_minutes: 4,
        interim_class: null,
        final_class: null,
        passed_by: null,
        words: 'what records do you hold for my name?',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    // Pick interim class `proofing_needed`, open confirm step, and click Confirm.
    fireEvent.change(answerSelect(), { target: { value: 'proofing_needed' } })
    fireEvent.click(answerBtn())
    const confirmBtn = c.querySelector(`#answer-${REQ}-confirm`) as HTMLButtonElement
    expect(confirmBtn).toBeTruthy()
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(w.posts).toEqual([REQ_ANSWER_URL]))

    // POST settles 200 OK with final_class still null (interim answer: AnswerAct stays mounted).
    w.recordRequests = {
      ...w.recordRequests,
      requests: [{
        ...w.recordRequests.requests[0],
        state: 'interim',
        interim_class: 'proofing_needed',
        final_class: null,
      }],
    }
    await act(async () => { w.held[0].resolve(json({ answer_class: 'proofing_needed' })) })
    await waitFor(() => {
      expect(answerSelect().value).toBe('')
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Answer recorded for RR-0301.')
    })

    // Operator next focuses <select> and chooses `answered_after_proof`: focus MUST stay on <select>!
    act(() => { answerSelect().focus() })
    expect(document.activeElement).toBe(answerSelect())
    fireEvent.change(answerSelect(), { target: { value: 'answered_after_proof' } })
    expect(document.activeElement,
      'R3-B1: WCAG 3.2.2 violation — focus yanked out of <select> onto #answer-* on input')
      .toBe(answerSelect())
  }, 30000)

  it('R3-B2: blurring out of RecordRequests Confirm step while POST is in flight '
     + 'never steals focus back to #answer-* when POST settles 409', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0302',
        state: 'waiting',
        age_minutes: 7,
        final_class: null,
        passed_by: null,
        words: 'records check request',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const selects = () => rrSection().querySelectorAll('select')
    const answerSelect = () => selects()[0] as HTMLSelectElement
    const passSelect = () => selects()[1] as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(passSelect()).toBeTruthy())

    // Pick answer, open confirm step, click Confirm (POST held in flight).
    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.click(answerBtn())
    const confirmBtn = c.querySelector(`#answer-${REQ}-confirm`) as HTMLButtonElement
    expect(confirmBtn).toBeTruthy()
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(w.posts).toEqual([REQ_ANSWER_URL]))

    // While POST is in flight, operator moves focus away to the Pass <select>.
    act(() => { passSelect().focus() })
    expect(document.activeElement).toBe(passSelect())
    expect(c.querySelector(`#answer-${REQ}-confirm`)).toBeNull()

    // POST settles 409: refusal renders and #answer-* re-arms, but focus MUST stay on passSelect!
    await act(async () => { w.held[0].resolve(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
      expect(answerBtn().disabled).toBe(false)
    })
    expect(document.activeElement,
      'R3-B2: Confirm finally stole focus back to #answer-* after operator blurred away')
      .toBe(passSelect())
  }, 30000)

  it('R3-C1: ending Session 1 clears refusals, Quarantine .qqueued, and record-requests:said '
     + 'even when Dean re-signs in via another tab / OIDC without password form submit', async () => {
    const w = world(texted('engaged', 0))
    w.quarantined = [quarantinedRow(QID)]
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0303',
        state: 'waiting',
        age_minutes: 3,
        final_class: null,
        passed_by: null,
        words: 'check session isolation',
      }],
    }
    const c = await openConsole()
    const putBox = () => c.querySelector(`#put-${QID}`) as HTMLInputElement | null
    const putHold = () => c.querySelector(`#readmit-${QID}`) as HTMLButtonElement | null
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => {
      expect(putBox()).toBeTruthy()
      expect(answerBtn()).toBeTruthy()
    })

    // 1. Set Quarantine .qqueued flag in Session 1.
    fireEvent.change(putBox()!, { target: { value: 'session 1 overflow readmit' } })
    fireEvent.pointerDown(putHold()!)
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL]))
    w.quarantined = []
    await act(async () => {
      w.held[0].resolve(json({ disposition: 'overflowed', overflow_id: 'o-c1' }))
    })
    await waitFor(() => expect(c.querySelector('section.quarantine .qqueued')).toBeTruthy())

    // 2. Set RecordRequests refusal (`record-requests:said`) in Session 1.
    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL, REQ_ANSWER_URL]))
    await act(async () => { w.held[1].resolve(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
    })

    // 3. Set Holds refusal AND keep an unsent Holds draft in Session 1.
    fireEvent.change(attemptBox(c), { target: { value: 'unsent draft for session 2' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([READMIT_URL, REQ_ANSWER_URL, ATTEMPT_URL]))
    await act(async () => { w.held[2].resolve(json({ detail: 'stale conflict' }, 409)) })
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')?.textContent)
        .toContain('stale conflict')
    })

    // Session 1 ends via focus look -> state === 'out' (NO password form submit!).
    w.ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')

    // Dean re-signs in via a second tab / OIDC cookie restoration, then leaves & returns.
    w.ended = false
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })

    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => {
      expect(attemptBox(c)).toBeTruthy()
      expect(c.querySelector('section.quarantine .esccalm')).toBeTruthy()
      expect(rrSection()).toBeTruthy()
    })

    // Unsent draft survives per issue 941; ALL Session 1 refusals & flags MUST be cleared!
    expect(attemptBox(c).value, 'unsent draft lost across Session 1 -> Session 2')
      .toBe('unsent draft for session 2')
    expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]'),
      'R3-C1: Session 1 Holds refusal leaked into Session 2').toBeNull()
    expect(c.querySelector('section.quarantine .qqueued'),
      'R3-C1: Session 1 Quarantine .qqueued flag leaked into Session 2').toBeNull()
    expect(rrSection().querySelector('[role="status"]')!.textContent,
      'R3-C1: Session 1 record-requests:said leaked into Session 2').toBe('')
  }, 30000)
})

describe('PR 2499 Round 1 — P0/P1 Side-Kick attack witnesses', () => {
  it('R1-P0-1: unmounted stale S1 askSeam after S1 -> out -> S2 on Mount 1 never latches '
     + 'pendingSessionCheck under S2 gen or kicks S2 to SignIn on Mount 2 /whoami 500', async () => {
    const w = world(texted('engaged', 0))
    let resolveS1Escalations!: (r: Response) => void
    let escCalls = 0
    w.onGet = (url) => {
      if (url.endsWith('/escalations')) {
        escCalls += 1
        if (escCalls === 1) {
          return new Promise<Response>((yes) => { resolveS1Escalations = yes })
        }
      }
      return null
    }
    const c = await openConsole()
    await waitFor(() => expect(resolveS1Escalations).toBeTypeOf('function'))

    // While Mount 1 stays mounted: Session 1 ends -> Dean signs back in as Session 2.
    w.ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(c)).toBe(DEAN.seat))
    await waitFor(() => expect(attemptBox(c)).toBeTruthy())

    // Unmount Mount 1 (mountedRef.current becomes false while sessionGenRef.current === S2).
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Track any spurious /whoami recheck triggered by stale S1 read settling 401.
    let staleWhoamiFired = 0
    w.onWhoami = () => {
      staleWhoamiFired += 1
      return Promise.resolve(new Response('seam down', { status: 500 }))
    }

    // Stale Session 1 read settles 401 while Mount 1 is unmounted!
    await act(async () => { resolveS1Escalations(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })
    expect(staleWhoamiFired,
      'R1-P0-1: stale unmounted S1 askSeam bypassed staleness guard and fired /whoami under S2 gen')
      .toBe(0)

    // Return to /console (Mount 2) where /whoami returns 500: MUST show seat error, NOT false SignIn alert!
    w.onWhoami = () => Promise.resolve(new Response('seam failed', { status: 500 }))
    await act(async () => { router.history.back() })

    await waitFor(() => {
      expect(masthead(c),
        'R1-P0-1: stale S1 401 poisoned S2 Mount 2 into SignIn alert on /whoami 500')
        .toBe('the seat could not be read')
    })
    expect(screen.queryByRole('alert')).toBeNull()
  }, 30000)

  it('R1-P0-2: unmounted stale DEAN S1 askSeam after DEAN -> LEAD seat switch on Mount 1 '
     + 'never poisons LEAD Mount 2 with a false SignIn alert on /whoami 500', async () => {
    const w = world(texted('engaged', 0))
    let resolveDeanEscalations!: (r: Response) => void
    let escCalls = 0
    w.onGet = (url) => {
      if (url.endsWith('/escalations')) {
        escCalls += 1
        if (escCalls === 1) {
          return new Promise<Response>((yes) => { resolveDeanEscalations = yes })
        }
      }
      return null
    }
    const c = await openConsole()
    await waitFor(() => expect(resolveDeanEscalations).toBeTypeOf('function'))

    // Another tab switches cookie to LEAD; focus look updates Mount 1 from DEAN -> LEAD.
    w.seat = LEAD
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(masthead(c)).toBe(LEAD.seat))

    // Unmount Mount 1 (mountedRef.current becomes false while live seat is LEAD).
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    let staleWhoamiFired = 0
    w.onWhoami = () => {
      staleWhoamiFired += 1
      return Promise.resolve(json({ detail: SEAM }, 401))
    }

    // Stale DEAN read settles 401 while Mount 1 is unmounted!
    await act(async () => { resolveDeanEscalations(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })
    expect(staleWhoamiFired,
      'R1-P0-2: stale unmounted DEAN askSeam fired /whoami under LEAD session')
      .toBe(0)

    // Return to /console (Mount 2) where /whoami returns 500: LEAD must see seat error, NOT false SignIn alert!
    w.onWhoami = () => Promise.resolve(new Response('seam failed', { status: 500 }))
    await act(async () => { router.history.back() })

    await waitFor(() => {
      expect(masthead(c),
        'R1-P0-2: stale DEAN 401 poisoned LEAD Mount 2 into false SignIn alert')
        .toBe('the seat could not be read')
    })
    expect(screen.queryByRole('alert')).toBeNull()
  }, 30000)

  it('R1-P1-1: out-of-order older seq=1 whoami 200 OK never wipes newer active seq=2 '
     + '401 refusal while whoami #2 is still pending', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0401',
        state: 'waiting',
        age_minutes: 6,
        final_class: null,
        passed_by: null,
        words: 'concurrent recheck ordering test',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    // Fire BOTH Holds attempt POST and RecordRequests answer POST.
    fireEvent.change(attemptBox(c), { target: { value: 'act 1 in R1-P1-1' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    // Hold BOTH /whoami rechecks (#1 for seq=1, #2 for seq=2).
    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) {
        return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      }
      return new Promise<Response>((yes) => { resolveWhoami2 = yes })
    }

    // Act #1 settles 401 -> starts /whoami #1 (seq=1).
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))

    // Act #2 settles 401 -> starts /whoami #2 (seq=2) and paints RecordRequests 401 refusal.
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => {
      expect(whoamiSeq).toBe(2)
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('The act was refused (401).')
    })

    // Older /whoami #1 (seq=1) resolves 200 OK BEFORE /whoami #2 (seq=2)!
    await act(async () => { resolveWhoami1(json(DEAN)) })
    await act(async () => { await Promise.resolve() })

    // Active seq=2 401 refusal MUST still stand while /whoami #2 is pending!
    expect(rrSection().querySelector('[role="status"]')!.textContent,
      'R1-P1-1: stale seq=1 whoami 200 OK wiped newer active seq=2 401 refusal')
      .toContain('The act was refused (401).')

    // Once /whoami #2 (seq=2) resolves 200 OK, BOTH 401 refusals clear cleanly.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('R1-P1-2A: pressing Cancel or Escape while RecordRequests Confirm POST is in flight '
     + 'returns focus to #answer-* when POST settles 409 instead of stranding on body', async () => {
    const reqListing = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0402',
        state: 'waiting',
        age_minutes: 8,
        final_class: null,
        passed_by: null,
        words: 'cancel while sending focus witness',
      }],
    }
    let resolvePost!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((yes) => { resolvePost = yes })
      }
      if (String(input).endsWith('/record-requests')) return Promise.resolve(json(reqListing))
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })
    const { container: c } = render(<RecordRequests seat={DEAN} />)
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.click(answerBtn())
    const confirmBtn = c.querySelector(`#answer-${REQ}-confirm`) as HTMLButtonElement
    fireEvent.click(confirmBtn)
    await waitFor(() => {
      expect(resolvePost).toBeTypeOf('function')
      expect(answerBtn().disabled).toBe(true)
    })

    // While POST is in flight and #answer-* is disabled, operator clicks Cancel.
    const cancelBtn = Array.from(rrSection().querySelectorAll('button'))
      .find((b) => b.textContent === 'Cancel') as HTMLButtonElement
    expect(cancelBtn).toBeTruthy()
    fireEvent.click(cancelBtn)
    expect(c.querySelector(`#answer-${REQ}-confirm`)).toBeNull()

    // POST settles 409 -> #answer-* re-enables and MUST receive focus (not body)!
    await act(async () => { resolvePost(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(answerBtn().disabled).toBe(false)
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
    })
    expect(document.activeElement,
      'R1-P1-2A: confirm() finally overwrote returnFocus after Cancel, stranding focus on body')
      .toBe(answerBtn())
  }, 30000)

  it('R1-P1-2B: synthetic blur (relatedTarget=null) from disabling Confirm while POST is in flight '
     + 'does not close step or strand focus on body when POST settles 409', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0403',
        state: 'waiting',
        age_minutes: 9,
        final_class: null,
        passed_by: null,
        words: 'disable blur race witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.click(answerBtn())
    const confirmBtn = c.querySelector(`#answer-${REQ}-confirm`) as HTMLButtonElement
    act(() => { confirmBtn.focus() })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(w.posts).toEqual([REQ_ANSWER_URL]))

    // Simulate browser blurring the newly disabled Confirm button (`relatedTarget: null`).
    fireEvent.blur(confirmBtn, { relatedTarget: null })
    expect(c.querySelector(`#answer-${REQ}-confirm`),
      'R1-P1-2B: disable-blur prematurely closed confirm step while POST was in flight')
      .toBeTruthy()

    // POST settles 409 -> focus MUST return to #answer-* (not stranded on body)!
    await act(async () => { w.held[0].resolve(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(answerBtn().disabled).toBe(false)
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
    })
    expect(document.activeElement,
      'R1-P1-2B: disable-blur prevented 409 refusal from returning focus to #answer-*')
      .toBe(answerBtn())
  }, 30000)
})

describe('PR 2499 Round 2 — ATTACK_1A..1E and ATTACK_2 witnesses', () => {
  it('ATTACK_1A: cross-mount stale seq=1 recheck failing after Mount 2 confirmed refreshSeq=2 '
     + 'never kicks live Mount 2 to SignIn', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0501',
        state: 'waiting',
        age_minutes: 4,
        final_class: null,
        passed_by: null,
        words: 'attack 1a witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    // Fire BOTH Holds attempt POST (#0) and RecordRequests answer POST (#1).
    fireEvent.change(attemptBox(c), { target: { value: 'attack 1a draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    // Act #0 settles 401 on Mount 1 -> starts /whoami #1 (seq=1, HELD).
    let resolveWhoami1!: (r: Response) => void
    let whoamiCalls = 0
    w.onWhoami = () => {
      whoamiCalls += 1
      if (whoamiCalls === 1) {
        return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      }
      return Promise.resolve(json(DEAN))
    }
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiCalls).toBe(1))

    // Unmount Mount 1 while seq=1 recheck is still in flight.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // While unmounted, Act #1 settles 401 -> latches pendingSessionCheck at seq=2.
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Return to /console (Mount 2): refresh() captures refreshSeq=2 and confirms 200 OK DEAN.
    await act(async () => { router.history.back() })
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c)).toBeTruthy()
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })

    // NOW stale Mount 1 /whoami #1 (seq=1) finally settles 401!
    await act(async () => { resolveWhoami1(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Live Mount 2 confirmed at refreshSeq=2 MUST stay signed in as DEAN!
    expect(masthead(c),
      'ATTACK_1A: stale seq=1 recheck failure kicked live Mount 2 confirmed at refreshSeq=2')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()
  }, 30000)

  it('ATTACK_1B: same-mount stale seq=1 recheck failing after newer seq=2 confirmed 200 OK '
     + 'never kicks live Mount 1 to SignIn', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0502',
        state: 'waiting',
        age_minutes: 5,
        final_class: null,
        passed_by: null,
        words: 'attack 1b witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'attack 1b draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      return new Promise<Response>((yes) => { resolveWhoami2 = yes })
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Newer /whoami #2 (seq=2) confirms 200 OK DEAN first!
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
    })

    // Stale /whoami #1 (seq=1) now fails 401 -> MUST be ignored!
    await act(async () => { resolveWhoami1(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    expect(masthead(c),
      'ATTACK_1B: stale seq=1 failure kicked live Mount 1 after seq=2 already confirmed 200 OK')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()
  }, 30000)

  it('ATTACK_1C: stale seq=1 recheck returning ops-lead after newer seq=2 confirmed dean-rivera '
     + 'never overwrites live seat or wipes Dean drafts', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0503',
        state: 'waiting',
        age_minutes: 6,
        final_class: null,
        passed_by: null,
        words: 'attack 1c witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'dean unsent draft in 1c' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      return new Promise<Response>((yes) => { resolveWhoami2 = yes })
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Newer seq=2 confirms DEAN first.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
    })

    // Stale seq=1 resolves 200 OK LEAD -> MUST be ignored; seat stays DEAN & draft intact!
    await act(async () => { resolveWhoami1(json(LEAD)) })
    await act(async () => { await Promise.resolve() })

    expect(masthead(c),
      'ATTACK_1C: stale seq=1 finishRecheckSwitched overwrote live DEAN seat with LEAD')
      .toBe(DEAN.seat)
    expect(attemptBox(c).value,
      'ATTACK_1C: stale seq=1 seat switch wiped Dean unsent draft')
      .toBe('dean unsent draft in 1c')
  }, 30000)

  it('ATTACK_1D: cross-mount stale seq=1 failing after seq=2 confirmed and Mount 1 unmounted '
     + 'does not re-latch pendingSessionCheck or poison Mount 2 /whoami 500 into SignIn', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0504',
        state: 'waiting',
        age_minutes: 6,
        final_class: null,
        passed_by: null,
        words: 'attack 1d witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'attack 1d draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      return new Promise<Response>((yes) => { resolveWhoami2 = yes })
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Newer seq=2 confirms 200 OK DEAN, then Mount 1 unmounts to /emergency-help.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
    })
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Stale seq=1 fails 500 while unmounted -> MUST NOT re-latch pendingSessionCheck!
    await act(async () => { resolveWhoami1(new Response('stale failure', { status: 500 })) })
    await act(async () => { await Promise.resolve() })

    // Return to /console (Mount 2) where /whoami returns 500 -> truthful seat error, NO SignIn alert!
    w.onWhoami = () => Promise.resolve(new Response('seam failed', { status: 500 }))
    await act(async () => { router.history.back() })

    await waitFor(() => {
      expect(masthead(c),
        'ATTACK_1D: stale unmounted seq=1 re-latched pendingSessionCheck and poisoned Mount 2 /whoami 500')
        .toBe('the seat could not be read')
    })
    expect(screen.queryByRole('alert')).toBeNull()
  }, 30000)

  it('ATTACK_1E: unmounted stale seq=1 failing while newer seq=2 recheck is still pending '
     + 'neither clobbers seq=2 recheckInFlight nor blocks seq=2 200 OK from clearing refusals', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0505',
        state: 'waiting',
        age_minutes: 6,
        final_class: null,
        passed_by: null,
        words: 'attack 1e witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'attack 1e draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      if (whoamiSeq === 2) return new Promise<Response>((yes) => { resolveWhoami2 = yes })
      return Promise.resolve(json(DEAN))
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Unmount Mount 1 while BOTH seq=1 and seq=2 rechecks are in flight.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Stale seq=1 settles 401 while newer seq=2 is STILL in flight -> must NOT
    // clobber seq=2's recheckInFlight or bump pending.seq past 2!
    await act(async () => { resolveWhoami1(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Mount 2 mounts (whoami #3 = 200 OK DEAN) while seq=2 is still in flight -> awaits seq=2.
    await act(async () => { router.history.back() })
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c)).toBeTruthy()
    })

    // Newer seq=2 settles 200 OK DEAN -> clears active 401 refusals cleanly.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('ATTACK_1E_SUPERSEDED: seq=1 from before seq=2 confirmation failing while seq=3 is pending '
     + 'never kicks live seat or clobbers seq=3 recheckInFlight', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0507',
        state: 'waiting',
        age_minutes: 7,
        final_class: null,
        passed_by: null,
        words: 'attack 1e superseded witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    let resolveWhoami3!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      if (whoamiSeq === 2) return new Promise<Response>((yes) => { resolveWhoami2 = yes })
      return new Promise<Response>((yes) => { resolveWhoami3 = yes })
    }

    // Act #1 -> 401 (seq=1 HELD), Act #2 -> 401 (seq=2 confirms 200 OK DEAN).
    fireEvent.change(attemptBox(c), { target: { value: 'attack 1e superseded draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))
    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => expect(rrSection().querySelector('[role="status"]')!.textContent).toBe(''))

    // Act #3 -> 401 (seq=3 HELD).
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toHaveLength(3))
    await act(async () => { w.held[2].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(3))

    // Superseded seq=1 settles 401 while seq=3 is pending -> MUST NOT kick DEAN!
    await act(async () => { resolveWhoami1(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })
    expect(masthead(c),
      'ATTACK_1E_SUPERSEDED: superseded seq=1 kicked DEAN while newer seq=3 was pending')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // Newer seq=3 confirms 200 OK DEAN -> clears Act #3 refusal cleanly.
    await act(async () => { resolveWhoami3(json(DEAN)) })
    await waitFor(() => {
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('ATTACK_2: blurring enabled Cancel button to non-focusable background while RecordRequests '
     + 'POST is in flight closes confirm step and does not steal focus back on 409', async () => {
    const reqListing = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0506',
        state: 'waiting',
        age_minutes: 9,
        final_class: null,
        passed_by: null,
        words: 'attack 2 enabled cancel blur witness',
      }],
    }
    let resolvePost!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((yes) => { resolvePost = yes })
      }
      if (String(input).endsWith('/record-requests')) return Promise.resolve(json(reqListing))
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })
    const { container: c } = render(<RecordRequests seat={DEAN} />)
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.click(answerBtn())
    const confirmBtn = c.querySelector(`#answer-${REQ}-confirm`) as HTMLButtonElement
    fireEvent.click(confirmBtn)
    await waitFor(() => {
      expect(resolvePost).toBeTypeOf('function')
      expect(answerBtn().disabled).toBe(true)
      expect(confirmBtn.disabled).toBe(true)
    })

    // Focus enabled Cancel button, then blur to non-focusable background (relatedTarget: null).
    const cancelBtn = Array.from(rrSection().querySelectorAll('button'))
      .find((b) => b.textContent === 'Cancel') as HTMLButtonElement
    expect(cancelBtn).toBeTruthy()
    expect(cancelBtn.disabled).toBe(false)
    act(() => { cancelBtn.focus() })
    fireEvent.blur(cancelBtn, { relatedTarget: null })

    // Confirm step MUST close immediately (only disabled submit button blur is ignored).
    expect(c.querySelector(`#answer-${REQ}-confirm`),
      'ATTACK_2: blurring enabled Cancel to background kept confirm step open')
      .toBeNull()

    // POST settles 409 -> focus MUST NOT be pulled back onto #answer-*!
    await act(async () => { resolvePost(json({ detail: 'conflict' }, 409)) })
    await waitFor(() => {
      expect(answerBtn().disabled).toBe(false)
      expect(rrSection().querySelector('[role="status"]')!.textContent)
        .toContain('Refused: it already has that answer')
    })
    expect(document.activeElement,
      'ATTACK_2: 409 refusal stole focus back to #answer-* after blurring enabled Cancel to background')
      .not.toBe(answerBtn())
  }, 30000)

  it('CROSS-MOUNT-1E-500: Mount 2 mounting 200 OK at refreshSeq=2 while seq=1 and seq=2 are in flight '
     + 'ignores stale seq=1 500 and awaits seq=2', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0508',
        state: 'waiting',
        age_minutes: 4,
        final_class: null,
        passed_by: null,
        words: 'cross-mount 1e 500 witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'cross-mount 1e 500 draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      if (whoamiSeq === 2) return new Promise<Response>((yes) => { resolveWhoami2 = yes })
      return Promise.resolve(json(DEAN))
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Unmount Mount 1 and mount Mount 2 (refreshSeq=2, 200 OK DEAN) BEFORE either recheck settles.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c)).toBeTruthy()
    })

    // Stale seq=1 settles 500 while Mount 2 is live and awaiting seq=2 -> MUST be ignored!
    await act(async () => { resolveWhoami1(new Response('transient seam 500', { status: 500 })) })
    await act(async () => { await Promise.resolve() })
    expect(masthead(c),
      'CROSS-MOUNT-1E-500: stale seq=1 500 kicked Mount 2 mounted at refreshSeq=2')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // Newer seq=2 settles 200 OK DEAN -> clears active 401 refusals cleanly.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('CROSS-MOUNT-1E-401: Mount 2 mounting 200 OK at refreshSeq=2 while seq=1 and seq=2 are in flight '
     + 'ignores stale seq=1 401 and awaits seq=2', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0509',
        state: 'waiting',
        age_minutes: 4,
        final_class: null,
        passed_by: null,
        words: 'cross-mount 1e 401 witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'cross-mount 1e 401 draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      if (whoamiSeq === 2) return new Promise<Response>((yes) => { resolveWhoami2 = yes })
      return Promise.resolve(json(DEAN))
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Unmount Mount 1 and mount Mount 2 (refreshSeq=2, 200 OK DEAN) BEFORE either recheck settles.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(c.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => {
      expect(masthead(c)).toBe(DEAN.seat)
      expect(attemptBox(c)).toBeTruthy()
    })

    // Stale seq=1 settles 401 while Mount 2 is live at refreshSeq=2 and awaiting seq=2 -> MUST be ignored!
    await act(async () => { resolveWhoami1(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })
    expect(masthead(c),
      'CROSS-MOUNT-1E-401: stale seq=1 401 kicked Mount 2 mounted at refreshSeq=2')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // Newer seq=2 settles 200 OK DEAN -> clears active 401 refusals cleanly.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('LIVE-1E-500: transient 500 on older seq=1 while newer seq=2 is still in flight on live Mount 1 '
     + 'defers to seq=2 instead of kicking DEAN', async () => {
    const w = world(texted('engaged', 0))
    w.recordRequests = {
      reference_is: 'a reference for finding the request',
      second_seat: true,
      floods: [],
      requests: [{
        request_id: REQ,
        reference: 'RR-0510',
        state: 'waiting',
        age_minutes: 4,
        final_class: null,
        passed_by: null,
        words: 'live 1e 500 witness',
      }],
    }
    const c = await openConsole()
    const rrSection = () => c.querySelector('section[aria-label="Record requests"]') as HTMLElement
    const answerSelect = () => rrSection().querySelector('select') as HTMLSelectElement
    const answerBtn = () => c.querySelector(`#answer-${REQ}`) as HTMLButtonElement
    await waitFor(() => expect(answerBtn()).toBeTruthy())

    fireEvent.change(attemptBox(c), { target: { value: 'live 1e 500 draft' } })
    fireEvent.pointerDown(attemptHold(c))
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]))

    fireEvent.change(answerSelect(), { target: { value: 'not_proved' } })
    fireEvent.pointerDown(answerBtn())
    await fullHold(HOLD_MS)
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, REQ_ANSWER_URL]))

    let whoamiSeq = 0
    let resolveWhoami1!: (r: Response) => void
    let resolveWhoami2!: (r: Response) => void
    w.onWhoami = () => {
      whoamiSeq += 1
      if (whoamiSeq === 1) return new Promise<Response>((yes) => { resolveWhoami1 = yes })
      return new Promise<Response>((yes) => { resolveWhoami2 = yes })
    }

    await act(async () => { w.held[0].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(1))
    await act(async () => { w.held[1].resolve(json({ detail: SEAM }, 401)) })
    await waitFor(() => expect(whoamiSeq).toBe(2))

    // Older seq=1 settles 500 while newer seq=2 is still pending -> MUST NOT kick DEAN!
    await act(async () => { resolveWhoami1(new Response('transient 500', { status: 500 })) })
    await act(async () => { await Promise.resolve() })
    expect(masthead(c),
      'LIVE-1E-500: transient 500 on seq=1 kicked DEAN while newer seq=2 was still in flight')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // Newer seq=2 confirms 200 OK DEAN -> clears active 401 refusals cleanly.
    await act(async () => { resolveWhoami2(json(DEAN)) })
    await waitFor(() => {
      expect(rrSection().querySelector('[role="status"]')!.textContent).toBe('')
      expect(attemptBox(c).closest('.escact')!.querySelector('p.refused[role="status"]')).toBeNull()
    })
  }, 30000)

  it('DIRECT-1E-3ARG: direct 3-arg finishRecheckEnded(seat, gen, seq1) while seq2 is in flight '
     + 'defers cleanly without calling onForceEnd or clobbering seq2', async () => {
    const onForceEnd = vi.fn()
    const onPendingError = vi.fn()
    const onSeatSwitch = vi.fn()
    const onSessionEnd = vi.fn()
    const seatKey = JSON.stringify([DEAN.tenant_id, DEAN.operator_id, DEAN.handle])
    let api!: ReturnType<typeof useSeatSession<typeof DEAN>>

    function Probe() {
      api = useSeatSession<typeof DEAN>(
        seatKey, 'in', onSessionEnd, onPendingError, onForceEnd, onSeatSwitch, 0,
      )
      return null
    }

    render(<SeatMemoryScope><Probe /></SeatMemoryScope>)
    const seq1 = api.beginRecheck(seatKey, api.sessionGen)
    const seq2 = api.beginRecheck(seatKey, api.sessionGen)
    expect(seq1).toBe(1)
    expect(seq2).toBe(2)

    // Direct 3-arg call for older seq=1 while seq=2 is in flight must defer.
    api.finishRecheckEnded(seatKey, api.sessionGen, seq1!)
    expect(onForceEnd,
      'DIRECT-1E-3ARG: 3-arg finishRecheckEnded(seq1) fired onForceEnd while seq2 was in flight')
      .not.toHaveBeenCalled()

    // Newer seq=2 confirms cleanly.
    api.finishRecheckConfirmed(seatKey, api.sessionGen, seq2!)
    expect(onForceEnd).not.toHaveBeenCalled()
  })
})
