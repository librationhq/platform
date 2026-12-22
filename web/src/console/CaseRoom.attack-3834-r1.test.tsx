// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3834 Round 1, head 07b74508).
//
// Targets TWO BLOCKING life-safety defects in ActCeremony on BOTH SignPanel and RefusePanel:
//   FINDING 1 (Multi-touch secondary pointer hold bypass):
//     ActCeremony's trigger onPointerDown (CaseRoom.tsx:1314-1324) checks only
//     ev.button !== 0 and modifier keys, omitting isPrimary === false secondary
//     pointer rejection (unlike sibling issue 961 surfaces Appeals.tsx,
//     Dispatch.tsx, RecordRequests.tsx, and quarantineReadmit.ts). On a tablet
//     or touchscreen, a resting secondary finger/palm (isPrimary: false,
//     pointerType: 'touch', button: 0) arms the 900ms hold and commits
//     POST /api/console/notices/{id}/approve (ringing every phone in the bound
//     audience) or POST /api/console/notices/{id}/reject (permanently ending the
//     notice), with zero primary-pointer deliberation.
//   FINDING 2 (Open .confirmstep stranded armed on touchcancel and contextmenu):
//     Commit 07b745084 added capture-phase window touchcancel listeners to
//     watchPostCommitPointer, watchAbortedPointerRelease, and attachHoldGuards,
//     but omitted capture-phase window touchcancel and contextmenu (plus ctrlKey
//     rejection on .confirmstep onPointerDown/onMouseDown) from .confirmstep's
//     window-guard effect (CaseRoom.tsx:1203-1225, 1455-1478). When an operator
//     touches Confirm (latching stepPointerDownRef and blurring .confirmstep
//     with relatedTarget: null) and the gesture aborts via non-bubbling
//     touchcancel (without pointercancel) or macOS Ctrl+Click / mobile
//     long-press contextmenu (button: 0, ctrlKey: true, native menu consuming
//     pointerup/mouseup), .confirmstep stays stranded open and armed with
//     stepPointerDownRef stuck true and focus lost on document.body.
//
// Fictional data only. Deterministic fake timers, zero colour literals, zero
// inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'

const CARD = '11111111-2222-4333-8444-5555a555b384'
const N1 = 'aaaaaaaa-0000-4000-8000-0000a000b384'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const DIGEST_V1 = 'a'.repeat(64)

const DRAFT_WORDS = {
  source: 'notice_columns' as const,
  body: 'Advisory for Cadwell Commons: avoid the north stairwell until facilities clears the steam line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the steam line.',
}

function makeDraftNotice(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'draft',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-22T20:00:00.000Z',
    approval: null,
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: DRAFT_WORDS,
    approvable: true,
    unapprovable_reason: null,
    rendering_hash: DIGEST_V1,
    approvable_detail: null,
    ...over,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

async function flushMicrotasks() {
  for (let i = 0; i < 10; i += 1) {
    await Promise.resolve()
  }
}

const PANELS = [
  {
    name: 'SignPanel',
    selector: '.theact:not(.refuseact)',
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    confirmName: /Confirm: refuse/,
    reason: 'Draft names the wrong stairwell for Cadwell Commons',
  },
] as const

function panelParts(container: HTMLElement, selector: string) {
  const panel = container.querySelector<HTMLElement>(selector)
  expect(panel, `missing panel ${selector}`).toBeTruthy()
  const input = panel!.querySelector<HTMLInputElement>('input.reasonin')
  const trigger = panel!.querySelector<HTMLButtonElement>('button.signhold')
  expect(input).toBeTruthy()
  expect(trigger).toBeTruthy()
  return { panel: panel!, input: input!, trigger: trigger! }
}

function dispatchPointer(
  target: EventTarget,
  type: 'pointerdown' | 'pointerup' | 'pointercancel',
  init: {
    button?: number
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    ctrlKey?: boolean
    clientX?: number
    clientY?: number
  },
) {
  const ev = new Event(type, { bubbles: true, cancelable: true })
  for (const [k, v] of Object.entries(init)) {
    Object.defineProperty(ev, k, { value: v, configurable: true })
  }
  act(() => { target.dispatchEvent(ev) })
  return ev
}

async function mountActs() {
  const posts: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      return jsonResponse(
        url.includes('/approve')
          ? { approval_id: 'ap-384', state: 'approved', approved_by: SEAT_A.handle }
          : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
      )
    }
    return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
  })
  const view = render(
    <main className="console">
      <CaseRoom cardId={CARD} seat={SEAT_A} />
    </main>,
  )
  await waitFor(() => expect(view.container.querySelector('.casenote')).toBeTruthy())
  return { ...view, posts }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / multi-touch pointer safety] — secondary non-primary touch/pen pointer (isPrimary: false) must never arm 900ms hold or commit POST', () => {
  it.each(PANELS)(
    '$name: resting secondary touch or pen pointer (isPrimary: false, button: 0) on Hold trigger must NOT arm .holding or commit POST after HOLD_MS, while primary touch (isPrimary: true) still commits',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      expect(trigger.disabled).toBe(false)

      vi.useFakeTimers()
      // 1. Secondary touch finger (isPrimary: false) must be completely ignored
      dispatchPointer(trigger, 'pointerdown', {
        button: 0,
        pointerId: 2,
        pointerType: 'touch',
        isPrimary: false,
        clientX: 48,
        clientY: 48,
      })
      const armedTouch = trigger.className.includes('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts, 'secondary touch finger committed POST!').toEqual([])
      expect(armedTouch, 'secondary touch finger armed .holding!').toBe(false)

      // 2. Secondary pen pointer (isPrimary: false) must also be ignored
      dispatchPointer(trigger, 'pointerdown', {
        button: 0,
        pointerId: 3,
        pointerType: 'pen',
        isPrimary: false,
        clientX: 48,
        clientY: 48,
      })
      const armedPen = trigger.className.includes('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts, 'secondary pen pointer committed POST!').toEqual([])
      expect(armedPen, 'secondary pen pointer armed .holding!').toBe(false)

      // 3. Control: genuine primary touch (isPrimary: true) still arms and commits cleanly
      dispatchPointer(trigger, 'pointerdown', {
        button: 0,
        pointerId: 1,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 48,
        clientY: 48,
      })
      expect(trigger.className).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
    },
  )
})

describe('FINDING 2 [BLOCKING · Life-safety / issue 961 confirm-step stranding] — touchcancel and contextmenu (macOS Ctrl+Click / mobile long-press) must close open .confirmstep and never strand stepPointerDownRef', () => {
  it.each(PANELS)(
    '$name: non-bubbling touchcancel while pressing Confirm inside .confirmstep must close .confirmstep cleanly with zero leaked listeners',
    async ({ selector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      const tracked = new Set(['touchcancel', 'contextmenu', 'pointercancel'])
      const origAdd = window.addEventListener.bind(window)
      const origRemove = window.removeEventListener.bind(window)
      const active = new Map<string, Set<EventListenerOrEventListenerObject>>()
      const keyOf = (type: string, opts?: boolean | AddEventListenerOptions) => {
        const cap = typeof opts === 'boolean' ? opts : Boolean(opts && opts.capture)
        return `${type}:${cap}`
      }
      vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          let set = active.get(k)
          if (!set) { set = new Set(); active.set(k, set) }
          set.add(listener)
        }
        return origAdd(type, listener as EventListenerOrEventListenerObject, options)
      })
      vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          const set = active.get(k)
          if (set) {
            set.delete(listener)
            if (set.size === 0) active.delete(k)
          }
        }
        return origRemove(type, listener as EventListenerOrEventListenerObject, options)
      })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(document.activeElement).toBe(step)
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      // Touch press inside .confirmstep latches stepPointerDownRef; blur(relatedTarget: null) is suppressed
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 304, pointerType: 'touch', isPrimary: true })
      act(() => { step.blur() })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()

      // System gesture cancels touch via non-bubbling touchcancel (without pointercancel)
      act(() => {
        confirmBtn.dispatchEvent(new Event('touchcancel', { bubbles: false }))
      })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect([...active.keys()]).toEqual([])
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: macOS Ctrl+Click (button: 0, ctrlKey: true) and mobile long-press contextmenu inside .confirmstep must close .confirmstep instead of stranding it armed',
    async ({ selector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. macOS Ctrl+Click on Confirm: button=0, ctrlKey=true -> blur(relatedTarget: null) -> contextmenu (no pointerup/mouseup)
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm1 = within(step1).getByRole('button', { name: confirmName })
      fireEvent.pointerDown(confirm1, { button: 0, ctrlKey: true, pointerId: 401, isPrimary: true })
      fireEvent.mouseDown(confirm1, { button: 0, ctrlKey: true })
      act(() => { step1.blur() })
      fireEvent.blur(step1, { relatedTarget: null })
      fireEvent.contextMenu(confirm1)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Touch long-press contextmenu inside .confirmstep: button=0 touch -> blur(relatedTarget: null) -> contextmenu (no pointerup)
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm2 = within(step2).getByRole('button', { name: confirmName })
      fireEvent.pointerDown(confirm2, { button: 0, pointerId: 402, pointerType: 'touch', isPrimary: true })
      act(() => { step2.blur() })
      fireEvent.blur(step2, { relatedTarget: null })
      fireEvent.contextMenu(confirm2)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])
    },
  )
})
