// Red-first regressions for the 4 #563 Chromium UI integration follow-up findings:
// 1. Shift/Tab modifier clears pre-load touch contact; preserve unchanged article 911 tap
//    across mount; blur substituted target on suppressed release so Enter cannot activate it.
// 2. Overlapping touch + mouse presses (both press orders, spaced timings) must not let a
//    mouse release on plain header text clear the unmoved touch guard.
// 3. After a 503 failure, the original Send report button must stay disabled for the unchanged
//    draft so the distinct retry button is the sole send control; editing clears that state.
// 4. Keep intended keyboard focus visible in the viewport when earlier urgent guidance or
//    appeal failure notices shift layout above it, without moving focus away.
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response, staticDocument } from './FrontDoor.fixture'
import {
  captureStartupFallbackSnapshot,
  isPointerPressHeld,
  resetInputSafetyForTests,
} from './inputSafety'
import { router } from './router'
import { StandingHelpEnhancement } from './SafetyLine'

const A = 'fictional-followup-receipt-a'
const B = 'fictional-followup-receipt-b'
const C = 'fictional-followup-receipt-c'
const REPORT_ID: Record<string, string> = {
  [A]: '10000000-0000-4000-8000-000000000601',
  [B]: '10000000-0000-4000-8000-000000000602',
  [C]: '10000000-0000-4000-8000-000000000603',
}
const reportLabel = 'What is happening, and where?'
const appealLabel = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const warningHeading = 'If someone may be in danger, call 911 now'

function receiptPayload(receipt: string, extra: Record<string, unknown> = {}) {
  return admitted({
    card_id: REPORT_ID[receipt].replace(/60(\d)$/, '61$1'),
    report_id: REPORT_ID[receipt],
    receipt,
    render_token: `${receipt}-render`,
    ...extra,
  })
}

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

function setViewport(width: number, height: number) {
  Object.defineProperty(window, 'innerWidth', { configurable: true, writable: true, value: width })
  Object.defineProperty(window, 'innerHeight', { configurable: true, writable: true, value: height })
  window.dispatchEvent(new Event('resize'))
}

function setScrollY(y: number) {
  Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: y })
  window.dispatchEvent(new Event('scroll'))
}

function dispatchPointerEvent(
  target: EventTarget,
  type: 'pointerdown' | 'pointerup' | 'pointercancel',
  init: { pointerId: number; pointerType: string; button?: number; clientX?: number; clientY?: number },
) {
  const event = new MouseEvent(type, {
    bubbles: true,
    cancelable: true,
    button: init.button ?? 0,
    clientX: init.clientX ?? 0,
    clientY: init.clientY ?? 0,
  })
  Object.defineProperty(event, 'pointerId', { value: init.pointerId })
  Object.defineProperty(event, 'pointerType', { value: init.pointerType })
  target.dispatchEvent(event)
  return event
}

function dispatchClick(
  target: EventTarget,
  init: MouseEventInit & { pointerType?: string; pointerId?: number } = {},
) {
  const { pointerType, pointerId, ...mouseInit } = init
  const event = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0, ...mouseInit })
  if (pointerType !== undefined) Object.defineProperty(event, 'pointerType', { value: pointerType })
  if (pointerId !== undefined) Object.defineProperty(event, 'pointerId', { value: pointerId })
  target.dispatchEvent(event)
  return event
}

function mockRect(el: Element, rect: Partial<DOMRect>) {
  const top = rect.top ?? 0
  const left = rect.left ?? 0
  const width = rect.width ?? 100
  const height = rect.height ?? 32
  return vi.spyOn(el, 'getBoundingClientRect').mockReturnValue({
    top,
    left,
    width,
    height,
    right: left + width,
    bottom: top + height,
    x: left,
    y: top,
    toJSON: () => ({}),
  })
}

async function mountEmergencyHelpOverFallback(scrollStart = 120) {
  resetInputSafetyForTests()
  setViewport(320, 568)
  setScrollY(scrollStart)
  captureStartupFallbackSnapshot()
  const rootEl = document.getElementById('root')!
  router.update({ history: createMemoryHistory({ initialEntries: ['/emergency-help'] }) })
  await router.load()
  const view = render(
    <>
      <StandingHelpEnhancement router={router} />
      <RouterProvider router={router} />
    </>,
    { container: rootEl },
  )
  await waitFor(() => expect(rootEl.querySelector('main[data-emergency-help]')).not.toBeNull())
  return { rootEl, view }
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  resetInputSafetyForTests()
  setViewport(1024, 768)
  setScrollY(0)
})

describe('Finding 1: modifier keys, article 911 tap across mount, and focus not stranded on suppressed target', () => {
  it.each(['Shift', 'Tab'] as const)(
    'cancels pre-load touch release onto Campus Safety on /emergency-help even after %s press+release while touching, and blurs substituted focus',
    async (modifierKey) => {
      const restore = staticDocument()
      try {
        const { view } = await mountEmergencyHelpOverFallback(120)
        // Scroll resets to 0 after mount.
        setScrollY(0)

        const main = document.querySelector<HTMLElement>('main[data-emergency-help]')!
        const campusSafety = within(main).getByRole('link', { name: '555-0199 (demo)' })

        // Simulate browser focusing the substituted target before release (e.g., via Tab or compat focus).
        campusSafety.focus()
        expect(document.activeElement).toBe(campusSafety)

        // User presses and releases Shift/Tab while still holding the pre-load touch contact.
        window.dispatchEvent(new KeyboardEvent('keydown', { key: modifierKey, bubbles: true, cancelable: true }))
        window.dispatchEvent(new KeyboardEvent('keyup', { key: modifierKey, bubbles: true, cancelable: true }))

        // Now the unmoved pre-load touch releases over enabled Campus Safety.
        let reachedCaptureUncanceled = false
        const captureObserver = (event: MouseEvent) => {
          if (!event.defaultPrevented) reachedCaptureUncanceled = true
        }
        document.addEventListener('click', captureObserver, true)
        try {
          dispatchPointerEvent(campusSafety, 'pointerup', {
            pointerId: 2,
            pointerType: 'touch',
            clientX: 120,
            clientY: 220,
          })
          campusSafety.dispatchEvent(new Event('touchend', { bubbles: true, cancelable: true }))
          const clickEvent = dispatchClick(campusSafety, {
            pointerType: 'touch',
            pointerId: 2,
            detail: 1,
            clientX: 120,
            clientY: 220,
          })
          expect(clickEvent.defaultPrevented).toBe(true)
          expect(reachedCaptureUncanceled).toBe(false)
        } finally {
          document.removeEventListener('click', captureObserver, true)
        }

        // Suppressed target MUST NOT retain keyboard focus so immediate Enter cannot activate it.
        expect(document.activeElement).not.toBe(campusSafety)
        expect(campusSafety.contains(document.activeElement)).toBe(false)

        // A genuine fresh independent Tab + Enter keyboard gesture afterward works normally.
        window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
        campusSafety.focus()
        let keyboardAllowed = false
        campusSafety.addEventListener(
          'click',
          (e) => {
            keyboardAllowed = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )
        window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
        dispatchClick(campusSafety, { detail: 0, clientX: 0, clientY: 0, screenX: 0, screenY: 0, pointerType: '' })
        expect(keyboardAllowed).toBe(true)

        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it('does not falsely suppress an unchanged deliberate article 911 tap across /emergency-help mount (even with Shift and no-op scroll/resize)', async () => {
    const restore = staticDocument()
    try {
      resetInputSafetyForTests()
      setViewport(320, 568)
      setScrollY(0)
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      const fallback911 = rootEl.querySelector<HTMLAnchorElement>('a[href="tel:911"]')!

      dispatchPointerEvent(fallback911, 'pointerdown', {
        pointerId: 3,
        pointerType: 'touch',
        clientX: 80,
        clientY: 140,
      })

      router.update({ history: createMemoryHistory({ initialEntries: ['/emergency-help'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('main[data-emergency-help]')).not.toBeNull())

      // No-op scroll/resize events at the exact same offset/size and a Shift keypress must not mark the press shifted.
      window.dispatchEvent(new Event('scroll'))
      window.dispatchEvent(new Event('resize'))
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Shift', bubbles: true }))
      window.dispatchEvent(new KeyboardEvent('keyup', { key: 'Shift', bubbles: true }))

      const mounted911 = within(rootEl.querySelector('main[data-emergency-help]')!).getByRole('link', { name: '911' })
      let allowed = false
      mounted911.addEventListener(
        'click',
        (e) => {
          allowed = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchPointerEvent(mounted911, 'pointerup', {
        pointerId: 3,
        pointerType: 'touch',
        clientX: 80,
        clientY: 140,
      })
      dispatchClick(mounted911, { pointerType: 'touch', pointerId: 3, detail: 1, clientX: 80, clientY: 140 })
      expect(allowed).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('Finding 2: overlapping touch + mouse presses never clear the unmoved touch guard', () => {
  it('blocks unmoved pre-load touch release onto Campus Safety when mouse presses and releases plain header text (touch before load, mouse post-load)', async () => {
    const restore = staticDocument()
    try {
      const { view } = await mountEmergencyHelpOverFallback(120)
      const headerNote = document.querySelector<HTMLElement>('#standing-safety .safety-line')!
      // Mouse presses plain header text AFTER mount while pre-load finger is still held.
      dispatchPointerEvent(headerNote, 'pointerdown', {
        pointerId: 1,
        pointerType: 'mouse',
        clientX: 20,
        clientY: 12,
      })
      headerNote.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
      setScrollY(0)

      // Release mouse on the same plain non-link header text.
      dispatchPointerEvent(headerNote, 'pointerup', {
        pointerId: 1,
        pointerType: 'mouse',
        clientX: 20,
        clientY: 12,
      })
      headerNote.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
      dispatchClick(headerNote, { pointerType: 'mouse', pointerId: 1, detail: 1, clientX: 20, clientY: 12 })

      // 110ms later, lift the unmoved pre-load finger over Campus Safety.
      await new Promise((resolve) => setTimeout(resolve, 110))
      const campusSafety = within(document.querySelector('main[data-emergency-help]')!).getByRole('link', {
        name: '555-0199 (demo)',
      })
      campusSafety.focus()
      dispatchPointerEvent(campusSafety, 'pointerup', {
        pointerId: 2,
        pointerType: 'touch',
        clientX: 120,
        clientY: 220,
      })
      const touchClick = dispatchClick(campusSafety, {
        pointerType: 'touch',
        pointerId: 2,
        detail: 1,
        clientX: 120,
        clientY: 220,
      })
      expect(touchClick.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(campusSafety)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('blocks unmoved pre-load touch release onto 911 when both touch and mouse started pre-load and mouse releases plain header text first', async () => {
    const restore = staticDocument()
    try {
      const { view } = await mountEmergencyHelpOverFallback(120)
      setScrollY(0)
      const headerNote = document.querySelector<HTMLElement>('#standing-safety .safety-line')!

      // Mouse orphan release on plain header text first.
      dispatchPointerEvent(headerNote, 'pointerup', {
        pointerId: 1,
        pointerType: 'mouse',
        clientX: 20,
        clientY: 12,
      })
      headerNote.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
      dispatchClick(headerNote, { pointerType: 'mouse', pointerId: 1, detail: 1, clientX: 20, clientY: 12 })

      // 110ms later, unmoved pre-load finger lifts over 911 in mounted main.
      await new Promise((resolve) => setTimeout(resolve, 110))
      const main911 = within(document.querySelector('main[data-emergency-help]')!).getByRole('link', { name: '911' })
      dispatchPointerEvent(main911, 'pointerup', {
        pointerId: 2,
        pointerType: 'touch',
        clientX: 80,
        clientY: 140,
      })
      const touchClick = dispatchClick(main911, {
        pointerType: 'touch',
        pointerId: 2,
        detail: 1,
        clientX: 80,
        clientY: 140,
      })
      expect(touchClick.defaultPrevented).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it.each(['touch-first', 'mouse-first'] as const)(
    'blocks unmoved touch release onto Campus Safety across mount with 90ms press gap and 110ms release gap (%s)',
    async (pressOrder) => {
      const restore = staticDocument()
      try {
        resetInputSafetyForTests()
        setViewport(320, 568)
        setScrollY(120)
        captureStartupFallbackSnapshot()
        const rootEl = document.getElementById('root')!
        const headerNote = document.querySelector<HTMLElement>('#standing-safety .safety-line')!
        const helpLink = document.querySelector<HTMLAnchorElement>('#standing-safety a[href="/emergency-help"]')!

        if (pressOrder === 'touch-first') {
          dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 40 })
          await new Promise((resolve) => setTimeout(resolve, 90))
          dispatchPointerEvent(headerNote, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 20, clientY: 12 })
          headerNote.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
        } else {
          dispatchPointerEvent(headerNote, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 20, clientY: 12 })
          headerNote.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
          await new Promise((resolve) => setTimeout(resolve, 90))
          dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 40 })
        }
        expect(isPointerPressHeld()).toBe(true)

        router.update({ history: createMemoryHistory({ initialEntries: ['/emergency-help'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('main[data-emergency-help]')).not.toBeNull())
        setScrollY(0)

        // Release mouse on the same plain non-link header text first.
        dispatchPointerEvent(headerNote, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 20, clientY: 12 })
        headerNote.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 20, clientY: 12 }))
        dispatchClick(headerNote, { pointerType: 'mouse', pointerId: 1, detail: 1, clientX: 20, clientY: 12 })

        // Touch contact is still held while mouse release completes!
        expect(isPointerPressHeld()).toBe(true)

        await new Promise((resolve) => setTimeout(resolve, 110))
        const campusSafety = within(document.querySelector('main[data-emergency-help]')!).getByRole('link', {
          name: '555-0199 (demo)',
        })
        campusSafety.focus()
        dispatchPointerEvent(campusSafety, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 40 })
        const touchClick = dispatchClick(campusSafety, {
          pointerType: 'touch',
          pointerId: 2,
          detail: 1,
          clientX: 120,
          clientY: 40,
        })
        expect(touchClick.defaultPrevented).toBe(true)
        expect(document.activeElement).not.toBe(campusSafety)
        view.unmount()
      } finally {
        restore()
      }
    },
  )
})

describe('Finding 3: single send control for unchanged draft after 503 failure', () => {
  it('disables original Send report after 503 for unchanged draft so rapid double-tap sends only once, makes retry sole send control, and re-enables on edit', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        if (posts.length === 1) {
          return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } })
        }
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const draft = 'The fictional north ramp is blocked.'
    expect(draft).toHaveLength(36)
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: draft } })

    const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement
    // First tap submits and receives immediate 503.
    await act(async () => {
      fireEvent.click(sendBtn)
    })
    await waitFor(() => expect(document.getElementById('report-status')?.textContent).toContain('We could not confirm'))

    // Original submit button MUST be disabled for the unchanged failed draft.
    expect(sendBtn.disabled).toBe(true)
    const retryBtn = within(document.getElementById('report-status')!).getByRole('button', {
      name: 'Send report again',
    }) as HTMLButtonElement
    expect(retryBtn.disabled).toBe(false)

    // Rapid second tap (~45.6ms later) on the original button (and form submit) MUST NOT fire a duplicate request.
    await new Promise((resolve) => setTimeout(resolve, 46))
    await act(async () => {
      fireEvent.click(sendBtn)
      fireEvent.submit(sendBtn.closest('form')!)
    })
    expect(posts).toHaveLength(1)

    // Deliberate edit clears the failed-unchanged state, re-enables normal submit, and leaves a single enabled send control.
    fireEvent.change(field, { target: { value: `${draft} Near door two.` } })
    expect(sendBtn.disabled).toBe(false)
    expect(within(document.getElementById('report-status')!).queryByRole('button', { name: 'Send report again' })).toBeNull()

    // Editing back to the original draft after clearing still keeps normal submit enabled as the single control.
    fireEvent.change(field, { target: { value: draft } })
    expect(sendBtn.disabled).toBe(false)
    await act(async () => {
      fireEvent.click(sendBtn)
    })
    await waitFor(() => expect(posts).toHaveLength(2))
    expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
  })

  it('supports immediate keyboard retry via Send report again with no artificial timer', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        if (posts.length === 1) {
          return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } })
        }
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional south ramp rail is loose.')
    await waitFor(() => expect(document.getElementById('report-status')?.textContent).toContain('We could not confirm'))

    const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement
    const retryBtn = within(document.getElementById('report-status')!).getByRole('button', {
      name: 'Send report again',
    }) as HTMLButtonElement
    expect(sendBtn.disabled).toBe(true)
    expect(retryBtn.disabled).toBe(false)

    retryBtn.focus()
    expect(document.activeElement).toBe(retryBtn)
    await act(async () => {
      fireEvent.click(retryBtn)
    })
    await waitFor(() => expect(posts).toHaveLength(2))
    expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
  })
})

describe('Finding 4: keep intended keyboard focus visible in viewport on layout shift from earlier cases', () => {
  it('scrolls B’s focused 911 link into view (instant/reduced-motion-safe) when earlier appeal A resolves urgently, without moving focus or hiding A', async () => {
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    setViewport(390, 844)
    await at('/')
    // Admit A and start appeal A (pending).
    sendReport('The fictional ramp needs repair.')
    await act(async () => {
      held[0].resolve(response(receiptPayload(A)))
    })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Queue B and focus B's 911 link inside #report-status.
    sendReport('The fictional sink is leaking.')
    await act(async () => {
      held[2].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: false,
        }),
      )
    })
    const status = document.getElementById('report-status')!
    const b911 = within(status).getByRole('link', { name: '911' })
    b911.focus()
    expect(document.activeElement).toBe(b911)

    // Simulate A's urgent warning pushing B's focused 911 offscreen (y=1228.33 at 390x844).
    mockRect(b911, { top: 1228.33, left: 40, width: 32, height: 24 })
    const scrollSpy = vi.fn()
    Object.defineProperty(b911, 'scrollIntoView', { configurable: true, value: scrollSpy })

    await act(async () => {
      held[1].resolve(
        response({
          disposition: 'appealed',
          report_id: REPORT_ID[A],
          words: null,
          emergency_redirect: true,
        }),
      )
    })

    // Focus stays on B's 911, scrollIntoView keeps it visible without smooth motion, and urgent A stays discoverable.
    expect(document.activeElement).toBe(b911)
    expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', inline: 'nearest', behavior: 'instant' })
    const urgentA = screen.getByRole('region', { name: warningHeading })
    expect(within(urgentA).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    expect(urgentA.querySelector('[aria-live="assertive"]')).not.toBeNull()
  })

  it('scrolls C’s focused status into view when 403 refusals arrive for appeals A and B above it, without moving focus', async () => {
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    setViewport(1280, 900)
    await at('/')

    // Admit A, start appeal A.
    sendReport('The fictional east door is stuck.')
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'East door appeal.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Admit B, start appeal B.
    sendReport('The fictional west door is stuck.')
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'West door appeal.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Admit C -> focus lands on C's status.
    sendReport('The fictional north door is stuck.')
    await act(async () => { held[4].resolve(response(receiptPayload(C))) })
    const status = document.getElementById('report-status')!
    expect(document.activeElement).toBe(status)

    const scrollSpy = vi.fn()
    Object.defineProperty(status, 'scrollIntoView', { configurable: true, value: scrollSpy })

    // First 403 leaves status onscreen (no unnecessary scroll).
    const rectSpy = mockRect(status, { top: 420, left: 200, width: 600, height: 80 })
    await act(async () => {
      held[1].resolve(new Response('{}', { status: 403, headers: { 'Content-Type': 'application/json' } }))
    })
    expect(document.activeElement).toBe(status)
    expect(scrollSpy).not.toHaveBeenCalled()

    // Second 403 pushes C's focused status offscreen (y=932.72 at 1280x900).
    rectSpy.mockReturnValue({
      top: 932.72,
      left: 200,
      width: 600,
      height: 80,
      right: 800,
      bottom: 1012.72,
      x: 200,
      y: 932.72,
      toJSON: () => ({}),
    })
    await act(async () => {
      held[3].resolve(new Response('{}', { status: 403, headers: { 'Content-Type': 'application/json' } }))
    })
    expect(document.activeElement).toBe(status)
    expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', inline: 'nearest', behavior: 'instant' })
  })
})

describe('R1 Attacker regressions (1/4/2): all 7 findings', () => {
  it('[R1-1 P0] second touch/pen graze on plain text after fallback mount does not clear preLoadPressPossible', async () => {
    const restore = staticDocument()
    try {
      const { view } = await mountEmergencyHelpOverFallback(120)
      setScrollY(0)
      const main = document.querySelector<HTMLElement>('main[data-emergency-help]')!
      const plainHeading = within(main).getByRole('heading', { level: 1 })
      const campusSafety = within(main).getByRole('link', { name: '555-0199 (demo)' })

      // Palm/thumb second touch contact grazes plain non-interactive heading after mount.
      dispatchPointerEvent(plainHeading, 'pointerdown', {
        pointerId: 7,
        pointerType: 'touch',
        clientX: 16,
        clientY: 16,
      })
      plainHeading.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
      dispatchPointerEvent(plainHeading, 'pointerup', {
        pointerId: 7,
        pointerType: 'touch',
        clientX: 16,
        clientY: 16,
      })
      dispatchClick(plainHeading, { pointerType: 'touch', pointerId: 7, detail: 1, clientX: 16, clientY: 16 })

      // Now the unmoved pre-load finger (pointerId 2) lifts over Campus Safety.
      dispatchPointerEvent(campusSafety, 'pointerup', {
        pointerId: 2,
        pointerType: 'touch',
        clientX: 120,
        clientY: 220,
      })
      const strayClick = dispatchClick(campusSafety, {
        pointerType: 'touch',
        pointerId: 2,
        detail: 1,
        clientX: 120,
        clientY: 220,
      })
      expect(strayClick.defaultPrevented).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R1-2a P1] pointerId reuse within 450ms does not falsely suppress a fresh deliberate tel:911 tap', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      return new Response(null, { status: 404 })
    })
    await at('/')
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
    const tel911 = within(guidance).getByRole('link', { name: '911' })

    // First touch (pointerId 2) starts on Help, shifts, and settles without clicking.
    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 100, clientY: 160 })
    setViewport(360, 640)
    dispatchPointerEvent(helpLink, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 100, clientY: 160 })

    // Within 450ms, a fresh deliberate touch reuses pointerId 2 on tel:911.
    let dialed911 = false
    tel911.addEventListener('click', (e) => { dialed911 = !e.defaultPrevented; e.preventDefault() }, { once: true })
    dispatchPointerEvent(tel911, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 140 })
    dispatchPointerEvent(tel911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 140 })
    dispatchClick(tel911, { pointerType: 'touch', pointerId: 2, detail: 1, clientX: 80, clientY: 140 })
    expect(dialed911).toBe(true)
  })

  it('[R1-2b P1] pointerId reuse within 450ms after valid Campus Safety tap does not allow mismatched Help -> Campus Safety bypass', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      return new Response(null, { status: 404 })
    })
    await at('/')
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
    const campus = within(guidance).getByRole('link', { name: '555-0199 (demo)' })

    // First touch (pointerId 2) starts and releases on Campus Safety (unshifted) without emitting click yet.
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 160 })
    dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 160 })

    // Within 450ms, new gesture reuses pointerId 2 starting on Help, shifting onto Campus Safety.
    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 160 })
    setViewport(320, 640)
    dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 160 })
    const wrongCampus = dispatchClick(campus, { pointerType: 'touch', pointerId: 2, detail: 1, clientX: 120, clientY: 160 })
    expect(wrongCampus.defaultPrevented).toBe(true)
  })

  it('[R1-2c P1] pre-load pointerup with distinct pointerId still creates orphanTouchUp even when another touch is already in settledTouches', async () => {
    const restore = staticDocument()
    try {
      const { view } = await mountEmergencyHelpOverFallback(120)
      setScrollY(0)
      const main = document.querySelector<HTMLElement>('main[data-emergency-help]')!
      const campus = within(main).getByRole('link', { name: '555-0199 (demo)' })

      // Finger 5 starts and settles on Campus Safety (unshifted, valid target in settledTouches).
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 5, pointerType: 'touch', clientX: 120, clientY: 220 })
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 5, pointerType: 'touch', clientX: 120, clientY: 220 })

      // Pre-load finger 9 (not in activeTouches or settledTouches) lifts over Campus Safety.
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 9, pointerType: 'touch', clientX: 120, clientY: 220 })
      const strayClick = dispatchClick(campus, { pointerType: 'touch', pointerId: 9, detail: 1, clientX: 120, clientY: 220 })
      expect(strayClick.defaultPrevented).toBe(true)

      // Finger 5's own legitimate tap click must still be allowed afterward (not stolen by finger 9).
      let finger5Allowed = false
      campus.addEventListener('click', (e) => { finger5Allowed = !e.defaultPrevented; e.preventDefault() }, { once: true })
      dispatchClick(campus, { pointerType: 'touch', pointerId: 5, detail: 1, clientX: 120, clientY: 220 })
      expect(finger5Allowed).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R1-3a P1] empty-pointerType click on plain text does not drain a still-held activeTouch', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      return new Response(null, { status: 404 })
    })
    await at('/')
    const heading = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })

    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 100, clientY: 160 })
    expect(isPointerPressHeld()).toBe(true)

    // Empty-pointerType pointer click lands on plain text while finger 3 is still down.
    dispatchClick(heading, { pointerType: '', detail: 1, clientX: 20, clientY: 20 })
    expect(isPointerPressHeld()).toBe(true)
  })

  it('[R1-3b P1] empty-pointerType click on plain text does not drain a shifted settledTouch waiting to cancel compat click', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })
    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'The fictional latch is loose.' } })
    const heading = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 4, pointerType: 'touch', clientX: 100, clientY: 160 })
    setViewport(360, 640)
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 4, pointerType: 'touch', clientX: 100, clientY: 160 })

    // Plain-text empty-pointerType click must not consume the shifted settled touch.
    dispatchClick(heading, { pointerType: '', detail: 1, clientX: 20, clientY: 20 })

    let compatClick!: MouseEvent
    await act(async () => {
      compatClick = dispatchClick(sendBtn, { pointerType: '', detail: 1, clientX: 100, clientY: 160 })
    })
    expect(compatClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
  })

  it('[R1-4 P1] falls back to scrollIntoView without behavior: instant when browser throws TypeError (older Safari/Firefox/Chromium)', async () => {
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    setViewport(390, 844)
    await at('/')
    sendReport('The fictional ramp needs repair.')
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Emergency at ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    sendReport('The fictional sink is leaking.')
    await act(async () => {
      held[2].resolve(response({ disposition: 'queued', card_id: null, report_id: null, receipt: null, render_token: null, emergency_redirect: false }))
    })
    const b911 = within(document.getElementById('report-status')!).getByRole('link', { name: '911' })
    b911.focus()
    mockRect(b911, { top: 1200, left: 40, width: 32, height: 24 })
    const scrollSpy = vi.fn((arg?: ScrollIntoViewOptions) => {
      if (arg && arg.behavior === 'instant') throw new TypeError("Unsupported ScrollBehavior 'instant'")
    })
    Object.defineProperty(b911, 'scrollIntoView', { configurable: true, value: scrollSpy })

    await act(async () => {
      held[1].resolve(response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }))
    })

    // Must not crash <main>; falls back to { block: 'nearest', inline: 'nearest' }.
    expect(document.querySelector('main')).not.toBeNull()
    expect(within(screen.getByRole('region', { name: warningHeading })).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    expect(document.activeElement).toBe(b911)
    expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', inline: 'nearest' })
  })

  it('[R1-5 P1] pressing Enter or Space during the 450ms touch compat window does not wipe settledTouches', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })
    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'The fictional hall rail is bent.' } })
    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 6, pointerType: 'touch', clientX: 100, clientY: 160 })
    setViewport(360, 640)
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 6, pointerType: 'touch', clientX: 100, clientY: 160 })

    // Enter and Space pressed during 450ms compat window must not disarm the compat click guard.
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
    window.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true }))

    const delayedCompatClick = dispatchClick(sendBtn, { pointerType: '', detail: 1, clientX: 100, clientY: 160 })
    expect(delayedCompatClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
  })

  it('[R1-6 P2] synchronous form submit in the microtask right after 503 reject (before React commit) cannot fire a duplicate POST', async () => {
    const held = deferred()
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        if (posts.length === 1) return held.promise
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'The fictional north gate is stuck.' } })
    const form = field.closest('form')!
    fireEvent.submit(form)
    expect(posts).toHaveLength(1)

    // Resolve 503 and fire submit in the immediate microtask before React commits state='failed'.
    held.resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    await Promise.resolve()
    await Promise.resolve()
    await Promise.resolve()
    await act(async () => {
      fireEvent.submit(form)
    })
    expect(posts).toHaveLength(1)
  })

  it('[R1-7 P2] keepFocusedInViewport respects visualViewport offsetTop/offsetLeft and re-runs when shownReceipt flips A -> null', async () => {
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', {
      configurable: true,
      value: { width: 390, height: 400, offsetTop: 200, offsetLeft: 0 },
    })
    try {
      await at('/')
      // Admit A and return 403 for appeal A (kept while A is shown).
      sendReport('The fictional ramp needs repair.')
      await act(async () => { held[0].resolve(response(receiptPayload(A))) })
      fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Appeal A.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
      await act(async () => {
        held[1].resolve(new Response('{}', { status: 403, headers: { 'Content-Type': 'application/json' } }))
      })

      // Focus the report textarea; rect.top=100 is below 0 but ABOVE visualViewport.offsetTop=200!
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Second fictional report.' } })
      const askLink = screen.getByRole('link', { name: 'Ask a person at the campus' })
      askLink.focus()
      mockRect(askLink, { top: 100, left: 20, width: 180, height: 24 })
      const scrollSpy = vi.fn()
      Object.defineProperty(askLink, 'scrollIntoView', { configurable: true, value: scrollSpy })

      // Submitting B flips state 'done' -> 'sending' and shownReceipt A -> null,
      // newly mounting A's notice above the form with the exact same `notices` array reference.
      await act(async () => {
        fireEvent.submit(field.closest('form')!)
      })
      expect(scrollSpy).toHaveBeenCalledWith({ block: 'nearest', inline: 'nearest', behavior: 'instant' })
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as { visualViewport?: unknown }).visualViewport
    }
  })
})
