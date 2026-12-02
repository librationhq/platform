// THE ATTACKER'S CASES AGAINST issue 534 (round 1) — "every console read needs a
// witnessed seat", the console's half: a session that ends while she works.
//
// Each case drives the PRODUCTION router and shell, the way
// `ConsoleShell.test.tsx` does, with `fetch` answered by hand. Nothing waits
// on the machine's speed: every late answer is a promise this file holds and
// releases itself.
//
// A BLOCKING defect fails plainly. An OPEN one is `it.fails` (vitest's own
// expected-failure form: the case passes only while its assertion fails, and
// itself fails the day the defect is cured, so the mark cannot outlive its
// reason), with the tree's two mark lines in the comment above it.
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { FREEZE_HOLD_MS } from './ConsoleShell'
import { router } from '../router'

const OPERATOR = {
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
/** A member's own words, as the queue serves them to a seat (fictional). */
const WORDS = 'The north stair in Cadwell Commons has no light at all tonight.'
const OPEN_POSTURE = {
  sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null,
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

/** What each read the shell makes (no `?card=`) answers a seat. */
function seated(url: string): Response {
  if (url.endsWith('/escalations')) return json({ escalations: [] })
  if (url.endsWith('/quarantine')) return json({ quarantined: [] })
  if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [], follow_ups: [], retired: [] })
  if (url.endsWith('/queue')) {
    return json({
      rows: [{ card_id: '11111111-2222-4333-8444-555555555555', content_text: WORDS,
               enqueued_at: '2026-08-01T00:00:00Z' }],
      total: 1, assist_banner: null,
      backlog: { waiting: 1, waiting_tripwire: 0, oldest_enqueued_at: null,
                 waiting_deferred: 0 },
    })
  }
  return json(OPEN_POSTURE)
}

async function at(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

/** The masthead's seat label: who the console says is at this seat. */
const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent

function held() {
  let resolve!: (r: Response) => void
  const promise = new Promise<Response>((yes) => { resolve = yes })
  return { promise, resolve }
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 534 attack r1 — a session that ends while the console is open', () => {
  // FINDING BLOCKING (web/src/console/ConsoleShell.tsx, `useSeat`'s `recheck`):
  // a re-check of the session is answered with no memory of WHEN it was
  // asked. Every read the shell mounts that answers 401 sends its own
  // whoami; the first 401 ends the session, and a later one (asked in the
  // same moment, with no session, but answered after she has signed in
  // again) ends the NEW session too: `setSeat(now => now.at === 'in' ? …)`
  // cannot tell her new seat from the one that ended. The change claims the
  // opposite for a stale read ("a stale read from an earlier session leaves
  // her signed in"); a stale RE-CHECK is the same staleness.
  it('a re-check asked while the session was gone does not throw her out of '
     + 'the session she signed in to again', async () => {
    let phase: 'open' | 'ended' | 'again' = 'open'
    const late: Array<ReturnType<typeof held>> = []
    let rechecks = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/login')) {
        phase = 'again'
        return Promise.resolve(json(OPERATOR))
      }
      if (url.endsWith('/session/whoami')) {
        // the first load: a seat stands; then the session ends on the server
        if (phase === 'open') { phase = 'ended'; return Promise.resolve(json(OPERATOR)) }
        if (phase === 'ended') {
          rechecks += 1
          // the first re-check is answered at once (no session) ...
          if (rechecks === 1) return Promise.resolve(json({ detail: SEAM }, 401))
          // ... the others, asked in the same moment, are answered late
          const answer = held()
          late.push(answer)
          return answer.promise
        }
        return Promise.resolve(json(OPERATOR))
      }
      // every read made while the session is gone is refused by the seam
      if (phase === 'ended') return Promise.resolve(json({ detail: SEAM }, 401))
      return Promise.resolve(seated(url))
    })
    const view = await at('/console')

    // The control: the session ended and she was told, and more than one
    // re-check was asked (one per refused read), so a late one exists.
    await screen.findByRole('alert')
    expect(masthead(view.container)).toBe('no operator signed in')
    expect(late.length).toBeGreaterThan(0)

    // She signs in again, and the console reads for her new seat.
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: OPERATOR.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(masthead(view.container)).toBe(OPERATOR.seat))
    await waitFor(() => expect(view.container.textContent).toContain(WORDS))

    // The late re-checks now land, with the answer the seam gave them when
    // they were asked: no session. They say nothing about the session she
    // holds now.
    await act(async () => { for (const answer of late) answer.resolve(json({ detail: SEAM }, 401)) })
    await act(async () => {})

    expect(masthead(view.container),
      'a re-check asked during the ENDED session signed her out of the NEW one')
      .toBe(OPERATOR.seat)
    expect(screen.queryByRole('alert')).toBeNull()
    expect(view.container.textContent).toContain(WORDS)
  })

  // FINDING OPEN (web/src/console/ConsoleShell.tsx: the shell's acts —
  // `FreezeSwitch.commit`, and alike `CaseRoom.tsx`, `Dispatch.tsx`,
  // `Holds.tsx`, `Escalations.tsx`, `Quarantine.tsx` — POST with a plain
  // `fetch`, so an act answered 401 never asks the session seam).
  // Pre-existing: before issue 534 an act's 401 did the same, and the change
  // declares it as a limit. It matters because the console reads only on
  // mount and after an act, so the way a person meets a session that ended
  // while the console was open is almost always an ACT, not a read.
  // (round two: the expected-failure mark came off here; the cure follows,
  // by the coordinator's decision that this finding is cured in issue 534.)
  it('an act answered 401 when her session has ended takes her to the '
           + 'sign-in, and the masthead stops naming her', async () => {
    let ended = false
    const calls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      calls.push(url)
      if (url.endsWith('/session/whoami')) {
        return Promise.resolve(ended ? json({ detail: SEAM }, 401) : json(OPERATOR))
      }
      if (url.includes('/send-posture/freeze')) return Promise.resolve(json({ detail: SEAM }, 401))
      return Promise.resolve(ended ? json({ detail: SEAM }, 401) : seated(url))
    })
    const view = await at('/console')
    await waitFor(() => expect(view.container.querySelector('.freezebox .freezecover')).toBeTruthy())

    // Her session ends while the console stands open; she then acts.
    ended = true
    fireEvent.click(view.container.querySelector('.freezebox .freezecover')!)
    fireEvent.change(view.container.querySelector('.freezebox .reasonin')!,
      { target: { value: 'a burst main in Cadwell Commons' } })
    fireEvent.pointerDown(view.container.querySelector('.freezebox .signhold')!)
    await waitFor(() => expect(calls.some((u) => u.endsWith('/send-posture/freeze'))).toBe(true),
      { timeout: FREEZE_HOLD_MS * 3 })
    // ~~await waitFor(() => expect(view.container.querySelector('.freezebox
    // .refused')?.textContent).toContain(SEAM)); expect(view.container
    // .querySelector('.freezebox .signhold')).toBeTruthy()~~ — round two (the
    // maker, issue 534): with the cure the seam confirms the end at once and
    // the rail, the switch and its refusal line are replaced by the sign-in,
    // as every read's panel is, so a check of the switch's own refusal line
    // can only race the seam. What it held, that the act is NOT shown as
    // done, is held here by the absence of any thrown state and one send
    // only, and after she signs in again by `ConsoleSession.test.tsx`'s
    // freeze journey (the rail's own read says the campus was not stopped,
    // nothing was re-sent, her reason is back in the box).

    // The defect: the console still names her as the seat, offers no way to
    // sign in, and never asked the seam whether the session ended.
    await waitFor(() => expect(screen.getByRole('alert')).toBeTruthy(), { timeout: 500 })
    expect(calls.filter((u) => u.endsWith('/send-posture/freeze'))).toHaveLength(1)
    expect(view.container.textContent).not.toContain('Thrown by')
    expect(view.container.textContent).not.toContain('frozen')
    expect(masthead(view.container)).toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
  }, 20000)
})
