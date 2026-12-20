// Issue 3671 / 563 — Console action-safety regression witnesses:
// 1. Genuine cancellation (early pointer/touch release, pointer cancel,
//    touch cancel, contextmenu, blur, scroll, resize, > 4px target shift,
//    layout-shift, popstate/Back, pagehide, hidden tab, mid-hold edit)
//    cancels the 900ms hold without committing and drains cleanly over 450ms.
// 2. HTTP 409/422 server refusals clear pending/draining/armed hold state
//    immediately (zero 450ms drain lag), expose refusal state, prevent stale
//    armed holds or duplicate submissions, and preserve safe recovery.
// 3. HOLD_MS stays 900ms verbatim (and non-primary pointer buttons and
//    modifier+Space chords never arm a hold on Holds.tsx).
// 4. Stationary touch whose target shifts > 4px cancels safely without
//    accidentally firing an act or opening .confirmstep.
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS as HOLDS_HOLD_MS, Holds, type CardHolds, type Seat } from './Holds'
import {
  HOLD_MS as SE_HOLD_MS,
  SeriousEvent,
  type SeriousEventPosture,
} from './SeriousEvent'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const DRAIN_MS = 450
const CARD = 'eeeeeeee-0000-4000-8000-000000003671'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000003671'
const TASK = 'bbbbbbbb-0000-4000-8000-000000003671'
const EP1_ID = '11111111-3671-4333-8444-555555555501'
const FIXED_NOW_MS = Date.parse('2026-12-19T12:00:00.000Z')
const FIXED_NOW = () => new Date(FIXED_NOW_MS)

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

const CAMPUS_WIDE_SEAT = {
  posture_scope: 'campus_wide' as const,
  may_activate_campus_wide: true,
  allowed_zones: [],
}

const ACTIVE_POSTURE: SeriousEventPosture = {
  active: true,
  campus_wide_active: true,
  automation_suspended: true,
  episodes: [
    {
      mode_id: EP1_ID,
      activated_by: 'dean-rivera',
      reason: 'Utility vault smoke check in Halvorsen Hall',
      scope_zone: null,
      activated_at: '2026-12-19T11:30:00.000Z',
      ttl_minutes: 60,
      expires_at: '2026-12-19T12:30:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: CAMPUS_WIDE_SEAT,
}

const INACTIVE_POSTURE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: CAMPUS_WIDE_SEAT,
}

function holdsFixture(): CardHolds {
  return {
    card_id: CARD,
    overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' }],
    in_flight: [{ notice_id: NOTICE, audience_idx: 1, state: 'notice_active' }],
    open_tasks: [
      {
        task_id: TASK,
        kind: 'waiting_card',
        opened_at: '2026-12-19T10:00:00.000Z',
      },
    ],
    correction_holds: [],
    rest_holds: [],
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej })
  return { promise, resolve, reject }
}

function makeRect(left: number, top: number, width = 180, height = 44): DOMRect {
  return {
    x: left,
    y: top,
    left,
    top,
    width,
    height,
    right: left + width,
    bottom: top + height,
    toJSON: () => ({}),
  } as DOMRect
}

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string; children: React.ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

async function flushMicrotasks() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve()
  }
}

function holdButtonIn(container: HTMLElement, label: string): HTMLButtonElement {
  const btn = [...container.querySelectorAll('button.signhold')].find(
    (el) => el.textContent?.includes(label),
  ) as HTMLButtonElement | undefined
  expect(btn).toBeTruthy()
  return btn!
}

function typeReason(btn: HTMLElement, value: string) {
  const input = btn.closest('.escact')!.querySelector('input.reasonin') as HTMLInputElement
  fireEvent.change(input, { target: { value } })
}

async function mountHolds(postImpl: (url: string) => Promise<Response> = async () => jsonResponse({})) {
  const posts: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      posts.push(url)
      return postImpl(url)
    }
    return jsonResponse(holdsFixture())
  })
  const view = render(
    <SeatMemoryScope>
      <SeatDraftHarness seatHandle={SEAT.handle}>
        <main className="console">
          <Holds cardId={CARD} seat={SEAT} />
        </main>
      </SeatDraftHarness>
    </SeatMemoryScope>,
  )
  await screen.findByText('audience 0')
  return { ...view, posts }
}

async function mountSeriousEvent(
  postImpl: (url: string) => Promise<Response> = async () => jsonResponse(ACTIVE_POSTURE),
  initial: SeriousEventPosture = INACTIVE_POSTURE,
) {
  const posts: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      posts.push(url)
      return postImpl(url)
    }
    return jsonResponse(initial)
  })
  const view = render(
    <SeatMemoryScope>
      <SeatDraftHarness seatHandle={SEAT.handle}>
        <main className="console">
          <SeriousEvent seat={SEAT} reading now={FIXED_NOW} />
        </main>
      </SeatDraftHarness>
    </SeatMemoryScope>,
  )
  await screen.findByText(initial.active ? 'active' : 'inactive')
  return { ...view, posts }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 3671 — Holds.tsx hold timings, 450ms drain, shift/Back safety, and immediate 409/422 clear', () => {
  it('preserves HOLD_MS = 900ms verbatim', () => {
    expect(HOLDS_HOLD_MS).toBe(900)
    expect(SE_HOLD_MS).toBe(900)
  })

  it('drains cleanly over 450ms on genuine early release and never commits', async () => {
    const { container, posts, unmount } = await mountHolds()
    const btn = holdButtonIn(container, 'discharge the obligation')
    typeReason(btn, 'verified empty floor')

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    expect(btn.classList.contains('holding')).toBe(true)
    expect(btn.getAttribute('data-hold-state')).toBe('holding')

    act(() => { vi.advanceTimersByTime(HOLDS_HOLD_MS - 100) })
    fireEvent.pointerUp(btn, { button: 0, pointerId: 1 })

    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(true)
    expect(btn.getAttribute('data-hold-state')).toBe('draining')

    // Still draining at 400ms (must NOT snap early)
    act(() => { vi.advanceTimersByTime(DRAIN_MS - 50) })
    expect(btn.classList.contains('draining')).toBe(true)
    expect(btn.getAttribute('data-hold-state')).toBe('draining')

    // Completes drain cleanly at 450ms (+ next frame tick)
    act(() => { vi.advanceTimersByTime(100) })
    expect(btn.classList.contains('draining')).toBe(false)
    expect(btn.getAttribute('data-hold-state')).toBe('idle')

    await act(async () => {
      vi.advanceTimersByTime(HOLDS_HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    unmount()
    expect(vi.getTimerCount()).toBe(0)
  })

  it('ignores non-primary pointer buttons, contextmenu, and modifier+Space on Holds.tsx', async () => {
    const { container, posts } = await mountHolds()
    const btn = holdButtonIn(container, 'confirm the handoff')
    typeReason(btn, 'confirmed with desk')

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 2, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS + 50); await flushMicrotasks() })
    expect(posts).toEqual([])

    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(btn, { key: ' ', ...mod })
      await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS + 50); await flushMicrotasks() })
      fireEvent.keyUp(btn, { key: ' ' })
    }
    expect(posts).toEqual([])

    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.contextMenu(btn)
    expect(btn.classList.contains('draining')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS + 50); await flushMicrotasks() })
    expect(posts).toEqual([])
  })

  it('cancels with 450ms drain when a stationary touch target shifts > 4px, scrolls, resizes, or receives Back (popstate)', async () => {
    const { container, posts } = await mountHolds()
    const btn = holdButtonIn(container, 'answer the clock')
    typeReason(btn, 'checked building log')

    let rect = makeRect(100, 200)
    vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

    vi.useFakeTimers()

    // 1. <= 4px jitter/shift keeps holding and does not falsely cancel
    fireEvent.pointerDown(btn, { button: 0, pointerId: 7, clientX: 150, clientY: 220 })
    rect = makeRect(100, 204) // exactly 4px
    fireEvent.pointerMove(btn, { pointerId: 7, clientX: 150, clientY: 220 })
    expect(btn.classList.contains('holding')).toBe(true)

    // 2. > 4px stationary target shift cancels with 450ms drain and blocks commit
    rect = makeRect(100, 205) // 5px > 4px
    fireEvent.pointerMove(btn, { pointerId: 7, clientX: 150, clientY: 220 })
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(true)
    expect(btn.getAttribute('data-hold-state')).toBe('draining')
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
    expect(btn.getAttribute('data-hold-state')).toBe('idle')

    // 3. Unannounced layout shift caught at commit boundary never fires POST
    rect = makeRect(100, 200)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 8, clientX: 150, clientY: 220 })
    rect = makeRect(100, 212) // shifted 12px without pointermove
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
    expect(btn.classList.contains('draining')).toBe(true)
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })

    // 4. Scroll cancels safely with 450ms drain
    rect = makeRect(100, 200)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 9, clientX: 150, clientY: 220 })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(btn.classList.contains('draining')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 5. Resize cancels safely with 450ms drain
    fireEvent.pointerDown(btn, { button: 0, pointerId: 10, clientX: 150, clientY: 220 })
    act(() => { window.dispatchEvent(new Event('resize')) })
    expect(btn.classList.contains('draining')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 6. Browser Back (popstate) cancels safely with 450ms drain
    fireEvent.pointerDown(btn, { button: 0, pointerId: 11, clientX: 150, clientY: 220 })
    act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
    expect(btn.classList.contains('draining')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
  })

  it('cancels hold when ready becomes false mid-hold and never fires stale POST', async () => {
    const { container, posts } = await mountHolds()
    const btn = holdButtonIn(container, 'resolve the notice')
    const input = btn.closest('.escact')!.querySelector('input.reasonin') as HTMLInputElement
    fireEvent.change(input, { target: { value: 'initial reason' } })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(400) })
    fireEvent.change(input, { target: { value: '   ' } })

    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS + 50); await flushMicrotasks() })
    expect(posts).toEqual([])
  })

  it.each([
    [409, { detail: 'audience 0 was already discharged' }, 'audience 0 was already discharged'],
    [422, { detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 'the act was refused (422)'],
  ])('clears armed/draining state immediately (zero 450ms lag) on HTTP %i refusal and recovers cleanly', async (status, body, shown) => {
    const pending = deferred<Response>()
    const { container, posts } = await mountHolds(() => pending.promise)
    const btn = holdButtonIn(container, 'discharge the obligation')
    const input = btn.closest('.escact')!.querySelector('input.reasonin') as HTMLInputElement
    fireEvent.change(input, { target: { value: 'floor confirmed clear' } })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toHaveLength(1)

    // Holding state is already cleared on commit (never stuck draining)
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(false)

    // Resolve server refusal — state flips to 'refused' IMMEDIATELY with 0ms advance!
    await act(async () => {
      pending.resolve(jsonResponse(body, status))
      await flushMicrotasks()
    })
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(false)
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    expect(btn.getAttribute('data-refusal-status')).toBe(String(status))
    const refusalEl = container.querySelector('.escact .refused[role="status"]')
    expect(refusalEl?.textContent).toBe(shown)
    expect(refusalEl?.textContent).not.toContain('[object Object]')

    // Duplicate press while sending already blocked; editing reason recovers cleanly to idle
    fireEvent.change(input, { target: { value: 'updated floor confirmation' } })
    expect(container.querySelector('.escact .refused[role="status"]')).toBeNull()
    expect(btn.getAttribute('data-hold-state')).toBe('idle')
    expect(btn.disabled).toBe(false)
    expect(posts).toHaveLength(1)
  })

  it('interrupts an active 450ms drain immediately (0ms lag) when a 409 refusal lands in seat memory, and handles touchCancel / visibilitychange / pagehide / ResizeObserver shift', async () => {
    let storeRef: ReturnType<typeof useSeatMemory> | null = null
    function Probe({ children }: { children: React.ReactNode }) {
      const store = useSeatMemory(SEAT.handle)
      storeRef = store
      return <Drafts.Provider value={store}>{children}</Drafts.Provider>
    }
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return jsonResponse({})
      }
      return jsonResponse(holdsFixture())
    })

    const origRO = globalThis.ResizeObserver
    let roCallback: ResizeObserverCallback | null = null
    class FakeResizeObserver {
      constructor(cb: ResizeObserverCallback) { roCallback = cb }
      observe() {}
      disconnect() { roCallback = null }
      unobserve() {}
    }
    globalThis.ResizeObserver = FakeResizeObserver as unknown as typeof ResizeObserver

    try {
      const { container } = render(
        <SeatMemoryScope>
          <Probe>
            <main className="console">
              <Holds cardId={CARD} seat={SEAT} />
            </main>
          </Probe>
        </SeatMemoryScope>,
      )
      await screen.findByText('audience 0')
      const btn = holdButtonIn(container, 'discharge the obligation')
      typeReason(btn, 'verified empty floor')
      let rect = makeRect(100, 200)
      vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

      vi.useFakeTimers()

      // 1. Mid-drain 409 refusal cancels the 450ms drain IMMEDIATELY (0ms advance!)
      fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.pointerUp(btn, { button: 0, pointerId: 1 })
      expect(btn.classList.contains('draining')).toBe(true)
      expect(btn.getAttribute('data-hold-state')).toBe('draining')

      act(() => {
        storeRef!.setRefusal(`/api/console/cards/${CARD}/audiences/0/discharge`, 'already discharged (409)')
      })
      expect(btn.classList.contains('draining')).toBe(false)
      expect(btn.getAttribute('data-hold-state')).toBe('refused')
      expect(vi.getTimerCount()).toBe(0)

      // 2. ResizeObserver target shift > 4px cancels safely with 450ms drain
      fireEvent.pointerDown(btn, { button: 0, pointerId: 2 })
      rect = makeRect(100, 208)
      act(() => { roCallback?.([], {} as ResizeObserver) })
      expect(btn.classList.contains('draining')).toBe(true)
      act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })

      // 3. touchMove > 4px target shift & touchCancel cancel safely
      rect = makeRect(100, 200)
      fireEvent.pointerDown(btn, { button: 0, pointerId: 3 })
      rect = makeRect(100, 209)
      fireEvent.touchMove(btn)
      expect(btn.classList.contains('draining')).toBe(true)
      act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })

      rect = makeRect(100, 200)
      fireEvent.pointerDown(btn, { button: 0, pointerId: 4 })
      fireEvent.touchCancel(btn)
      expect(btn.classList.contains('draining')).toBe(true)
      act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })

      // 4. pagehide and hidden tab cancel immediately with zero dangling timers
      fireEvent.pointerDown(btn, { button: 0, pointerId: 5 })
      act(() => { window.dispatchEvent(new Event('pagehide')) })
      expect(btn.getAttribute('data-hold-state')).toBe('idle')
      expect(vi.getTimerCount()).toBe(0)

      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      fireEvent.pointerDown(btn, { button: 0, pointerId: 6 })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      expect(btn.getAttribute('data-hold-state')).toBe('idle')
      expect(vi.getTimerCount()).toBe(0)
      Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })

      await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
      expect(posts).toEqual([])
    } finally {
      globalThis.ResizeObserver = origRO
    }
  })
})

describe('issue 3671 — SeriousEvent.tsx 450ms drain, shifted-touch/Back safety, and immediate 409/422 clear', () => {
  it('drains cleanly over 450ms on early release and cancels safely on > 4px shift/scroll/resize/popstate without opening .confirmstep', async () => {
    const { posts, unmount } = await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Testing shift and drain safety' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    let rect = makeRect(80, 160)
    vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

    vi.useFakeTimers()

    // Early release drains over 450ms
    expect(vi.getTimerCount(), 'before pointerDown 1').toBe(0)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1, clientX: 120, clientY: 180 })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerUp(btn, { button: 0, pointerId: 1, clientX: 120, clientY: 180 })
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(true)
    expect(btn.getAttribute('data-hold-state')).toBe('draining')

    act(() => { vi.advanceTimersByTime(DRAIN_MS - 50) })
    expect(btn.classList.contains('draining')).toBe(true)
    act(() => { vi.advanceTimersByTime(100) })
    expect(btn.classList.contains('draining')).toBe(false)
    expect(btn.getAttribute('data-hold-state')).toBe('idle')
    expect(vi.getTimerCount(), 'after drain 1').toBe(0)

    // Stationary touch shifted > 4px cancels AND swallows synthetic click (no accidental .confirmstep!)
    rect = makeRect(80, 160)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 2, clientX: 120, clientY: 180 })
    rect = makeRect(80, 166) // 6px shift > 4px
    fireEvent.pointerMove(btn, { pointerId: 2, clientX: 120, clientY: 180 })
    fireEvent.click(btn)
    expect(btn.classList.contains('draining')).toBe(true)
    expect(screen.queryByRole('group')).toBeNull()
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
    expect(vi.getTimerCount(), 'after shift drain').toBe(0)

    // Back (popstate) closes an armed .confirmstep so returning never lands on a stale confirm dialog
    fireEvent.click(btn)
    expect(screen.getByRole('group')).toBeTruthy()
    act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
    expect(screen.queryByRole('group')).toBeNull()
    expect(posts).toEqual([])

    // Flush jsdom SelectionImpl._associateRange setTimeout(0) scheduled by .focus()
    act(() => { vi.advanceTimersByTime(0) })
    unmount()
    expect(vi.getTimerCount()).toBe(0)
  })

  it('clears armed/draining state and .confirmstep immediately (zero 450ms lag) on HTTP 422 and 409 refusals', async () => {
    const pending422 = deferred<Response>()
    const { posts } = await mountSeriousEvent(() => pending422.promise)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    const reasonIn = screen.getByLabelText(/why serious-event mode is needed/i)
    fireEvent.change(reasonIn, { target: { value: 'Checking immediate 422 clear' } })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.click(btn)
    const confirmBtn = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    fireEvent.click(confirmBtn)
    expect(posts).toHaveLength(1)

    // Settle 422 immediately with zero timer advancement
    await act(async () => {
      pending422.resolve(jsonResponse({ detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 422))
      await flushMicrotasks()
    })
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(false)
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    expect(btn.getAttribute('data-refusal-status')).toBe('422')
    expect(screen.queryByRole('group')).toBeNull()
    expect(screen.getByRole('status').textContent).toContain('422')
    expect(document.body.textContent).not.toContain('[object Object]')

    // Edit reason -> clears refusal state cleanly back to idle
    fireEvent.change(reasonIn, { target: { value: 'Corrected reason after 422' } })
    expect(btn.getAttribute('data-hold-state')).toBe('idle')
  })

  it('clears an active 450ms drain immediately on HTTP 409 refusal with zero artificial lag and triggers fresh GET', async () => {
    const pending409 = deferred<Response>()
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return Promise.resolve(jsonResponse(INACTIVE_POSTURE))
      }
      if (init?.method === 'POST') return pending409.promise
      throw new Error(`unexpected ${url}`)
    })

    render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <SeriousEvent seat={SEAT} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('inactive')
    expect(getCount).toBe(1)

    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking immediate 409 clear' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(SE_HOLD_MS); await flushMicrotasks() })

    await act(async () => {
      pending409.resolve(jsonResponse({ detail: 'campus-wide episode already active' }, 409))
      await flushMicrotasks()
    })

    expect(getCount).toBe(2)
    expect(screen.getByRole('status').textContent).toBe('campus-wide episode already active')
    // Query the live button after the 409 posture refresh remounts ActivateForm
    const liveBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })
    expect(liveBtn.classList.contains('holding')).toBe(false)
    expect(liveBtn.classList.contains('draining')).toBe(false)
    expect(liveBtn.getAttribute('data-hold-state')).toBe('refused')
    expect(liveBtn.getAttribute('data-refusal-status')).toBe('409')
    expect(screen.queryByRole('group')).toBeNull()
  })

  it('clears RenewForm armed state immediately on HTTP 422 and closes cleanly on HTTP 409 without duplicate POSTs', async () => {
    const replies = [
      jsonResponse({ detail: [{ loc: ['body', 'reason'], msg: 'too short' }] }, 422),
      jsonResponse({ detail: 'renewal cap reached' }, 409),
    ]
    const { posts } = await mountSeriousEvent(async () => replies.shift()!, ACTIVE_POSTURE)

    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Continuing utility response' },
    })
    const renewBtn = screen.getByRole('button', { name: /hold to renew serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.click(renewBtn)
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await act(async () => { await flushMicrotasks() })
    expect(posts).toHaveLength(1)
    expect(renewBtn.getAttribute('data-hold-state')).toBe('refused')
    expect(renewBtn.getAttribute('data-refusal-status')).toBe('422')
    expect(screen.queryByRole('group')).toBeNull()
    expect(screen.getByRole('status').textContent).toContain('422')

    fireEvent.click(renewBtn)
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await act(async () => { await flushMicrotasks() })
    expect(posts).toHaveLength(2)
    expect(screen.queryByRole('group')).toBeNull()
    expect(screen.getByRole('status').textContent).toBe('renewal cap reached')
  })

  it('PROBE-1: fast non-remounting 422 refusal while pointer is held does not pop open .confirmstep on release', async () => {
    const pending422 = deferred<Response>()
    await mountSeriousEvent(() => pending422.promise)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking held.current on 422' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    await act(async () => { vi.advanceTimersByTime(SE_HOLD_MS); await flushMicrotasks() })
    await act(async () => {
      pending422.resolve(jsonResponse({ detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 422))
      await flushMicrotasks()
    })
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    // User now releases pointer and browser fires trailing synthetic click
    fireEvent.pointerUp(btn, { button: 0, pointerId: 1 })
    fireEvent.click(btn)
    expect(screen.queryByRole('group')).toBeNull()
    // Next deliberate click opens .confirmstep cleanly
    fireEvent.click(btn)
    expect(screen.getByRole('group')).toBeTruthy()
  })

  it('PROBE-2: pointerLeave or blur after > 4px shift cancellation does not wipe click suppression', async () => {
    await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking suppressClick persistence' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })
    let rect = makeRect(80, 160)
    vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

    vi.useFakeTimers()
    // Leg A: shift > 4px then pointerLeave then synthetic click -> must stay suppressed
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    rect = makeRect(80, 170)
    fireEvent.pointerMove(btn, { pointerId: 1 })
    expect(btn.classList.contains('draining')).toBe(true)
    fireEvent.pointerLeave(btn, { pointerId: 1 })
    fireEvent.click(btn)
    expect(screen.queryByRole('group')).toBeNull()

    // Leg B: contextMenu then blur then synthetic click -> must stay suppressed
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })
    rect = makeRect(80, 160)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 2 })
    fireEvent.contextMenu(btn)
    fireEvent.blur(btn)
    fireEvent.click(btn)
    expect(screen.queryByRole('group')).toBeNull()
  })

  it('PROBE-3: pagehide and hidden tab cancel an active 450ms drain immediately on Holds.tsx and SeriousEvent.tsx', async () => {
    // Holds.tsx leg
    const holdsView = await mountHolds()
    const holdsBtn = holdButtonIn(holdsView.container, 'discharge the obligation')
    typeReason(holdsBtn, 'verified empty floor')

    vi.useFakeTimers()
    fireEvent.pointerDown(holdsBtn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(200) })
    fireEvent.pointerUp(holdsBtn, { button: 0, pointerId: 1 })
    expect(holdsBtn.getAttribute('data-hold-state')).toBe('draining')
    act(() => { window.dispatchEvent(new Event('pagehide')) })
    expect(holdsBtn.getAttribute('data-hold-state')).toBe('idle')
    expect(vi.getTimerCount()).toBe(0)

    fireEvent.pointerDown(holdsBtn, { button: 0, pointerId: 2 })
    act(() => { vi.advanceTimersByTime(200) })
    fireEvent.pointerUp(holdsBtn, { button: 0, pointerId: 2 })
    expect(holdsBtn.getAttribute('data-hold-state')).toBe('draining')
    Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
    act(() => { document.dispatchEvent(new Event('visibilitychange')) })
    expect(holdsBtn.getAttribute('data-hold-state')).toBe('idle')
    expect(vi.getTimerCount()).toBe(0)
    Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
    holdsView.unmount()

    vi.useRealTimers()
    vi.restoreAllMocks()

    // SeriousEvent.tsx leg
    await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking draining pagehide' },
    })
    const seBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })
    let rect = makeRect(80, 160)
    vi.spyOn(seBtn, 'getBoundingClientRect').mockImplementation(() => rect)

    vi.useFakeTimers()
    fireEvent.pointerDown(seBtn, { button: 0, pointerId: 3 })
    rect = makeRect(80, 170)
    fireEvent.pointerMove(seBtn, { pointerId: 3 })
    expect(seBtn.getAttribute('data-hold-state')).toBe('draining')
    act(() => { window.dispatchEvent(new Event('pagehide')) })
    expect(seBtn.getAttribute('data-hold-state')).toBe('idle')
    expect(vi.getTimerCount()).toBe(0)
    // pagehide also cleared suppressClick so returning user's bare click works
    fireEvent.click(seBtn)
    expect(screen.getByRole('group')).toBeTruthy()
  })

  it('PROBE-4: foreign pointerCancel and stray pointerLeave during Space hold do not cancel the active hold', async () => {
    const { posts } = await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking pointer isolation' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    // Foreign pointerCancel (pointerId 99 while holding pointerId 1) must be ignored
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerCancel(btn, { pointerId: 99 })
    expect(btn.getAttribute('data-hold-state')).toBe('holding')
    fireEvent.pointerUp(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })

    // Stray pointerLeave during Space-hold must be ignored and allow full 900ms Space commit
    fireEvent.keyDown(btn, { key: ' ' })
    act(() => { vi.advanceTimersByTime(400) })
    fireEvent.pointerLeave(btn, { pointerId: 5 })
    expect(btn.getAttribute('data-hold-state')).toBe('holding')
    await act(async () => { vi.advanceTimersByTime(SE_HOLD_MS); await flushMicrotasks() })
    expect(posts).toHaveLength(1)
  })

  it('PROBE-5: idle contextMenu does not swallow the next assistive bare click', async () => {
    await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking idle contextmenu' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    expect(btn.getAttribute('data-hold-state')).toBe('idle')
    fireEvent.contextMenu(btn)
    fireEvent.click(btn)
    expect(screen.getByRole('group')).toBeTruthy()
  })

  it('PROBE-6: Enter pressed mid-hold cancels the hold synchronously so HOLD_MS never races to fire POST', async () => {
    const { posts } = await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking Enter mid-hold race' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(SE_HOLD_MS - 1) })
    fireEvent.keyDown(btn, { key: 'Enter' })
    expect(screen.getByRole('group')).toBeTruthy()
    await act(async () => { vi.advanceTimersByTime(50); await flushMicrotasks() })
    expect(posts).toEqual([])
  })

  it('PROBE-7: SeriousEvent interrupts an active 450ms drain immediately (0ms lag) when a refusal lands in seat memory', async () => {
    let storeRef: ReturnType<typeof useSeatMemory> | null = null
    function Probe({ children }: { children: React.ReactNode }) {
      const store = useSeatMemory(SEAT.handle)
      storeRef = store
      return <Drafts.Provider value={store}>{children}</Drafts.Provider>
    }
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return jsonResponse(ACTIVE_POSTURE)
      return jsonResponse(ACTIVE_POSTURE)
    })

    render(
      <SeatMemoryScope>
        <Probe>
          <main className="console">
            <SeriousEvent seat={SEAT} reading now={FIXED_NOW} />
          </main>
        </Probe>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Checking seat memory refusal mid-drain' },
    })
    const renewBtn = screen.getByRole('button', { name: /hold to renew serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(renewBtn, { button: 0, pointerId: 1 })
    act(() => { vi.advanceTimersByTime(200) })
    fireEvent.pointerUp(renewBtn, { button: 0, pointerId: 1 })
    expect(renewBtn.getAttribute('data-hold-state')).toBe('draining')

    act(() => {
      storeRef!.setRefusal(`/api/console/send-posture/serious-event/${encodeURIComponent(EP1_ID)}/renew`, 'renewal cap reached')
    })
    expect(renewBtn.classList.contains('draining')).toBe(false)
    expect(renewBtn.getAttribute('data-hold-state')).toBe('refused')
    expect(vi.getTimerCount()).toBe(0)
  })

  it('C1: ActivateForm network refusal (status === 0) sets data-hold-state="refused" immediately with absent data-refusal-status and clears on edit', async () => {
    const first = deferred<Response>()
    const second = deferred<Response>()
    const queue = [first.promise, second.promise]
    const { posts } = await mountSeriousEvent(() => queue.shift()!)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    const reasonIn = screen.getByLabelText(/why serious-event mode is needed/i)
    fireEvent.change(reasonIn, { target: { value: 'Checking network failure refusal signal' } })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.click(btn)
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(posts).toHaveLength(1)

    await act(async () => {
      first.reject(new TypeError('Failed to fetch'))
      await flushMicrotasks()
    })
    expect(btn.classList.contains('holding')).toBe(false)
    expect(btn.classList.contains('draining')).toBe(false)
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    expect(btn.getAttribute('data-refusal-status')).toBeNull()
    expect(screen.queryByRole('group')).toBeNull()
    expect(screen.getByRole('status').textContent).toContain('Failed to fetch')

    // Editing clears refusal state cleanly back to idle
    fireEvent.change(reasonIn, { target: { value: 'Retrying after network failure' } })
    expect(btn.getAttribute('data-hold-state')).toBe('idle')
    expect(screen.queryByRole('status')).toBeNull()

    // Fresh deliberate gesture after network refusal also transitions back to refused on repeat status === 0
    fireEvent.click(btn)
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(posts).toHaveLength(2)
    await act(async () => {
      second.reject(new TypeError('Failed to fetch'))
      await flushMicrotasks()
    })
    expect(btn.getAttribute('data-hold-state')).toBe('refused')
    expect(btn.getAttribute('data-refusal-status')).toBeNull()
  })

  it.each([
    ['scroll', () => { window.dispatchEvent(new Event('scroll')) }],
    ['popstate', () => { window.dispatchEvent(new PopStateEvent('popstate')) }],
    ['pointercancel', (btn: HTMLElement) => { fireEvent.pointerCancel(btn, { pointerId: 1 }) }],
    ['touchcancel', (btn: HTMLElement) => { fireEvent.touchCancel(btn) }],
    ['contextmenu', (btn: HTMLElement) => { fireEvent.contextMenu(btn) }],
  ])('C2: clears suppressClick when the 450ms drain completes after %s so a subsequent bare assistive click works', async (_name, cancel) => {
    const { posts } = await mountSeriousEvent()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking suppressClick reset after drain' },
    })
    const btn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()

    // During active drain, a trailing synthetic click is still suppressed
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    expect(btn.getAttribute('data-hold-state')).toBe('holding')
    act(() => { cancel(btn) })
    expect(btn.getAttribute('data-hold-state')).toBe('draining')
    fireEvent.click(btn)
    expect(screen.queryByRole('group')).toBeNull()
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })
    expect(btn.getAttribute('data-hold-state')).toBe('idle')

    // After cancellation with NO trailing browser click finishes draining to idle,
    // a subsequent bare assistive click must NOT be swallowed
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1 })
    expect(btn.getAttribute('data-hold-state')).toBe('holding')
    act(() => { cancel(btn) })
    expect(btn.getAttribute('data-hold-state')).toBe('draining')
    act(() => { vi.advanceTimersByTime(DRAIN_MS + 50) })
    expect(btn.getAttribute('data-hold-state')).toBe('idle')

    fireEvent.click(btn)
    expect(screen.getByRole('group')).toBeTruthy()
    expect(posts).toEqual([])
  })
})
