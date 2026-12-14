// Issue 2708: ConsoleShell focus/visibilitychange `look()` recheck MUST route
// through SeatMemoryBacking `RecheckHooks` (monotonic seq, confirmedCheckSeq
// staleness guard, cross-mount propagation) while preserving `refused = false`
// transport-error semantics.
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
const SEAM = 'this seat has no witnessed session — an operator must sign in.'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function seated(url: string): Response {
  if (url.endsWith('/escalations')) return json({ escalations: [] })
  if (url.endsWith('/quarantine')) return json({ quarantined: [] })
  if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [], follow_ups: [] })
  if (url.endsWith('/appeals')) return json({ appeals: [] })
  if (url.endsWith('/record-requests')) return json({ detail: 'not a shield seat' }, 403)
  if (url.endsWith('/queue')) {
    return json({
      rows: [],
      total: 0,
      assist_banner: null,
      backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
    })
  }
  if (url.endsWith('/send-posture/serious-event')) {
    return json({ active: false, campus_wide_active: false, automation_suspended: false, episodes: [] })
  }
  return json({
    sends_open: true,
    frozen_for_campus: false,
    thrown_by: null,
    reason: null,
    at: null,
    last_beat_at: null,
    campus_episode: 'ep-2708',
  })
}

function held() {
  let resolve!: (r: Response) => void
  let reject!: (e: Error) => void
  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}

const masthead = (c: HTMLElement) => c.querySelector('.console .mast .meta')!.textContent

async function openConsole() {
  window.history.replaceState({}, '', '/console')
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(view.container.querySelector('.console .mast .meta')?.textContent).toBe(DEAN.seat))
  return view
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 2708 — focus/visibilitychange look() routes through RecheckHooks', () => {
  it('stale focus look() returning 401 after a newer focus look() confirmed 200 OK never evicts the live seat', async () => {
    let whoamiCalls = 0
    const look1 = held()
    const look2 = held()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return look1.promise
        if (whoamiCalls === 3) return look2.promise
        return Promise.resolve(json(DEAN))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(3))

    // Newer look #2 confirms DEAN alive first
    await act(async () => { look2.resolve(json(DEAN)) })
    await act(async () => { await Promise.resolve() })

    // Stale look #1 now settles 401 -> MUST be ignored!
    await act(async () => { look1.resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    expect(masthead(view.container),
      'stale focus look() 401 evicted live seat after newer look() confirmed 200 OK')
      .toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('stale focus look() returning a different seat after a newer confirmation never overwrites live seat or wipes unsent draft', async () => {
    let whoamiCalls = 0
    const look1 = held()
    const look2 = held()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return look1.promise
        if (whoamiCalls === 3) return look2.promise
        return Promise.resolve(json(DEAN))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await waitFor(() => expect(view.container.querySelector('.freezebox .freezecover')).toBeTruthy())
    fireEvent.click(view.container.querySelector('.freezebox .freezecover')!)
    fireEvent.change(view.container.querySelector('.freezebox .reasonin')!,
      { target: { value: 'dean freeze draft 2708' } })

    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(3))

    // Newer look #2 confirms DEAN first
    await act(async () => { look2.resolve(json(DEAN)) })
    await act(async () => { await Promise.resolve() })

    // Stale look #1 resolves LEAD -> MUST be ignored!
    await act(async () => { look1.resolve(json(LEAD)) })
    await act(async () => { await Promise.resolve() })

    expect(masthead(view.container),
      'stale focus look() overwrote confirmed live DEAN seat with LEAD')
      .toBe(DEAN.seat)
    expect((view.container.querySelector('.freezebox .reasonin') as HTMLInputElement).value)
      .toBe('dean freeze draft 2708')
  })

  it('unmounted focus look() settling 401 propagates across route unmount/remount so Mount 2 shows ended SignIn alert on 500 or 401', async () => {
    let whoamiCalls = 0
    const look1 = held()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return look1.promise
        return Promise.resolve(json({ detail: SEAM }, 401))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))

    // Leave /console while focus look() is in flight
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Focus look() settles 401 while shell is unmounted -> MUST latch pendingSessionCheck
    await act(async () => { look1.resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Return to /console -> Mount 2 gets 401 (plain out) and MUST promote to ended alert!
    await act(async () => { router.history.back() })
    await waitFor(() => {
      expect(screen.queryByRole('alert'),
        'unmounted focus look() 401 was dropped instead of promoting Mount 2 to ended SignIn alert')
        .toBeTruthy()
    })
  })

  it('preserves refused=false transport-error semantics: focus look() 500/network failure neither kicks live seat nor poisons Mount 2', async () => {
    let whoamiCalls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return Promise.resolve(new Response('seam hiccup', { status: 500 }))
        if (whoamiCalls === 3) return Promise.reject(new TypeError('offline'))
        return Promise.resolve(new Response('mount2 error', { status: 500 }))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))
    await act(async () => { await Promise.resolve() })
    expect(masthead(view.container)).toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    await act(async () => { document.dispatchEvent(new Event('visibilitychange')) })
    await waitFor(() => expect(whoamiCalls).toBe(3))
    await act(async () => { await Promise.resolve() })
    expect(masthead(view.container)).toBe(DEAN.seat)
    expect(screen.queryByRole('alert')).toBeNull()

    // Navigate away and back to Mount 2 returning 500 -> truthful seat error, NO phantom SignIn alert
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => expect(masthead(view.container)).toBe('the seat could not be read'))
    expect(screen.queryByRole('alert')).toBeNull()
  })
})
