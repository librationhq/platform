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
    await waitFor(() => expect(document.activeElement).not.toBe(document.body))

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
    await waitFor(() => expect(document.activeElement).not.toBe(document.body))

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
    await waitFor(() => expect(document.activeElement).not.toBe(document.body))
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
    fireEvent.click(within(screen.getByRole('group', { name: /confirm: stand down/i })).getByRole('button', { name: /confirm:/i }))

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

  it('prevents cross-seat 200 posture disclosure and cross-seat 409 blank dead-end + activeMutations wedge on seat switch', async () => {
    const SHIELD_SEAT = { handle: 'shield-officer', display_name: 'Shield Officer' }
    const SHIELD_MSG = 'Shield seats cannot read serious-event mode posture (Ruling 140).'
    const slowActivate = deferred<Response>()
    const slowStandDown = deferred<Response>()
    let activeSeat = APPROVER.handle

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        if (activeSeat === SHIELD_SEAT.handle) {
          return Promise.resolve(jsonResponse({ detail: { code: 'shield_seat', message: SHIELD_MSG } }, 403))
        }
        return Promise.resolve(jsonResponse(ACTIVE_POSTURE))
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) return slowActivate.promise
      if (init?.method === 'POST' && url.endsWith('/stand-down')) return slowStandDown.promise
      throw new Error(`unexpected ${url}`)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')

    // Seat A starts slow Activate AND slow StandDown
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Seat A confidential emergency.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Seat A stand-down.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm: stand down/i })).getByRole('button', { name: /confirm:/i }))

    // Seat A signs out (reading=false), then Seat B (shield seat) signs in (same mounted <SeriousEvent>!)
    activeSeat = SHIELD_SEAT.handle
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={null} reading={false} now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SHIELD_SEAT.handle}>
          <main className="console">
            <SeriousEvent seat={SHIELD_SEAT} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    expect(await screen.findByText(SHIELD_MSG)).toBeTruthy()
    expect((screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement).disabled).toBe(false)

    // 1. Seat A's slow 200 OK resolves -> MUST NOT disclose Seat A's campus_wide posture into Seat B!
    await act(async () => {
      slowActivate.resolve(jsonResponse(ACTIVE_POSTURE))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(SHIELD_MSG)).toBeTruthy()
    expect(screen.queryByText(EP1_ID)).toBeNull()
    expect(screen.queryByText('campus automation suspended')).toBeNull()

    // 2. Seat A's slow 409 resolves -> MUST NOT wipe Seat B's 403 refusal to a blank box or disable Refresh!
    await act(async () => {
      slowStandDown.resolve(jsonResponse({ detail: 'Seat A stale conflict' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(SHIELD_MSG)).toBeTruthy()
    expect(screen.queryByText('Seat A stale conflict')).toBeNull()
    expect((screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement).disabled).toBe(false)
  })

  it('discards stale in-flight GET responses superseded by a newer 200 handleUpdated(next) posture (readSeqRef)', async () => {
    const EP2_ID = '33333333-3333-4333-8333-333333333333'
    const twoEpisodes: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        ACTIVE_POSTURE.episodes[0],
        {
          ...ACTIVE_POSTURE.episodes[0],
          mode_id: EP2_ID,
          scope_zone: 'north-quad',
          reason: 'North Quad alarm',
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
          reason: 'Renewed campus window',
        },
      ],
    }
    const slowGet2 = deferred<Response>()
    const renewPost = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(jsonResponse(twoEpisodes))
        return slowGet2.promise
      }
      if (init?.method === 'POST' && url.includes(EP1_ID) && url.endsWith('/renew')) {
        return renewPost.promise
      }
      if (init?.method === 'POST' && url.includes(EP2_ID) && url.endsWith('/stand-down')) {
        return Promise.resolve(jsonResponse({ detail: 'ep2 already stood down' }, 409))
      }
      throw new Error(`unexpected ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText(EP1_ID)
    await screen.findByText(EP2_ID)

    // Start ep1 Renew (in flight)
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP1_ID}.*renew`, 'i') }))
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(`${EP1_ID}.*why this window needs renewal`, 'i') }), {
      target: { value: 'Extending ep1' },
    })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP1_ID}.*hold to renew`, 'i') }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    // Simultaneously ep2 StandDown gets 409 -> triggers slow GET #2
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP2_ID}.*stand down`, 'i') }))
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(`${EP2_ID}.*why serious-event mode can stand down`, 'i') }), {
      target: { value: 'Standing down ep2' },
    })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP2_ID}.*hold to stand down`, 'i') }))
    fireEvent.click(within(screen.getByRole('group', { name: new RegExp(`${EP2_ID}.*confirm: stand down`, 'i') })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(getCount).toBe(2))

    // ep1 Renew settles 200 OK with renewedPosture BEFORE slow GET #2 resolves
    await act(async () => {
      renewPost.resolve(jsonResponse(renewedPosture))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(EP1_RENEWED_ID)).toBeTruthy()
    expect(screen.getByText('Serious-event window renewed.')).toBeTruthy()

    // Now stale slow GET #2 resolves carrying pre-renew twoEpisodes -> MUST be discarded!
    await act(async () => {
      slowGet2.resolve(jsonResponse(twoEpisodes))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(EP1_RENEWED_ID)).toBeTruthy()
    expect(screen.queryByText(EP1_ID)).toBeNull()
    expect(screen.getByText('Serious-event window renewed.')).toBeTruthy()
  })

  it('defers 15s expiry refresh while operator is typing in an open form, and restores focus when a focused episode expires in background', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    let getCount = 0
    const expiringPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          expires_at: '2026-12-16T02:30:10.000Z',
        },
      ],
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      return jsonResponse(getCount === 1 ? expiringPosture : INACTIVE_POSTURE)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading />
      </main>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(1)

    // 1. Open ActivateForm and type while expiry passes -> 15s timer MUST defer instead of unmounting open form!
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    const reasonBox = screen.getByLabelText(/why serious-event mode is needed/i) as HTMLTextAreaElement
    reasonBox.focus()
    fireEvent.change(reasonBox, { target: { value: 'Still typing my reason' } })
    await act(async () => {
      vi.advanceTimersByTime(30_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(1)
    expect(reasonBox.isConnected).toBe(true)
    expect(reasonBox.value).toBe('Still typing my reason')
    expect(document.activeElement).toBe(reasonBox)

    // 2. Close form and focus the expiring episode's Renew button -> next tick performs background refresh and restores focus!
    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    const renewToggle = screen.getByRole('button', { name: /renew$/i })
    renewToggle.focus()
    expect(document.activeElement).toBe(renewToggle)

    await act(async () => {
      vi.advanceTimersByTime(15_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(2)
    expect(screen.getByText('inactive')).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)
  })

  it('preserves confirmation/refusal across unread failed follow-up GET, restores focus without stranding pendingFocusRef, and clears presented staleRefusal on unmount', async () => {
    // 1. 200 OK with truncated body followed by failed GET (500) -> confirmation preserved + focus NOT on document.body
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return getCount === 1 ? jsonResponse(ACTIVE_POSTURE) : new Response('db down', { status: 500 })
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        return new Response('{"truncated":', { status: 200, headers: { 'Content-Type': 'application/json' } })
      }
      throw new Error(`unexpected ${url}`)
    })

    const v1 = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')
    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'All clear' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    const c1 = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    c1.focus()
    fireEvent.click(c1)

    expect(await screen.findByText('could not read')).toBeTruthy()
    const statusEl = await screen.findByText('Serious-event window stood down.')
    expect(statusEl).toBeTruthy()
    await waitFor(() => expect(document.activeElement).toBe(statusEl))
    v1.unmount()
    vi.restoreAllMocks()

    // 2. 409 on StandDown followed by failed GET (500) -> refusal VISIBLE alongside could not read + focused;
    //    then once presented on healthy remount, subsequent unmount clears SeatMemoryScope so Mount 3 starts calm!
    let getMode: 'active' | 'fail' | 'inactive' = 'active'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        if (getMode === 'active') return jsonResponse(ACTIVE_POSTURE)
        if (getMode === 'fail') return new Response('db down', { status: 500 })
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        getMode = 'fail'
        return jsonResponse({ detail: 'already stood down before refresh failure' }, 409)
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
      target: { value: 'Stand down attempt' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    const c2 = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    c2.focus()
    fireEvent.click(c2)

    expect(await screen.findByText('could not read')).toBeTruthy()
    const refusedEl = await screen.findByText('already stood down before refresh failure')
    expect(refusedEl).toBeTruthy()
    await waitFor(() => expect(document.activeElement).toBe(refusedEl))

    // Unmount Mount 1 (which already presented the refusal) -> Mount 2 with inactive posture MUST NOT replay it forever!
    getMode = 'inactive'
    rerender(<Harness show={false} />)
    rerender(<Harness show />)
    expect(await screen.findByText('inactive')).toBeTruthy()
    expect(screen.queryByText('already stood down before refresh failure')).toBeNull()
  })

  it('resets activeMutations on store-only change for the same seatHandle so Refresh and 15s expiry timer are never wedged', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    const slowActivate = deferred<Response>()
    let getCount = 0
    const expiringPosture: SeriousEventPosture = {
      ...ACTIVE_POSTURE,
      episodes: [
        {
          ...ACTIVE_POSTURE.episodes[0],
          expires_at: '2026-12-16T02:30:10.000Z',
        },
      ],
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return Promise.resolve(jsonResponse(getCount <= 2 ? expiringPosture : INACTIVE_POSTURE))
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) {
        return slowActivate.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    function makeStore(): ReturnType<typeof useSeatMemory> {
      const words = new Map<string, string>()
      const marks = new Set<string>()
      const refusals = new Map<string, string>()
      const settled = new Map<string, number>()
      const flags = new Map<string, boolean>()
      const subs = new Set<() => void>()
      const tell = () => { for (const fn of [...subs]) fn() }
      return {
        get: (k) => words.get(k) || '',
        set: (k, v) => { if (v) words.set(k, v); else words.delete(k); tell() },
        sending: (r) => marks.has(r),
        send: (r) => {
          marks.add(r); tell()
          return () => { marks.delete(r); tell() }
        },
        acted: (s) => settled.get(s) || 0,
        markActed: (s) => { settled.set(s, (settled.get(s) || 0) + 1); tell() },
        refusal: (r) => refusals.get(r) || null,
        setRefusal: (r, m) => { if (m) refusals.set(r, m); else refusals.delete(r); tell() },
        flag: (k) => flags.get(k) === true,
        setFlag: (k, v) => { if (v) flags.set(k, true); else flags.delete(k); tell() },
        sessionEnded: () => false,
        subscribe: (fn) => { subs.add(fn); return () => { subs.delete(fn) } },
      }
    }

    const store1 = makeStore()
    const store2 = makeStore()

    const { rerender } = render(
      <Drafts.Provider value={store1}>
        <main className="console">
          <SeriousEvent seat={APPROVER} reading />
        </main>
      </Drafts.Provider>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(1)

    // Start slow POST /activate under store1 (activeMutations becomes 1, Refresh disabled)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'In-flight activate before store swap.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect((screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement).disabled).toBe(true)

    // Swap Drafts store to store2 for the EXACT SAME seatHandle while slowActivate is still in flight!
    rerender(
      <Drafts.Provider value={store2}>
        <main className="console">
          <SeriousEvent seat={APPROVER} reading />
        </main>
      </Drafts.Provider>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(2)

    // activeMutations MUST have reset to 0: Refresh is enabled even before slowActivate settles!
    expect((screen.getByRole('button', { name: /refresh/i }) as HTMLButtonElement).disabled).toBe(false)

    // And the 15s expiry timer MUST NOT be wedged -> advancing 15s triggers GET #3 and transitions to inactive!
    await act(async () => {
      vi.advanceTimersByTime(15_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(3)
    expect(screen.getByText('inactive')).toBeTruthy()

    // Old store1 mutation settling later MUST NOT corrupt store2's state
    await act(async () => {
      slowActivate.resolve(jsonResponse(ACTIVE_POSTURE))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('inactive')).toBeTruthy()
  })
})
