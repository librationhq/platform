// THE ATTACKER'S CASE AGAINST issue 534, ROUND THREE — the one rule for her
// words ("a draft survives any refusal of its act and never the act itself")
// meets an act whose answer never arrives.
//
// It drives the PRODUCTION router and shell, the way `ConsoleDrafts.test.tsx`
// does, with `fetch` answered by hand. The server's write and the lost answer
// are made by construction: the POST changes what the next read serves, then
// rejects as a transport failure does.
//
// Cured under issue 941: `Holds.tsx::OverlayRow` keys the attempt draft by the
// card's `overlay`, so a read showing `contact_attempted` after a lost answer
// opens a fresh key and never offers already-recorded words armed beneath it.
//
// The third case is a passing guard, the only test that holds the assignment
// acknowledgment's 401 (without it, that act could stop asking the session
// seam and every other test would still pass).
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS } from './Dispatch'
import type { OpenDispatch } from './Dispatch'
import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import { SessionEnds } from './session'
import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand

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
function texted(overlay: string): CardHolds {
  return {
    card_id: CARD, overlay, live_overlays: [overlay], unserved: [], in_flight: [],
    open_tasks: [], correction_holds: [], rest_holds: [], sms_only: true,
    attempt_open: true,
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
  // Cured under issue 941: `Holds.tsx::OverlayRow` keys its attempt draft by
  // `overlay` (`release:attempt-${cardId}:${overlay}`), so once the next read
  // shows `contact_attempted` ("A named human recorded an attempt to reach
  // this person.") the words typed at `engaged` are never offered armed
  // beneath it.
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

  // Probe E (issue 941): the same lost-answer path reached via the standing
  // safety line (`/console -> /emergency-help -> Back`) without a session end.
  it('an attempt recorded on the server whose answer was lost is not offered '
     + 'again, armed, after leaving for emergency guidance and coming back', async () => {
    let holds = texted('engaged')
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(DEAN))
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
    await waitFor(() => expect(view.container.textContent).toContain('Failed to fetch'))

    // She leaves via the standing safety line to /emergency-help and returns Back.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    expect(view.container.querySelector('.console'), 'the console is still mounted').toBeNull()
    await act(async () => { router.history.back() })
    await waitFor(() => expect(masthead(view.container)).toBe(DEAN.seat))
    await waitFor(() => expect(view.container.textContent)
      .toContain('A named human recorded an attempt to reach this person.'))
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())
    expect(posts).toHaveLength(1)

    expect(attemptBox(view.container)!.value,
      'the words of an attempt the server recorded survived into the new overlay').toBe('')
    expect(attemptButton(view.container)!.disabled,
      'the attempt hold is armed beneath the read that says it was recorded').toBe(true)
    const offeredAgain = attemptBox(view.container)!.value === ATTEMPT
      && !attemptButton(view.container)!.disabled
    expect(offeredAgain).toBe(false)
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
