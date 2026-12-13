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

import { FREEZE_HOLD_MS } from './ConsoleShell'
import type { DispatchPage, OpenDispatch } from './Dispatch'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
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
  + 'This refusal does not say whether a session was absent, expired, or '
  + 'forged, deliberately.'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const PAGE = 'cccccccc-0000-4000-8000-000000000011'
const ATTEMPT_URL = `/api/console/cards/${CARD}/contact-attempted`
const FREEZE_URL = '/api/console/send-posture/freeze'
const ACK_URL = `/api/console/pages/${PAGE}/acknowledge`

const EPISODE = {
  open: '77777777-0000-4000-8000-0000000000a0',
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

function world(initialHolds: CardHolds) {
  const w = {
    posts: [] as string[],
    gets: [] as string[],
    held: [] as Array<{ resolve: (r: Response) => void; reject: (e: unknown) => void }>,
    holds: initialHolds,
    posture: OPEN,
    dispatch: { pages: [openPage()], assignments: [], follow_ups: [] } as OpenDispatch,
    ended: false,
    seat: DEAN,
    onPost: null as null | ((url: string) => Promise<Response> | null),
  }
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    if (url.endsWith('/session/login')) {
      w.ended = false
      return Promise.resolve(json(w.seat))
    }
    if (url.endsWith('/session/whoami')) {
      w.gets.push(url)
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
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
    if (url.endsWith('/dispatch')) return Promise.resolve(json(w.dispatch))
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    if (url.endsWith('/notices')) return Promise.resolve(json({ card_id: CARD, notices: [] }))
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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]), { timeout: HOLD_MS * 3 })
    await waitFor(() => expect(c.textContent).toContain('Failed to fetch'))

    await toEmergencyHelpAndBack(c)
    expect(attemptBox(c).value,
      'attempt #2 words already sealed on the server resurfaced at attempt_count 2').toBe('')
    expect(attemptHold(c).disabled,
      'attempt #2 hold re-armed with already-sealed words').toBe(true)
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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]), { timeout: HOLD_MS * 3 })
    await waitFor(() => expect(c.textContent).toContain('Failed to fetch'))

    // Later, handoff confirmed and a new emergency re-engages the card (overlay_reengage -> engaged),
    // with monotonic attempt_count still 1.
    w.holds = texted('engaged', 1)
    await toEmergencyHelpAndBack(c)
    expect(attemptBox(c).value,
      'stale attempt #1 words from prior engaged episode resurfaced on overlay_reengage').toBe('')
    expect(attemptHold(c).disabled,
      'attempt hold armed with stale words from a prior emergency episode').toBe(true)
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
    await waitFor(() => expect(w.posts).toEqual([FREEZE_URL]), { timeout: FREEZE_HOLD_MS * 3 })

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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]), { timeout: HOLD_MS * 3 })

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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]), { timeout: HOLD_MS * 3 })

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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL]), { timeout: HOLD_MS * 3 })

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
    await waitFor(() => expect(w.posts).toEqual([ATTEMPT_URL, FREEZE_URL]),
      { timeout: FREEZE_HOLD_MS * 3 })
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
    await waitFor(() => expect(w.posts).toEqual([ACK_URL]), { timeout: HOLD_MS * 3 })

    await toEmergencyHelpAndBack(c)
    await waitFor(() => expect(ackHold(c)?.disabled).toBe(true))

    w.dispatch = { pages: [], assignments: [], follow_ups: [] }
    await act(async () => { w.held[0].resolve(json({ ok: true })) })
    await waitFor(() => expect(ackHold(c),
      'Mount #2 dispatch panel stayed stale after page ack settled 200').toBeUndefined())
  }, 30000)
})
