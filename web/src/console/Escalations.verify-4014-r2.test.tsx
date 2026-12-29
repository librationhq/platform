// Independent Round-2 verification suite for PR 4014 (Escalations.tsx at 8a15a6b8).
// Fictional handles, refs, and UUIDs only.
import { act, cleanup, fireEvent, render, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, HOLD_MS, type Escalation, type Seat } from './Escalations'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const SEAT: Seat = { handle: 'fictional-desk', display_name: 'Fictional Desk' }

function makeRow(id: number, ref: string): Escalation {
  return {
    task_id: `50142000-0000-4000-8000-00000000000${id}`,
    member_ref: ref,
    notice_id: `50142000-0000-4000-8000-00000000a00${id}`,
    reason: 'channel_failed',
    high_need: id === 1,
    opened_at: '2026-12-29T09:00:00Z',
    notice_owner_ref: 'fictional-owner',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    holding_id: `50142000-0000-4000-8000-00000000b00${id}`,
    held_by: SEAT.handle,
    holder_basis: 'card_assignee',
    held_since: '2026-12-29T10:00:00Z',
    ack_due: null,
  }
}

const ROW_1 = makeRow(1, 'fictional-alpha')
const ROW_2 = makeRow(2, 'fictional-beta')

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

async function tick(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

function SeatHost({ seat, children }: { seat: Seat | null; children: React.ReactNode }) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={drafts}>
      <main className="console">{children}</main>
    </Drafts.Provider>
  )
}

async function setupTwoRows(fakeRaf = true) {
  vi.useFakeTimers({
    toFake: fakeRaf
      ? ['Date', 'setTimeout', 'clearTimeout', 'requestAnimationFrame', 'cancelAnimationFrame']
      : ['Date', 'setTimeout', 'clearTimeout'],
  })
  const posts: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      posts.push({ url, body: JSON.parse(String(init.body)) })
      return new Response(JSON.stringify({ detail: 'Fictional refusal.' }), { status: 409 })
    }
    return new Response(JSON.stringify({ escalations: [ROW_1, ROW_2] }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    })
  })

  const view = render(
    <SeatMemoryScope>
      <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
    </SeatMemoryScope>,
  )
  await act(async () => {})

  const rows = view.container.querySelectorAll('.esc')
  const row1El = rows[0] as HTMLElement
  const row2El = rows[1] as HTMLElement
  const f1 = row1El.querySelector('.reasonin') as HTMLInputElement
  const b1 = row1El.querySelector('.signhold') as HTMLButtonElement
  const f2 = row2El.querySelector('.reasonin') as HTMLInputElement
  const b2 = row2El.querySelector('.signhold') as HTMLButtonElement

  fireEvent.change(f1, { target: { value: 'Reached alpha at desk.' } })
  fireEvent.change(f2, { target: { value: 'Reached beta at desk.' } })

  return { view, row1El, row2El, f1, b1, f2, b2, posts }
}

describe('PR 4014 R2 cure verification for Round-1 Findings 1-3', () => {
  it.each(['touch', 'mouse', 'pen'] as const)(
    'FINDING-1 rendered-frame companion (%s): DOM layout shift off stationary contact cancels on rendered frame and never commits after snapping back',
    async (pointerType) => {
      const { b2, posts } = await setupTwoRows(true)
      const rect = vi.spyOn(b2, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 350, 200, 60))

      fireEvent(b2, new PointerEvent('pointerdown', {
        bubbles: true, pointerType, pointerId: pointerType === 'mouse' ? 1 : 7, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 360,
      }))
      expect(b2.classList.contains('holding')).toBe(true)

      await tick(300)
      rect.mockReturnValue(new DOMRect(120, 420, 200, 60))
      await tick(300)
      expect(b2.classList.contains('holding')).toBe(false)

      rect.mockReturnValue(new DOMRect(120, 350, 200, 60))
      await tick(400)
      expect(posts).toHaveLength(0)
    },
  )

  it.each([
    ['mouse', 'Escape'],
    ['pen', 'Escape'],
    ['mouse', 'overlapping Space on another row'],
    ['mouse', 'window blur'],
    ['pen', 'visibilitychange'],
  ] as const)(
    'FINDING-2 cure: interrupted %s hold (%s) does not open confirmstep on release, and fresh tap works after',
    async (pointerType, cause) => {
      const { b1, b2, row1El, posts } = await setupTwoRows(true)
      vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
      act(() => { b2.focus() })

      const pid = pointerType === 'mouse' ? 1 : 9
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(300)
      expect(b1.classList.contains('holding')).toBe(true)

      if (cause === 'Escape') {
        fireEvent.keyDown(document.body, { key: 'Escape' })
      } else if (cause === 'overlapping Space on another row') {
        fireEvent.keyDown(b2, { key: ' ', code: 'Space' })
      } else if (cause === 'window blur') {
        act(() => { window.dispatchEvent(new FocusEvent('blur')) })
      } else {
        const hidden = vi.spyOn(document, 'hidden', 'get').mockReturnValue(true)
        const state = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
        fireEvent(document, new Event('visibilitychange', { bubbles: true }))
        hidden.mockReturnValue(false)
        state.mockReturnValue('visible')
        fireEvent(document, new Event('visibilitychange', { bubbles: true }))
      }
      expect(b1.classList.contains('holding')).toBe(false)

      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      fireEvent(b1, new PointerEvent('click', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: false,
        button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
      }))

      expect(posts).toHaveLength(0)
      expect(row1El.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(b2)

      // Fresh tap still opens review cleanly
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(50)
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      fireEvent(b1, new PointerEvent('click', {
        bubbles: true, pointerType, pointerId: pid, isPrimary: false,
        button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
      }))
      expect(row1El.querySelector('.confirmstep')).not.toBeNull()
    },
  )

  it.each(['reused pointerId', 'touch-origin MouseEvent without pointerId'] as const)(
    'FINDING-3 cure: stale touch press does not swallow genuine Row-1 tap when Row 2 is holding (%s)',
    async (clickShape) => {
      const { b1, b2, row1El, posts } = await setupTwoRows(true)
      vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))

      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(100)
      fireEvent.keyDown(b1, { key: 'Escape' })
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))

      await tick(50)
      act(() => { b2.focus() })
      fireEvent.keyDown(b2, { key: ' ', code: 'Space' })
      expect(b2.classList.contains('holding')).toBe(true)

      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      expect(b2.classList.contains('holding')).toBe(false)
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      if (clickShape === 'reused pointerId') {
        fireEvent(b1, new PointerEvent('click', {
          bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: false,
          button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
        }))
      } else {
        const click = new MouseEvent('click', {
          bubbles: true, button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
        })
        Object.defineProperty(click, 'sourceCapabilities', { value: { firesTouchEvents: true } })
        fireEvent(b1, click)
      }

      expect(posts).toHaveLength(0)
      expect(row1El.querySelector('.confirmstep')).not.toBeNull()
    },
  )
})

describe('PR 4014 R2 new diff edge probes', () => {
  it('elementFromPoint: child <small> keeps hold alive; occluding overlay cancels hold and blocks allowTap; null cancels hold', async () => {
    const { b1, row1El, posts } = await setupTwoRows(true)
    vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
    const small = b1.querySelector('small') as HTMLElement
    const overlay = document.createElement('div')
    document.body.appendChild(overlay)

    const origEfp = document.elementFromPoint
    let hit: Element | null = small
    Object.defineProperty(document, 'elementFromPoint', {
      configurable: true,
      writable: true,
      value: () => hit,
    })

    try {
      // 1. Child <small> inside button keeps hold alive and commits
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 11, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(HOLD_MS)
      expect(posts).toHaveLength(1)
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType: 'touch', pointerId: 11, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      fireEvent(b1, new PointerEvent('click', {
        bubbles: true, pointerType: 'touch', pointerId: 11, isPrimary: false,
        button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
      }))
      expect(row1El.querySelector('.confirmstep')).toBeNull()

      // 2. Occluding overlay without moving bounds cancels hold on rendered frame
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 12, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(200)
      hit = overlay
      await tick(100)
      expect(b1.classList.contains('holding')).toBe(false)
      hit = small
      await tick(700)
      expect(posts).toHaveLength(1)
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType: 'touch', pointerId: 12, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      fireEvent(b1, new PointerEvent('click', {
        bubbles: true, pointerType: 'touch', pointerId: 12, isPrimary: false,
        button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
      }))
      expect(row1El.querySelector('.confirmstep')).toBeNull()

      // 3. Occluding overlay during short lift blocks allowTap -> no confirmstep
      hit = small
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 13, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      hit = overlay
      fireEvent(b1, new PointerEvent('pointerup', {
        bubbles: true, pointerType: 'touch', pointerId: 13, isPrimary: true,
        button: 0, buttons: 0, clientX: 180, clientY: 180,
      }))
      fireEvent(b1, new PointerEvent('click', {
        bubbles: true, pointerType: 'touch', pointerId: 13, isPrimary: false,
        button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
      }))
      expect(row1El.querySelector('.confirmstep')).toBeNull()

      // 4. elementFromPoint returning null cancels hold
      hit = small
      fireEvent(b1, new PointerEvent('pointerdown', {
        bubbles: true, pointerType: 'touch', pointerId: 14, isPrimary: true,
        button: 0, buttons: 1, clientX: 180, clientY: 180,
      }))
      await tick(200)
      hit = null
      await tick(100)
      expect(b1.classList.contains('holding')).toBe(false)
      await tick(700)
      expect(posts).toHaveLength(1)
    } finally {
      Object.defineProperty(document, 'elementFromPoint', {
        configurable: true,
        writable: true,
        value: origEfp,
      })
      overlay.remove()
    }
  })

  it('presses Map: overlapping mouse+touch, ctrlKey/non-primary preservation, and consumeTrailingClick (0,0)/assistive guards', async () => {
    const { b1, row1El, posts } = await setupTwoRows(true)
    vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))

    // Start mouse hold, interrupt with Escape, lift mouse -> pending mouse lift at (180, 180)
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'mouse', pointerId: 1, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(100)
    fireEvent.keyDown(b1, { key: 'Escape' })
    fireEvent(b1, new PointerEvent('pointerup', {
      bubbles: true, pointerType: 'mouse', pointerId: 1, isPrimary: true,
      button: 0, buttons: 0, clientX: 180, clientY: 180,
    }))

    // ctrlKey mouse down must NOT delete pending mouse lift
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'mouse', pointerId: 1, isPrimary: true,
      button: 0, buttons: 1, ctrlKey: true, clientX: 180, clientY: 180,
    }))

    // Bare assistive click at (0, 0) without pointerType/pointerId must NOT be swallowed
    fireEvent(b1, new MouseEvent('click', {
      bubbles: true, button: 0, buttons: 0, detail: 0, clientX: 0, clientY: 0,
    }))
    expect(row1El.querySelector('.confirmstep')).not.toBeNull()
    fireEvent.keyDown(row1El.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(row1El.querySelector('.confirmstep')).toBeNull()

    // Legacy mouse click at real lift location (180, 180) within 450 ms IS consumed
    fireEvent(b1, new MouseEvent('click', {
      bubbles: true, button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
    }))
    expect(row1El.querySelector('.confirmstep')).toBeNull()

    // Non-primary touch must NOT clear an interrupted primary touch press
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 21, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(100)
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 22, isPrimary: false,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    expect(b1.classList.contains('holding')).toBe(false)
    fireEvent(b1, new PointerEvent('pointerup', {
      bubbles: true, pointerType: 'touch', pointerId: 21, isPrimary: true,
      button: 0, buttons: 0, clientX: 180, clientY: 180,
    }))
    fireEvent(b1, new PointerEvent('click', {
      bubbles: true, pointerType: 'touch', pointerId: 21, isPrimary: false,
      button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
    }))
    expect(row1El.querySelector('.confirmstep')).toBeNull()
    expect(posts).toHaveLength(0)
  })

  it('requestAnimationFrame lifecycle: cancels cleanly on stop, commit, and unmount with zero runaway frames', async () => {
    const { b1, view, posts } = await setupTwoRows(true)
    vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))

    const rafSpy = vi.spyOn(globalThis, 'requestAnimationFrame')
    const cafSpy = vi.spyOn(globalThis, 'cancelAnimationFrame')

    // 1. Escape stop cancels rAF cleanly
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 31, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(100)
    const rafBeforeStop = rafSpy.mock.calls.length
    expect(rafBeforeStop).toBeGreaterThan(0)
    fireEvent.keyDown(b1, { key: 'Escape' })
    expect(cafSpy).toHaveBeenCalled()
    const rafAtStop = rafSpy.mock.calls.length
    await tick(2000)
    expect(rafSpy.mock.calls.length).toBe(rafAtStop)

    // 2. Commit cancels rAF cleanly
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 32, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(HOLD_MS)
    expect(posts).toHaveLength(1)
    const rafAtCommit = rafSpy.mock.calls.length
    await tick(2000)
    expect(rafSpy.mock.calls.length).toBe(rafAtCommit)

    // 3. Unmount during active hold cancels rAF cleanly
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 33, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(100)
    view.unmount()
    const rafAtUnmount = rafSpy.mock.calls.length
    await tick(2000)
    expect(rafSpy.mock.calls.length).toBe(rafAtUnmount)
  })

  it('Space hold respects document.hidden at expiry and subsequent genuine activations all work', async () => {
    const { b1, row1El, posts } = await setupTwoRows(true)
    vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
    act(() => { b1.focus() })

    // Document hidden without visibilitychange event still aborts Space commit
    const hidden = vi.spyOn(document, 'hidden', 'get').mockReturnValue(false)
    fireEvent.keyDown(b1, { key: ' ', code: 'Space' })
    await tick(500)
    hidden.mockReturnValue(true)
    await tick(500)
    expect(posts).toHaveLength(0)
    fireEvent.keyUp(b1, { key: ' ', code: 'Space' })
    hidden.mockReturnValue(false)

    // Subsequent genuine Space 900 ms hold commits
    fireEvent.keyDown(b1, { key: ' ', code: 'Space' })
    await tick(HOLD_MS)
    expect(posts).toHaveLength(1)
    fireEvent.keyUp(b1, { key: ' ', code: 'Space' })

    // Subsequent genuine Enter -> Confirm commits
    fireEvent.keyDown(b1, { key: 'Enter' })
    const confirmBtn = within(row1El.querySelector('.confirmstep') as HTMLElement)
      .getByRole('button', { name: /Confirm: close the last inch/ })
    await act(async () => { fireEvent.click(confirmBtn) })
    expect(posts).toHaveLength(2)
  })
})
