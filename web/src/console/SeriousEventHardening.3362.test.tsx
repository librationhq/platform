// Batch 54U — Issue 3362: SeriousEvent hardening:
// 1. Trigger posture re-read on HTTP 403 alongside 404/409 across Activate, Renew, StandDown.
// 2. Persist staleRefusal in SeatMemoryScope (Drafts) across unmount/remount.
// 3. Guard Refresh and 15s expiry timer while any mutation is in flight, and
//    keep onUpdated transitions safe if a child form unmounts while panel stays mounted.
// 4. Restore keyboard focus cleanly (tabIndex=-1 refusal/status heading) on
//    403/404/409 stale refresh and Refresh click (never drop focus to document.body).
// 5. Replace one-shot expiredRefreshedKeyRef latch with bounded retry/backoff
//    so browser-vs-PG clock skew never wedges the rail at 0m left.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { SeriousEvent, type SeriousEventPosture } from './SeriousEvent'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const APPROVER = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const EP1_ID = '11111111-1111-4111-8111-111111111111'
const EP1_RENEWED_ID = '22222222-2222-4222-8222-222222222222'
const FIXED_NOW_MS = Date.parse('2026-12-16T02:30:00.000Z')
const FIXED_NOW = () => new Date(FIXED_NOW_MS)

const CAMPUS_SEAT = {
  posture_scope: 'campus_wide' as const,
  may_activate_campus_wide: true,
  allowed_zones: [],
}

const NONE_SEAT = {
  posture_scope: 'none' as const,
  may_activate_campus_wide: false,
  allowed_zones: [],
}

const INACTIVE_POSTURE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: CAMPUS_SEAT,
}

const ACTIVE_POSTURE: SeriousEventPosture = {
  active: true,
  campus_wide_active: true,
  automation_suspended: true,
  episodes: [
    {
      mode_id: EP1_ID,
      activated_by: 'dean-rivera',
      reason: 'Cadwell Commons steam main leak',
      scope_zone: null,
      activated_at: '2026-12-16T02:00:00.000Z',
      ttl_minutes: 60,
      expires_at: '2026-12-16T03:00:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: CAMPUS_SEAT,
}

const DEMOTED_POSTURE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: NONE_SEAT,
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>((res) => { resolve = res })
  return { promise, resolve }
}

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string; children: React.ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 3362 — SeriousEvent 403 re-read, SeatMemoryScope staleRefusal, mutation guards, focus & expiry backoff', () => {
  it('triggers fresh posture GET on HTTP 403 across Activate, Renew, and StandDown while preserving refusal message and focus', async () => {
    let getCount = 0
    let currentPosture: SeriousEventPosture = ACTIVE_POSTURE

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return jsonResponse(currentPosture)
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) {
        return jsonResponse({ detail: 'seat lost serious-event activate authority' }, 403)
      }
      if (init?.method === 'POST' && url.endsWith('/renew')) {
        return jsonResponse({ detail: 'seat lost serious-event renew authority' }, 403)
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        currentPosture = DEMOTED_POSTURE
        return jsonResponse({ detail: 'seat demoted from serious-event approver' }, 403)
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')
    expect(getCount).toBe(1)

    // 1. Activate 403 -> triggers GET #2, preserves refusal, restores focus (not document.body)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking 403 activate' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    const actConfirm = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    actConfirm.focus()
    fireEvent.click(actConfirm)
    await waitFor(() => expect(getCount).toBe(2))
    const actRefused = await screen.findByText('seat lost serious-event activate authority')
    expect(actRefused).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)

    // 2. Renew 403 -> triggers GET #3, preserves refusal, restores focus
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Checking 403 renew' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    const renewConfirm = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    renewConfirm.focus()
    fireEvent.click(renewConfirm)
    await waitFor(() => expect(getCount).toBe(3))
    expect(await screen.findByText('seat lost serious-event renew authority')).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)

    // 3. StandDown 403 with mid-session demotion -> triggers GET #4, shows demoted state + preserves refusal + focus
    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Checking 403 stand-down' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    const sdConfirm = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    sdConfirm.focus()
    fireEvent.click(sdConfirm)
    await waitFor(() => expect(getCount).toBe(4))
    expect(await screen.findByText('not shown for this seat')).toBeTruthy()
    const sdRefused = await screen.findByText('seat demoted from serious-event approver')
    expect(sdRefused).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)
  })

  it('persists staleRefusal in SeatMemoryScope across unmount/remount when episode disappears on 409/404/403', async () => {
    const postDeferred = deferred<Response>()
    let currentPosture: SeriousEventPosture = ACTIVE_POSTURE

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        return Promise.resolve(jsonResponse(currentPosture))
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        return postDeferred.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    function Harness({ show }: { show: boolean }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={APPROVER.handle}>
            <main className="console">
              {show ? <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} /> : <p>away</p>}
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { rerender } = render(<Harness show />)
    await screen.findByText('active')

    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Standing down before navigating away.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    // Navigate away while POST /stand-down is in flight
    rerender(<Harness show={false} />)
    expect(screen.getByText('away')).toBeTruthy()

    // While unmounted, POST settles 409 and server episode is gone
    currentPosture = INACTIVE_POSTURE
    await act(async () => {
      postDeferred.resolve(jsonResponse({ detail: 'episode already stood down while you were away' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Return to /console -> inactive posture MUST STILL show the persisted staleRefusal!
    rerender(<Harness show />)
    expect(await screen.findByText('inactive')).toBeTruthy()
    expect(await screen.findByText('episode already stood down while you were away')).toBeTruthy()
  })

  it('disables Refresh and defers 15s expiry timer while a mutation is in flight, and restores focus on Refresh click', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    const renewDeferred = deferred<Response>()
    let getCount = 0
    const expiringPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          expires_at: '2026-12-16T02:30:10.000Z', // expires in 10 seconds
        },
      ],
    }
    const renewedPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          mode_id: EP1_RENEWED_ID,
          supersedes_mode_id: EP1_ID,
          expires_at: '2026-12-16T03:30:00.000Z',
        },
      ],
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return Promise.resolve(jsonResponse(expiringPosture))
      }
      if (init?.method === 'POST' && url.endsWith('/renew')) {
        return renewDeferred.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading />
      </main>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(1)

    // Start Renew mutation (in flight)
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Extending before expiry' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    // Refresh MUST be disabled while Renew POST is in flight!
    const refreshBtn = screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement
    expect(refreshBtn.disabled).toBe(true)

    // Advance 30s past expiry while Renew POST is STILL in flight -> expiry timer MUST NOT fire GET or unmount RenewForm!
    await act(async () => {
      vi.advanceTimersByTime(30_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(1)
    expect(screen.getByLabelText(/why this window needs renewal/i)).toBeTruthy()

    // Resolve Renew POST -> updates cleanly to renewedPosture + shows status notice!
    await act(async () => {
      renewDeferred.resolve(jsonResponse(renewedPosture))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(EP1_RENEWED_ID)).toBeTruthy()
    expect(screen.getByRole('status').textContent).toMatch(/renewed/i)

    // Now Refresh is re-enabled; clicking Refresh restores focus to a tabIndex=-1 heading (never document.body)
    const enabledRefresh = screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement
    expect(enabledRefresh.disabled).toBe(false)
    enabledRefresh.focus()
    fireEvent.click(enabledRefresh)
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(2)
    expect(document.activeElement).not.toBe(document.body)
  })

  it('retries expired posture with bounded backoff under browser-vs-PG clock skew instead of wedging permanently at 0m left', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    let getCount = 0
    const skewedPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          expires_at: '2026-12-16T02:30:10.000Z', // expires in 10s
        },
      ],
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      // GET #1 (initial) and GET #2 (first expiry tick — PG clock lags by a few ms) still return active!
      // GET #3 (retry tick) finally sees PG expired -> INACTIVE_POSTURE
      if (getCount <= 2) return jsonResponse(skewedPosture)
      return jsonResponse(INACTIVE_POSTURE)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading />
      </main>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(1)

    // Tick 1 at +15s: browser sees >= expires_at -> fires GET #2, PG still returns active (skew!)
    await act(async () => {
      vi.advanceTimersByTime(15_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(2)
    expect(screen.getByText(/0m left/)).toBeTruthy()

    // Tick 2 at +15s: MUST retry instead of being permanently wedged at 0m left!
    await act(async () => {
      vi.advanceTimersByTime(15_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(3)
    expect(screen.getByText('inactive')).toBeTruthy()
  })

  it('bounds expiry retries so a permanently skewed server never polls infinitely', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    let getCount = 0
    const stuckPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          expires_at: '2026-12-16T02:30:05.000Z',
        },
      ],
    }
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      return jsonResponse(stuckPosture)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading />
      </main>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(1)

    // Advance 10 full minutes (40 ticks of 15s)
    for (let i = 0; i < 40; i++) {
      await act(async () => {
        vi.advanceTimersByTime(15_000)
        await Promise.resolve()
        await Promise.resolve()
      })
    }
    // Initial GET (1) + bounded retries (at least 2 retries, strictly capped <= 6 total)
    expect(getCount).toBeGreaterThanOrEqual(3)
    expect(getCount).toBeLessThanOrEqual(6)
  })
})
