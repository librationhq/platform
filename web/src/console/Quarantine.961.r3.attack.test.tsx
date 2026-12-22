// Independent adversarial attack witnesses for PR 3819 Round 3 (`Quarantine.tsx`).
// Covers:
//   1. FINDING-R3-1: React 19 commit-to-passive-effect race lets an armed 900ms
//      hold timer fire POST /readmit AFTER Quarantine unmounted (real ConsoleShell
//      navigation away), switched seats (SEAT_A -> SEAT_B), or signed out
//      (SEAT_A -> null), because unmount/seat teardown runs in passive useEffect,
//      rectShifted(startRect, readBoxRect(null)) returns false, and neither
//      commit() nor readmit() checks control.current?.isConnected or
//      seatEpochRef.current before calling fetch().
//   2. FINDING-R3-2: Editing the reason draft while .confirmstep is open (in the
//      same event turn, in React's commit-to-passive-effect window, or via shared
//      Drafts store) does not close .confirmstep synchronously or guard confirm()
//      with reasonSeqRef, allowing Confirm to POST an unconfirmed edited reason
//      without a fresh two-separate-presses confirmation.
//   3. FINDING-R3-3: When SEAT_A's POST /readmit is in flight across
//      SEAT_A -> null -> SEAT_A (or SEAT_A -> SEAT_B -> SEAT_A) inside
//      SeatMemoryScope, 200 OK is dropped by monotonic seatEpochRef before
//      answer(raw) and onReadmitted(), leaving the already-readmitted row on
//      screen with the already-sealed draft re-armed for double submission.
//   4. FINDING-R3-4: Multi-touch secondary pointers (isPrimary=false, palm
//      rejection pointerdown/pointerup/pointercancel) and non-primary button
//      release dismiss .confirmstep mid-tap while the primary pointer is
//      pressing Confirm.
//
// Fictional handles, refs, and UUIDs only (`dean-rivera`, `r-okafor`, `example.edu`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { useLayoutEffect } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ConsoleShell } from './ConsoleShell'
import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, SessionEnds, useDraft, useSeatMemory } from './session'

const NOW = new Date('2026-12-21T07:00:00.000Z')
const QID_1 = 'dddddddd-0000-4000-8000-000000000961'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }

function row(over: Partial<Quarantined> = {}): Quarantined {
  return {
    quarantine_id: QID_1,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-12-21T06:00:00.000Z',
    source: 'spine.intake_overflow',
    readmittable: true,
    claimed_channel: 'member_sms',
    claimed_tier: 'unverified',
    claimed_lane: 'normal',
    ...over,
  }
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function SeatHost({
  seat,
  children,
}: {
  seat: Seat | null
  children: React.ReactNode
}) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={drafts}>
      <main className="console">{children}</main>
    </Drafts.Provider>
  )
}

function mockConsoleShellFetch(
  posts: Array<{ url: string; body: unknown }>,
  rows: Quarantined[],
) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.includes('/api/console/session/whoami')) {
      return json({
        operator_id: 'op-1',
        handle: SEAT_A.handle,
        display_name: SEAT_A.display_name,
        tenant_id: 'tenant-1',
        seat: 'Meridian Ridge · desk Dean Rivera',
      })
    }
    if (url.includes('/api/console/quarantine') && init?.method === 'POST') {
      posts.push({ url, body: JSON.parse(String(init.body)) })
      return json({ disposition: 'admitted' })
    }
    if (url.includes('/api/console/quarantine')) {
      return json({ quarantined: rows } satisfies OpenQuarantine)
    }
    if (url.includes('/api/console/send-posture')) {
      return json({
        sends_open: true,
        frozen_for_campus: false,
        thrown_by: null,
        reason: null,
        at: null,
        last_beat_at: NOW.toISOString(),
        campus_episode: null,
      })
    }
    if (url.includes('/api/console/beat-alarm')) {
      return json({
        page_id: null,
        raised_at: null,
        delivery: null,
        seat_ref: null,
        acknowledged_by: null,
        acknowledged_at: null,
        observer_looked_at: null,
      })
    }
    if (url.includes('/api/console/escalations')) return json({ escalations: [] })
    if (url.includes('/api/console/queue')) return json({ cards: [], next_cursor: null, total: 0 })
    if (url.includes('/api/console/ledger')) return json({ entries: [] })
    if (url.includes('/api/console/record-requests')) return json({ requests: [] })
    if (url.includes('/api/console/dispatch')) return json({ assignments: [], attempts: [] })
    if (url.includes('/api/console/serious-event')) return json({ active: false, episode: null })
    return json({})
  })
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('PR 3819 Round 3 adversarial attack witnesses — Quarantine.tsx', () => {
  it('FINDING-R3-1: armed 900ms hold never POSTs /readmit after unmount (real ConsoleShell), direct SEAT_A -> SEAT_B switch, or sign-out in commit-to-passive-effect window', async () => {
    // Leg A: Real ConsoleShell + SeatMemoryScope navigating away to /emergency-help at HOLD_MS - 5
    {
      const posts: Array<{ url: string; body: unknown }> = []
      mockConsoleShellFetch(posts, [row()])

      let fireOnAway = false
      function AwayLayoutProbe({ away }: { away: boolean }) {
        useLayoutEffect(() => {
          if (fireOnAway && away) {
            fireOnAway = false
            vi.advanceTimersByTime(5)
          }
        }, [away])
        return null
      }

      const view = render(
        <SeatMemoryScope>
          <ConsoleShell />
          <AwayLayoutProbe away={false} />
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
      vi.setSystemTime(NOW)

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Navigating away before hold completes.' },
      })
      fireEvent.pointerDown(view.container.querySelector(`#readmit-${QID_1}`)!, {
        button: 0, isPrimary: true, pointerId: 1, pointerType: 'mouse',
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 5) })

      fireOnAway = true
      view.rerender(
        <SeatMemoryScope>
          <div data-testid="emergency-help">Emergency help</div>
          <AwayLayoutProbe away={true} />
        </SeatMemoryScope>,
      )
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(posts, 'Leg A: unmounted ConsoleShell/Quarantine must never POST /readmit').toHaveLength(0)

      view.unmount()
      vi.useRealTimers()
      vi.useFakeTimers({ toFake: ['Date'] })
      vi.setSystemTime(NOW)
      vi.restoreAllMocks()
    }

    // Leg B: Direct seat switch SEAT_A -> SEAT_B at HOLD_MS - 5 must never POST SEAT_A reason under SEAT_B
    {
      const posts: Array<{ url: string; body: unknown }> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') {
          posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
          return json({ disposition: 'admitted' })
        }
        return json({ quarantined: [row()] } satisfies OpenQuarantine)
      })

      let fireOnSwitch = false
      function SwitchLayoutProbe({ seat }: { seat: Seat | null }) {
        useLayoutEffect(() => {
          if (fireOnSwitch && seat?.handle === SEAT_B.handle) {
            fireOnSwitch = false
            vi.advanceTimersByTime(5)
          }
        }, [seat])
        return null
      }

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}>
            <Quarantine seat={SEAT_A} />
            <SwitchLayoutProbe seat={SEAT_A} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
      vi.setSystemTime(NOW)

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'SEAT_A reason must not seal under SEAT_B.' },
      })
      fireEvent.pointerDown(view.container.querySelector(`#readmit-${QID_1}`)!, {
        button: 0, isPrimary: true, pointerId: 2, pointerType: 'mouse',
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 5) })

      fireOnSwitch = true
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_B}>
            <Quarantine seat={SEAT_B} />
            <SwitchLayoutProbe seat={SEAT_B} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(posts, 'Leg B: seat switch SEAT_A -> SEAT_B must never POST /readmit').toHaveLength(0)

      view.unmount()
      vi.useRealTimers()
      vi.useFakeTimers({ toFake: ['Date'] })
      vi.setSystemTime(NOW)
      vi.restoreAllMocks()
    }

    // Leg C: Sign-out SEAT_A -> null at HOLD_MS - 5 must never POST while signed out
    {
      const posts: Array<{ url: string; body: unknown }> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') {
          posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
          return json({ disposition: 'admitted' })
        }
        return json({ quarantined: [row()] } satisfies OpenQuarantine)
      })

      let fireOnSignOut = false
      function SignOutLayoutProbe({ signedIn }: { signedIn: boolean }) {
        useLayoutEffect(() => {
          if (fireOnSignOut && !signedIn) {
            fireOnSignOut = false
            vi.advanceTimersByTime(5)
          }
        }, [signedIn])
        return null
      }

      const view = render(
        <main className="console">
          <Quarantine seat={SEAT_A} />
          <SignOutLayoutProbe signedIn={true} />
        </main>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
      vi.setSystemTime(NOW)

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Seat signed out mid-hold.' },
      })
      fireEvent.keyDown(view.container.querySelector(`#readmit-${QID_1}`)!, { key: ' ' })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 5) })

      fireOnSignOut = true
      view.rerender(
        <main className="console">
          <Quarantine seat={null} />
          <SignOutLayoutProbe signedIn={false} />
        </main>,
      )
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(posts, 'Leg C: sign-out SEAT_A -> null must never POST /readmit').toHaveLength(0)
    }

    // Positive control: uninterrupted 900ms hold on mounted signed-in SEAT_A commits once
    {
      vi.useRealTimers()
      vi.useFakeTimers({ toFake: ['Date'] })
      vi.setSystemTime(NOW)
      vi.restoreAllMocks()
      const posts: Array<{ url: string; body: unknown }> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') {
          posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
          return json({ disposition: 'admitted' })
        }
        return json({ quarantined: [row()] } satisfies OpenQuarantine)
      })
      const { container } = render(<main className="console"><Quarantine seat={SEAT_A} /></main>)
      await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
      vi.setSystemTime(NOW)
      fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Uninterrupted hold control.' },
      })
      fireEvent.keyDown(container.querySelector(`#readmit-${QID_1}`)!, { key: ' ' })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(posts).toHaveLength(1)
    }
  })

  it('FINDING-R3-2: editing reason while .confirmstep is open dismisses step and never allows Confirm to POST an unconfirmed edited or stale reason', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ detail: 'standing for probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    let clickDuringLayout = false
    let setExternalDraft: ((v: string) => void) | null = null
    function ConfirmRaceProbe() {
      const [draft, setDraft] = useDraft(`readmit:${QID_1}`)
      setExternalDraft = setDraft
      useLayoutEffect(() => {
        if (clickDuringLayout && draft !== 'Confirmed reason A.') {
          clickDuringLayout = false
          const btn = document.getElementById(`readmit-${QID_1}-confirm`) as HTMLButtonElement | null
          if (btn) btn.click()
        }
      }, [draft])
      return null
    }

    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A}>
          <Quarantine seat={SEAT_A} />
          <ConfirmRaceProbe />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement

    // Leg A: Render-to-passive-effect race after input edit
    fireEvent.change(reasonInput, { target: { value: 'Confirmed reason A.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    clickDuringLayout = true
    fireEvent.change(reasonInput, { target: { value: 'Unconfirmed reason B.' } })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts, 'Leg A: commit-to-effect edit must not commit via stale .confirmstep').toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg B: Same-turn synchronous edit + Confirm click before React commits
    fireEvent.change(reasonInput, { target: { value: 'Confirmed reason A.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmB = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    act(() => {
      fireEvent.change(reasonInput, { target: { value: 'Edited same-turn reason C.' } })
      fireEvent.click(confirmB)
    })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts, 'Leg B: same-turn edit + Confirm click must not commit').toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg C: External Drafts store update while .confirmstep is open
    fireEvent.change(reasonInput, { target: { value: 'Confirmed reason A.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    clickDuringLayout = true
    act(() => { setExternalDraft?.('External draft update D.') })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts, 'Leg C: external Drafts mutation must not commit via stale .confirmstep').toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Positive control: opening a fresh .confirmstep for the current reason commits cleanly
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    }))
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0].body).toEqual({ reason: 'External draft update D.' })
  })

  it('FINDING-R3-3: SEAT_A -> null -> SEAT_A and SEAT_A -> SEAT_B -> SEAT_A while POST settles 200 OK empty the sealed draft and re-read without leaking into SEAT_B', async () => {
    // Leg A: SEAT_A -> null -> SEAT_A (same operator returns while her POST is still in flight)
    {
      const postA = deferred<Response>()
      let items: Quarantined[] = [row()]
      let getCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCount += 1
        return Promise.resolve(json({ quarantined: items } satisfies OpenQuarantine))
      })

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Sealed words must empty and row must re-read.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      // Session drops to null and same SEAT_A signs back in while POST is still pending
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={null}><Quarantine seat={null} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(2))
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(3))
      await waitFor(() => expect((view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement | null)?.disabled).toBe(true))

      // Server accepts SEAT_A's POST -> must clear SEAT_A's draft and re-read to calm (never leave sealed draft armed!)
      items = []
      await act(async () => {
        postA.resolve(json({ disposition: 'admitted' }, 200))
        await Promise.resolve()
        await Promise.resolve()
      })
      await waitFor(() => expect(view.container.querySelector('.esccalm')).toBeTruthy())
      expect(view.container.querySelector(`#put-${QID_1}`)).toBeNull()
      view.unmount()
      vi.restoreAllMocks()
    }

    // Leg B: SEAT_A -> SEAT_B -> SEAT_A (ABA) while POST settles 200 OK -> must re-read to calm
    {
      const postA = deferred<Response>()
      let items: Quarantined[] = [row()]
      let getCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCount += 1
        return Promise.resolve(json({ quarantined: items } satisfies OpenQuarantine))
      })

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'ABA seat return reason.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_B}><Quarantine seat={SEAT_B} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(2))
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(3))
      await waitFor(() => expect((view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement | null)?.disabled).toBe(true))

      items = []
      await act(async () => {
        postA.resolve(json({ disposition: 'admitted' }, 200))
        await Promise.resolve()
        await Promise.resolve()
      })
      await waitFor(() => expect(view.container.querySelector('.esccalm')).toBeTruthy())
      expect(view.container.querySelector(`#put-${QID_1}`)).toBeNull()
      view.unmount()
      vi.restoreAllMocks()
    }

    // Negative control (P1-2 preserved): SEAT_A -> SEAT_B while SEAT_A POST settles 200 overflowed
    // must NOT touch SEAT_B's draft, confirmstep, qqueued, or SessionEnds
    {
      const postA = deferred<Response>()
      const sessionAsked = vi.fn()
      let getCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCount += 1
        return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
      })

      const view = render(
        <SessionEnds.Provider value={sessionAsked}>
          <SeatMemoryScope>
            <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
          </SeatMemoryScope>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'SEAT_A draft.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      view.rerender(
        <SessionEnds.Provider value={sessionAsked}>
          <SeatMemoryScope>
            <SeatHost seat={SEAT_B}><Quarantine seat={SEAT_B} /></SeatHost>
          </SeatMemoryScope>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(getCount).toBe(2))
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      const inputB = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
      const holdB = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
      fireEvent.change(inputB, { target: { value: 'SEAT_B active draft.' } })
      fireEvent.keyDown(holdB, { key: 'Enter' })
      const stepB = view.container.querySelector('.confirmstep') as HTMLElement
      const getsBefore = getCount

      await act(async () => {
        postA.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-a' }, 200))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(inputB.value).toBe('SEAT_B active draft.')
      expect(view.container.querySelector('.confirmstep')).toBe(stepB)
      expect(view.container.querySelector('.qqueued')).toBeNull()
      expect(getCount).toBe(getsBefore)
      expect(sessionAsked).not.toHaveBeenCalled()
    }
  })

  it('FINDING-R3-4: secondary pointer palm touch and non-primary button release do not dismiss .confirmstep mid-tap while primary outside/cancel still dismiss cleanly', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ detail: 'standing for probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const activeWin = new Map<string, number>()
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) + 1)
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) - 1)
      return origWinRem(type, listener, options)
    })

    const { container } = render(
      <div>
        <button type="button" id="outside-peer">Outside peer</button>
        <main className="console"><Quarantine seat={SEAT_A} /></main>
      </div>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking multi-touch confirmstep isolation.' },
    })

    // Open .confirmstep and press primary finger on Confirm
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirmBtn, { button: 0, isPrimary: true, pointerId: 10, pointerType: 'touch' })

    // 1. Secondary palm touch outside must NOT dismiss .confirmstep
    fireEvent.pointerDown(document.body, { button: 0, isPrimary: false, pointerId: 11, pointerType: 'touch' })
    expect(confirmBtn.isConnected, 'secondary pointerDown outside must not unmount Confirm').toBe(true)

    // 2. Secondary finger lifting outside must NOT dismiss .confirmstep
    fireEvent.pointerUp(document.body, { button: 0, isPrimary: false, pointerId: 11, pointerType: 'touch' })
    await act(async () => { await Promise.resolve() })
    expect(confirmBtn.isConnected, 'secondary pointerUp outside must not unmount Confirm').toBe(true)

    // 3. Secondary finger pointercancel must NOT dismiss .confirmstep
    fireEvent.pointerCancel(window, { isPrimary: false, pointerId: 11, pointerType: 'touch' })
    expect(confirmBtn.isConnected, 'secondary pointerCancel must not unmount Confirm').toBe(true)

    // 4. Right-button release outside while primary pointer is still down on Confirm must NOT dismiss .confirmstep
    fireEvent.pointerUp(document.body, { button: 2, isPrimary: true, pointerId: 10, pointerType: 'mouse' })
    fireEvent.mouseUp(document.body, { button: 2 })
    await act(async () => { await Promise.resolve() })
    expect(confirmBtn.isConnected, 'non-primary button release must not unmount Confirm').toBe(true)

    // Primary finger completes tap on Confirm -> commits 1 POST!
    fireEvent.pointerUp(confirmBtn, { button: 0, isPrimary: true, pointerId: 10, pointerType: 'touch' })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(posts).toHaveLength(1))
    await waitFor(() => expect(container.querySelector('.confirmstep')).toBeNull())

    // Negative controls: primary outside pointerdown & primary pointercancel STILL dismiss cleanly with 0 leaked listeners
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.pointerDown(document.body, { button: 0, isPrimary: true, pointerId: 12, pointerType: 'touch' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step2 = container.querySelector('.confirmstep') as HTMLElement
    const confirm2 = within(step2).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirm2, { button: 0, isPrimary: true, pointerId: 13, pointerType: 'touch' })
    fireEvent.pointerCancel(window, { isPrimary: true, pointerId: 13, pointerType: 'touch' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    for (const evt of ['pointerup', 'mouseup', 'pointercancel', 'blur', 'pointerdown', 'keydown', 'popstate', 'pagehide']) {
      expect(activeWin.get(evt) ?? 0, `leaked window.${evt}`).toBe(0)
    }
  })
})
