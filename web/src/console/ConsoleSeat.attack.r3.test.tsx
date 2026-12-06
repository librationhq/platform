// THE ATTACKER'S CASE AGAINST issue 534, ROUND THREE — the one rule for her
// words ("a draft survives any refusal of its act and never the act itself")
// meets an act whose answer never arrives.
//
// It drives the PRODUCTION router and shell, the way `ConsoleDrafts.test.tsx`
// does, with `fetch` answered by hand. The server's write and the lost answer
// are made by construction: the POST changes what the next read serves, then
// rejects as a transport failure does.
//
// An OPEN defect is `it.fails` (vitest's own expected-failure form: the case
// passes only while its assertion fails, and itself fails the day the defect
// is cured), with the tree's two mark lines in the comment above it.
//
// The second case is not a defect: it is a passing guard, the only test that
// holds the assignment acknowledgment's 401 (without it, that act could stop
// asking the session seam and every other test would still pass).
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS } from './Dispatch'
import type { OpenDispatch } from './Dispatch'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import { SessionEnds } from './session'
import { router } from '../router'

const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
/** `session.py::_UNWITNESSED`, as the wire carries it. */
const SEAM = 'this seat has no witnessed session — an operator must sign in. '
  + 'This refusal does not say whether a session was absent, expired, or '
  + 'forged, deliberately.'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
/** What a named human tried, in her words (fictional). */
const ATTEMPT = 'rang back from the campus desk; no answer'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

/** A texted emergency card: the attempt is offered at `engaged` and again at
 *  `contact_attempted` (`Holds.test.tsx`'s H-1 and H-2). */
function texted(overlay: string, attempt_count = 0): CardHolds {
  return {
    card_id: CARD, overlay, live_overlays: [overlay], unserved: [], in_flight: [],
    open_tasks: [], correction_holds: [], rest_holds: [], sms_only: true,
    attempt_open: true, attempt_count,
  } as CardHolds
}

function seated(url: string): Response {
  if (url.endsWith('/escalations')) return json({ escalations: [] })
  if (url.endsWith('/quarantine')) return json({ quarantined: [] })
  if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [], follow_ups: [] })
  if (url.endsWith('/queue')) {
    return json({ rows: [], total: 0, assist_banner: null,
                  backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                             waiting_deferred: 0 } })
  }
  if (url.endsWith('/notices')) return json({ card_id: CARD, notices: [] })
  if (url.endsWith('/late-disposition')) return json({ detail: 'no such card' }, 404)
  if (url.includes('/ledger')) {
    return json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0, first_break: null,
      at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'] } })
  }
  return json({ sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null })
}

async function at(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent
const attemptBox = (c: HTMLElement) =>
  c.querySelector(`#hold-attempt-${CARD}`) as HTMLInputElement | null
const attemptButton = (c: HTMLElement) =>
  [...c.querySelectorAll('.signhold')]
    .find((el) => el.textContent!.includes('record your attempt')) as HTMLButtonElement | undefined

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 534 attack r3 — an act whose answer is lost after the server wrote it', () => {
  // Cured (issue 941): `Holds.tsx::OverlayRow` keys the attempt draft by
  // `(cardId, overlay, attemptCount)` (`release:attempt-${cardId}:${overlay}:${attemptCount}`),
  // so both a first attempt at `engaged` and a repeated attempt at
  // `contact_attempted` whose HTTP answer was lost after the server recorded
  // it are not offered again armed beneath a subsequent server read.
  it('an attempt recorded on the server whose answer was lost is not '
     + 'offered again, armed with the same words, once a read shows it recorded', async () => {
    let ended = false
    let holds = texted('engaged')
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/login')) { ended = false; return Promise.resolve(json(DEAN)) }
      if (url.endsWith('/session/whoami')) {
        return Promise.resolve(ended ? json({ detail: SEAM }, 401) : json(DEAN))
      }
      if (init?.method === 'POST') {
        posts.push(url)
        // the server writes the attempt; the answer is lost on the way back
        holds = texted('contact_attempted')
        return Promise.reject(new TypeError('Failed to fetch'))
      }
      if (url.endsWith('/holds')) return Promise.resolve(json(holds))
      return Promise.resolve(seated(url))
    })
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    fireEvent.change(attemptBox(view.container)!, { target: { value: ATTEMPT } })
    fireEvent.pointerDown(attemptButton(view.container)!)
    await waitFor(() => expect(posts).toHaveLength(1), { timeout: HOLD_MS * 3 })

    // Later, the room is read again (here: the session ends and the same seat
    // signs in, which remounts every panel from the server's read).
    ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(view.container)).toBe(DEAN.seat))
    await waitFor(() => expect(view.container.textContent)
      .toContain('A named human recorded an attempt to reach this person.'))
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    expect(posts).toHaveLength(1)

    const offeredAgain = attemptBox(view.container)!.value === ATTEMPT
      && !attemptButton(view.container)!.disabled
    expect(offeredAgain,
      'the words of an attempt the server recorded are offered again, armed, beneath the read that says it was recorded')
      .toBe(false)
  }, 30000)

  it('a repeated attempt at contact_attempted whose answer was lost after write '
     + 'is not offered again armed after 401 re-login, and a second hold sends nothing', async () => {
    let ended = false
    let holds = texted('contact_attempted', 1)
    const posts: string[] = []
    const SECOND_ATTEMPT = 'second call from the campus desk; spoke to hall staff'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/login')) { ended = false; return Promise.resolve(json(DEAN)) }
      if (url.endsWith('/session/whoami')) {
        return Promise.resolve(ended ? json({ detail: SEAM }, 401) : json(DEAN))
      }
      if (init?.method === 'POST') {
        posts.push(url)
        // Server seals attempt #2 while overlay stays contact_attempted; answer drops.
        holds = texted('contact_attempted', 2)
        return Promise.reject(new TypeError('Failed to fetch'))
      }
      if (url.endsWith('/holds')) return Promise.resolve(json(holds))
      return Promise.resolve(seated(url))
    })
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    fireEvent.change(attemptBox(view.container)!, { target: { value: SECOND_ATTEMPT } })
    fireEvent.pointerDown(attemptButton(view.container)!)
    await waitFor(() => expect(posts).toHaveLength(1), { timeout: HOLD_MS * 3 })

    // Session ends (401) and the same seat signs back in.
    ended = true
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await screen.findByRole('alert')
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: DEAN.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(view.container)).toBe(DEAN.seat))
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())

    expect(attemptBox(view.container)!.value,
      'repeated attempt words stood armed after server advanced attempt_count 1 -> 2').toBe('')
    expect(attemptButton(view.container)!.disabled).toBe(true)

    // Trying to hold again must send no duplicate POST.
    fireEvent.pointerDown(attemptButton(view.container)!)
    await act(async () => { await new Promise((r) => setTimeout(r, 2 * HOLD_MS)) })
    fireEvent.pointerUp(attemptButton(view.container)!)
    expect(posts).toHaveLength(1)
  }, 30000)

  it('at contact_attempted: a pre-write drop keeps words armed across emergency-guidance '
     + 'navigation, while a post-write drop (attempt_count 1 -> 2) disarms and blocks double-POST', async () => {
    let holds = texted('contact_attempted', 1)
    let writeOnPost = false
    const posts: string[] = []
    const SECOND_ATTEMPT = 'walked to the east desk; left a note for the resident'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(DEAN))
      if (init?.method === 'POST') {
        posts.push(url)
        if (writeOnPost) holds = texted('contact_attempted', 2)
        return Promise.reject(new TypeError('Failed to fetch'))
      }
      if (url.endsWith('/holds')) return Promise.resolve(json(holds))
      return Promise.resolve(seated(url))
    })
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())

    // 1. Pre-write transport failure (attempt_count stays 1).
    fireEvent.change(attemptBox(view.container)!, { target: { value: SECOND_ATTEMPT } })
    fireEvent.pointerDown(attemptButton(view.container)!)
    await waitFor(() => expect(posts).toHaveLength(1), { timeout: HOLD_MS * 3 })

    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    expect(attemptBox(view.container)!.value,
      'pre-write transport drop lost her words').toBe(SECOND_ATTEMPT)
    expect(attemptButton(view.container)!.disabled).toBe(false)

    // 2. Retry succeeds on server (attempt_count 1 -> 2) but HTTP answer drops.
    writeOnPost = true
    fireEvent.pointerDown(attemptButton(view.container)!)
    await waitFor(() => expect(posts).toHaveLength(2), { timeout: HOLD_MS * 3 })

    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    expect(attemptBox(view.container)!.value,
      'post-write lost answer stayed armed after navigation re-read').toBe('')
    expect(attemptButton(view.container)!.disabled).toBe(true)

    fireEvent.pointerDown(attemptButton(view.container)!)
    await act(async () => { await new Promise((r) => setTimeout(r, 2 * HOLD_MS)) })
    fireEvent.pointerUp(attemptButton(view.container)!)
    expect(posts).toHaveLength(2)
  }, 30000)
})

describe('issue 534 attack r3 — the assignment acknowledgment asks the seam', () => {
  // For the seat whose session ended while it acknowledged an assignment:
  // the act's 401 must ask the session seam (so she is taken to the sign-in),
  // exactly once, and the act is sent once. The act keeps no draft, so only
  // this case holds that its answer still passes through `useAct`.
  it('the assignment acknowledgment, refused for want of a session, asks the '
     + 'seam once and is sent once', async () => {
    const assignment = 'dddddddd-0000-4000-8000-000000000001'
    const seat = { handle: DEAN.handle, display_name: DEAN.display_name }
    const lane = {
      pages: [],
      assignments: [{
        assignment_id: assignment, card_id: CARD, assignee_ref: seat.handle,
        assigned_at: new Date(Date.now() - 3600000).toISOString(),
        ack_deadline: new Date(Date.now() + 1800000).toISOString(),
      }],
      follow_ups: [],
    } as OpenDispatch
    const asked = vi.fn()
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return Promise.resolve(json({ detail: SEAM }, 401))
      }
      return Promise.resolve(json(lane))
    })
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Dispatch seat={seat} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    const ack = [...container.querySelectorAll('.signhold')]
      .find((el) => el.textContent!.includes('acknowledge the assignment'))!
    fireEvent.pointerDown(ack)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: DISPATCH_HOLD_MS * 3 })
    expect(posts).toEqual([`/api/console/assignments/${assignment}/acknowledge`])
  })
})
