// Independent Round-1 verification tests for PR 4014 (Escalations.tsx).
// Fictional handles, refs, and UUIDs only.
import { act, cleanup, fireEvent, render, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, HOLD_MS, type Escalation, type Seat } from './Escalations'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const SEAT: Seat = { handle: 'fictional-desk', display_name: 'Fictional Desk' }

function makeRow(id: number, ref: string): Escalation {
  return {
    task_id: `50140000-0000-4000-8000-00000000000${id}`,
    member_ref: ref,
    notice_id: `50140000-0000-4000-8000-00000000a00${id}`,
    reason: 'channel_failed',
    high_need: id === 1,
    opened_at: '2026-12-29T09:00:00Z',
    notice_owner_ref: 'fictional-owner',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    holding_id: `50140000-0000-4000-8000-00000000b00${id}`,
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

async function setupTwoRows() {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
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

describe('PR 4014 R1 blocking defects', () => {
  it('FINDING-1: DOM layout shift moving Close off a stationary touch and back before 900 ms must cancel the hold and never commit', async () => {
    const { b2, posts } = await setupTwoRows()
    const rect = vi.spyOn(b2, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 350, 200, 60))

    fireEvent(b2, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 360,
    }))
    expect(b2.classList.contains('holding')).toBe(true)

    // At 300 ms a sibling row expands (DOM layout shift with no scroll/resize/pointermove),
    // moving Close completely off the stationary finger at y=360.
    await tick(300)
    rect.mockReturnValue(new DOMRect(120, 420, 200, 60))
    await tick(300)

    // At 600 ms the sibling row collapses back before 900 ms.
    rect.mockReturnValue(new DOMRect(120, 350, 200, 60))
    await tick(400)

    expect(posts).toHaveLength(0)
  })

  it.each([
    ['mouse', 'Escape'],
    ['pen', 'Escape'],
    ['mouse', 'overlapping Space on another row'],
  ] as const)('FINDING-2: interrupted %s hold (%s) must not open confirmstep on release', async (pointerType, cause) => {
    const { b1, b2, row1El, posts } = await setupTwoRows()
    act(() => { b2.focus() })

    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType, pointerId: 1, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(300)
    expect(b1.classList.contains('holding')).toBe(true)

    if (cause === 'Escape') {
      fireEvent.keyDown(document.body, { key: 'Escape' })
    } else {
      fireEvent.keyDown(b2, { key: ' ', code: 'Space' })
    }
    expect(b1.classList.contains('holding')).toBe(false)

    // Releasing the cancelled mouse/pen press on Row 1 must not pop open Row 1's confirmstep
    // or steal focus from Row 2.
    fireEvent(b1, new PointerEvent('pointerup', {
      bubbles: true, pointerType, pointerId: 1, isPrimary: true,
      button: 0, buttons: 0, clientX: 180, clientY: 180,
    }))
    fireEvent(b1, new PointerEvent('click', {
      bubbles: true, pointerType, pointerId: 1, isPrimary: false,
      button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
    }))

    expect(posts).toHaveLength(0)
    expect(row1El.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(b2)
  })

  it.each(['reused pointerId', 'touch-origin MouseEvent without pointerId'] as const)(
    'FINDING-3: stale touchPress after an interrupted lift with no click must not swallow a genuine tap on Row 1 when Row 2 is holding (%s)',
    async (clickShape) => {
      const { b1, b2, row1El, posts } = await setupTwoRows()
      vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))

      // 1. Touch hold on Row 1 is interrupted and lifts without producing a click
      // (matching multi-touch or far-outside lift under implicit capture).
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

      // 2. Row 2 starts a Space hold.
      await tick(50)
      act(() => { b2.focus() })
      fireEvent.keyDown(b2, { key: ' ', code: 'Space' })
      expect(b2.classList.contains('holding')).toBe(true)

      // 3. Operator genuinely taps Row 1. Row 2's capture pointerdown listener marks the
      // event interrupted and stops Row 2; Row 1's start() returns early without clearing
      // the stale touchPress, so Row 1's genuine tap click is swallowed.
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

describe('PR 4014 R1 verified passing behaviors', () => {
  it('Escape with focus on document.body cancels active touch hold', async () => {
    const { b1, posts } = await setupTwoRows()
    ;(document.activeElement as HTMLElement | null)?.blur?.()
    expect(document.activeElement).toBe(document.body)
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(300)
    fireEvent.keyDown(document.body, { key: 'Escape' })
    expect(b1.classList.contains('holding')).toBe(false)
    await tick(HOLD_MS)
    expect(posts).toHaveLength(0)
  })

  it('non-bubbling inner container scroll cancels stationary touch hold', async () => {
    const { b1, view, posts } = await setupTwoRows()
    const rect = vi.spyOn(b1, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
      button: 0, buttons: 1, clientX: 180, clientY: 180,
    }))
    await tick(300)
    expect(b1.classList.contains('holding')).toBe(true)
    rect.mockReturnValue(new DOMRect(120, 20, 200, 60))
    act(() => {
      view.container.dispatchEvent(new Event('scroll', { bubbles: false }))
    })
    expect(b1.classList.contains('holding')).toBe(false)
    await tick(HOLD_MS)
    expect(posts).toHaveLength(0)
  })

  it('delayed trailing touch click on Row 1 does not cancel a fresh Space hold on Row 2', async () => {
    const { b1, b2, row1El, posts } = await setupTwoRows()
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
    act(() => { b2.focus() })
    fireEvent.keyDown(b2, { key: ' ', code: 'Space' })
    await tick(200)
    fireEvent(b1, new PointerEvent('click', {
      bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: false,
      button: 0, buttons: 0, detail: 1, clientX: 180, clientY: 180,
    }))
    expect(row1El.querySelector('.confirmstep')).toBeNull()
    expect(b2.classList.contains('holding')).toBe(true)
    await tick(700)
    expect(posts).toHaveLength(1)
    expect(posts[0].url).toContain(ROW_2.task_id)
  })

  it('Control-click on Hold to close preserves non-hold protection and rapid draft edits/deletion never restore an old draft', async () => {
    const { b1, f1, row1El, posts } = await setupTwoRows()
    fireEvent(b1, new PointerEvent('pointerdown', {
      bubbles: true, pointerType: 'mouse', pointerId: 1, isPrimary: true,
      button: 0, buttons: 1, ctrlKey: true,
    }))
    expect(b1.classList.contains('holding')).toBe(false)
    await tick(HOLD_MS + 100)
    expect(posts).toHaveLength(0)

    fireEvent.change(f1, { target: { value: '' } })
    expect(b1.disabled).toBe(true)
    fireEvent.change(f1, { target: { value: 'Corrected final note.' } })
    expect(f1.value).toBe('Corrected final note.')

    fireEvent.keyDown(b1, { key: 'Enter' })
    const confirmBtn = within(row1El.querySelector('.confirmstep') as HTMLElement)
      .getByRole('button', { name: /Confirm: close the last inch/ })
    await act(async () => { fireEvent.click(confirmBtn) })
    expect(posts).toHaveLength(1)
    expect(posts[0].body).toEqual({ reason: 'Corrected final note.' })
    expect(f1.value).toBe('Corrected final note.')
  })
})
