// Independent main-branch UX sweep for web/src/console/Escalations.tsx
// (commit 397eeb4a). Exercises the Close control across:
//   - CONTROLS proving normal safe behavior PASS on 397eeb4a;
//   - SWEEP-1..SWEEP-7 deterministic failing tests proving genuine, unaddressed
//     defects on 397eeb4a (explicitly excluding PR 3950 ctrlKey on
//     onPointerDown and PR 4007 Option+Space U+00A0 on onKeyUp).
//
// Fictional data only (`example.edu`, `555-01xx`, fictional handles/IDs).
// Deterministic fake timers and deferred promises only; zero raw sleeps.
import { act, cleanup, fireEvent, render, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, HOLD_MS } from './Escalations'
import type { Escalation, OpenEscalations, Seat } from './Escalations'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const FIXED_NOW = new Date('2026-12-20T14:00:00.000Z')
const OPENED_A = '2026-12-20T13:15:00.000Z'
const OPENED_B = '2026-12-20T13:25:00.000Z'

const SEAT_A: Seat = { handle: 'dean-meridian', display_name: 'Dean Meridian' }
const TASK_A = 'task-alpha-1'
const TASK_B = 'task-beta-2'
const NOTICE_A = 'notice-north-1'
const NOTICE_B = 'notice-south-2'
const HOLD_A = 'hold-row-1'
const HOLD_B = 'hold-row-2'

function makeTask(over: Partial<Escalation> = {}): Escalation {
  return {
    task_id: TASK_A,
    member_ref: 'member-north-0101',
    notice_id: NOTICE_A,
    reason: 'dispatch_expired',
    high_need: true,
    opened_at: OPENED_A,
    notice_owner_ref: 'north-duty-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
    holding_id: HOLD_A,
    held_by: SEAT_A.handle,
    holder_basis: 'on_call_contact',
    held_since: OPENED_A,
    ack_due: '2026-12-20T14:30:00.000Z',
    ...over,
  }
}

function twoTasks(): Escalation[] {
  return [
    makeTask({
      task_id: TASK_A,
      member_ref: 'member-north-0101',
      notice_id: NOTICE_A,
      high_need: true,
      opened_at: OPENED_A,
      holding_id: HOLD_A,
    }),
    makeTask({
      task_id: TASK_B,
      member_ref: 'member-south-0102',
      notice_id: NOTICE_B,
      high_need: false,
      opened_at: OPENED_B,
      notice_owner_ref: 'south-duty-lead',
      holding_id: HOLD_B,
    }),
  ]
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
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

async function flushMicrotasks() {
  for (let i = 0; i < 12; i += 1) {
    await Promise.resolve()
  }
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

function dispatchPointer(
  target: EventTarget,
  type:
    | 'pointerdown'
    | 'pointermove'
    | 'pointerup'
    | 'pointercancel'
    | 'pointerleave'
    | 'pointerout',
  init: {
    button?: number
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    clientX?: number
    clientY?: number
    relatedTarget?: EventTarget | null
    bubbles?: boolean
  } = {},
) {
  const ev = new MouseEvent(type, {
    bubbles: init.bubbles !== undefined ? init.bubbles : type !== 'pointerleave',
    cancelable: true,
    button: init.button !== undefined ? init.button : 0,
    clientX: init.clientX !== undefined ? init.clientX : 140,
    clientY: init.clientY !== undefined ? init.clientY : 120,
    relatedTarget: init.relatedTarget !== undefined ? init.relatedTarget : null,
  })
  Object.defineProperty(ev, 'pointerId', {
    value: init.pointerId !== undefined ? init.pointerId : 1,
    configurable: true,
  })
  Object.defineProperty(ev, 'pointerType', {
    value: init.pointerType !== undefined ? init.pointerType : 'touch',
    configurable: true,
  })
  Object.defineProperty(ev, 'isPrimary', {
    value: init.isPrimary !== undefined ? init.isPrimary : true,
    configurable: true,
  })
  act(() => { target.dispatchEvent(ev) })
  return ev
}

function setVisibility(state: 'hidden' | 'visible') {
  Object.defineProperty(document, 'visibilityState', {
    value: state,
    configurable: true,
  })
  Object.defineProperty(document, 'hidden', {
    value: state === 'hidden',
    configurable: true,
  })
  act(() => { document.dispatchEvent(new Event('visibilitychange')) })
}

function trackWindowListeners(types: string[]) {
  const wanted = new Set(types)
  const active = new Set<string>()
  const origAdd = window.addEventListener.bind(window)
  const origRem = window.removeEventListener.bind(window)
  const ids = new WeakMap<object, number>()
  let seq = 1
  const keyOf = (type: string, fn: unknown, opts: unknown) => {
    const cap = typeof opts === 'boolean'
      ? opts
      : Boolean((opts as AddEventListenerOptions | undefined)?.capture)
    let id = 0
    if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
      id = ids.get(fn as object) || 0
      if (!id) {
        id = seq
        seq += 1
        ids.set(fn as object, id)
      }
    }
    return `${type}:${id}:${cap}`
  }
  vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
    if (wanted.has(t)) active.add(keyOf(t, fn, opts))
    return origAdd(t, fn, opts)
  })
  vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
    if (wanted.has(t)) active.delete(keyOf(t, fn, opts))
    return origRem(t, fn, opts)
  })
  return active
}

function SeatHost({
  seat,
  children,
  onStore,
}: {
  seat: Seat | null
  children: React.ReactNode
  onStore?: (store: ReturnType<typeof useSeatMemory>) => void
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  onStore?.(store)
  return (
    <Drafts.Provider value={store}>
      <main className="console">{children}</main>
    </Drafts.Provider>
  )
}

type PostRecord = { url: string; body: unknown }

async function mountEscalations({
  tasks = [makeTask()],
  postHandler,
  seat = SEAT_A,
  withScope = false,
}: {
  tasks?: Escalation[]
  postHandler?: (url: string, body: unknown) => Promise<Response>
  seat?: Seat | null
  withScope?: boolean
} = {}) {
  vi.useFakeTimers()
  vi.setSystemTime(FIXED_NOW)
  const posts: PostRecord[] = []
  let current = [...tasks]
  let capturedStore: ReturnType<typeof useSeatMemory> = null

  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const body = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body })
      if (postHandler) {
        return postHandler(url, body)
      }
      current = current.filter((t) => !url.includes(`/escalations/${t.task_id}/resolve`))
      return jsonResponse({}, 200)
    }
    return jsonResponse({ escalations: current } satisfies OpenEscalations, 200)
  })

  const ui = withScope ? (
    <SeatMemoryScope>
      <SeatHost seat={seat} onStore={(s) => { capturedStore = s }}>
        <Escalations seat={seat} />
      </SeatHost>
    </SeatMemoryScope>
  ) : (
    <main className="console">
      <Escalations seat={seat} />
    </main>
  )
  const view = render(ui)
  await act(async () => { await flushMicrotasks() })
  expect(view.container.querySelector('.esccard')).toBeTruthy()
  return { ...view, posts, getStore: () => capturedStore }
}

function rowControls(container: HTMLElement, taskId: string) {
  const input = container.querySelector<HTMLInputElement>(`#walk-${taskId}`)
  const btn = container.querySelector<HTMLButtonElement>(`#close-${taskId}`)
  expect(input, `missing input for ${taskId}`).toBeTruthy()
  expect(btn, `missing button for ${taskId}`).toBeTruthy()
  const row = btn!.closest('.esc') as HTMLElement
  expect(row, `missing .esc row for ${taskId}`).toBeTruthy()
  return { row, input: input!, btn: btn! }
}

afterEach(() => {
  Object.defineProperty(document, 'visibilityState', {
    value: 'visible',
    configurable: true,
  })
  Object.defineProperty(document, 'hidden', {
    value: false,
    configurable: true,
  })
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

// ── CONTROLS (expected to PASS on 397eeb4a) ──────────────────────────────────
describe('CONTROLS — normal safe Close behaviors that pass on 397eeb4a', () => {
  it('CTRL-1: early pointer release (without synthetic click), pointercancel, pointerleave, pointerout, button blur, and clearing reason mid-hold commit nothing', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Reached at north desk (555-0142)' } })

    // 1. Early pointerup at 300ms
    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 2. pointercancel at 300ms
    dispatchPointer(btn, 'pointerdown', { pointerId: 2, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(btn, 'pointercancel', { pointerId: 2, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 3. pointerleave at 300ms
    dispatchPointer(btn, 'pointerdown', { pointerId: 3, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerLeave(btn)
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 4. pointerout leaving control at 300ms
    dispatchPointer(btn, 'pointerdown', { pointerId: 4, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerOut(btn, { relatedTarget: document.body })
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 5. Focused button blur at 300ms
    act(() => { btn.focus() })
    dispatchPointer(btn, 'pointerdown', { pointerId: 5, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.blur(btn)
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])

    // 6. Clearing reason to whitespace mid-hold at 300ms
    dispatchPointer(btn, 'pointerdown', { pointerId: 6, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.change(input, { target: { value: '   ' } })
    expect(btn.disabled).toBe(true)
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
  })

  it('CTRL-2: uninterrupted primary touch hold (900ms) commits once with { reason } and zero resolver field', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Confirmed by phone 555-0142' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })

    expect(posts).toEqual([
      {
        url: `/api/console/escalations/${TASK_A}/resolve`,
        body: { reason: 'Confirmed by phone 555-0142' },
      },
    ])
  })

  it('CTRL-3: uninterrupted keyboard Space hold (900ms) commits once', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Spoke at north-desk@example.edu office' } })

    act(() => { btn.focus() })
    fireEvent.keyDown(btn, { key: ' ', code: 'Space' })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })

    expect(posts).toEqual([
      {
        url: `/api/console/escalations/${TASK_A}/resolve`,
        body: { reason: 'Spoke at north-desk@example.edu office' },
      },
    ])
  })

  it('CTRL-4: separate two-press confirmation via Enter + Confirm (and short tap < 250ms) targets only the confirmed task among two open tasks', async () => {
    const { container, posts } = await mountEscalations({ tasks: twoTasks() })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Draft for alpha' } })
    fireEvent.change(rowB.input, { target: { value: 'Reached beta at 555-0188' } })

    // Short tap (< 250ms) on Task B opens .confirmstep cleanly; Escape dismisses
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(50) })
    dispatchPointer(rowB.btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(rowB.btn)
    const tapStep = rowB.row.querySelector<HTMLElement>('.confirmstep')
    expect(tapStep).toBeTruthy()
    fireEvent.keyDown(tapStep!, { key: 'Escape' })
    expect(rowB.row.querySelector('.confirmstep')).toBeNull()

    // Enter + Confirm targets only Task B
    act(() => { rowB.btn.focus() })
    fireEvent.keyDown(rowB.btn, { key: 'Enter' })
    const stepB = rowB.row.querySelector<HTMLElement>('.confirmstep')
    expect(stepB).toBeTruthy()
    expect(document.activeElement).toBe(stepB)
    expect(rowA.row.querySelector('.confirmstep')).toBeNull()

    const confirmB = within(stepB!).getByRole('button', { name: /Confirm: close the last inch/ })
    fireEvent.click(confirmB)
    await act(async () => { await flushMicrotasks() })

    expect(posts).toEqual([
      {
        url: `/api/console/escalations/${TASK_B}/resolve`,
        body: { reason: 'Reached beta at 555-0188' },
      },
    ])
  })

  it('CTRL-5: Task A 409 refusal while focus is explicitly on Task B input leaves Task B draft and focus intact, and Enter mid-hold cancels timer without posting', async () => {
    const pendingA = deferred<Response>()
    const { container, posts } = await mountEscalations({
      tasks: twoTasks(),
      withScope: true,
      postHandler: () => pendingA.promise,
    })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha check 555-0142' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta check 555-0188' } })

    // Enter mid-hold on Task B cancels hold timer and opens .confirmstep with zero POST
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(500) })
    fireEvent.keyDown(rowB.btn, { key: 'Enter' })
    expect(rowB.row.querySelector('.confirmstep')).toBeTruthy()
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await flushMicrotasks() })
    expect(posts).toEqual([])
    fireEvent.keyDown(rowB.row.querySelector('.confirmstep')!, { key: 'Escape' })

    // Task A confirms; operator moves explicit focus to Task B's input; Task A 409 leaves Task B untouched
    fireEvent.keyDown(rowA.btn, { key: 'Enter' })
    const confirmA = within(rowA.row.querySelector<HTMLElement>('.confirmstep')!)
      .getByRole('button', { name: /Confirm: close the last inch/ })
    fireEvent.click(confirmA)
    act(() => { rowB.input.focus() })
    await act(async () => {
      pendingA.resolve(jsonResponse({ detail: 'colleague already closed alpha' }, 409))
      await flushMicrotasks()
    })
    expect(document.activeElement).toBe(rowB.input)
    expect(rowB.input.value).toBe('Beta check 555-0188')
    expect(rowA.row.querySelector('.refused')?.textContent).toBe('colleague already closed alpha')
  })
})

// ── SWEEP-1 [BLOCKING · Life-safety] ─────────────────────────────────────────
// Active pointer/touch and Space holds ignore interruption signals (Escape,
// contextmenu, window blur+return, document visibilitychange hidden/visible,
// pagehide, popstate) and commit POST /resolve at HOLD_MS.
describe('SWEEP-1 [BLOCKING] — interrupted primary touch and Space holds must cancel instead of committing', () => {
  it.each([
    [
      'Escape on control',
      (btn: HTMLButtonElement) => {
        fireEvent.keyDown(btn, { key: 'Escape' })
      },
    ],
    [
      'Escape on window/document (touch hold with focus elsewhere)',
      () => {
        fireEvent.keyDown(document.body, { key: 'Escape' })
      },
    ],
    [
      'contextmenu on Close control (mobile long-press / right-click)',
      (btn: HTMLButtonElement) => {
        fireEvent.contextMenu(btn)
      },
    ],
    [
      'window blur + return (app switch / OS sheet)',
      () => {
        act(() => { window.dispatchEvent(new FocusEvent('blur')) })
        act(() => { window.dispatchEvent(new FocusEvent('focus')) })
      },
    ],
    [
      'document visibilitychange hidden -> visible (tab switch / lock screen)',
      () => {
        setVisibility('hidden')
        setVisibility('visible')
      },
    ],
    [
      'document stays hidden through HOLD_MS (background tab commit)',
      () => {
        setVisibility('hidden')
      },
    ],
    [
      'pagehide',
      () => {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      },
    ],
    [
      'popstate (browser Back)',
      () => {
        act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      },
    ],
  ])('SWEEP-1a: primary touch hold interrupted at 300ms by %s cancels and commits nothing', async (_label, interrupt) => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Waiting to confirm at 555-0142' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    interrupt(btn)
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })

  it.each([
    [
      'Escape on control',
      (btn: HTMLButtonElement) => {
        fireEvent.keyDown(btn, { key: 'Escape' })
      },
    ],
    [
      'contextmenu on control',
      (btn: HTMLButtonElement) => {
        fireEvent.contextMenu(btn)
      },
    ],
    [
      'window blur + return',
      () => {
        act(() => { window.dispatchEvent(new FocusEvent('blur')) })
        act(() => { window.dispatchEvent(new FocusEvent('focus')) })
      },
    ],
    [
      'document visibilitychange hidden -> visible',
      () => {
        setVisibility('hidden')
        setVisibility('visible')
      },
    ],
    [
      'popstate (browser Back)',
      () => {
        act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      },
    ],
  ])('SWEEP-1b: keyboard Space hold interrupted at 300ms by %s cancels and commits nothing', async (_label, interrupt) => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Checking hallway 555-0142' } })

    act(() => { btn.focus() })
    fireEvent.keyDown(btn, { key: ' ', code: 'Space' })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    interrupt(btn)
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })
})

// ── SWEEP-2 [BLOCKING · Life-safety] ─────────────────────────────────────────
// Multi-touch and pointer-lifecycle gaps: secondary touch arms hold, second
// touch on same control or elsewhere on row fails to cancel active primary
// touch hold, off-control pointerup / implicit-capture drag-off / >4px shift /
// scroll / resize / touchcancel fail to cancel active hold.
describe('SWEEP-2 [BLOCKING] — multi-touch, off-control release, drag-off, layout shift, and touchcancel safety', () => {
  it('SWEEP-2a: idle non-primary secondary touch/pen pointer (isPrimary: false, button: 0) must not arm hold or commit POST', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Unconfirmed palm contact' } })

    dispatchPointer(btn, 'pointerdown', {
      button: 0,
      pointerId: 2,
      pointerType: 'touch',
      isPrimary: false,
    })
    const armed = btn.classList.contains('holding')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS + 50)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(armed).toBe(false)
  })

  it('SWEEP-2b: second touch on the same Close control at 300ms (without releasing pointer 1) must cancel primary touch hold', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Pinch collision on close control' } })

    dispatchPointer(btn, 'pointerdown', {
      pointerId: 1,
      pointerType: 'touch',
      isPrimary: true,
      clientX: 130,
      clientY: 120,
    })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(btn, 'pointerdown', {
      pointerId: 2,
      pointerType: 'touch',
      isPrimary: false,
      clientX: 170,
      clientY: 120,
    })
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })

  it('SWEEP-2c: second touch elsewhere on the same row at 300ms (without releasing pointer 1) must cancel primary touch hold', async () => {
    const { container, posts } = await mountEscalations()
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Second touch on row header' } })
    const who = row.querySelector<HTMLElement>('.escwho')!

    dispatchPointer(btn, 'pointerdown', {
      pointerId: 1,
      pointerType: 'touch',
      isPrimary: true,
    })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(who, 'pointerdown', {
      pointerId: 2,
      pointerType: 'touch',
      isPrimary: false,
    })
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })

  it.each([
    [
      'window/body pointerup outside control (no pointerleave)',
      () => {
        dispatchPointer(document.body, 'pointerup', {
          pointerId: 1,
          pointerType: 'touch',
          isPrimary: true,
          clientX: 140,
          clientY: 320,
        })
      },
    ],
    [
      'implicit touch-capture pointermove far outside button rect',
      (btn: HTMLButtonElement) => {
        dispatchPointer(btn, 'pointermove', {
          pointerId: 1,
          pointerType: 'touch',
          isPrimary: true,
          clientX: 140,
          clientY: 320,
        })
      },
    ],
    [
      'scroll during hold',
      () => {
        act(() => { window.dispatchEvent(new Event('scroll')) })
      },
    ],
    [
      'resize during hold',
      () => {
        act(() => { window.dispatchEvent(new Event('resize')) })
      },
    ],
    [
      'native OS touchcancel without pointercancel',
      (btn: HTMLButtonElement) => {
        act(() => { btn.dispatchEvent(new Event('touchcancel', { bubbles: true, cancelable: false })) })
      },
    ],
  ])('SWEEP-2d: active primary touch hold interrupted at 300ms by %s cancels and commits nothing', async (_label, trigger) => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue(makeRect(100, 100, 180, 44))
    fireEvent.change(input, { target: { value: 'Checking drag and cancel safety' } })

    dispatchPointer(btn, 'pointerdown', {
      pointerId: 1,
      pointerType: 'touch',
      isPrimary: true,
      clientX: 140,
      clientY: 120,
    })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    trigger(btn)
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })

  it('SWEEP-2e: target button shifting > 4px under a stationary touch must cancel instead of committing', async () => {
    const { container, posts } = await mountEscalations()
    const { input, btn } = rowControls(container, TASK_A)
    let rect = makeRect(100, 100, 180, 44)
    vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)
    fireEvent.change(input, { target: { value: 'Stationary touch shift check' } })

    dispatchPointer(btn, 'pointerdown', {
      pointerId: 1,
      pointerType: 'touch',
      isPrimary: true,
      clientX: 140,
      clientY: 120,
    })
    expect(btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    rect = makeRect(100, 118, 180, 44)
    dispatchPointer(btn, 'pointermove', {
      pointerId: 1,
      pointerType: 'touch',
      isPrimary: true,
      clientX: 140,
      clientY: 120,
    })
    const stillHolding = btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHolding).toBe(false)
  })
})

// ── SWEEP-3 [BLOCKING · Life-safety] ─────────────────────────────────────────
// Two concurrent open tasks: switching from Task A mid-hold to Task B
// (touch/hold, focus/edit reason, or opening Task B's confirm step) fails to
// cancel Task A's timer, allowing simultaneous holds and silent close of Task A.
describe('SWEEP-3 [BLOCKING] — two concurrent open tasks: switching to Task B mid-hold must cancel Task A', () => {
  it('SWEEP-3a: starting a touch hold on Task A then touching/holding Task B at 300ms must cancel Task A instead of running dual holds', async () => {
    const { container, posts } = await mountEscalations({
      tasks: twoTasks(),
      postHandler: async () => jsonResponse({ detail: 'hold open to inspect both' }, 409),
    })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha draft note' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta draft note' } })

    dispatchPointer(rowA.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(rowA.btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 2, pointerType: 'touch', isPrimary: true })
    const bothHolding = rowA.btn.classList.contains('holding') && rowB.btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await flushMicrotasks()
    })
    expect(posts.filter((p) => p.url.includes(TASK_A))).toEqual([])
    expect(bothHolding).toBe(false)
  })

  it('SWEEP-3b: starting a touch hold on Task A then focusing and typing in Task B reason input at 300ms must cancel Task A', async () => {
    const { container, posts } = await mountEscalations({ tasks: twoTasks() })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha draft note' } })

    // Touch press does not focus button on mobile/Safari; activeElement stays on input A
    act(() => { rowA.input.focus() })
    dispatchPointer(rowA.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(rowA.btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    act(() => { rowB.input.focus() })
    fireEvent.change(rowB.input, { target: { value: 'Reached beta at north gate' } })
    const stillHoldingA = rowA.btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHoldingA).toBe(false)
  })

  it('SWEEP-3c: starting a touch hold on Task A then opening Task B confirm step at 300ms must cancel Task A', async () => {
    const { container, posts } = await mountEscalations({ tasks: twoTasks() })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha draft note' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta draft note' } })

    act(() => { rowA.input.focus() })
    dispatchPointer(rowA.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(rowA.btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.click(rowB.btn)
    expect(rowB.row.querySelector('.confirmstep')).toBeTruthy()
    const stillHoldingA = rowA.btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(posts).toEqual([])
    expect(stillHoldingA).toBe(false)
  })

  it('SWEEP-3d: starting a Space hold on focused Task A then touching Task B at 300ms must cancel Task A', async () => {
    const { container, posts } = await mountEscalations({ tasks: twoTasks() })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha draft note' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta draft note' } })

    act(() => { rowA.btn.focus() })
    fireEvent.keyDown(rowA.btn, { key: ' ', code: 'Space' })
    expect(rowA.btn.classList.contains('holding')).toBe(true)

    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 2, pointerType: 'touch', isPrimary: true })
    const stillHoldingA = rowA.btn.classList.contains('holding')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await flushMicrotasks()
    })
    expect(posts.filter((p) => p.url.includes(TASK_A))).toEqual([])
    expect(stillHoldingA).toBe(false)
  })
})

// ── SWEEP-4 [BLOCKING · Life-safety] ─────────────────────────────────────────
// Cross-task interference under two concurrent tasks:
//   (4a) Task A's 409 refusal steals focus back to Task A while operator is
//        awaiting Task B's in-flight Confirm (and strands focus on Task A even
//        after Task B's own 409 refusal).
//   (4b) Task A's network refusal steals focus back to Task A while operator is
//        touch-holding Task B.
//   (4c) Task A's unfiltered armHeldWatcher lets Task B's pointerup wipe Task A's
//        click suppression so lifting finger 1 from Task A pops Task A's confirmstep.
describe('SWEEP-4 [BLOCKING] — two concurrent open tasks: 409/network focus theft and cross-row armHeldWatcher collision', () => {
  it('SWEEP-4a: Task A 409 refusal while operator has moved to Task B in-flight Confirm must not hijack focus to Task A or break Task B refusal focus recovery', async () => {
    const pendingA = deferred<Response>()
    const pendingB = deferred<Response>()
    const { container } = await mountEscalations({
      tasks: twoTasks(),
      withScope: true,
      postHandler: (url) => (url.includes(TASK_A) ? pendingA.promise : pendingB.promise),
    })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha reached 555-0142' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta reached 555-0188' } })

    // Confirm Task A -> Confirm A disables
    fireEvent.keyDown(rowA.btn, { key: 'Enter' })
    const confirmA = within(rowA.row.querySelector<HTMLElement>('.confirmstep')!)
      .getByRole('button', { name: /Confirm: close the last inch/ }) as HTMLButtonElement
    act(() => { confirmA.focus() })
    fireEvent.click(confirmA)
    expect(confirmA.disabled).toBe(true)

    // Operator moves on to confirm Task B -> Confirm B disables -> real browser drops
    // focus from a disabled activeElement to document.body (emulated via non-disabled stepB blur)
    fireEvent.keyDown(rowB.btn, { key: 'Enter' })
    const stepB = rowB.row.querySelector<HTMLElement>('.confirmstep')!
    const confirmB = within(stepB)
      .getByRole('button', { name: /Confirm: close the last inch/ }) as HTMLButtonElement
    act(() => { confirmB.focus() })
    fireEvent.click(confirmB)
    expect(confirmB.disabled).toBe(true)
    act(() => {
      stepB.focus()
      stepB.blur()
    })
    expect(document.activeElement).toBe(document.body)

    // Task A settles with 409 while operator is now on Task B -> must NOT hijack focus to Task A
    await act(async () => {
      pendingA.resolve(jsonResponse({ detail: 'colleague already closed alpha' }, 409))
      await flushMicrotasks()
    })
    const activeAfterA = document.activeElement

    // Task B then settles with 409 -> focus must return to Task B, not remain hijacked on Task A
    await act(async () => {
      pendingB.resolve(jsonResponse({ detail: 'colleague already closed beta' }, 409))
      await flushMicrotasks()
    })
    expect(activeAfterA).not.toBe(rowA.btn)
    expect(document.activeElement).toBe(rowB.btn)
  })

  it('SWEEP-4b: Task A network refusal while operator holds Task B by touch must not steal focus back to Task A', async () => {
    const pendingA = deferred<Response>()
    const { container } = await mountEscalations({
      tasks: twoTasks(),
      withScope: true,
      postHandler: () => pendingA.promise,
    })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha reached 555-0142' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta reached 555-0188' } })

    fireEvent.keyDown(rowA.btn, { key: 'Enter' })
    const stepA = rowA.row.querySelector<HTMLElement>('.confirmstep')!
    const confirmA = within(stepA)
      .getByRole('button', { name: /Confirm: close the last inch/ }) as HTMLButtonElement
    act(() => { confirmA.focus() })
    fireEvent.click(confirmA)
    act(() => {
      stepA.focus()
      stepA.blur()
    })
    expect(document.activeElement).toBe(document.body)

    // Operator starts a touch hold on Task B (touch pointerdown leaves focus on document.body)
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 2, pointerType: 'touch', isPrimary: true })
    expect(rowB.btn.classList.contains('holding')).toBe(true)

    await act(async () => {
      pendingA.reject(new TypeError('Failed to fetch'))
      await flushMicrotasks()
    })
    expect(rowA.row.querySelector('.refused')?.textContent).toContain('Failed to fetch')
    expect(document.activeElement).not.toBe(rowA.btn)
  })

  it('SWEEP-4c: after Task A 900ms hold + fast 409, a second finger releasing on Task B must not wipe Task A click suppression', async () => {
    const { container } = await mountEscalations({
      tasks: twoTasks(),
      postHandler: async () => jsonResponse({ detail: 'alpha already closed' }, 409),
    })
    const rowA = rowControls(container, TASK_A)
    const rowB = rowControls(container, TASK_B)
    fireEvent.change(rowA.input, { target: { value: 'Alpha reached 555-0142' } })
    fireEvent.change(rowB.input, { target: { value: 'Beta reached 555-0188' } })

    // Finger 1 completes 900ms hold on Task A; fast 409 re-enables rowA.btn while finger 1 stays down
    dispatchPointer(rowA.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(rowA.btn.disabled).toBe(false)

    // Finger 2 taps and releases on Task B while finger 1 is still down on Task A
    dispatchPointer(rowB.btn, 'pointerdown', { pointerId: 2, pointerType: 'touch', isPrimary: false })
    dispatchPointer(rowB.btn, 'pointerup', { pointerId: 2, pointerType: 'touch', isPrimary: false })

    // Now finger 1 lifts from Task A and browser fires trailing synthetic click on Task A
    dispatchPointer(rowA.btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(rowA.btn)

    expect(rowA.row.querySelector('.confirmstep')).toBeNull()
  })
})

// ── SWEEP-5 [BLOCKING · Life-safety / Ruling 961] ────────────────────────────
// Two-step confirmation (.confirmstep) faults:
//   (5a) Safari/iOS/Firefox-macOS pointerdown on Confirm blurs .confirmstep with
//        relatedTarget: null and unmounts Confirm before click fires.
//   (5b) Open .confirmstep stays stranded armed across visibilitychange, window
//        blur, contextmenu, pagehide, popstate, and outside pointerdown.
//   (5c) Shared useInFlight peer sending=true fails to close Copy 2's pre-flight
//        .confirmstep, drops dismissal events, and re-arms Confirm after 409
//        (also allowing dual armed .confirmstep groups across two rows).
//   (5d) Confirm button commits on modified clicks (Ctrl/Meta/Alt/Shift+Click).
describe('SWEEP-5 [BLOCKING] — two-step confirmation (.confirmstep) availability, interruption dismissal, shared-flight stranding, and modified click', () => {
  it('SWEEP-5a: pressing Confirm on Safari/iOS/Firefox-macOS (pointerDown on Confirm + blur with relatedTarget: null before click) must not unmount .confirmstep before click commits', async () => {
    const { container, posts } = await mountEscalations()
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Reached at south stairwell 555-0142' } })

    fireEvent.keyDown(btn, { key: 'Enter' })
    const step = row.querySelector<HTMLElement>('.confirmstep')!
    expect(step).toBeTruthy()
    expect(document.activeElement).toBe(step)
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: close the last inch/ })

    // Safari / iOS / Firefox-macOS sequence: pointerdown on non-focusable button
    // fires blur on focused .confirmstep with relatedTarget: null before pointerup+click
    dispatchPointer(confirmBtn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.blur(step, { relatedTarget: null })

    expect(row.querySelector('.confirmstep')).toBeTruthy()
    dispatchPointer(confirmBtn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(confirmBtn)
    await act(async () => { await flushMicrotasks() })

    expect(posts).toHaveLength(1)
  })

  it.each([
    [
      'document visibilitychange hidden -> visible',
      () => {
        setVisibility('hidden')
        setVisibility('visible')
      },
    ],
    [
      'window blur',
      () => {
        act(() => { window.dispatchEvent(new FocusEvent('blur')) })
      },
    ],
    [
      'contextmenu on confirm step',
      (row: HTMLElement) => {
        fireEvent.contextMenu(row.querySelector('.confirmstep')!)
      },
    ],
    [
      'pagehide',
      () => {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      },
    ],
    [
      'popstate (browser Back)',
      () => {
        act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      },
    ],
    [
      'outside pointerdown on non-focusable row text',
      (row: HTMLElement) => {
        dispatchPointer(row.querySelector('.escwho')!, 'pointerdown', {
          pointerId: 1,
          pointerType: 'touch',
          isPrimary: true,
        })
      },
    ],
  ])('SWEEP-5b: open .confirmstep must dismiss on %s instead of staying stranded armed', async (_label, interrupt) => {
    const { container } = await mountEscalations()
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Checking confirm step interruption' } })

    fireEvent.keyDown(btn, { key: 'Enter' })
    expect(row.querySelector('.confirmstep')).toBeTruthy()

    interrupt(row)
    expect(row.querySelector('.confirmstep')).toBeNull()
  })

  it('SWEEP-5c: shared useInFlight peer sending=true must close Copy 2 pre-flight .confirmstep instead of stranding and re-arming it after 409', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(FIXED_NOW)
    const pending = deferred<Response>()
    const tasks = twoTasks()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return jsonResponse({ escalations: tasks } satisfies OpenEscalations, 200)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A}>
          <div data-testid="copy1"><Escalations seat={SEAT_A} /></div>
          <div data-testid="copy2"><Escalations seat={SEAT_A} /></div>
        </SeatHost>
      </SeatMemoryScope>,
    )
    await act(async () => { await flushMicrotasks() })
    const copy1 = container.querySelector<HTMLElement>('[data-testid="copy1"]')!
    const copy2 = container.querySelector<HTMLElement>('[data-testid="copy2"]')!
    const c1A = rowControls(copy1, TASK_A)
    const c2A = rowControls(copy2, TASK_A)
    const c2B = rowControls(copy2, TASK_B)

    fireEvent.change(c1A.input, { target: { value: 'Shared flight check alpha' } })
    fireEvent.change(c2B.input, { target: { value: 'Shared flight check beta' } })
    expect(c2A.btn.disabled).toBe(false)

    // Copy 2 opens .confirmstep for Task A; Copy 1 commits Task A via hold
    fireEvent.keyDown(c2A.btn, { key: 'Enter' })
    expect(c2A.row.querySelector('.confirmstep')).toBeTruthy()

    dispatchPointer(c1A.btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(c2A.btn.disabled).toBe(true)

    // Operator presses Escape on Copy 2's Task A confirm step and opens Task B's confirm step
    const strandedStep = c2A.row.querySelector<HTMLElement>('.confirmstep')
    if (strandedStep) {
      fireEvent.keyDown(strandedStep, { key: 'Escape' })
    }
    fireEvent.keyDown(c2B.btn, { key: 'Enter' })
    expect(c2B.row.querySelector('.confirmstep')).toBeTruthy()

    // Copy 1 settles 409 -> Copy 2's Task A .confirmstep must NOT still be open & re-armed beside Task B
    await act(async () => {
      pending.resolve(jsonResponse({ detail: 'already closed on server' }, 409))
      await flushMicrotasks()
    })
    expect(c2A.row.querySelector('.confirmstep')).toBeNull()
  })

  it.each([
    ['Ctrl+Click', { ctrlKey: true }],
    ['Meta+Click', { metaKey: true }],
    ['Alt+Click', { altKey: true }],
    ['Shift+Click', { shiftKey: true }],
  ])('SWEEP-5d: modified %s on Confirm button must not commit POST', async (_label, mods) => {
    const { container, posts } = await mountEscalations()
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Modified confirm click check' } })

    fireEvent.keyDown(btn, { key: 'Enter' })
    const confirmBtn = within(row.querySelector<HTMLElement>('.confirmstep')!)
      .getByRole('button', { name: /Confirm: close the last inch/ })
    fireEvent.click(confirmBtn, mods)
    await act(async () => { await flushMicrotasks() })

    expect(posts).toEqual([])
  })
})

// ── SWEEP-6 [BLOCKING · Life-safety / Hold ceremony integrity] ───────────────
//   (6a) Aborted pointer hold released at 600ms (>= 250ms) + browser's trailing
//        click pops open .confirmstep unasked.
//   (6b) Mid-hold synced draft edit at 300ms + pointerUp + trailing click pops
//        open .confirmstep unasked for the unseen edited draft.
//   (6c) Completed Space hold + fast 409 -> Space keyup does not preventDefault
//        and trailing browser click pops open .confirmstep unasked.
//   (6d) Completed touch hold + fast 409 -> armHeldWatcher expires after 1 rAF
//        (~16ms), letting mobile touch compat click (100ms) pop .confirmstep.
//   (6e) Completed touch hold + fast 409 -> interruption via contextmenu,
//        touchcancel, window blur, or visibilitychange leaks window listeners
//        and leaves held.current stuck true, swallowing the next bare click.
describe('SWEEP-6 [BLOCKING] — aborted-hold / mid-hold edit / Space-release / armHeldWatcher defects', () => {
  it('SWEEP-6a: aborting a 600ms touch hold via pointerUp + trailing click must not pop open .confirmstep unasked', async () => {
    const { container, posts } = await mountEscalations()
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Backing out after 600ms' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(600) })
    dispatchPointer(btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(btn)

    expect(row.querySelector('.confirmstep')).toBeNull()
    expect(posts).toEqual([])
  })

  it('SWEEP-6b: mid-hold draft change at 300ms (via seat memory) + pointerUp + trailing click must not pop open .confirmstep for the changed draft', async () => {
    const { container, posts, getStore } = await mountEscalations({ withScope: true })
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Original note 555-0142' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    act(() => { getStore()!.set(`close:${TASK_A}`, 'Externally edited note 555-0199') })
    expect(btn.classList.contains('holding')).toBe(false)

    dispatchPointer(btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    fireEvent.click(btn)

    expect(row.querySelector('.confirmstep')).toBeNull()
    expect(posts).toEqual([])
  })

  it('SWEEP-6c: completed Space hold + fast 409 -> releasing Space must preventDefault and suppress trailing click from opening .confirmstep', async () => {
    const { container } = await mountEscalations({
      postHandler: async () => jsonResponse({ detail: 'colleague already closed' }, 409),
    })
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Space release after fast 409' } })

    act(() => { btn.focus() })
    fireEvent.keyDown(btn, { key: ' ', code: 'Space' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(btn.disabled).toBe(false)

    const up = new KeyboardEvent('keyup', {
      key: ' ',
      code: 'Space',
      bubbles: true,
      cancelable: true,
    })
    act(() => { btn.dispatchEvent(up) })
    fireEvent.click(btn)

    expect(row.querySelector('.confirmstep')).toBeNull()
    expect(up.defaultPrevented).toBe(true)
  })

  it('SWEEP-6d: completed touch hold + fast 409 -> delayed touch compatibility click (100ms after pointerUp, after 1 rAF) must not pop open .confirmstep', async () => {
    const { container } = await mountEscalations({
      postHandler: async () => jsonResponse({ detail: 'colleague already closed' }, 409),
    })
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Delayed touch compat click check' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(btn.disabled).toBe(false)

    dispatchPointer(btn, 'pointerup', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    // 100ms passes (several rAF frames, still well within mobile 300ms-450ms compat click window)
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.click(btn)

    expect(row.querySelector('.confirmstep')).toBeNull()
  })

  it.each([
    [
      'contextmenu',
      (btn: HTMLButtonElement) => {
        fireEvent.contextMenu(btn)
      },
    ],
    [
      'touchcancel (without pointercancel)',
      (btn: HTMLButtonElement) => {
        act(() => { btn.dispatchEvent(new Event('touchcancel', { bubbles: true })) })
      },
    ],
    [
      'window blur',
      () => {
        act(() => { window.dispatchEvent(new FocusEvent('blur')) })
      },
    ],
    [
      'visibilitychange hidden',
      () => {
        setVisibility('hidden')
        setVisibility('visible')
      },
    ],
  ])('SWEEP-6e: post-commit armHeldWatcher interrupted by %s must detach window listeners and not swallow a later deliberate bare click', async (_label, interrupt) => {
    const activeWin = trackWindowListeners(['pointerup', 'pointercancel'])
    const { container } = await mountEscalations({
      postHandler: async () => jsonResponse({ detail: 'colleague already closed' }, 409),
    })
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Post-commit watcher cleanup check' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })
    expect(btn.disabled).toBe(false)

    // Interruption happens instead of pointerup/pointercancel
    interrupt(btn)
    const leaked = [...activeWin]

    // Returning operator's deliberate bare assistive click must open .confirmstep, not be swallowed
    fireEvent.click(btn)
    expect(row.querySelector('.confirmstep')).toBeTruthy()
    expect(leaked).toEqual([])
  })
})

// ── SWEEP-7 [BLOCKING · Honest refusal on blank network error] ───────────────
// When POST /resolve rejects with an empty or invisible error message (e.g.
// blank Error / invisible glyph), close() passes err.message verbatim to
// setRefused without visibleOrFallback, leaving zero visible refusal banner.
describe('SWEEP-7 [BLOCKING] — network/transport rejection with empty or invisible message must still surface a visible refusal', () => {
  it.each([
    ['empty Error("")', () => Promise.reject(new Error(''))],
    ['whitespace Error("   ")', () => Promise.reject(new Error('   '))],
    ['invisible ZWSP Error("\\u200b")', () => Promise.reject(new Error('\u200b'))],
  ])('SWEEP-7a: POST rejecting with %s renders a visible status refusal instead of silent blank', async (_label, rejectPost) => {
    const { container } = await mountEscalations({
      postHandler: () => rejectPost(),
    })
    const { row, input, btn } = rowControls(container, TASK_A)
    fireEvent.change(input, { target: { value: 'Network refusal visibility check' } })

    dispatchPointer(btn, 'pointerdown', { pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await flushMicrotasks()
    })

    const refusal = row.querySelector<HTMLElement>('.escact .refused[role="status"]')
    expect(refusal).toBeTruthy()
    expect(refusal!.textContent?.trim().replace(/\u200b/g, '')).not.toBe('')
  })
})
