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

  it('unmounting before a scheduled live-shell end commits never wedges closingGen on Mount 2', async () => {
    // Drive the exact race via useSeatSession + SeatMemoryScope: Mount 1's
    // finishRecheckEnded sets closingGen and schedules onForceEnd, then Mount 1
    // unmounts BEFORE React commits state='out'. Mount 2 returns with state='in'
    // (200 OK DEAN) and MUST still be able to run beginRecheck cleanly!
    const { SeatMemoryScope, useSeatSession } = await import('./session')
    const seatKey = JSON.stringify([DEAN.tenant_id, DEAN.operator_id, DEAN.handle])
    const onSessionEnd = vi.fn()
    const onPendingError = vi.fn()
    const onForceEnd = vi.fn()
    const onSeatSwitch = vi.fn()
    let api!: ReturnType<typeof useSeatSession<typeof DEAN>>

    function Probe({ refreshSeq }: { refreshSeq: number }) {
      api = useSeatSession<typeof DEAN>(
        seatKey, 'in', onSessionEnd, onPendingError, onForceEnd, onSeatSwitch, refreshSeq,
      )
      return null
    }

    function Harness({ show, refreshSeq }: { show: boolean; refreshSeq: number }) {
      return (
        <SeatMemoryScope>
          {show ? <Probe refreshSeq={refreshSeq} /> : null}
        </SeatMemoryScope>
      )
    }

    const view = render(<Harness show refreshSeq={0} />)
    const seq1 = api.beginRecheck(seatKey, api.sessionGen, false)
    expect(seq1).toBe(1)

    // finishRecheckEnded runs on live Mount 1 -> calls onForceEnd (stubbed, simulating unmount before commit)
    api.finishRecheckEnded(seatKey, api.sessionGen, seq1!, false, false)
    expect(onForceEnd).toHaveBeenCalledTimes(1)

    // Mount 1 unmounts before React commits state='out'
    view.rerender(<Harness show={false} refreshSeq={0} />)

    // Mount 2 mounts after a fresh /whoami 200 OK (DEAN) with refreshSeq captured after unmount
    const capturedAfterUnmount = api.captureCheckSeq()
    view.rerender(<Harness show refreshSeq={capturedAfterUnmount} />)

    // Future beginRecheck on Mount 2 MUST NOT return null!
    const seq2 = api.beginRecheck(seatKey, api.sessionGen, false)
    expect(seq2, 'closingGen stayed wedged across unmount before commit, bricking Mount 2 beginRecheck')
      .not.toBeNull()
  })

  it('unmounted older look1 (seq=1) settling 401 never drops newer look2 (seq=2) 200 OK confirmation', async () => {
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
        return Promise.resolve(new Response('mount2 transient 500', { status: 500 }))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    // Fire two focus look() calls: look1 (seq=1) and look2 (seq=2)
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(3))

    // Unmount Mount 1 while BOTH look1 and look2 are in flight
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Older look1 (seq=1) settles 401 first while unmounted
    await act(async () => { look1.resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Newer look2 (seq=2) settles 200 OK DEAN -> MUST clear look1's pending latch!
    await act(async () => { look2.resolve(json(DEAN)) })
    await act(async () => { await Promise.resolve() })

    // Mount 2 returns and hits a 500 -> MUST show truthful seat error, NOT a phantom SignIn alert!
    await act(async () => { router.history.back() })
    await waitFor(() => expect(masthead(view.container)).toBe('the seat could not be read'))
    expect(screen.queryByRole('alert'),
      'older unmounted look1 (seq=1) dropped newer look2 (seq=2) 200 OK confirmation')
      .toBeNull()
  })

  it('Mount 2 refresh() started BEFORE unmounted look1 settled 401 still re-verifies instead of overriding look1', async () => {
    let whoamiCalls = 0
    const look1 = held()
    const mount2Refresh = held()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return look1.promise
        if (whoamiCalls === 3) return mount2Refresh.promise
        // The flushed recheck confirms the session really ended
        return Promise.resolve(json({ detail: SEAM }, 401))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))

    // Unmount Mount 1 while look1 is in flight, then mount Mount 2 (starts whoami #3 while look1 still pending)
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    await act(async () => { router.history.back() })
    await waitFor(() => expect(whoamiCalls).toBe(3))

    // look1 settles 401 while Mount 2 is still loading
    await act(async () => { look1.resolve(json({ detail: SEAM }, 401)) })
    await act(async () => { await Promise.resolve() })

    // Mount 2's pre-existing refresh resolves stale 200 OK DEAN -> MUST flush fresh seam recheck (#4) -> 401 alert!
    await act(async () => { mount2Refresh.resolve(json(DEAN)) })
    await waitFor(() => expect(whoamiCalls).toBe(4))
    await waitFor(() => expect(screen.queryByRole('alert')).toBeTruthy())
  })

  it('W1: unmounted focus look() resolving 200 OK LEAD while Mount 2 is in error transitions cleanly to LEAD instead of stranding in error', async () => {
    let whoamiCalls = 0
    const look1 = held()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) {
        whoamiCalls += 1
        if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
        if (whoamiCalls === 2) return look1.promise
        // Mount 2 initial refresh hits transient 500 -> liveState='error'
        return Promise.resolve(new Response('transient mount2 500', { status: 500 }))
      }
      return Promise.resolve(seated(url))
    })

    const view = await openConsole()
    await act(async () => { window.dispatchEvent(new Event('focus')) })
    await waitFor(() => expect(whoamiCalls).toBe(2))

    // Unmount Mount 1 while look1 (seq=1, refused=false) is still in flight
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())

    // Mount 2 returns and enters liveState='error' on transient 500
    await act(async () => { router.history.back() })
    await waitFor(() => expect(masthead(view.container)).toBe('the seat could not be read'))
    expect(screen.queryByRole('alert')).toBeNull()

    // look1 now resolves 200 OK LEAD -> Mount 2 MUST switch cleanly from 'error' to LEAD
    await act(async () => { look1.resolve(json(LEAD)) })
    await waitFor(() => {
      expect(masthead(view.container),
        'W1: finishRecheckSwitched missed liveState=error and stranded Mount 2 in error instead of switching to LEAD')
        .toBe(LEAD.seat)
    })
    expect(screen.queryByRole('alert')).toBeNull()
  })

  for (const order of ['look2-before-seam1', 'look2-after-seam1'] as const) {
    for (const staleOutcome of ['401', 'switch-lead'] as const) {
      it(`W2 (${order}, ${staleOutcome}): Mount 2 refresh(refreshSeq=2) confirming DEAN supersedes pre-mount look2 (seq=2) while seam1 (seq=1) is in flight`, async () => {
        let whoamiCalls = 0
        let firstAppealsRead = true
        const heldAppeals401 = held()
        const seam1 = held()
        const look2 = held()
        vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
          const url = String(input)
          if (url.endsWith('/session/whoami')) {
            whoamiCalls += 1
            if (whoamiCalls === 1) return Promise.resolve(json(DEAN))
            if (whoamiCalls === 2) return seam1.promise
            if (whoamiCalls === 3) return look2.promise
            // Mount 2 refresh (whoami #4) confirms DEAN strictly after seam1 and look2 began
            return Promise.resolve(json(DEAN))
          }
          if (url.endsWith('/appeals') && firstAppealsRead) {
            firstAppealsRead = false
            return heldAppeals401.promise
          }
          return Promise.resolve(seated(url))
        })

        const view = await openConsole()
        await waitFor(() => expect(view.container.querySelector('.freezebox .freezecover')).toBeTruthy())
        fireEvent.click(view.container.querySelector('.freezebox .freezecover')!)
        fireEvent.change(view.container.querySelector('.freezebox .reasonin')!,
          { target: { value: `dean draft w2 ${order} ${staleOutcome}` } })

        // Trigger seam1 (seq=1, refused=true) via 401 on a console read
        await act(async () => { heldAppeals401.resolve(json({ detail: SEAM }, 401)) })
        await waitFor(() => expect(whoamiCalls).toBe(2))

        // Trigger look2 (seq=2, refused=false) via window focus while seam1 is still in flight
        await act(async () => { window.dispatchEvent(new Event('focus')) })
        await waitFor(() => expect(whoamiCalls).toBe(3))

        // Unmount Mount 1 while BOTH seam1 (seq=1) and look2 (seq=2) are in flight
        await act(async () => { await router.navigate({ to: '/emergency-help' }) })
        await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())

        // Mount 2 mounts and confirms DEAN via refresh(refreshSeq=2)
        await act(async () => { router.history.back() })
        await waitFor(() => expect(whoamiCalls).toBe(4))
        await waitFor(() => expect(masthead(view.container)).toBe(DEAN.seat))

        const settleLook2 = async () => {
          await act(async () => {
            look2.resolve(staleOutcome === '401' ? json({ detail: SEAM }, 401) : json(LEAD))
          })
          await act(async () => { await Promise.resolve() })
        }
        const settleSeam1 = async () => {
          await act(async () => { seam1.resolve(json(DEAN)) })
          await act(async () => { await Promise.resolve() })
        }

        if (order === 'look2-before-seam1') {
          await settleLook2()
          expect(masthead(view.container),
            `W2 (${order}, ${staleOutcome}): stale pre-mount look2 evicted or overwrote Mount 2 before seam1 settled`)
            .toBe(DEAN.seat)
          expect(screen.queryByRole('alert')).toBeNull()
          await settleSeam1()
        } else {
          await settleSeam1()
          await settleLook2()
        }

        expect(masthead(view.container),
          `W2 (${order}, ${staleOutcome}): stale pre-mount look2 evicted or overwrote Mount 2`)
          .toBe(DEAN.seat)
        expect(screen.queryByRole('alert')).toBeNull()

        // Verify unsent draft was NOT wiped by stale switch
        if (!view.container.querySelector('.freezebox .reasonin')) {
          fireEvent.click(view.container.querySelector('.freezebox .freezecover')!)
        }
        expect((view.container.querySelector('.freezebox .reasonin') as HTMLInputElement).value)
          .toBe(`dean draft w2 ${order} ${staleOutcome}`)
      })
    }
  }
})
