// THE SESSION SEAM, IN EVERY ORDER (issue 534, round two).
//
// Ruling 213: every console read and act needs a witnessed seat. These cases
// hold what the console does when the seam's answers arrive late, out of
// order, for a seat that is no longer the one on screen, or not at all; when
// an act is refused for want of a session; and when another tab signs in as
// another seat. Each drives the PRODUCTION router and shell with `fetch`
// answered by hand. Nothing waits on the machine's speed: every late answer
// is a promise this file holds and releases itself.
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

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
/** `session.py::_UNWITNESSED`, as the wire carries it. */
const SEAM = 'this seat has no witnessed session — an operator must sign in. '
  + 'This refusal does not say whether a session was absent, expired, or '
  + 'forged, deliberately.'
/** A member's own words, as the queue serves them to a seat (fictional). */
const WORDS = 'The north stair in Cadwell Commons has no light at all tonight.'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

/** What each read the shell makes (no `?card=`) answers a seat. */
function seated(url: string): Response {
  if (url.endsWith('/escalations')) return json({ escalations: [] })
  if (url.endsWith('/quarantine')) return json({ quarantined: [] })
  if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [] })
  if (url.endsWith('/queue')) {
    return json({
      rows: [{ card_id: '11111111-2222-4333-8444-555555555555', content_text: WORDS,
               enqueued_at: '2026-08-01T00:00:00Z' }],
      total: 1, assist_banner: null,
      backlog: { waiting: 1, waiting_tripwire: 0, oldest_enqueued_at: null,
                 waiting_deferred: 0 },
    })
  }
  return json({ sends_open: true, frozen_for_campus: false, thrown_by: null,
                reason: null, at: null })
}

async function at(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent

function held() {
  let resolve!: (r: Response) => void
  let reject!: (e: Error) => void
  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}

function signIn(handle: string) {
  fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: handle } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('the session seam answers late, out of order, or not at all', () => {
  it('re-checks asked for the first seat change nothing once a DIFFERENT seat '
     + 'has signed in', async () => {
    // The session ends while Dean works. Every refused read asks the seam;
    // the first answer ends the session, the rest are held. Ops Lead signs
    // in at this seat. The held answers then land: some say "no session",
    // one still names Dean (asked before the end reached that request).
    // None of them is about Ops Lead's session.
    let phase: 'open' | 'ended' | 'lead' = 'open'
    let rechecks = 0
    const late: Array<ReturnType<typeof held>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/login')) {
        phase = 'lead'
        return Promise.resolve(json(LEAD))
      }
      if (url.endsWith('/session/whoami')) {
        if (phase === 'open') { phase = 'ended'; return Promise.resolve(json(DEAN)) }
        if (phase === 'ended') {
          rechecks += 1
          if (rechecks === 1) return Promise.resolve(json({ detail: SEAM }, 401))
          const answer = held()
          late.push(answer)
          return answer.promise
        }
        return Promise.resolve(json(LEAD))
      }
      if (phase === 'ended') return Promise.resolve(json({ detail: SEAM }, 401))
      return Promise.resolve(seated(url))
    })
    const view = await at('/console')
    await screen.findByRole('alert')
    expect(late.length).toBeGreaterThan(1)

    signIn(LEAD.handle)
    await waitFor(() => expect(masthead(view.container)).toBe(LEAD.seat))
    await waitFor(() => expect(view.container.textContent).toContain(WORDS))

    await act(async () => {
      late.forEach((answer, i) => answer.resolve(
        i === 0 ? json(DEAN) : json({ detail: SEAM }, 401)))
    })
    await act(async () => {})
    expect(masthead(view.container),
      'an answer asked for Dean changed the seat Ops Lead holds').toBe(LEAD.seat)
    expect(screen.queryByRole('alert')).toBeNull()
    expect(view.container.textContent).toContain(WORDS)
  })

  it('a refused read whose re-check cannot reach the seam does not go on '
     + 'naming the seat: she is taken to the sign-in', async () => {
    // The server refused a read for want of a session, and the seam cannot
    // be asked (a network failure). The panel's own refusal says an operator
    // must sign in; the masthead must not go on saying she is signed in.
    let whoami = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoami += 1
        return whoami === 1 ? Promise.resolve(json(DEAN))
          : Promise.reject(new TypeError('network unreachable'))
      }
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ detail: SEAM }, 401))
      return Promise.resolve(seated(url))
    })
    const view = await at('/console')
    const alert = await screen.findByRole('alert')
    await waitFor(() => expect(document.activeElement).toBe(alert))
    expect(masthead(view.container)).toBe('no operator signed in')
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
    expect(view.container.textContent).not.toContain(WORDS)
  })

  it('a re-check that answers 500 after a refused read takes her to the '
     + 'sign-in too, and a 500 with no refused read changes nothing', async () => {
    let whoami = 0
    let refuse = true
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoami += 1
        return Promise.resolve(whoami === 1 ? json(DEAN) : new Response('nope', { status: 500 }))
      }
      if (url.endsWith('/dispatch') && refuse) return Promise.resolve(json({ detail: SEAM }, 401))
      return Promise.resolve(seated(url))
    })
    const view = await at('/console')
    await screen.findByRole('alert')
    expect(masthead(view.container)).toBe('no operator signed in')
    // the control: a read refused for another reason (403) asks nothing
    cleanup()
    vi.restoreAllMocks()
    whoami = 0
    refuse = false
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoami += 1
        return Promise.resolve(whoami === 1 ? json(DEAN) : new Response('nope', { status: 500 }))
      }
      if (url.endsWith('/dispatch')) return Promise.resolve(json({ detail: 'not for this seat' }, 403))
      return Promise.resolve(seated(url))
    })
    const again = await at('/console')
    await waitFor(() => expect(again.container.textContent).toContain(WORDS))
    await act(async () => {})
    expect(whoami).toBe(1)
    expect(masthead(again.container)).toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()
  })
})
