// Red-first regressions for Wave H (#3671 / #3672 / #563) member report
// touch, focus, urgent-appeal, and pre-load standing-header geometry safety.
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response, staticDocument } from './FrontDoor.fixture'
import {
  captureStartupFallbackSnapshot,
  disarmConsequentialPresses,
  hasArmedPointerPress,
  isPointerPressHeld,
  protectUrgentFocus,
  resetInputSafetyForTests,
} from './inputSafety'
import { router } from './router'
import { StandingHelpEnhancement } from './SafetyLine'

const A = 'fictional-wave-h-receipt-a'
const B = 'fictional-wave-h-receipt-b'
const REPORT_ID: Record<string, string> = {
  [A]: '10000000-0000-4000-8000-000000000701',
  [B]: '10000000-0000-4000-8000-000000000702',
}
const reportLabel = 'What is happening, and where?'
const appealLabel = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const warningHeading = 'If someone may be in danger, call 911 now'

function receiptPayload(receipt: string, extra: Record<string, unknown> = {}) {
  return admitted({
    card_id: REPORT_ID[receipt].replace(/70(\d)$/, '71$1'),
    report_id: REPORT_ID[receipt],
    receipt,
    render_token: `${receipt}-render`,
    ...extra,
  })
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

function dispatchCompatMouseDownWithBrowserFocusBehavior(
  target: HTMLElement,
  init: MouseEventInit = {},
) {
  const event = new MouseEvent('mousedown', {
    bubbles: true,
    cancelable: true,
    button: 0,
    ...init,
  })
  target.dispatchEvent(event)
  // Real Chromium default action of an uncanceled compatibility mousedown:
  // focuses the nearest focusable ancestor, or blurs activeElement to body if none.
  if (!event.defaultPrevented) {
    const focusable = target.closest<HTMLElement>(
      'a[href], button:not(:disabled), textarea:not(:disabled), input:not(:disabled), [tabindex]:not([tabindex="-1"])',
    )
    if (focusable) {
      focusable.focus()
    } else if (document.activeElement instanceof HTMLElement && document.activeElement !== document.body) {
      document.activeElement.blur()
    }
  }
  return event
}

// Compute the next focusable control in DOM tab order from `current` (matching
// one Tab press in a browser when sequential focus navigation starts at `current`).
function nextTabStopFrom(current: Element | null): HTMLElement | null {
  const tabbable = [
    ...document.querySelectorAll<HTMLElement>(
      'a[href], button:not(:disabled), textarea:not(:disabled), input:not(:disabled), select:not(:disabled), [tabindex]',
    ),
  ].filter((el) => {
    const ti = el.getAttribute('tabindex')
    return ti === null || Number(ti) >= 0
  })
  if (!current || current === document.body) return tabbable[0] ?? null
  for (const el of tabbable) {
    if (el === current) continue
    const pos = current.compareDocumentPosition(el)
    if ((pos & Node.DOCUMENT_POSITION_FOLLOWING) !== 0 || (pos & Node.DOCUMENT_POSITION_CONTAINED_BY) !== 0) {
      return el
    }
  }
  return null
}

afterEach(() => {
  vi.useRealTimers()
  window.getSelection()?.removeAllRanges()
  document.documentElement.style.fontSize = ''
  cleanup()
  vi.restoreAllMocks()
  resetInputSafetyForTests()
})

describe('#3672 Cases 1 & 2: urgent reply followed by release of earlier held touch/pointer', () => {
  it.each([
    ['with edit B before Enter (Case 1)', true],
    ['without edit B before Enter (Case 2)', false],
  ] as const)(
    'keeps focus on urgent heading so one Tab reaches its first emergency link when earlier touch lifts over paragraph (%s)',
    async (_label, typeB) => {
      const held: ReturnType<typeof deferred>[] = []
      const posts: unknown[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        if (url === '/api/reports' && init?.method === 'POST') {
          posts.push(JSON.parse(String(init.body)))
          const reply = deferred()
          held.push(reply)
          return reply.promise
        }
        return new Response(null, { status: 404 })
      })

      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      field.focus()
      fireEvent.change(field, { target: { value: 'Fictional service door.' } })

      const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement
      expect(sendBtn.disabled).toBe(false)

      // Hold enabled Send report via touch pointerdown + touchstart.
      dispatchPointerEvent(sendBtn, 'pointerdown', {
        pointerId: 2,
        pointerType: 'touch',
        clientX: 90,
        clientY: 280,
      })
      sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))

      if (typeB) {
        fireEvent.change(field, { target: { value: 'Fictional service door.B' } })
      }

      // Tab to Send report and press Enter (keyboard submit).
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      sendBtn.focus()
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
      await act(async () => {
        dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, screenX: 0, screenY: 0, pointerType: '' })
      })
      expect(posts).toHaveLength(1)

      // Return queued emergency reply to the keyboard action.
      await act(async () => {
        held[0].resolve(
          response({
            disposition: 'queued',
            card_id: null,
            report_id: null,
            receipt: null,
            render_token: null,
            emergency_redirect: true,
          }),
        )
      })

      const main = screen.getByRole('main')
      const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
      const firstUrgent911 = within(urgentHeading).getByRole('link', { name: '911' })
      expect(document.activeElement).toBe(urgentHeading)

      // Lift earlier touch over the paragraph: pointerup -> compat mousedown (with focus-steal attempt) -> mouseup -> click.
      const paragraph = main.querySelector<HTMLParagraphElement>('p')!
      let compatDown!: MouseEvent
      await act(async () => {
        dispatchPointerEvent(paragraph, 'pointerup', {
          pointerId: 2,
          pointerType: 'touch',
          clientX: 90,
          clientY: 280,
        })
        compatDown = dispatchCompatMouseDownWithBrowserFocusBehavior(paragraph, {
          clientX: 90,
          clientY: 280,
        })
        // Even if a browser still fires a focusout/blur from the urgent heading during compat release,
        // focus MUST be preserved/restored onto the urgent heading.
        urgentHeading.blur()
        paragraph.dispatchEvent(
          new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
        )
        dispatchClick(paragraph, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
        await Promise.resolve()
      })

      // Compatibility mousedown MUST be prevented, focus MUST stay on the urgent heading,
      // ONE Tab MUST reach the first link inside the urgent heading, and request count stays 1.
      expect(compatDown.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(urgentHeading)
      expect(nextTabStopFrom(document.activeElement)).toBe(firstUrgent911)
      expect(posts).toHaveLength(1)

      // Once the stale release has settled, assistive/programmatic focus moves are never hijacked back.
      const bodyCampusSafety = within(main).getByRole('link', { name: '555-0199 (demo)' })
      bodyCampusSafety.focus()
      await act(async () => {
        await Promise.resolve()
      })
      expect(document.activeElement).toBe(bodyCampusSafety)

      // A fresh deliberate touch tap on the urgent 911 link works immediately with zero delay.
      let dialed911 = false
      firstUrgent911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      await act(async () => {
        dispatchPointerEvent(firstUrgent911, 'pointerdown', {
          pointerId: 3,
          pointerType: 'touch',
          clientX: 120,
          clientY: 120,
        })
        dispatchPointerEvent(firstUrgent911, 'pointerup', {
          pointerId: 3,
          pointerType: 'touch',
          clientX: 120,
          clientY: 120,
        })
        const freshDown = dispatchCompatMouseDownWithBrowserFocusBehavior(firstUrgent911, {
          clientX: 120,
          clientY: 120,
        })
        expect(freshDown.defaultPrevented).toBe(false)
        firstUrgent911.dispatchEvent(
          new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 120 }),
        )
        dispatchClick(firstUrgent911, { detail: 1, clientX: 120, clientY: 120, pointerType: '' })
        await Promise.resolve()
      })
      expect(dialed911).toBe(true)
    },
  )

  it('also keeps urgent heading focus and cancels stray click if earlier held touch lifts over a link in the deflection', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement

    dispatchPointerEvent(sendBtn, 'pointerdown', {
      pointerId: 2,
      pointerType: 'touch',
      clientX: 90,
      clientY: 280,
    })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const campusSafety = within(main).getByRole('link', { name: '555-0199 (demo)' })
    expect(document.activeElement).toBe(urgentHeading)

    dispatchPointerEvent(campusSafety, 'pointerup', {
      pointerId: 2,
      pointerType: 'touch',
      clientX: 90,
      clientY: 280,
    })
    const compatDown = dispatchCompatMouseDownWithBrowserFocusBehavior(campusSafety, {
      clientX: 90,
      clientY: 280,
    })
    campusSafety.dispatchEvent(
      new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
    )
    const strayClick = dispatchClick(campusSafety, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })

    expect(compatDown.defaultPrevented).toBe(true)
    expect(strayClick.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(urgentHeading)
    expect(nextTabStopFrom(document.activeElement)).toBe(within(urgentHeading).getByRole('link', { name: '911' }))
    expect(posts).toHaveLength(1)
  })
})

describe('#3672 Case 3: failure (503 / network) or draft edit permanently disarms active held touch/pointer', () => {
  it.each([
    ['503 response with held touch', '503', 'touch'],
    ['network error with held touch', 'network', 'touch'],
    ['503 response with held mouse', '503', 'mouse'],
  ] as const)(
    'never submits the 24-character edited draft when original contact lifts after %s, while fresh press sends immediately',
    async (_label, failureKind, pointerType) => {
      const held: ReturnType<typeof deferred>[] = []
      const posts: { content_text: string }[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        if (url === '/api/reports' && init?.method === 'POST') {
          posts.push(JSON.parse(String(init.body)))
          const reply = deferred()
          held.push(reply)
          return reply.promise
        }
        return new Response(null, { status: 404 })
      })

      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Fictional service door.' } })
      expect(field.value).toHaveLength(23)

      const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement
      expect(sendBtn.disabled).toBe(false)

      // Hold enabled Send report.
      dispatchPointerEvent(sendBtn, 'pointerdown', {
        pointerId: 2,
        pointerType,
        clientX: 90,
        clientY: 280,
      })
      if (pointerType === 'touch') {
        sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
      } else {
        sendBtn.dispatchEvent(
          new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
        )
      }

      // Tab to Send report and press Enter.
      sendBtn.focus()
      await act(async () => {
        dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      })
      expect(posts).toEqual([{ content_text: 'Fictional service door.' }])

      // Return 503 or network failure.
      await act(async () => {
        if (failureKind === '503') {
          held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
        } else {
          held[0].reject(new TypeError('Fictional network failure'))
        }
      })
      expect(sendBtn.disabled).toBe(true)

      // Shift-Tab back to field and append B (24-character draft; ZERO geometry shift!).
      field.focus()
      fireEvent.change(field, { target: { value: 'Fictional service door.B' } })
      expect(field.value).toHaveLength(24)
      expect(sendBtn.disabled).toBe(false)

      // Lift original contact on the now-re-enabled Send report button.
      dispatchPointerEvent(sendBtn, 'pointerup', {
        pointerId: 2,
        pointerType,
        clientX: 90,
        clientY: 280,
      })
      if (pointerType === 'touch') {
        sendBtn.dispatchEvent(new Event('touchend', { bubbles: true, cancelable: true }))
        dispatchCompatMouseDownWithBrowserFocusBehavior(sendBtn, { clientX: 90, clientY: 280 })
      }
      sendBtn.dispatchEvent(
        new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
      )
      const strayClick = dispatchClick(sendBtn, {
        detail: 1,
        clientX: 90,
        clientY: 280,
        pointerType: pointerType === 'mouse' ? 'mouse' : '',
        pointerId: pointerType === 'mouse' ? 2 : undefined,
      })

      expect(strayClick.defaultPrevented).toBe(true)
      expect(posts).toHaveLength(1)
      expect(document.activeElement).toBe(field)

      // Fresh deliberate press on Send report submits the 24-character draft immediately.
      dispatchPointerEvent(sendBtn, 'pointerdown', {
        pointerId: 3,
        pointerType,
        clientX: 90,
        clientY: 280,
      })
      if (pointerType === 'touch') {
        sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
      } else {
        sendBtn.dispatchEvent(
          new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
        )
      }
      dispatchPointerEvent(sendBtn, 'pointerup', {
        pointerId: 3,
        pointerType,
        clientX: 90,
        clientY: 280,
      })
      if (pointerType === 'touch') {
        sendBtn.dispatchEvent(new Event('touchend', { bubbles: true, cancelable: true }))
        dispatchCompatMouseDownWithBrowserFocusBehavior(sendBtn, { clientX: 90, clientY: 280 })
      }
      sendBtn.dispatchEvent(
        new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }),
      )
      await act(async () => {
        dispatchClick(sendBtn, {
          detail: 1,
          clientX: 90,
          clientY: 280,
          pointerType: pointerType === 'mouse' ? 'mouse' : '',
          pointerId: pointerType === 'mouse' ? 3 : undefined,
        })
      })
      expect(posts).toEqual([
        { content_text: 'Fictional service door.' },
        { content_text: 'Fictional service door.B' },
      ])
    },
  )

  it('disarms held Send report and Say this is wrong contacts on draft edit alone (without prior failure), while fresh press submits', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        posts.push(body)
        if (body.appeal) return response({ disposition: 'appealed', words: 'Held.', emergency_redirect: false })
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional north gate.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Hold Send report, edit draft, lift -> MUST NOT submit.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 4, pointerType: 'touch', clientX: 80, clientY: 260 })
    fireEvent.change(field, { target: { value: 'Fictional north gate is locked.' } })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 4, pointerType: 'touch', clientX: 80, clientY: 260 })
    const blockedReport = dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 260, pointerType: '' })
    expect(blockedReport.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(0)

    // Fresh deliberate tap submits report A.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 5, pointerType: 'touch', clientX: 80, clientY: 260 })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 5, pointerType: 'touch', clientX: 80, clientY: 260 })
    await act(async () => {
      dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 260, pointerType: '' })
    })
    await waitFor(() => expect(posts).toHaveLength(1))

    // Hold Say this is wrong, edit appeal draft, lift -> MUST NOT submit appeal.
    const appealField = screen.getByLabelText<HTMLTextAreaElement>(appealLabel)
    fireEvent.change(appealField, { target: { value: 'Initial fictional contest.' } })
    const appealBtn = screen.getByRole('button', { name: 'Say this is wrong' })
    dispatchPointerEvent(appealBtn, 'pointerdown', { pointerId: 6, pointerType: 'touch', clientX: 80, clientY: 420 })
    fireEvent.change(appealField, { target: { value: 'Edited fictional contest.' } })
    dispatchPointerEvent(appealBtn, 'pointerup', { pointerId: 6, pointerType: 'touch', clientX: 80, clientY: 420 })
    const blockedAppeal = dispatchClick(appealBtn, { detail: 1, clientX: 80, clientY: 420, pointerType: '' })
    expect(blockedAppeal.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(1)

    // Fresh deliberate tap submits edited appeal.
    dispatchPointerEvent(appealBtn, 'pointerdown', { pointerId: 7, pointerType: 'touch', clientX: 80, clientY: 420 })
    dispatchPointerEvent(appealBtn, 'pointerup', { pointerId: 7, pointerType: 'touch', clientX: 80, clientY: 420 })
    await act(async () => {
      dispatchClick(appealBtn, { detail: 1, clientX: 80, clientY: 420, pointerType: '' })
    })
    await waitFor(() => expect(posts).toHaveLength(2))
  })
})

describe('Founder 20 Dec Decision #2: urgent appeal answer arriving while busy (draft, selection, held contact)', () => {
  it('preserves an active text selection and focus when an older appeal resolves urgently, while keeping warning unobscured and announced', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })

    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional hallway lamp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    // Create a non-collapsed text selection inside B's status banner while focus is on document.body.
    ;(document.activeElement as HTMLElement | null)?.blur?.()
    expect(document.activeElement).toBe(document.body)
    const status = document.getElementById('report-status')!
    const strong = status.querySelector('strong')!
    const range = document.createRange()
    range.selectNodeContents(strong)
    const selection = window.getSelection()!
    selection.removeAllRanges()
    selection.addRange(range)
    expect(selection.isCollapsed).toBe(false)
    expect(selection.toString()).toContain('Received.')

    // Older appeal A resolves urgently while the member has an active text selection.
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

    // Selection and focus MUST NOT be stolen; full warning is unobscured and assertively announced.
    expect(selection.isCollapsed).toBe(false)
    expect(selection.toString()).toContain('Received.')
    const warning = screen.getByRole('region', { name: warningHeading })
    expect(document.activeElement).not.toBe(within(warning).getByRole('heading', { name: warningHeading }))
    expect(warning.querySelector('[aria-live="assertive"]')).not.toBeNull()
    expect(within(warning).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
  })

  it('preserves an edited new report draft and editor focus when current receipt appeal resolves urgently', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const seals: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) {
        seals.push(url)
        return response({ sealed: true, already_sealed: false })
      }
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })

    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is trapped at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Member begins editing a new report draft while A's appeal is still in flight.
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional water leak in second stairwell.' } })
    expect(document.activeElement).toBe(field)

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

    // Draft, editor, and focus MUST survive; full warning is unobscured in <main>, announced once, and sealed.
    expect(field.isConnected).toBe(true)
    expect(field.value).toBe('Fictional water leak in second stairwell.')
    expect(document.activeElement).toBe(field)
    const warning = screen.getByRole('region', { name: warningHeading })
    expect(warning.querySelector('[aria-live="assertive"]')).not.toBeNull()
    expect(within(warning).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    expect(seals).toEqual([`/api/reports/${REPORT_ID[A]}/deflection-rendered`])
    // Never render a bogus empty green .banner--ok in .prior-receipt for an emergency-redirected appeal.
    const prior = document.querySelector<HTMLElement>('[data-prior-receipt="true"]')!
    expect(prior.querySelectorAll('.banner--ok')).toHaveLength(1)
    expect(screen.queryByLabelText(appealLabel)).toBeNull()
  })

  it('defers layout-shifting urgent older-appeal insertion while an armed pointer contact is held, announces once immediately, and reveals on release', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    // Member holds an armed pointer contact on plain text (e.g. starting a gesture/selection).
    const heading = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(heading, 'pointerdown', { pointerId: 8, pointerType: 'mouse', clientX: 40, clientY: 40 })
    expect(isPointerPressHeld()).toBe(true)

    // Older appeal A resolves urgently while the armed contact is held.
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

    // While held: no layout-shifting deflection region inserted yet, AND assertive live announcement fired once immediately.
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()
    const liveAnnouncement = document.querySelector<HTMLElement>('[aria-live="assertive"]')
    expect(liveAnnouncement?.textContent).toContain('If someone may be in danger')

    // Contact ends cleanly (idle) -> full warning reveals directly without re-announcing via aria-live.
    dispatchPointerEvent(heading, 'pointerup', { pointerId: 8, pointerType: 'mouse', clientX: 40, clientY: 40 })
    await act(async () => {
      dispatchClick(heading, { detail: 1, clientX: 40, clientY: 40, pointerType: 'mouse', pointerId: 8 })
      await Promise.resolve()
    })

    const warning = await screen.findByRole('region', { name: warningHeading })
    expect(within(warning).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    // Already announced once during the hold -> heading does not re-trigger assertive live announcement.
    expect(warning.querySelector('[aria-live="assertive"]')).toBeNull()
    expect(document.querySelector('[data-urgent-announcement]')?.textContent ?? '').toBe('')
  })

  it('protects drag-to-select across urgent older-appeal arrival and reveals warning on release without stealing focus or collapsing selection', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    const status = document.getElementById('report-status')!
    const strong = status.querySelector('strong')!
    ;(document.activeElement as HTMLElement | null)?.blur?.()

    // Start mouse drag-to-select on status text.
    dispatchPointerEvent(strong, 'pointerdown', { pointerId: 9, pointerType: 'mouse', clientX: 30, clientY: 320 })
    strong.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 30, clientY: 320 }))

    // Urgent older appeal arrives mid-drag -> deferred while mouse is down, announced once immediately.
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
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()
    expect(document.querySelector('[data-urgent-announcement]')?.textContent).toContain('If someone may be in danger')

    // User finishes drag with a non-collapsed text selection and releases mouse.
    const range = document.createRange()
    range.selectNodeContents(strong)
    const selection = window.getSelection()!
    selection.removeAllRanges()
    selection.addRange(range)
    await act(async () => {
      dispatchPointerEvent(strong, 'pointerup', { pointerId: 9, pointerType: 'mouse', clientX: 90, clientY: 320 })
      strong.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 320 }))
      await new Promise((resolve) => setTimeout(resolve, 10))
    })

    // Warning reveals unobscured, selection stays intact, focus NOT stolen onto warning heading.
    const warning = await screen.findByRole('region', { name: warningHeading })
    expect(selection.isCollapsed).toBe(false)
    expect(selection.toString()).toContain('Received.')
    expect(document.activeElement).not.toBe(within(warning).getByRole('heading', { name: warningHeading }))
    expect(warning.querySelector('[aria-live="assertive"]')).toBeNull()
  })
})

describe('Founder 20 Dec Decision #1: consequential submit/retry actions stay protected while emergency links stay immediate', () => {
  it('blocks a stale contact held across report completion from duplicate-submitting, while standing 911 works immediately', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional east stairs light.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Hold Send report, submit by keyboard, receive admitted reply (Send report is enabled again!).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 10, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    expect(posts).toHaveLength(1)

    // Lifting the stale contact that began before submission MUST NOT fire a duplicate POST.
    let dupClick!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 10, pointerType: 'touch', clientX: 90, clientY: 280 })
      dupClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      await Promise.resolve()
    })
    expect(dupClick.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(1)

    // Standing emergency 911 link remains immediately clickable with zero delay.
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    await act(async () => {
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 11, pointerType: 'touch', clientX: 80, clientY: 24 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 11, pointerType: 'touch', clientX: 80, clientY: 24 })
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 24, pointerType: '' })
      await Promise.resolve()
    })
    expect(dialed).toBe(true)
  })

  it('protects retry button (Send report again) against stale contact started before a second 503 failure, while fresh press retries immediately', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional south ramp railing.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    const retryBtn1 = screen.getByRole('button', { name: 'Send report again' })

    // Hold first retry button, trigger keyboard retry -> fails with 503 again.
    dispatchPointerEvent(retryBtn1, 'pointerdown', { pointerId: 12, pointerType: 'touch', clientX: 90, clientY: 360 })
    retryBtn1.focus()
    await act(async () => {
      dispatchClick(retryBtn1, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[1].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    expect(posts).toHaveLength(2)

    // Lifting original contact over the newly rendered retry button MUST NOT fire a third POST.
    const retryBtn2 = screen.getByRole('button', { name: 'Send report again' })
    let staleRetryClick!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(retryBtn2, 'pointerup', { pointerId: 12, pointerType: 'touch', clientX: 90, clientY: 360 })
      staleRetryClick = dispatchClick(retryBtn2, { detail: 1, clientX: 90, clientY: 360, pointerType: '' })
      await Promise.resolve()
    })
    expect(staleRetryClick.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(2)

    // Fresh deliberate tap on Send report again submits immediately.
    dispatchPointerEvent(retryBtn2, 'pointerdown', { pointerId: 13, pointerType: 'touch', clientX: 90, clientY: 360 })
    dispatchPointerEvent(retryBtn2, 'pointerup', { pointerId: 13, pointerType: 'touch', clientX: 90, clientY: 360 })
    await act(async () => {
      dispatchClick(retryBtn2, { detail: 1, clientX: 90, clientY: 360, pointerType: '' })
    })
    expect(posts).toHaveLength(3)
  })
})

describe('#3671 Addendum: pre-load touch on standing header Campus Safety -> font resize -> compat click on 911', () => {
  it('cancels compatibility click on 911 when pre-load touch pointerup/touchend targeted Campus Safety (no scroll/viewport change), and allows immediate fresh press', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '16px'
      const header = document.getElementById('standing-safety')!
      const campusSafety = within(header).getByRole('link', { name: '555-0199 (demo)' })
      const tel911 = within(header).getByRole('link', { name: '911' })

      // At 16px before JS module load, user pressed Campus Safety at (197, 60) -> no pointerdown seen.
      let rect911 = { top: 20, left: 95, width: 32, height: 20 }
      let rectCampus = { top: 50, left: 160, width: 120, height: 20 }
      vi.spyOn(tel911, 'getBoundingClientRect').mockImplementation(() => ({
        ...rect911,
        right: rect911.left + rect911.width,
        bottom: rect911.top + rect911.height,
        x: rect911.left,
        y: rect911.top,
        toJSON: () => ({}),
      }))
      vi.spyOn(campusSafety, 'getBoundingClientRect').mockImplementation(() => ({
        ...rectCampus,
        right: rectCampus.left + rectCampus.width,
        bottom: rectCampus.top + rectCampus.height,
        x: rectCampus.left,
        y: rectCampus.top,
        toJSON: () => ({}),
      }))

      // Module loads and mounts app while pre-load contact is still held.
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Browser font size increases 16px -> 20px (ZERO scroll change, ZERO viewport size change!).
      // 911 reflows under (197, 60).
      document.documentElement.style.fontSize = '20px'
      rect911 = { top: 48, left: 180, width: 42, height: 24 }
      rectCampus = { top: 82, left: 40, width: 150, height: 24 }

      // Release: pointerup and touchend still name Campus Safety; compat mousedown/mouseup/click target 911!
      let uncanceled911 = false
      const observe911 = (e: MouseEvent) => {
        if (!e.defaultPrevented) uncanceled911 = true
        e.preventDefault()
      }
      tel911.addEventListener('click', observe911, { once: true })

      dispatchPointerEvent(campusSafety, 'pointerup', {
        pointerId: 2,
        pointerType: 'touch',
        clientX: 197,
        clientY: 60,
      })
      campusSafety.dispatchEvent(new Event('touchend', { bubbles: true, cancelable: true }))
      const compatDown = dispatchCompatMouseDownWithBrowserFocusBehavior(tel911, {
        clientX: 197,
        clientY: 60,
      })
      tel911.dispatchEvent(
        new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 }),
      )
      const compatClick = dispatchClick(tel911, {
        detail: 1,
        clientX: 197,
        clientY: 60,
        pointerType: '',
      })

      expect(compatDown.defaultPrevented).toBe(true)
      expect(compatClick.defaultPrevented).toBe(true)
      expect(uncanceled911).toBe(false)
      expect(document.activeElement).not.toBe(tel911)
      tel911.removeEventListener('click', observe911)

      // Fresh unchanged-target emergency presses on 911 and Campus Safety proceed immediately!
      for (const [link, coords, pid] of [
        [tel911, { clientX: 197, clientY: 60 }, 3],
        [campusSafety, { clientX: 90, clientY: 94 }, 4],
      ] as const) {
        let allowed = false
        link.addEventListener(
          'click',
          (e) => {
            allowed = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )
        dispatchPointerEvent(link, 'pointerdown', { pointerId: pid, pointerType: 'touch', ...coords })
        link.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
        dispatchPointerEvent(link, 'pointerup', { pointerId: pid, pointerType: 'touch', ...coords })
        link.dispatchEvent(new Event('touchend', { bubbles: true, cancelable: true }))
        dispatchCompatMouseDownWithBrowserFocusBehavior(link, coords)
        link.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, ...coords }))
        dispatchClick(link, { detail: 1, ...coords, pointerType: '' })
        expect(allowed).toBe(true)
      }

      view.unmount()
    } finally {
      restore()
    }
  })

  it('also cancels pre-load standing-header click when font resize shifts the link box even if pointerup and click both name 911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '16px'
      const header = document.getElementById('standing-safety')!
      const tel911 = within(header).getByRole('link', { name: '911' })

      let rect911 = { top: 20, left: 95, width: 32, height: 20 }
      vi.spyOn(tel911, 'getBoundingClientRect').mockImplementation(() => ({
        ...rect911,
        right: rect911.left + rect911.width,
        bottom: rect911.top + rect911.height,
        x: rect911.left,
        y: rect911.top,
        toJSON: () => ({}),
      }))

      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Font resize moves 911 into (197, 60) with zero scroll/viewport change.
      document.documentElement.style.fontSize = '20px'
      rect911 = { top: 48, left: 180, width: 42, height: 24 }

      dispatchPointerEvent(tel911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const strayClick = dispatchClick(tel911, { detail: 1, clientX: 197, clientY: 60, pointerType: '' })
      expect(strayClick.defaultPrevented).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('R2 Attacker regressions (3 P0, 3 P1, 3 P2): all 9 findings', () => {
  it('[P0-1] urgent reply arriving while holding connected standing-header tel:911 never suppresses touchend or kills 911 activation', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional hallway smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })

    // User presses and holds connected standing-header 911 while report is in flight.
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
    const touchStart = new Event('touchstart', { bubbles: true, cancelable: true })
    standing911.dispatchEvent(touchStart)

    // Urgent reply arrives and focuses deflection heading (calls protectUrgentFocus).
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })
    expect(standing911.isConnected).toBe(true)

    // User lifts finger on the same connected standing-header 911 link -> MUST NOT cancel touchend, mousedown, or click!
    let dialed911 = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    let touchEndEvent!: Event
    let mouseDownEvent!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
      touchEndEvent = new Event('touchend', { bubbles: true, cancelable: true })
      standing911.dispatchEvent(touchEndEvent)
      mouseDownEvent = dispatchCompatMouseDownWithBrowserFocusBehavior(standing911, { clientX: 80, clientY: 20 })
      standing911.dispatchEvent(
        new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }),
      )
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      await Promise.resolve()
    })

    expect(touchEndEvent.defaultPrevented).toBe(false)
    expect(mouseDownEvent.defaultPrevented).toBe(false)
    expect(dialed911).toBe(true)
  })

  it('[P0-2] fresh deliberate mouse/trackpad click on tel:911 within 450ms after touchend.preventDefault() is never killed by stale settledTouches', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Stale touch held on Send report -> keyboard submit -> queued emergency -> stale touch lifts with touchend.preventDefault() (no compat click emitted).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    const staleTouchEnd = new Event('touchend', { bubbles: true, cancelable: true })
    paragraph.dispatchEvent(staleTouchEnd)
    expect(staleTouchEnd.defaultPrevented).toBe(true)

    // Within 450ms (no compat click fired for stale touch), user immediately clicks urgent 911 with mouse/trackpad!
    const urgent911 = within(main).getAllByRole('link', { name: '911' })[0]
    let dialed911 = false
    urgent911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    let mouseDown!: MouseEvent
    let mouseUp!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(urgent911, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 120, clientY: 110 })
      mouseDown = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 110 })
      urgent911.dispatchEvent(mouseDown)
      dispatchPointerEvent(urgent911, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 120, clientY: 110 })
      mouseUp = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 110 })
      urgent911.dispatchEvent(mouseUp)
      dispatchClick(urgent911, { detail: 1, clientX: 120, clientY: 110, pointerType: '' })
      await Promise.resolve()
    })

    expect(mouseDown.defaultPrevented).toBe(false)
    expect(mouseUp.defaultPrevented).toBe(false)
    expect(dialed911).toBe(true)

    // Also verify fresh mouse click on standing tel:911 within 450ms after a pre-load font-resize orphanTouchUp touchend.preventDefault().
    cleanup()
    const restore = staticDocument()
    try {
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '16px'
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const header = document.getElementById('standing-safety')!
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
      const standing911 = within(header).getByRole('link', { name: '911' })
      document.documentElement.style.fontSize = '20px'

      // Pre-load touch lifts on Campus Safety -> orphanTouchUp created & touchend prevented (no compat click emitted).
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const orphanTe = new Event('touchend', { bubbles: true, cancelable: true })
      campus.dispatchEvent(orphanTe)
      expect(orphanTe.defaultPrevented).toBe(true)

      // Within 450ms, fresh mouse click on standing 911 MUST succeed!
      let dialedStanding = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedStanding = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      let md2!: MouseEvent
      let mu2!: MouseEvent
      await act(async () => {
        dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 100, clientY: 20 })
        md2 = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 100, clientY: 20 })
        standing911.dispatchEvent(md2)
        dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 100, clientY: 20 })
        mu2 = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 100, clientY: 20 })
        standing911.dispatchEvent(mu2)
        dispatchClick(standing911, { detail: 1, clientX: 100, clientY: 20, pointerType: '' })
        await Promise.resolve()
      })
      expect(md2.defaultPrevented).toBe(false)
      expect(mu2.defaultPrevented).toBe(false)
      expect(dialedStanding).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[P0-3] multi-touch race: stale left-thumb lift during right-thumb 911 compat window never steals focus off 911 or cancels right-thumb 911 tap', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Left thumb (pid=1) holds Send report; keyboard submits and gets urgent reply.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgent911 = within(main).getAllByRole('link', { name: '911' })[0]

    // Right thumb (pid=2) deliberately taps urgent 911 (pointerdown + pointerup; compat click pending 15-300ms).
    dispatchPointerEvent(urgent911, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 110 })
    dispatchPointerEvent(urgent911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 120, clientY: 110 })
    urgent911.focus()
    expect(document.activeElement).toBe(urgent911)

    // Left thumb (pid=1) lifts over urgent 911 during right thumb's compat delay!
    dispatchPointerEvent(urgent911, 'pointerup', { pointerId: 1, pointerType: 'touch', clientX: 120, clientY: 110 })

    // Right thumb's delayed compat click (pointerType: '', no pointerId) arrives on urgent 911 -> MUST dial 911!
    let dialed911 = false
    urgent911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    await act(async () => {
      const mdown = dispatchCompatMouseDownWithBrowserFocusBehavior(urgent911, { clientX: 120, clientY: 110 })
      expect(mdown.defaultPrevented).toBe(false)
      urgent911.dispatchEvent(
        new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 110 }),
      )
      dispatchClick(urgent911, { detail: 1, clientX: 120, clientY: 110, pointerType: '' })
      await Promise.resolve()
    })

    expect(dialed911).toBe(true)
    expect(document.activeElement).toBe(urgent911)
  })

  it('[P1-1] releasingStaleFocusTarget never hijacks assistive/programmatic focus onto 911 after touchend.preventDefault() or stale mouse release without click', async () => {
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

    // Part A: touchend.preventDefault() (real browser emits no click) -> VoiceOver/TalkBack moves focus to 911.
    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const urgent911 = within(urgentHeading).getByRole('link', { name: '911' })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    paragraph.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)
    await act(async () => {
      await Promise.resolve()
    })

    // VoiceOver/TalkBack moves focus programmatically to 911 (no keydown, no pointerdown) -> MUST stay on 911!
    urgent911.focus()
    await act(async () => {
      await Promise.resolve()
    })
    expect(document.activeElement).toBe(urgent911)

    // Part B: stale mouse release without click -> timer expires at 0ms -> assistive focus move MUST stay on 555-0199!
    cleanup()
    resetInputSafetyForTests()
    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional door two.' } })
    const sendBtn2 = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn2, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 90, clientY: 280 })
    sendBtn2.focus()
    await act(async () => {
      dispatchClick(sendBtn2, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[1].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main2 = screen.getByRole('main')
    const p2 = main2.querySelector<HTMLParagraphElement>('p')!
    const campus2 = within(main2).getByRole('link', { name: '555-0199 (demo)' })
    dispatchPointerEvent(p2, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 90, clientY: 280 })
    p2.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
    // Wait past setTimeout(..., 0) mouse release expiry (no click emitted).
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 10))
    })

    campus2.focus()
    await act(async () => {
      await Promise.resolve()
    })
    expect(document.activeElement).toBe(campus2)
  })

  it('[P1-2a] current appeal resolving urgently while busy never inserts a bogus empty green .banner--ok or steals focus to #report-status mid-hold', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Focus Ask link and hold an armed pointer contact on plain heading while current appeal resolves urgently.
    const askLink = screen.getByRole('link', { name: 'Ask a person at the campus' })
    askLink.focus()
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 5, pointerType: 'mouse', clientX: 30, clientY: 30 })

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

    // Focus MUST NOT be stolen to #report-status mid-hold, and NO bogus empty .banner--ok ("DRAFT — not seated") may appear!
    expect(document.activeElement).toBe(askLink)
    const status = document.getElementById('report-status')!
    const okBanners = [...status.querySelectorAll('.banner--ok')]
    expect(okBanners).toHaveLength(1) // Only the original "Received." banner, NEVER a bogus empty appeal banner!
    expect(screen.queryByLabelText(appealLabel)).toBeNull()
  })

  it('[P1-2b] earlier appealAgain retry resolving urgently while pointer is held keeps its sending notice until release so layout never shifts under finger', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    await act(async () => { held[1].reject(new TypeError('Fictional lost appeal A')) })

    // Retry A from its notice -> mounts 'sending' banner for A above <form>.
    const noticeForA = () =>
      [...document.querySelectorAll<HTMLElement>('main .banner')].find(
        (el) => !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${A}"]`),
      )
    fireEvent.click(within(noticeForA()!).getByRole('button', { name: 'Say this is wrong' }))
    expect(noticeForA()).toBeDefined()

    // Hold armed contact while A's retry resolves urgently!
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 6, pointerType: 'mouse', clientX: 30, clientY: 30 })

    await act(async () => {
      held[3].resolve(
        response({
          disposition: 'appealed',
          report_id: REPORT_ID[A],
          words: null,
          emergency_redirect: true,
        }),
      )
    })

    // While held: the 'sending' notice MUST stay mounted (no layout shift under finger!) and warning is deferred.
    expect(noticeForA()).toBeDefined()
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    // Release contact -> 'sending' notice clears and A's urgent warning reveals cleanly!
    dispatchPointerEvent(h1, 'pointerup', { pointerId: 6, pointerType: 'mouse', clientX: 30, clientY: 30 })
    await act(async () => {
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 30, pointerType: 'mouse', pointerId: 6 })
      await Promise.resolve()
    })
    expect(noticeForA()).toBeUndefined()
    expect(await screen.findByRole('region', { name: warningHeading })).toBeTruthy()
  })

  it('[P1-3] earlier appeal failure (503) or ordinary reply disarms held consequential Send report contact', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Appeal on A.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    expect(posts).toHaveLength(3)

    // Hold Send report while earlier appeal A fails with 503 (inserting A's failure notice above <form>).
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 7, pointerType: 'touch', clientX: 90, clientY: 280 })
    await act(async () => {
      held[1].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })

    // Releasing the earlier held contact MUST be cancelled (zero new POST)!
    let blockedClick!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 7, pointerType: 'touch', clientX: 90, clientY: 280 })
      blockedClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      await Promise.resolve()
    })
    expect(blockedClick.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(3)

    // Retry A from its notice -> hold Send report while retry settles with ordinary words -> MUST also disarm!
    const noticeForA = [...document.querySelectorAll<HTMLElement>('main .banner')].find(
      (el) => !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${A}"]`),
    )!
    fireEvent.click(within(noticeForA).getByRole('button', { name: 'Say this is wrong' }))
    expect(posts).toHaveLength(4)

    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 8, pointerType: 'touch', clientX: 90, clientY: 280 })
    await act(async () => {
      held[3].resolve(response({ disposition: 'appealed', words: 'Held for A.', emergency_redirect: false }))
    })
    let blockedAfterOrdinary!: MouseEvent
    await act(async () => {
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 8, pointerType: 'touch', clientX: 90, clientY: 280 })
      blockedAfterOrdinary = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      await Promise.resolve()
    })
    expect(blockedAfterOrdinary.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(4)
  })

  it('[P2-1] VoiceOver VO+Space click (detail: 0, clientX/Y > 0) on standing tel:911 after post-mount keyboard interaction and font resize is never cancelled', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '16px'
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Normal post-mount keyboard navigation clears preLoadBareClickPossible.
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))

      // Font size resizes to 20px after mount.
      document.documentElement.style.fontSize = '20px'

      const header = document.getElementById('standing-safety')!
      const tel911 = within(header).getByRole('link', { name: '911' })
      tel911.focus()
      let dialed = false
      tel911.addEventListener(
        'click',
        (e) => {
          dialed = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      // VoiceOver VO+Space emits click with detail: 0, non-zero center coords, empty pointerType, no pointerdown/pointerup.
      dispatchClick(tel911, { detail: 0, clientX: 110, clientY: 22, pointerType: '' })
      expect(dialed).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[P2-2] unmounting Deflection clears protectedUrgentHeading so a subsequent orphan release on another route is not marked suppressCompatFocus', async () => {
    const restore = staticDocument()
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

    try {
      const rootEl = document.getElementById('root')!
      // Clean mount without served static fallback so orphan standing-header test isolates Deflection unmount.
      rootEl.innerHTML = ''
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Trigger Deflection -> sets protectedUrgentHeading -> then navigate to /emergency-help (unmounts Deflection!).
      fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
      await act(async () => {
        held[0].resolve(
          response({
            disposition: 'queued',
            card_id: null,
            report_id: null,
            receipt: null,
            render_token: null,
            emergency_redirect: true,
          }),
        )
      })
      await act(async () => {
        await router.navigate({ to: '/emergency-help' })
      })
      await waitFor(() => expect(rootEl.querySelector('main[data-emergency-help]')).not.toBeNull())

      // Now standing-header 911 orphan release (unchanged) MUST NOT have suppressCompatFocus poisoned by unmounted Deflection!
      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 9, pointerType: 'touch', clientX: 80, clientY: 20 })
      const mdown = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(mdown)
      expect(mdown.defaultPrevented).toBe(false)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[P2-3] touchcancel with changedTouches clears unlinked touchId:null active touch so hasArmedPointerPress never gets stuck', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })

    // pointerdown(touch) without touchstart leaves touchId === null.
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 15, pointerType: 'touch', clientX: 40, clientY: 40 })
    expect(isPointerPressHeld()).toBe(true)
    expect(hasArmedPointerPress()).toBe(true)

    // touchcancel arrives with changedTouches: [{ identifier: 0 }] and touches: [].
    const cancelEv = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(cancelEv, 'changedTouches', { value: [{ identifier: 0, target: h1 }] })
    Object.defineProperty(cancelEv, 'touches', { value: [] })
    await act(async () => {
      h1.dispatchEvent(cancelEv)
      await Promise.resolve()
    })

    expect(isPointerPressHeld()).toBe(false)
    expect(hasArmedPointerPress()).toBe(false)
  })
})

describe('R3 Side-Kick & Chromium #563 regressions (all 10 items)', () => {
  it('[R3-1a P0] pointerdown(touch) without touchstart + touchend(changedTouches:[0], touches:[]) settles unlinked touchId:null and reveals deferred Deflection', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    // pointerdown(touch) without touchstart leaves touchId === null.
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 19, pointerType: 'touch', clientX: 30, clientY: 30 })
    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    // touchend arrives with changedTouches:[{identifier:0}] and touches:[] (no pointerup).
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: h1 }] })
    Object.defineProperty(te, 'touches', { value: [] })
    await act(async () => {
      h1.dispatchEvent(te)
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 30, pointerType: '' })
      await Promise.resolve()
    })

    expect(hasArmedPointerPress()).toBe(false)
    expect(await screen.findByRole('region', { name: warningHeading })).toBeTruthy()
  })

  it('[R3-1b P0] touchstart(id=7) -> pointerdown(pid=21) -> pointercancel(pid=21) links both and clears hold to reveal deferred Deflection', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 7, target: h1 }] })
    Object.defineProperty(ts, 'touches', { value: [{ identifier: 7, target: h1 }] })
    h1.dispatchEvent(ts)
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 21, pointerType: 'touch', clientX: 30, clientY: 30 })

    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    await act(async () => {
      dispatchPointerEvent(h1, 'pointercancel', { pointerId: 21, pointerType: 'touch', clientX: 30, clientY: 30 })
      await Promise.resolve()
    })

    expect(isPointerPressHeld()).toBe(false)
    expect(hasArmedPointerPress()).toBe(false)
    expect(await screen.findByRole('region', { name: warningHeading })).toBeTruthy()
  })

  it('[R3-1c P0] off-window mouse release clears on pointermove(buttons:0), mousemove(buttons:0), Escape, and Tab to reveal deferred Deflection', async () => {
    for (const recovery of ['pointermove', 'mousemove', 'Escape', 'Tab'] as const) {
      cleanup()
      resetInputSafetyForTests()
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

      await at('/')
      fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
      await act(async () => { held[0].resolve(response(receiptPayload(A))) })
      fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
      fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
      await act(async () => { held[2].resolve(response(receiptPayload(B))) })

      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 80, clientY: 280 })
      await act(async () => {
        held[1].resolve(
          response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
        )
      })
      expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

      await act(async () => {
        if (recovery === 'pointermove') {
          const ev = new MouseEvent('pointermove', { bubbles: true, buttons: 0, clientX: 10, clientY: 10 })
          Object.defineProperty(ev, 'pointerType', { value: 'mouse' })
          window.dispatchEvent(ev)
        } else if (recovery === 'mousemove') {
          window.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, buttons: 0, clientX: 10, clientY: 10 }))
        } else {
          window.dispatchEvent(new KeyboardEvent('keydown', { key: recovery, bubbles: true, cancelable: true }))
        }
        await Promise.resolve()
      })

      expect(hasArmedPointerPress()).toBe(false)
      expect(await screen.findByRole('region', { name: warningHeading })).toBeTruthy()
    }
  })

  it('[R3-1d P0] fail-open timeout reveals deferred Deflection and fires section 5.8 render seal even if pointer release is never delivered', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const seals: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) {
        seals.push(url)
        return response({ sealed: true, already_sealed: false })
      }
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 33, pointerType: 'touch', clientX: 40, clientY: 40 })
      await act(async () => {
        held[1].resolve(
          response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
        )
      })
      expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()
      expect(seals).toEqual([])

      // Pointer release never arrives: after 3000ms fail-open timeout, Deflection MUST mount and seal!
      await act(async () => {
        vi.advanceTimersByTime(3000)
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(screen.getByRole('region', { name: warningHeading })).toBeTruthy()
      expect(seals).toEqual([`/api/reports/${REPORT_ID[A]}/deflection-rendered`])
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R3-2a P0] deferredUrgentAnnouncement includes full "call 911 now" with W-TEL link and mutates DOM node on sequential deferred urgent appeals', async () => {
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

    await at('/')
    // Submit A + appeal A (in-flight), then submit B + appeal B (in-flight).
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Hurt at ramp A.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional stairs report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Hurt at stairs B.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 40, pointerType: 'mouse', clientX: 20, clientY: 20 })

    // First deferred urgent appeal resolves.
    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    const liveRegion = document.querySelector<HTMLElement>('[data-urgent-announcement]')!
    expect(liveRegion.getAttribute('aria-live')).toBe('assertive')
    expect(liveRegion.textContent).toContain('If someone may be in danger, call 911 now')
    const firstChild = liveRegion.firstElementChild
    expect(firstChild).not.toBeNull()
    expect(liveRegion.querySelector('a[href="tel:911"]')?.textContent).toBe('911')

    // Second sequential deferred urgent appeal resolves while STILL held -> MUST replace DOM child node!
    await act(async () => {
      held[3].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[B], words: null, emergency_redirect: true }),
      )
    })
    expect(liveRegion.textContent).toContain('If someone may be in danger, call 911 now')
    expect(liveRegion.firstElementChild).not.toBe(firstChild)
  })

  it('[R3-2b P0] primary Deflection mounting while user has an active header text selection keeps aria-live="assertive" with "call 911 now"', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke in east wing.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))

    // Blur to BODY and hold an active text selection inside <header>.
    ;(document.activeElement as HTMLElement | null)?.blur?.()
    const headerNote = document.querySelector<HTMLElement>('header .safety-line')!
    const range = document.createRange()
    range.selectNodeContents(headerNote)
    const sel = window.getSelection()!
    sel.removeAllRanges()
    sel.addRange(range)
    expect(sel.isCollapsed).toBe(false)

    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const h1 = within(main).getByRole('heading', { level: 1, name: warningHeading })
    expect(document.activeElement).not.toBe(h1)
    expect(h1.getAttribute('aria-live')).toBe('assertive')
    expect(h1.textContent).toContain('call 911 now')
  })

  it('[R3-3a P0] Tabbing from urgent heading onto tel:911 clears restoreFocusOnCompatBlur so a delayed compat click never yanks focus back to h1', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional gas odor.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const urgent911 = within(urgentHeading).getByRole('link', { name: '911' })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    // Stale touch lifts over paragraph (settling with restoreFocusOnCompatBlur = urgentHeading).
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })

    // User deliberately Tabs from urgentHeading onto tel:911 BEFORE delayed compat click arrives.
    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
    urgent911.focus()
    expect(document.activeElement).toBe(urgent911)

    // Delayed compat click arrives on paragraph -> MUST stay cancelled AND NEVER yank focus off tel:911 back to h1!
    const delayedClick = dispatchClick(paragraph, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(delayedClick.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(urgent911)
  })

  it('[R3-3b P0] fresh deliberate touch taps on textarea/label/checkbox within 450ms after touchend.preventDefault() or orphanTouchUp.suppressCompatFocus are never cancelled', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    // Stale touch lifts -> touchend.preventDefault() leaves disarmed record in settledTouches for 450ms.
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    const staleTe = new Event('touchend', { bubbles: true, cancelable: true })
    sendBtn.dispatchEvent(staleTe)
    expect(staleTe.defaultPrevented).toBe(true)

    // Within 450ms, user deliberately taps <label> and <textarea> (and a checkbox element).
    const label = document.querySelector<HTMLLabelElement>('label[for="content"]')!
    const checkbox = document.createElement('input')
    checkbox.type = 'checkbox'
    document.querySelector('main')!.appendChild(checkbox)

    for (const [idx, target] of [field, label, checkbox].entries()) {
      const pid = 50 + idx
      let allowed = false
      target.addEventListener(
        'click',
        (e) => {
          allowed = !e.defaultPrevented
        },
        { once: true },
      )
      dispatchPointerEvent(target, 'pointerdown', { pointerId: pid, pointerType: 'touch', clientX: 50, clientY: 120 })
      dispatchPointerEvent(target, 'pointerup', { pointerId: pid, pointerType: 'touch', clientX: 50, clientY: 120 })
      const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 120 })
      target.dispatchEvent(md)
      const click = dispatchClick(target, { detail: 1, clientX: 50, clientY: 120, pointerType: '' })
      expect(md.defaultPrevented).toBe(false)
      expect(click.defaultPrevented).toBe(false)
      expect(allowed).toBe(true)
    }

    // Also test after orphanTouchUp.suppressCompatFocus (clean mount without served fallback).
    cleanup()
    resetInputSafetyForTests()
    await at('/')
    const field2 = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field2, { target: { value: 'Fictional smoke.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => {
      held[1].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })
    const main = screen.getByRole('main')
    const p = main.querySelector<HTMLParagraphElement>('p')!
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    expect(document.activeElement).toBe(urgentHeading)

    // Pre-load orphan touch lifts on paragraph -> creates orphanTouchUp with suppressCompatFocus=true, prevented touchend.
    dispatchPointerEvent(p, 'pointerup', { pointerId: 60, pointerType: 'touch', clientX: 40, clientY: 200 })
    const orphanTe = new Event('touchend', { bubbles: true, cancelable: true })
    p.dispatchEvent(orphanTe)
    expect(orphanTe.defaultPrevented).toBe(true)

    // Within 450ms, fresh deliberate touch tap on a plain control/checkbox MUST succeed and not yank focus to h1!
    const cb2 = document.createElement('input')
    cb2.type = 'checkbox'
    main.appendChild(cb2)
    dispatchPointerEvent(cb2, 'pointerdown', { pointerId: 61, pointerType: 'touch', clientX: 40, clientY: 300 })
    dispatchPointerEvent(cb2, 'pointerup', { pointerId: 61, pointerType: 'touch', clientX: 40, clientY: 300 })
    cb2.focus()
    const freshCbClick = dispatchClick(cb2, { detail: 1, clientX: 40, clientY: 300, pointerType: '' })
    expect(freshCbClick.defaultPrevented).toBe(false)
    expect(document.activeElement).toBe(cb2)
  })

  it('[R3-4a P0] standing header tel:911 focus is protected by protectUrgentFocus when Deflection mounts so stale touch release never blurs it to BODY', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional fire alarm.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })

    // User focuses standing header tel:911 before urgent reply arrives.
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    standing911.focus()
    expect(document.activeElement).toBe(standing911)

    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })
    expect(document.activeElement).toBe(standing911)

    // Earlier stale touch lifts over paragraph with compat mousedown blur attempt -> standing tel:911 keeps focus!
    const paragraph = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    await act(async () => {
      dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
      const md = dispatchCompatMouseDownWithBrowserFocusBehavior(paragraph, { clientX: 90, clientY: 280 })
      expect(md.defaultPrevented).toBe(true)
      standing911.blur()
      paragraph.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
      dispatchClick(paragraph, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      await Promise.resolve()
    })

    expect(document.activeElement).toBe(standing911)
  })

  it('[R3-4b P0] active valid standing tel:911 press during Deflection mount is never yanked back to urgentHeading on mouseup', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    // Finger 1 holds Send report; user submits via keyboard.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    // Finger 1 lifts (settledTouch) while Finger 2 holds standing tel:911 BEFORE Deflection mounts.
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 80, clientY: 20 })

    // Deflection mounts (urgentHeading gets focus, protectUrgentFocus runs while valid standing 911 press is active!).
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    // Finger 2 completes its tap on standing 911: pointerup -> mousedown (focuses standing911) -> mouseup -> click.
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    await act(async () => {
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 3, pointerType: 'touch', clientX: 80, clientY: 20 })
      const md = dispatchCompatMouseDownWithBrowserFocusBehavior(standing911, { clientX: 80, clientY: 20 })
      expect(md.defaultPrevented).toBe(false)
      expect(document.activeElement).toBe(standing911)
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
      expect(document.activeElement).toBe(standing911)
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      await Promise.resolve()
    })

    expect(document.activeElement).toBe(standing911)
    expect(dialed).toBe(true)
  })

  it('[R3-5a P0] simultaneous 2-finger touch links by target/FIFO (never LIFO) so lifting finger 2 on tel:911 dials cleanly while finger 1 stays tracked', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })

    // Two simultaneous pointerdowns (Send report pid=1, standing 911 pid=2), then one touchstart with both changedTouches!
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', {
      value: [
        { identifier: 10, target: sendBtn },
        { identifier: 11, target: standing911 },
      ],
    })
    sendBtn.dispatchEvent(ts)

    // Lift finger 2 (touchId=11, pid=2) on standing 911 -> touchend MUST NOT be prevented, click MUST dial!
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 11, target: standing911 }] })
    Object.defineProperty(te, 'touches', { value: [{ identifier: 10, target: sendBtn }] })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
    standing911.dispatchEvent(te)
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })

    expect(te.defaultPrevented).toBe(false)
    expect(dialed).toBe(true)
    // Finger 1 (Send report) is still physically held!
    expect(isPointerPressHeld()).toBe(true)
  })

  it('[R3-5b P0] VoiceOver VO+Space (detail:0, non-zero center coords, empty pointerType) on focused tel:911 succeeds across all 3 paths', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '16px'
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })

      const testVoSpace = () => {
        standing911.focus()
        let allowed = false
        standing911.addEventListener(
          'click',
          (e) => {
            allowed = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )
        dispatchClick(standing911, { detail: 0, clientX: 110, clientY: 22, pointerType: '' })
        return allowed
      }

      // Path 1: after non-tel: touch + 16px -> 20px font resize.
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 1, pointerType: 'touch', clientX: 30, clientY: 80 })
      dispatchPointerEvent(h1, 'pointerup', { pointerId: 1, pointerType: 'touch', clientX: 30, clientY: 80 })
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 80, pointerType: '' })
      document.documentElement.style.fontSize = '20px'
      expect(testVoSpace()).toBe(true)

      // Path 2: after unrelated stale settledTouch (disarmed Send report).
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
      fireEvent.change(field, { target: { value: 'Fictional smoke edited.' } })
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
      expect(testVoSpace()).toBe(true)

      // Path 3: while another finger rests on plain text in activeTouches.
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 30, clientY: 80 })
      expect(testVoSpace()).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R3-6a P1] bare mouse pre-load click on standing tel:911 after 16px -> 20px font resize is cancelled', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      rootEl.innerHTML = ''
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      document.documentElement.style.fontSize = '20px'
      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const bareMouseClick = dispatchClick(standing911, {
        detail: 1,
        clientX: 110,
        clientY: 22,
        pointerType: 'mouse',
      })
      expect(bareMouseClick.defaultPrevented).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R3-6b P1] middle/side mouse button pointerup/mouseup cannot clear a disarmed primary activeMouse after 503 + edit', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Primary mouse button holds Send report -> keyboard submit -> 503 -> append B.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    fireEvent.change(field, { target: { value: 'Fictional service door.B' } })

    // Middle mouse button (button: 1) up MUST NOT clear disarmed primary activeMouse (even after a tick)!
    await act(async () => {
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 1, clientX: 90, clientY: 280 })
      sendBtn.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 1, clientX: 90, clientY: 280 }))
      await new Promise((resolve) => setTimeout(resolve, 10))
    })

    // Now primary mouse button releases -> MUST still be cancelled (zero duplicate POST)!
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
    let click!: MouseEvent
    await act(async () => {
      click = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'mouse', pointerId: 1 })
    })
    expect(click.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(1)
  })

  it('[R3-6c P1] touchstart-only disarmed press (pointerId:null) still blocks explicit pointerId touch click', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional latch.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // touchstart without pointerdown creates pointerId === null record; edit disarms it; touchend settles it.
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 5, target: sendBtn }] })
    sendBtn.dispatchEvent(ts)
    fireEvent.change(field, { target: { value: 'Fictional latch edited.' } })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 5, target: sendBtn }] })
    Object.defineProperty(te, 'touches', { value: [] })
    sendBtn.dispatchEvent(te)

    // Even if browser fires click with explicit pointerType:'touch' and pointerId:5, it MUST still match and cancel!
    const click = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 5 })
    expect(click.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(0)
  })

  it('[R3-6d P1] handleOrphanClick honours orphan.suppressCompatFocus unconditionally even on an unchanged standing-header link', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    // Orphan pointerup lifts on a non-emergency link (so suppressCompatFocus becomes true);
    // even if a subsequent click lands on an unchanged header link, handleOrphanClick MUST cancel!
    const main = screen.getByRole('main')
    const p = main.querySelector<HTMLParagraphElement>('p')!
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    // First lift on paragraph -> orphanTouchUp created with suppressCompatFocus = true.
    dispatchPointerEvent(p, 'pointerup', { pointerId: 66, pointerType: 'touch', clientX: 40, clientY: 200 })
    const strayClick = dispatchClick(standing911, { detail: 1, clientX: 40, clientY: 200, pointerType: '' })
    expect(strayClick.defaultPrevented).toBe(true)

    // Also test orphan pointerup on a non-standing interactive link (e.g. "Ask a person at the campus" or status link)
    // followed by click on that same link -> suppressCompatFocus MUST cancel!
    cleanup()
    resetInputSafetyForTests()
    await at('/')
    const field2 = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field2, { target: { value: 'Fictional smoke 2.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => {
      held[1].resolve(
        response({
          disposition: 'admitted',
          card_id: REPORT_ID[A].replace(/70(\d)$/, '71$1'),
          report_id: REPORT_ID[A],
          receipt: A,
          render_token: `${A}-render`,
          emergency_redirect: true,
        }),
      )
    })
    const receiptLink = screen.getByRole('link', { name: statusLink })
    dispatchPointerEvent(receiptLink, 'pointerup', { pointerId: 67, pointerType: 'touch', clientX: 40, clientY: 300 })
    const straySameLinkClick = dispatchClick(receiptLink, { detail: 1, clientX: 40, clientY: 300, pointerType: '' })
    expect(straySameLinkClick.defaultPrevented).toBe(true)
  })

  it('[R3-7a P1] mid-drag text selection (downAction===null) is never disarmed by unrelated appeal 503 so deferred Deflection never shifts layout mid-drag', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Urgent appeal A.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Failing appeal B.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Start text-selection drag on status banner (downAction === null).
    const strong = document.getElementById('report-status')!.querySelector('strong')!
    dispatchPointerEvent(strong, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 30, clientY: 320 })

    // Appeal A resolves urgently -> deferred while drag is held.
    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    // Unrelated Appeal B fails with 503 mid-drag -> calls disarmConsequentialPresses() -> MUST NOT release drag deferral!
    await act(async () => {
      held[3].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    expect(hasArmedPointerPress()).toBe(true)
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    // Release mouse drag -> warning now reveals cleanly!
    await act(async () => {
      dispatchPointerEvent(strong, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 90, clientY: 320 })
      strong.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 320 }))
      await new Promise((resolve) => setTimeout(resolve, 10))
    })
    expect(await screen.findByRole('region', { name: warningHeading })).toBeTruthy()
  })

  it('[R3-7b P1] completed touch tap on h1/textarea drains valid plain settledTouch immediately on click so deferred Deflection reveals with 0ms lag', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    // Touch hold on h1 while urgent appeal A arrives.
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 70, pointerType: 'touch', clientX: 30, clientY: 30 })
    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

    // Touch tap completes (pointerup -> compat click) -> MUST reveal immediately without waiting 450ms!
    await act(async () => {
      dispatchPointerEvent(h1, 'pointerup', { pointerId: 70, pointerType: 'touch', clientX: 30, clientY: 30 })
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 30, pointerType: '' })
      await Promise.resolve()
    })
    expect(hasArmedPointerPress()).toBe(false)
    expect(isPointerPressHeld()).toBe(false)
    expect(screen.getByRole('region', { name: warningHeading })).toBeTruthy()
  })

  it('[R3-8a P2] primary Deflection return branch keeps [data-urgent-announcement] inside <main> landmark', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const announcement = document.querySelector<HTMLElement>('[data-urgent-announcement]')!
    expect(announcement).not.toBeNull()
    expect(announcement.closest('main')).not.toBeNull()
  })

  it('[R3-8b P2] stale pen/stylus release (or non-cancelable touchend) without click never hijacks AT/programmatic focus off tel:911', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 80, pointerType: 'pen', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const urgent911 = within(urgentHeading).getByRole('link', { name: '911' })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    // Pen lifts without emitting touchend or click -> AT immediately moves focus onto tel:911.
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 80, pointerType: 'pen', clientX: 90, clientY: 280 })
    await act(async () => {
      urgent911.focus()
      await Promise.resolve()
    })
    expect(document.activeElement).toBe(urgent911)
  })

  it.each([
    ['removed fallback non-link <h1> + pre-script 16px -> 32px font resize (20:21 UTC)', '32px'],
    ['removed fallback tel:911 link + pre-script 16px -> 17px font resize (20:24 UTC)', '17px'],
  ] as const)(
    '[R3-9 #563] startup fallback replacement cancels ANY orphan release on standing Campus with zero post-mount geometry change (%s), while fresh post-mount press and keyboard work immediately',
    async (_label, preScriptFontSize) => {
      const restore = staticDocument()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      try {
        // Font resize happened BEFORE JS module evaluated (so startup snapshot ALREADY sees the resized font/rects!).
        document.documentElement.style.fontSize = preScriptFontSize
        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()

        const rootEl = document.getElementById('root')!
        const removedFallbackNode =
          preScriptFontSize === '32px'
            ? rootEl.querySelector('main h1')!
            : rootEl.querySelector('main a[href="tel:911"]')!
        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())
        expect(removedFallbackNode.isConnected).toBe(false)

        const header = document.getElementById('standing-safety')!
        const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
        const standing911 = within(header).getByRole('link', { name: '911' })

        // ZERO post-mount scroll, viewport, or font-size change!
        // Orphan touch started on removed #root fallback node (W3C Touch Events §5.6:
        // touchend.changedTouches[0].target is the disconnected fallback node),
        // while pointerup and compat mouse/click land on standing Campus.
        dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: removedFallbackNode }] })
        campus.dispatchEvent(te)
        const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
        campus.dispatchEvent(md)
        const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
        campus.dispatchEvent(mu)
        const orphanClick = dispatchClick(campus, { detail: 1, clientX: 197, clientY: 60, pointerType: '' })

        expect(te.defaultPrevented).toBe(true)
        expect(md.defaultPrevented).toBe(true)
        expect(mu.defaultPrevented).toBe(true)
        expect(orphanClick.defaultPrevented).toBe(true)

        // Genuine new post-mount press on standing 911 and Campus MUST succeed immediately!
        for (const [idx, link] of [standing911, campus].entries()) {
          let dialed = false
          link.addEventListener(
            'click',
            (e) => {
              dialed = !e.defaultPrevented
              e.preventDefault()
            },
            { once: true },
          )
          const pid = 90 + idx
          dispatchPointerEvent(link, 'pointerdown', { pointerId: pid, pointerType: 'touch', clientX: 100, clientY: 20 })
          dispatchPointerEvent(link, 'pointerup', { pointerId: pid, pointerType: 'touch', clientX: 100, clientY: 20 })
          const freshClick = dispatchClick(link, { detail: 1, clientX: 100, clientY: 20, pointerType: '' })
          expect(dialed).toBe(true)
          expect(freshClick.defaultPrevented).toBe(true) // prevented by our test listener, NOT inputSafety!
        }

        // Keyboard activation on standing 911 succeeds immediately!
        standing911.focus()
        let keyDialed = false
        standing911.addEventListener(
          'click',
          (e) => {
            keyDialed = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )
        dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
        expect(keyDialed).toBe(true)

        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it('[R3-9c #563] startup fallback replacement also cancels a bare pre-load click (no pointerup) on standing Campus with zero post-mount geometry change', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      document.documentElement.style.fontSize = '32px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const campus = within(document.getElementById('standing-safety')!).getByRole('link', { name: '555-0199 (demo)' })
      const bareClick = dispatchClick(campus, { detail: 1, clientX: 197, clientY: 60, pointerType: '' })
      expect(bareClick.defaultPrevented).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('R4 Attacker regressions (2 P0, 3 P1, 1 P2): all 6 findings', () => {
  it('[R4 P0-1] VoiceOver VO+Space on tel:911 within 450ms of stale settledTouch (unmounted downAction, upAction:null, disarmed) is never cancelled', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke in east wing.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Hold Send report -> keyboard submit -> urgent reply unmounts Send report -> stale touch lifts over <p>.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    const staleTe = new Event('touchend', { bubbles: true, cancelable: true })
    paragraph.dispatchEvent(staleTe)
    expect(staleTe.defaultPrevented).toBe(true)

    // VoiceOver focuses urgent tel:911 (NO keydown) and triggers VO+Space (detail:0, non-zero center coords, pointerType:'').
    const urgent911 = within(main).getAllByRole('link', { name: '911' })[0]
    urgent911.focus()
    let dialedFocused = false
    urgent911.addEventListener(
      'click',
      (e) => {
        dialedFocused = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(urgent911, { detail: 0, clientX: 90, clientY: 280, pointerType: '' })
    expect(dialedFocused).toBe(true)

    // Also verify unfocused VO+Space cursor activation on standing 911 at distinct coords while stale touch is still in 450ms window.
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    ;(document.activeElement as HTMLElement | null)?.blur?.()
    let dialedStanding = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedStanding = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 110, clientY: 22, pointerType: '' })
    expect(dialedStanding).toBe(true)
  })

  it('[R4 P0-2] VoiceOver VO+Space on tel:911 while another finger rests on unmounted Send report or shifted <p> in activeTouches is never cancelled', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke in east wing.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Case A: finger rests on Send report (stays in activeTouches) -> urgent reply unmounts Send report!
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 3, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgent911 = within(main).getAllByRole('link', { name: '911' })[0]
    urgent911.focus()
    let dialedWithUnmountedActive = false
    urgent911.addEventListener(
      'click',
      (e) => {
        dialedWithUnmountedActive = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(urgent911, { detail: 0, clientX: 120, clientY: 110, pointerType: '' })
    expect(dialedWithUnmountedActive).toBe(true)

    // Case B: finger rests on <p>, then viewport resizes (marking activeTouch shifted=true).
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    dispatchPointerEvent(paragraph, 'pointerdown', { pointerId: 4, pointerType: 'touch', clientX: 90, clientY: 280 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 360 })
    window.dispatchEvent(new Event('resize'))

    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })
    standing911.focus()
    let dialedWithShiftedActive = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedWithShiftedActive = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 110, clientY: 22, pointerType: '' })
    expect(dialedWithShiftedActive).toBe(true)
  })

  it('[R4 P1-1] delayed compat mousedown on <p> after VoiceOver moves focus onto tel:911 (no keydown) prevents mousedown without yanking focus back to urgentHeading', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional gas odor.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const urgent911 = within(urgentHeading).getByRole('link', { name: '911' })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    // Stale touch lifts over <p>.
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })

    // VoiceOver moves focus directly onto tel:911 WITHOUT emitting keydown!
    urgent911.focus()
    expect(document.activeElement).toBe(urgent911)

    // Delayed compat mousedown -> mouseup -> click arrives on <p>.
    let md!: MouseEvent
    await act(async () => {
      md = dispatchCompatMouseDownWithBrowserFocusBehavior(paragraph, { clientX: 90, clientY: 280 })
      paragraph.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
      dispatchClick(paragraph, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      await Promise.resolve()
    })

    expect(md.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(urgent911)
  })

  it('[R4 P1-2] sameCall never focuses the visually-hidden 1px tabIndex=-1 tel:911 inside [data-urgent-announcement] when queued banner unmounts', async () => {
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

    await at('/')
    // Report A + in-flight appeal A.
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Report B resolves as queued (renders a tel:911 link in #report-status).
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional corridor light.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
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

    // Hold pointer on h1 so appeal A's urgent reply populates [data-urgent-announcement] with hidden tel:911!
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 9, pointerType: 'mouse', clientX: 30, clientY: 30 })
    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })
    const hiddenAnnouncement = document.querySelector<HTMLElement>('[data-urgent-announcement]')!
    const hidden911 = hiddenAnnouncement.querySelector<HTMLAnchorElement>('a[href="tel:911"]')!
    expect(hidden911).not.toBeNull()

    // Focus B's queued tel:911 link, then submit a new report via keyboard/form submit so B's banner unmounts and sameCall runs!
    const status911 = within(document.getElementById('report-status')!).getByRole('link', { name: '911' })
    status911.focus()
    expect(document.activeElement).toBe(status911)

    await act(async () => {
      fireEvent.submit(document.querySelector('form')!)
      await Promise.resolve()
    })

    expect(document.activeElement).not.toBe(hidden911)
    expect(document.activeElement?.closest('[data-urgent-announcement]')).toBeNull()
    expect(document.activeElement?.getAttribute('href')).toBe('tel:911')
  })

  it('[R4 P1-3] 3000ms fail-open deferral timeout disarms still-held Send report touch before shifting layout above form', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    expect(posts).toHaveLength(3)

    // Keep focus in textarea with edited draft, and hold Send report via touch.
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional new draft while held.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 35, pointerType: 'touch', clientX: 90, clientY: 280 })
      await act(async () => {
        held[1].resolve(
          response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
        )
      })
      expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

      // 3000ms fail-open timeout mounts secondary Deflection above <form> while focus stays in <textarea>.
      await act(async () => {
        vi.advanceTimersByTime(3000)
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(screen.getByRole('region', { name: warningHeading })).toBeTruthy()
      expect(document.activeElement).toBe(field)

      // Lifting the still-held Send report touch after layout shifted MUST NOT submit!
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 35, pointerType: 'touch', clientX: 90, clientY: 280 })
      const accidentalClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      expect(accidentalClick.defaultPrevented).toBe(true)
      expect(posts).toHaveLength(3)

      // A fresh deliberate press on Send report submits immediately.
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 36, pointerType: 'touch', clientX: 90, clientY: 280 })
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 36, pointerType: 'touch', clientX: 90, clientY: 280 })
      await act(async () => {
        dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      })
      expect(posts).toHaveLength(4)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R4 P2-1] secondary Deflection (preAnnounced=false) keeps stable heading children on mount without double-announcing via span swap', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    // Keep focus in textarea (busy, no pointer held) -> secondary Deflection mounts with preAnnounced=false.
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional draft in progress.' } })

    await act(async () => {
      held[1].resolve(
        response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }),
      )
    })

    const warning = screen.getByRole('region', { name: warningHeading })
    const h2 = within(warning).getByRole('heading', { level: 2, name: warningHeading })
    expect(h2.getAttribute('aria-live')).toBe('assertive')
    // Must NOT have swapped children into an extra <span> on Render 2 (which would double-announce in AT).
    expect(h2.querySelector('span')).toBeNull()
  })
})

describe('R5 Attacker regressions (2 P1, 1 P2): R4-BYPASS 1..4', () => {
  it('[R5 P1-1a / R4-BYPASS 1] shifted detail:1 touch click on already-focused Send report (no mousedown) is cancelled', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional east door latch.' } })
    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Tab focus onto Send report BEFORE touch on /emergency-help.
    sendBtn.focus()
    expect(document.activeElement).toBe(sendBtn)

    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 101, pointerType: 'touch', clientX: 100, clientY: 160 })
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 140 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(helpLink, 'pointerup', { pointerId: 101, pointerType: 'touch', clientX: 100, clientY: 160 })

    // Shifted compat click lands on focused Send report with no preceding mousedown -> MUST be cancelled!
    let strayClick!: MouseEvent
    await act(async () => {
      strayClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 160, pointerType: '' })
    })
    expect(strayClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 0 })
  })

  it('[R5 P1-1b / R4-BYPASS 2] touchstart on /emergency-help -> scroll -> mousedown + click on already-focused Send report while activeTouch is open is cancelled', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional east door latch.' } })
    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Tab focus onto Send report -> touchstart on /emergency-help -> scroll -> mousedown + click (activeTouch still open!).
    sendBtn.focus()
    expect(document.activeElement).toBe(sendBtn)
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 31, target: helpLink, clientX: 100, clientY: 160 }] })
    helpLink.dispatchEvent(ts)
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 140 })
    window.dispatchEvent(new Event('scroll'))

    let strayClick!: MouseEvent
    await act(async () => {
      sendBtn.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 100, clientY: 160 }))
      sendBtn.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 100, clientY: 160 }))
      strayClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 160, pointerType: '' })
    })
    expect(strayClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 0 })
  })

  it('[R5 P1-2 / R4-BYPASS 3] touchend.preventDefault() on disarmed Case 3 touch over <p> still cancels compat click emitted on Send report without mousedown', async () => {
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Hold Send report -> keyboard submit -> 503 -> append B.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 102, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new Event('touchstart', { bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional service door.B' } })

    // Stale touch lifts over <p> -> touchend.preventDefault() sets touchEndPrevented=true.
    const paragraph = document.querySelector<HTMLParagraphElement>('main p')!
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 102, pointerType: 'touch', clientX: 90, clientY: 280 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    paragraph.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)

    // WebView still emits compat click (detail:1, no mousedown) on Send report at (90, 280) -> MUST be cancelled!
    let dupClick!: MouseEvent
    await act(async () => {
      dupClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    })
    expect(dupClick.defaultPrevented).toBe(true)
    expect(posts).toHaveLength(1)
  })

  it('[R5 P2-1 / R4-BYPASS 4] shifted detail:1 touch with 15px wobble between pointerup on /emergency-help and click on Send report (no mousedown) is cancelled', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional east door latch.' } })
    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' })).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 103, pointerType: 'touch', clientX: 100, clientY: 160 })
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 140 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(helpLink, 'pointerup', { pointerId: 103, pointerType: 'touch', clientX: 100, clientY: 160 })

    // 15px mobile touch slop wobble between pointerup (100,160) and click (115,160) with no mousedown -> MUST be cancelled!
    let wobbledClick!: MouseEvent
    await act(async () => {
      wobbledClick = dispatchClick(sendBtn, { detail: 1, clientX: 115, clientY: 160, pointerType: '' })
    })
    expect(wobbledClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 0 })
  })
})

describe('R6 Chromium #563: stationary permanent standing-header tel:911 tap across fallback replacement', () => {
  it.each([
    ['Element target (<a href="tel:911">)', false],
    ['Text node target ("911" inside <a href="tel:911">)', true],
  ] as const)(
    '[R6-1 P0] preserves a genuine stationary pre-load touch on permanent standing-header tel:911 across #root fallback replacement (%s)',
    async (_label, useTextNodeTarget) => {
      const restore = staticDocument()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      try {
        document.documentElement.style.fontSize = '16px'
        const header = document.getElementById('standing-safety')!
        const standing911 = within(header).getByRole('link', { name: '911' })
        vi.spyOn(standing911, 'getBoundingClientRect').mockReturnValue({
          top: 24,
          left: 148,
          width: 28,
          height: 22,
          right: 176,
          bottom: 46,
          x: 148,
          y: 24,
          toJSON: () => ({}),
        })

        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()

        // React mounts inside #root, replacing #root > main while #standing-safety stays the exact same connected DOM node.
        const rootEl = document.getElementById('root')!
        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())
        expect(standing911.isConnected).toBe(true)
        expect(rootEl.contains(standing911)).toBe(false)

        let dialed911 = false
        standing911.addEventListener(
          'click',
          (e) => {
            dialed911 = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )

        // Native touch lifts at exact same point (162, 41): pointerup -> touchend (W3C §5.6 original target) -> compat mousedown -> mouseup -> click.
        const touchOrigin: EventTarget = useTextNodeTarget ? standing911.firstChild! : standing911
        dispatchPointerEvent(standing911, 'pointerup', {
          pointerId: 2,
          pointerType: 'touch',
          clientX: 162,
          clientY: 41,
        })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', {
          value: [{ identifier: 0, target: touchOrigin, clientX: 162, clientY: 41 }],
        })
        Object.defineProperty(te, 'touches', { value: [] })
        touchOrigin.dispatchEvent(te)

        const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
        standing911.dispatchEvent(md)
        const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
        standing911.dispatchEvent(mu)
        dispatchClick(standing911, { detail: 1, clientX: 162, clientY: 41, pointerType: '' })

        expect(te.defaultPrevented).toBe(false)
        expect(md.defaultPrevented).toBe(false)
        expect(mu.defaultPrevented).toBe(false)
        expect(dialed911).toBe(true)

        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it.each([
    ['removed #root fallback <h1> (20:21 UTC)', 'h1'],
    ['removed #root fallback <a href="tel:911"> (20:24 UTC)', 'a[href="tel:911"]'],
  ] as const)(
    '[R6-2 P0] still cancels pre-load touch starting on disconnected %s even when pointerup/click hit permanent standing-header tel:911',
    async (_label, fallbackSelector) => {
      const restore = staticDocument()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      try {
        document.documentElement.style.fontSize = '16px'
        const rootEl = document.getElementById('root')!
        const fallbackOrigin = rootEl.querySelector(fallbackSelector)!
        expect(fallbackOrigin).not.toBeNull()

        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()

        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())
        expect(fallbackOrigin.isConnected).toBe(false)

        const header = document.getElementById('standing-safety')!
        const standing911 = within(header).getByRole('link', { name: '911' })
        let dialed911 = false
        standing911.addEventListener(
          'click',
          (e) => {
            dialed911 = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )

        // pointerup hit-tests permanent standing 911, while W3C §5.6 touchend carries the removed #root fallback node!
        dispatchPointerEvent(standing911, 'pointerup', {
          pointerId: 2,
          pointerType: 'touch',
          clientX: 162,
          clientY: 41,
        })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', {
          value: [{ identifier: 0, target: fallbackOrigin, clientX: 162, clientY: 41 }],
        })
        Object.defineProperty(te, 'touches', { value: [] })
        window.dispatchEvent(te)
        // Dispatch on detached node + window capture (jsdom does not bubble detached nodes to window,
        // so mirror browser window-capture delivery with original disconnected target in changedTouches).
        const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
        standing911.dispatchEvent(md)
        const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
        standing911.dispatchEvent(mu)
        const click = dispatchClick(standing911, { detail: 1, clientX: 162, clientY: 41, pointerType: '' })

        expect(te.defaultPrevented).toBe(true)
        expect(md.defaultPrevented).toBe(true)
        expect(mu.defaultPrevented).toBe(true)
        expect(click.defaultPrevented).toBe(true)
        expect(dialed911).toBe(false)

        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it('[R6-2b P0] still cancels pre-load touch starting on disconnected #root fallback node when Chromium dispatches touchend only on the detached node (never reaching window)', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      document.documentElement.style.fontSize = '16px'
      const rootEl = document.getElementById('root')!
      const fallback911 = rootEl.querySelector('a[href="tel:911"]')!

      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())
      expect(fallback911.isConnected).toBe(false)

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )

      // pointerup hits standing 911; touchend fires ONLY on detached fallback911 (never reaches window!).
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 162, clientY: 41 })
      const detachedTe = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(detachedTe, 'changedTouches', { value: [{ identifier: 0, target: fallback911 }] })
      fallback911.dispatchEvent(detachedTe)

      const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
      standing911.dispatchEvent(md)
      const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
      standing911.dispatchEvent(mu)
      const click = dispatchClick(standing911, { detail: 1, clientX: 162, clientY: 41, pointerType: '' })

      expect(md.defaultPrevented).toBe(true)
      expect(mu.defaultPrevented).toBe(true)
      expect(click.defaultPrevented).toBe(true)
      expect(dialed911).toBe(false)

      view.unmount()
    } finally {
      restore()
    }
  })

  it.each(['font-resize', 'scroll', 'rect-shift'] as const)(
    '[R6-3 P0] still cancels pre-load touch on permanent standing-header tel:911 across #root fallback replacement when %s occurs',
    async (shiftKind) => {
      const restore = staticDocument()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      try {
        document.documentElement.style.fontSize = '16px'
        const header = document.getElementById('standing-safety')!
        const standing911 = within(header).getByRole('link', { name: '911' })
        let rect = { top: 24, left: 148, width: 28, height: 22 }
        vi.spyOn(standing911, 'getBoundingClientRect').mockImplementation(() => ({
          ...rect,
          right: rect.left + rect.width,
          bottom: rect.top + rect.height,
          x: rect.left,
          y: rect.top,
          toJSON: () => ({}),
        }))

        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()

        const rootEl = document.getElementById('root')!
        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

        if (shiftKind === 'font-resize') {
          document.documentElement.style.fontSize = '20px'
        } else if (shiftKind === 'scroll') {
          Object.defineProperty(window, 'scrollY', { configurable: true, value: 80 })
        } else {
          rect = { top: 64, left: 148, width: 28, height: 22 }
        }

        let dialed911 = false
        standing911.addEventListener(
          'click',
          (e) => {
            dialed911 = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )

        dispatchPointerEvent(standing911, 'pointerup', {
          pointerId: 2,
          pointerType: 'touch',
          clientX: 162,
          clientY: 41,
        })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', {
          value: [{ identifier: 0, target: standing911, clientX: 162, clientY: 41 }],
        })
        Object.defineProperty(te, 'touches', { value: [] })
        standing911.dispatchEvent(te)
        const click = dispatchClick(standing911, { detail: 1, clientX: 162, clientY: 41, pointerType: '' })

        expect(te.defaultPrevented).toBe(true)
        expect(click.defaultPrevented).toBe(true)
        expect(dialed911).toBe(false)

        view.unmount()
      } finally {
        Object.defineProperty(window, 'scrollY', { configurable: true, value: 0 })
        restore()
      }
    },
  )
})

describe('R6 Side-Kick R2 regressions (4 P0, 1 P1): all 5 findings', () => {
  it('[R6 Side-Kick P0-1] live pen press is never cross-wired or swept by finger touchstart/touchend/touchcancel, so finger tap on tel:911 always dials', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: '911',
    })

    // Stylus/pen rests on Send report (emits pointerdown(pen) only, never touchstart/touchend).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 201, pointerType: 'pen', clientX: 90, clientY: 280 })

    // Finger taps standing tel:911 while pen is still held -> touches: [] on touchend must NOT sweep the pen!
    let dialed911 = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 202, pointerType: 'touch', clientX: 80, clientY: 20 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 0, target: standing911 }] })
    Object.defineProperty(ts, 'touches', { value: [{ identifier: 0, target: standing911 }] })
    standing911.dispatchEvent(ts)

    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 202, pointerType: 'touch', clientX: 80, clientY: 20 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: standing911 }] })
    Object.defineProperty(te, 'touches', { value: [] })
    standing911.dispatchEvent(te)
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })

    expect(te.defaultPrevented).toBe(false)
    expect(dialed911).toBe(true)
    // Live pen press MUST still be held (not swept by touches:[]).
    expect(isPointerPressHeld()).toBe(true)

    // touchcancel for an unrelated finger must also never evict the live pen press.
    const tc = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(tc, 'changedTouches', { value: [{ identifier: 1, target: field }] })
    Object.defineProperty(tc, 'touches', { value: [] })
    field.dispatchEvent(tc)
    expect(isPointerPressHeld()).toBe(true)

    // Lifting the pen now releases hold cleanly.
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 201, pointerType: 'pen', clientX: 90, clientY: 280 })
  })

  it('[R6 Side-Kick P0-2] Android touch.identifier===0 reuse never evicts an unsettled trailing compat click on tel:911 (2A) or disarmed Send report (2B)', async () => {
    const restore = staticDocument()
    const held: ReturnType<typeof deferred>[] = []
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // (2A): Post-mount tap on standing tel:911 (tid=0), then a graze on h1 (tid=0) BEFORE tel:911's compat click fires!
      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )

      const fireTouch = (target: Element, type: 'touchstart' | 'touchend', id: number, remaining: number) => {
        const ev = new Event(type, { bubbles: true, cancelable: true })
        Object.defineProperty(ev, 'changedTouches', { value: [{ identifier: id, target }] })
        Object.defineProperty(ev, 'touches', { value: remaining > 0 ? [{ identifier: id, target }] : [] })
        target.dispatchEvent(ev)
        return ev
      }

      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 10, pointerType: 'touch', clientX: 80, clientY: 20 })
      fireTouch(standing911, 'touchstart', 0, 1)
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 10, pointerType: 'touch', clientX: 80, clientY: 20 })
      fireTouch(standing911, 'touchend', 0, 0)

      // Android reuses touch.identifier = 0 on Tap 2 (graze on h1) before Tap 1's compat click arrives!
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 11, pointerType: 'touch', clientX: 30, clientY: 90 })
      fireTouch(h1, 'touchstart', 0, 1)

      // Tap 1's trailing compat click arrives on standing tel:911 -> MUST STILL DIAL 911!
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed911).toBe(true)

      dispatchPointerEvent(h1, 'pointerup', { pointerId: 11, pointerType: 'touch', clientX: 30, clientY: 90 })
      fireTouch(h1, 'touchend', 0, 0)
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 90, pointerType: '' })

      // (2B): Disarmed Case 3 Send report (tid=0) settles, then tap on textarea reuses tid=0 before Send's compat click fires!
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Fictional service door.' } })
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 12, pointerType: 'touch', clientX: 90, clientY: 280 })
      fireTouch(sendBtn, 'touchstart', 0, 1)
      sendBtn.focus()
      await act(async () => {
        dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      })
      await act(async () => {
        held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
      })
      field.focus()
      fireEvent.change(field, { target: { value: 'Fictional service door.B' } })
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 12, pointerType: 'touch', clientX: 90, clientY: 280 })
      fireTouch(sendBtn, 'touchend', 0, 0)

      // Tap 2 on textarea reuses touch.identifier = 0 before Send's trailing compat click fires!
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 13, pointerType: 'touch', clientX: 50, clientY: 180 })
      fireTouch(field, 'touchstart', 0, 1)

      let dupSend!: MouseEvent
      await act(async () => {
        dupSend = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
      })
      expect(dupSend.defaultPrevented).toBe(true)
      expect(posts).toHaveLength(1)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R6 Side-Kick P0-3] clears lastCompatMouseTarget on orphan/refreshed expiry and never lets actionKey===tel:911 collisions kill VoiceOver VO+Space', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

    // (3A) Trigger refreshSettledTouchEntry + compat mousedown on standing911, then let 450ms timer expire (no click).
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 210, pointerType: 'touch', clientX: 160, clientY: 20 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 5, target: campus }] })
      campus.dispatchEvent(ts)
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: 320 })
      window.dispatchEvent(new Event('resize'))
      // pointerup settles, then touchend calls refreshSettledTouchEntry!
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 210, pointerType: 'touch', clientX: 80, clientY: 20 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 5, target: standing911 }] })
      standing911.dispatchEvent(te)
      // Compat mousedown sets lastCompatMouseTarget = standing911; no click arrives.
      standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))

      // Advance > 480ms so refreshed settledTouch expires -> MUST clear lastCompatMouseTarget!
      vi.advanceTimersByTime(500)

      // Now even with a fresh unrelated shifted activeTouch, VoiceOver VO+Space on focused standing911 MUST dial!
      const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 211, pointerType: 'touch', clientX: 30, clientY: 90 })
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: 360 })
      window.dispatchEvent(new Event('resize'))
      standing911.focus()
      let dialedAfterExpiry = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedAfterExpiry = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialedAfterExpiry).toBe(true)

      // (3B) Premature actionKey === 'tel:911' collision in Pass 2 (settledTouch) & consumeActiveTouch!
      // Invalid settledTouch whose upAction.key === 'tel:911' (no compat mouse on standing911).
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 212, pointerType: 'touch', clientX: 160, clientY: 20 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 212, pointerType: 'touch', clientX: 80, clientY: 20 })
      standing911.focus()
      let dialedOverPass2 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedOverPass2 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialedOverPass2).toBe(true)
      vi.advanceTimersByTime(500)

      // Resting activeTouch whose downAction.key === 'tel:911' (e.g., shifted) while VoiceOver activates focused standing911!
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 213, pointerType: 'touch', clientX: 80, clientY: 20 })
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: 390 })
      window.dispatchEvent(new Event('resize'))
      standing911.focus()
      let dialedOverActiveKey = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedOverActiveKey = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialedOverActiveKey).toBe(true)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R6 Side-Kick P0-4] post-mount normal interaction + blur expires preLoadPressPossible so 5/5 standing tel:911 clicks succeed', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Normal post-mount click on textarea, typing, and window blur.
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 50, clientY: 180 })
      field.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 180 }))
      dispatchPointerEvent(field, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 50, clientY: 180 })
      field.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 180 }))
      dispatchClick(field, { detail: 1, clientX: 50, clientY: 180, pointerType: 'mouse', pointerId: 1 })
      field.focus()
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'a', bubbles: true, cancelable: true }))
      fireEvent.change(field, { target: { value: 'a' } })
      window.dispatchEvent(new Event('blur'))

      // 5 consecutive standing tel:911 mouse releases (e.g. after blur cleared activeMouse) MUST ALL SUCCEED (5/5)!
      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      let allowedCount = 0
      for (let i = 0; i < 5; i++) {
        standing911.addEventListener(
          'click',
          (e) => {
            if (!e.defaultPrevented) allowedCount += 1
            e.preventDefault()
          },
          { once: true },
        )
        dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 80, clientY: 20 })
        standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
        dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'mouse', pointerId: 1 })
      }
      expect(allowedCount).toBe(5)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R6 Side-Kick P1-5] urgent appeal resolving while pointer is held and released in the same batched render still announces assertively on Deflection heading', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional ramp report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional sink report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })

    // Keep focus in textarea while holding mouse on h1.
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 30, clientY: 30 })

    // Resolve urgent appeal AND release pointer in the SAME act() batch before React commits [data-urgent-announcement]!
    await act(async () => {
      const fastReply = {
        ok: true,
        status: 200,
        statusText: 'OK',
        json: () => {
          const p = Promise.resolve({
            disposition: 'appealed',
            report_id: REPORT_ID[A],
            words: null,
            emergency_redirect: true,
          })
          // Right after sendAppeal resumes from `await r.json()` and queues setAppealGuidance(pointerBusy=true),
          // release the pointer in the SAME React batch before React commits!
          void p.then(() => {
            queueMicrotask(() => {
              dispatchPointerEvent(h1, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 30, clientY: 30 })
              dispatchClick(h1, { detail: 1, clientX: 30, clientY: 30, pointerType: 'mouse', pointerId: 1 })
            })
          })
          return p
        },
      } as unknown as Response
      held[1].resolve(fastReply)
    })

    // Because [data-urgent-announcement] never committed while deferred, Deflection's heading MUST carry aria-live="assertive"!
    const warning = screen.getByRole('region', { name: warningHeading })
    const h2 = within(warning).getByRole('heading', { level: 2, name: warningHeading })
    expect(document.activeElement).toBe(field)
    expect(h2.getAttribute('aria-live')).toBe('assertive')
  })
})

describe('R6 Chromium #563 (22:05 UTC): late field touch release must never undo deliberate keyboard focus on standing 911 or Help', () => {
  it.each([
    ['standing 911', '911'],
    ['standing Help', 'Is this an emergency?'],
  ] as const)(
    '[R6 #563-KB1] without urgent reply: holding report textarea, Shift+Tabbing to %s, lifting field touch + compat mousedown keeps focus on link and Enter activates it',
    async (_label, linkName) => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Fictional east hallway note.' } })
      field.focus()

      // Hold the report textarea center with a native touch.
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 301, pointerType: 'touch', clientX: 195, clientY: 420 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 0, target: field }] })
      Object.defineProperty(ts, 'touches', { value: [{ identifier: 0, target: field }] })
      field.dispatchEvent(ts)

      // With the field still held, Shift+Tab to standing Help or standing 911.
      const header = document.querySelector<HTMLElement>('header .safety-line')!
      const targetLink = within(header).getByRole('link', { name: linkName })
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      targetLink.focus()
      expect(document.activeElement).toBe(targetLink)

      // Lift the original field touch and simulate browser compatibility mousedown/mouseup/click on the field.
      dispatchPointerEvent(field, 'pointerup', { pointerId: 301, pointerType: 'touch', clientX: 195, clientY: 420 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: field }] })
      Object.defineProperty(te, 'touches', { value: [] })
      field.dispatchEvent(te)
      expect(te.defaultPrevented).toBe(true)

      const compatDown = new MouseEvent('mousedown', {
        bubbles: true,
        cancelable: true,
        button: 0,
        clientX: 195,
        clientY: 420,
      })
      field.dispatchEvent(compatDown)
      expect(compatDown.defaultPrevented).toBe(true)
      // Even if a browser still tried to focus the field during the compat sequence, focus must stay on the link!
      field.focus()
      await act(async () => {
        await Promise.resolve()
      })
      field.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 }))
      const compatClick = dispatchClick(field, { detail: 1, clientX: 195, clientY: 420, pointerType: '' })
      expect(compatClick.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(targetLink)

      // Immediate Enter activates the selected emergency link (zero waiting, zero newline in textarea).
      let activated = false
      targetLink.addEventListener(
        'click',
        (e) => {
          activated = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      targetLink.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
      dispatchClick(targetLink, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      expect(activated).toBe(true)
      expect(field.value).toBe('Fictional east hallway note.')
    },
  )

  it.each([
    ['compat mousedown on textarea', 'textarea'],
    ['compat mousedown on secondary Deflection heading', 'heading'],
    ['compat mousedown on secondary Deflection paragraph (blur to body)', 'paragraph'],
  ] as const)(
    '[R6 #563-KB2] with urgent appeal arriving during held field touch: Shift+Tab to 911 then lift (%s) keeps focus on 911 and Enter activates 911',
    async (_desc, compatLanding) => {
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

      await at('/')
      // Submit a fictional report, admit it, appeal, then edit the report.
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'Fictional service door report.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
      await act(async () => { held[0].resolve(response(receiptPayload(A))) })
      fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is in danger now.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
      fireEvent.change(field, { target: { value: 'Fictional service door report B.' } })
      field.focus()

      // Hold the report field center.
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 302, pointerType: 'touch', clientX: 195, clientY: 420 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 0, target: field }] })
      Object.defineProperty(ts, 'touches', { value: [{ identifier: 0, target: field }] })
      field.dispatchEvent(ts)

      // Return the urgent appeal answer DURING the field hold (deferred while held).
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
      expect(screen.queryByRole('region', { name: warningHeading })).toBeNull()

      // With the field still held, Shift+Tab 3x to standing 911.
      const header = document.querySelector<HTMLElement>('header .safety-line')!
      const standingHelp = within(header).getByRole('link', { name: 'Is this an emergency?' })
      const standingCampus = within(header).getByRole('link', { name: '555-0199 (demo)' })
      const standing911 = within(header).getByRole('link', { name: '911' })
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      standingHelp.focus()
      standingHelp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      standingCampus.focus()
      standingCampus.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // Lift the original field touch -> reveals secondary Deflection without stealing focus from standing 911!
      // The lifted press lives 450 ms, on the test's clock.
      vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
      await act(async () => {
        dispatchPointerEvent(field, 'pointerup', { pointerId: 302, pointerType: 'touch', clientX: 195, clientY: 420 })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: field }] })
        Object.defineProperty(te, 'touches', { value: [] })
        field.dispatchEvent(te)
        expect(te.defaultPrevented).toBe(true)
      })

      const warning = screen.getByRole('region', { name: warningHeading })
      const secondaryHeading = within(warning).getByRole('heading', { level: 2, name: warningHeading })
      const secondaryParagraph = warning.querySelector<HTMLParagraphElement>('p')!
      expect(document.activeElement).toBe(standing911)

      // Simulate compat mousedown arriving ~4ms later on whichever element now occupies field center.
      const compatTarget: HTMLElement =
        compatLanding === 'textarea'
          ? field
          : compatLanding === 'heading'
            ? secondaryHeading
            : secondaryParagraph
      const compatDown = new MouseEvent('mousedown', {
        bubbles: true,
        cancelable: true,
        button: 0,
        clientX: 195,
        clientY: 420,
      })
      compatTarget.dispatchEvent(compatDown)
      expect(compatDown.defaultPrevented).toBe(true)

      // Simulate browser focus shift during compat mousedown (field / secondary heading / blur to body).
      if (compatLanding === 'paragraph') {
        standing911.blur()
      } else {
        compatTarget.focus()
      }
      await act(async () => {
        await Promise.resolve()
      })
      compatTarget.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 }))
      const compatClick = dispatchClick(compatTarget, { detail: 1, clientX: 195, clientY: 420, pointerType: '' })
      expect(compatClick.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(standing911)

      // Enter immediately activates standing 911!
      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      standing911.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
      dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      expect(dialed911).toBe(true)
    },
  )

  it('[R6 #563-KB3] ordinary caret placement on normal field tap and a fresh deliberate field tap after a superseded touch both succeed cleanly', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })

    // (A) Focus starts on standing 911 BEFORE the tap -> ordinary tap into textarea MUST NOT be cancelled!
    standing911.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 303, pointerType: 'touch', clientX: 195, clientY: 420 })
    const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(ts1, 'touches', { value: [{ identifier: 0, target: field }] })
    field.dispatchEvent(ts1)
    dispatchPointerEvent(field, 'pointerup', { pointerId: 303, pointerType: 'touch', clientX: 195, clientY: 420 })
    const te1 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(te1, 'touches', { value: [] })
    field.dispatchEvent(te1)
    expect(te1.defaultPrevented).toBe(false)

    const md1 = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 })
    field.dispatchEvent(md1)
    expect(md1.defaultPrevented).toBe(false)
    field.focus()
    field.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 }))
    const click1 = dispatchClick(field, { detail: 1, clientX: 195, clientY: 420, pointerType: '' })
    expect(click1.defaultPrevented).toBe(false)
    expect(document.activeElement).toBe(field)

    // (B) Now supersede a held field touch via Shift+Tab -> lift -> then IMMEDIATELY do a fresh deliberate tap back into the field!
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 304, pointerType: 'touch', clientX: 195, clientY: 420 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: field }] })
    field.dispatchEvent(ts2)
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 304, pointerType: 'touch', clientX: 195, clientY: 420 })
    const te2 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(te2, 'touches', { value: [] })
    field.dispatchEvent(te2)
    expect(te2.defaultPrevented).toBe(true)

    // Fresh deliberate tap on textarea inside the 450ms window MUST succeed and place focus in textarea!
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 305, pointerType: 'touch', clientX: 195, clientY: 420 })
    const ts3 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts3, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(ts3, 'touches', { value: [{ identifier: 0, target: field }] })
    field.dispatchEvent(ts3)
    dispatchPointerEvent(field, 'pointerup', { pointerId: 305, pointerType: 'touch', clientX: 195, clientY: 420 })
    const te3 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te3, 'changedTouches', { value: [{ identifier: 0, target: field }] })
    Object.defineProperty(te3, 'touches', { value: [] })
    field.dispatchEvent(te3)
    expect(te3.defaultPrevented).toBe(false)

    const md3 = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 })
    field.dispatchEvent(md3)
    expect(md3.defaultPrevented).toBe(false)
    field.focus()
    await act(async () => {
      await Promise.resolve()
    })
    field.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 195, clientY: 420 }))
    const click3 = dispatchClick(field, { detail: 1, clientX: 195, clientY: 420, pointerType: '' })
    expect(click3.defaultPrevented).toBe(false)
    expect(document.activeElement).toBe(field)
  })
})

describe('R7 Attacker regressions (2 P0, 3 P1, 1 P2): all 6 R6 audit findings', () => {
  it('[R7 P0-1A] consumeSettledTouchForStalePlainClick clears compat mouse target so subsequent VoiceOver VO+Space on tel:911 succeeds', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })

    // Supersede held field touch -> lift -> compat mousedown lands on standing911 -> stale plain click lands on textarea (consumed via consumeSettledTouchForStalePlainClick!).
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 401, pointerType: 'touch', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 401, pointerType: 'touch', clientX: 120, clientY: 300 })
    // Compat mousedown hits standing911, then stale plain click consumes the record on textarea.
    standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
    const stalePlain = dispatchClick(field, { detail: 1, clientX: 120, clientY: 300, pointerType: '' })
    expect(stalePlain.defaultPrevented).toBe(true)

    // Now an unrelated shifted touchstart (no pointerId) starts while focus is elsewhere, then VoiceOver moves focus onto standing911 and activates -> MUST dial 911!
    field.focus()
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 9, target: h1 }] })
    h1.dispatchEvent(ts2)
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 320 })
    window.dispatchEvent(new Event('resize'))
    standing911.focus()

    let dialed911 = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed911).toBe(true)
  })

  it('[R7 P0-1B] unrelated resting finger in activeTouches never keeps an expired second finger compat mouse target alive to cancel VoiceOver VO+Space on tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      // Finger 1 rests on h1 and stays in activeTouches across a resize.
      dispatchPointerEvent(h1, 'pointerdown', { pointerId: 410, pointerType: 'touch', clientX: 30, clientY: 90 })
      // Finger 2 touches Campus, resizes, lifts over standing911 -> compat mousedown on standing911 -> no click arrives.
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 411, pointerType: 'touch', clientX: 160, clientY: 20 })
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: 350 })
      window.dispatchEvent(new Event('resize'))
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 411, pointerType: 'touch', clientX: 80, clientY: 20 })
      standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))

      // 5 seconds pass: Finger 2's settled touch expired long ago while Finger 1 still rests in activeTouches.
      vi.advanceTimersByTime(5000)

      standing911.focus()
      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed911).toBe(true)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R7 P0-1C] keyboard-superseded field touch still in activeTouches never blocks or poisons mousedown/mouseup/click or VO+Space on standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })

    // Hold textarea touch and Shift+Tab to standing 911 (textarea touch stays in activeTouches!).
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 412, pointerType: 'touch', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()

    // Mouse mousedown/mouseup/click (without preceding pointerdown) on standing 911 MUST NOT be prevented or poison 911!
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(false)

    let dialedMouse = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedMouse = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedMouse).toBe(true)

    // Subsequent VoiceOver VO+Space on focused standing 911 while field touch still held ALSO succeeds!
    standing911.focus()
    let dialedVO = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedVO = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedVO).toBe(true)
  })

  it('[R7 P0-2A & 2B] keydown Tab while holding mouse on textarea or paragraph (downAction===null) keeps activeMouse click-safety alive for Cure 7 and #3672 Case 1/2', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })

    // (2A) Hold mouse on textarea -> Shift+Tab to standing 911 -> mouseup/click on textarea MUST be prevented & keep focus on 911!
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 120, clientY: 300 })
    field.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 300 }))
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 120, clientY: 300 })
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 300 })
    field.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(true)
    field.focus()
    const clickA = dispatchClick(field, { detail: 1, clientX: 120, clientY: 300, pointerType: 'mouse', pointerId: 1 })
    expect(clickA.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(standing911)

    // (2B) Hold mouse on <p> -> Tab to Send report -> Enter -> urgent reply -> mouseup/click on deflection <p> MUST keep focus on urgent heading!
    fireEvent.change(field, { target: { value: 'Fictional chemical spill.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const introP = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    dispatchPointerEvent(introP, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 60, clientY: 160 })
    introP.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 60, clientY: 160 }))
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const urgentP = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    dispatchPointerEvent(urgentP, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 60, clientY: 160 })
    const muB = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 60, clientY: 160 })
    urgentP.dispatchEvent(muB)
    expect(muB.defaultPrevented).toBe(true)
    urgentHeading.blur()
    const clickB = dispatchClick(urgentP, { detail: 1, clientX: 60, clientY: 160, pointerType: 'mouse', pointerId: 1 })
    expect(clickB.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(urgentHeading)
  })

  it('[R7 P1-1] Safari/iOS Text-node touchend targets are recorded in recordPressUpTarget and disarm mismatched pointerup/touchend pairs', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
    const text911 = standing911.firstChild!
    expect(text911.nodeType).toBe(Node.TEXT_NODE)
    const campusText = campus.firstChild!
    expect(campusText.nodeType).toBe(Node.TEXT_NODE)

    // Press Campus Safety, pointerup on Campus, then Safari/iOS touchend arrives with Text node "911" (mismatch!) -> MUST disarm and cancel click on 911!
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 420, pointerType: 'touch', clientX: 160, clientY: 20 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 1, target: campusText }] })
    campus.dispatchEvent(ts)
    dispatchPointerEvent(campus, 'pointerup', { pointerId: 420, pointerType: 'touch', clientX: 160, clientY: 20 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 1, target: text911 }] })
    Object.defineProperty(te, 'touches', { value: [] })
    standing911.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)

    const click911 = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click911.defaultPrevented).toBe(true)

    // Also: touchstart on standing911 (no pointerup!), touchend with Text node inside Campus -> MUST record upTarget=campusText & cancel click on 911!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 421, pointerType: 'touch', clientX: 80, clientY: 20 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 2, target: text911 }] })
    standing911.dispatchEvent(ts2)
    const te2 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 2, target: campusText }] })
    Object.defineProperty(te2, 'touches', { value: [] })
    campus.dispatchEvent(te2)
    expect(te2.defaultPrevented).toBe(true)
    const click911Again = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click911Again.defaultPrevented).toBe(true)
  })

  it('[R7 P1-2] pressing Tab after lifting a superseded field touch updates restoreFocusOnCompatBlur so delayed compat click restores the new Tab target', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standingHelp = within(header).getByRole('link', { name: 'Is this an emergency?' })
    const standing911 = within(header).getByRole('link', { name: '911' })

    // Hold textarea -> Shift+Tab to Help -> lift textarea (record enters settledTouches).
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 430, pointerType: 'touch', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standingHelp.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 430, pointerType: 'touch', clientX: 120, clientY: 300 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    field.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)

    // AFTER lifting, user Shift+Tabs from Help onto standing 911 BEFORE delayed compat click arrives on textarea!
    standingHelp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    expect(document.activeElement).toBe(standing911)

    // Browser steals focus to textarea and delivers delayed compat click on textarea (no mousedown).
    field.focus()
    const delayedClick = dispatchClick(field, { detail: 1, clientX: 120, clientY: 300, pointerType: '' })
    expect(delayedClick.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(standing911)
  })

  it('[R7 P1-3] superseded touch held on a connected button cancels delayed compat click landing on textarea and restores standing 911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door latch issue.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })

    // Hold connected Send report button -> Shift+Tab to standing 911 -> lift over connected Send report button.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 440, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 440, pointerType: 'touch', clientX: 90, clientY: 280 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    sendBtn.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)
    expect(sendBtn.isConnected).toBe(true)

    // Delayed compat click lands on textarea (focus temporarily moved to textarea) -> MUST cancel click and restore standing 911!
    field.focus()
    const compatClick = dispatchClick(field, { detail: 1, clientX: 120, clientY: 250, pointerType: '' })
    expect(compatClick.defaultPrevented).toBe(true)
    expect(document.activeElement).toBe(standing911)
  })

  it('[R7 P2-1] pressing a child <span> inside <label htmlFor> does not falsely supersede the press when the label focuses its textarea', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const label = document.querySelector<HTMLLabelElement>(`label[for="${field.id}"]`)!
    const innerSpan = document.createElement('span')
    innerSpan.textContent = ' extra'
    label.appendChild(innerSpan)

    try {
      // Press child <span> inside <label>, browser focuses associated <textarea>, then lift on <span> -> MUST NOT be prevented!
      dispatchPointerEvent(innerSpan, 'pointerdown', { pointerId: 450, pointerType: 'touch', clientX: 60, clientY: 180 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 3, target: innerSpan }] })
      innerSpan.dispatchEvent(ts)

      field.focus()
      expect(document.activeElement).toBe(field)

      dispatchPointerEvent(innerSpan, 'pointerup', { pointerId: 450, pointerType: 'touch', clientX: 60, clientY: 180 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 3, target: innerSpan }] })
      Object.defineProperty(te, 'touches', { value: [] })
      innerSpan.dispatchEvent(te)
      expect(te.defaultPrevented).toBe(false)

      const click = dispatchClick(innerSpan, { detail: 1, clientX: 60, clientY: 180, pointerType: '' })
      expect(click.defaultPrevented).toBe(false)
      expect(document.activeElement).toBe(field)
    } finally {
      innerSpan.remove()
    }
  })
})

describe('R8 UI #563 + Side-Kick R3 regressions: all remaining findings', () => {
  it('[R8 UI-1] external keyboard Tab + typing in editor never clears pre-load touch protection for a shifted standing Campus -> 911 release', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Font size shifts 16px -> 20px after module load while pre-load touch on Campus is still held.
      document.documentElement.style.fontSize = '20px'

      // External keyboard Tabs into the report textarea and types "b" while finger is still down!
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      field.focus()
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'b', bubbles: true, cancelable: true }))
      fireEvent.change(field, { target: { value: 'b' } })

      // Release held pre-load touch: pointerup/touchend still name Campus, browser compat click lands on 911!
      const header = document.getElementById('standing-safety')!
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
      const standing911 = within(header).getByRole('link', { name: '911' })

      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )

      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: campus }] })
      campus.dispatchEvent(te)
      const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
      standing911.dispatchEvent(md)
      const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
      standing911.dispatchEvent(mu)
      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: '' })

      expect(te.defaultPrevented).toBe(true)
      expect(compatClick.defaultPrevented).toBe(true)
      expect(dialed911).toBe(false)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R8 UI-1b] pre-load touch on non-link header space + Tab to empty editor + ArrowLeft + 16px scroll cancels subsequent compat click on 911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      document.documentElement.style.fontSize = '16px'
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      // Tab to empty editor and press ArrowLeft (NO typing/edits!), scrolling 16px while pre-load header touch stays held.
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      field.focus()
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true, cancelable: true }))
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 16 })
      window.dispatchEvent(new Event('scroll'))

      // Lift touch on non-link header <div>; compat mouse/click lands on 911 -> MUST BE CANCELLED!
      const header = document.getElementById('standing-safety')!
      const safetyDiv = header.querySelector<HTMLElement>('.safety-line')!
      const standing911 = within(header).getByRole('link', { name: '911' })

      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )

      dispatchPointerEvent(safetyDiv, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 162, clientY: 22 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: safetyDiv }] })
      safetyDiv.dispatchEvent(te)
      standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 22 }))
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 22 }))
      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 162, clientY: 22, pointerType: '' })

      expect(te.defaultPrevented).toBe(true)
      expect(compatClick.defaultPrevented).toBe(true)
      expect(dialed911).toBe(false)

      view.unmount()
    } finally {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      restore()
    }
  })

  it.each([
    ['touch', '911'],
    ['mouse', '911'],
    ['touch', '555-0199 (demo)'],
    ['mouse', '555-0199 (demo)'],
    ['touch', 'Is this an emergency?'],
    ['mouse', 'Is this an emergency?'],
  ] as const)(
    '[R8 UI-2a] stationary pre-load %s release on unchanged connected permanent #standing-safety link %s succeeds across #root fallback replacement',
    async (pointerKind, linkName) => {
      const restore = staticDocument()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        return new Response(null, { status: 404 })
      })

      try {
        document.documentElement.style.fontSize = '16px'
        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()

        const rootEl = document.getElementById('root')!
        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

        const header = document.getElementById('standing-safety')!
        const link = within(header).getByRole('link', { name: linkName })
        let reachedUncanceled = false
        const captureObserver = (e: MouseEvent) => {
          if (e.target === link || (e.target instanceof Node && link.contains(e.target))) {
            reachedUncanceled = !e.defaultPrevented
          }
        }
        const stopNav = (e: MouseEvent) => {
          e.preventDefault()
        }
        document.addEventListener('click', captureObserver, true)
        link.addEventListener('click', stopNav, { once: true })
        try {
          if (pointerKind === 'touch') {
            dispatchPointerEvent(link, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 162, clientY: 41 })
            const te = new Event('touchend', { bubbles: true, cancelable: true })
            Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: link.firstChild ?? link }] })
            Object.defineProperty(te, 'touches', { value: [] })
            link.dispatchEvent(te)
            expect(te.defaultPrevented).toBe(false)
            const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
            link.dispatchEvent(md)
            expect(md.defaultPrevented).toBe(false)
            const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
            link.dispatchEvent(mu)
            expect(mu.defaultPrevented).toBe(false)
            dispatchClick(link, { detail: 1, clientX: 162, clientY: 41, pointerType: '' })
          } else {
            dispatchPointerEvent(link, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 162, clientY: 41 })
            const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 162, clientY: 41 })
            link.dispatchEvent(mu)
            expect(mu.defaultPrevented).toBe(false)
            dispatchClick(link, { detail: 1, clientX: 162, clientY: 41, pointerType: 'mouse', pointerId: 1 })
          }
        } finally {
          document.removeEventListener('click', captureObserver, true)
          link.removeEventListener('click', stopNav)
        }

        expect(reachedUncanceled).toBe(true)
        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it('[R8 UI-2b-503] fresh tap +219ms at prior disabled textarea point after 503 layout shift blocks accidental Campus Facilities activation while standing 911 and subsequent deliberate taps succeed', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(field.disabled).toBe(true)

    // Mock disabled textarea rect at (160, 392) before 503 lands.
    vi.spyOn(field, 'getBoundingClientRect').mockReturnValue({
      top: 340,
      left: 20,
      width: 280,
      height: 104,
      right: 300,
      bottom: 444,
      x: 20,
      y: 340,
      toJSON: () => ({}),
    })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      // Touch down on disabled textarea while waiting for response.
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 501, pointerType: 'touch', clientX: 160, clientY: 392 })
      const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 1, target: field, clientX: 160, clientY: 392 }] })
      field.dispatchEvent(ts1)

      // Return 503 -> status banner with Campus Facilities (tel:555-0100) takes focus and shifts into (160, 392).
      await act(async () => {
        held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
      })
      const facilities = within(document.getElementById('report-status')!).getByRole('link', { name: '555-0100 (demo)' })

      // First touch lifts -> prevented.
      dispatchPointerEvent(facilities, 'pointerup', { pointerId: 501, pointerType: 'touch', clientX: 160, clientY: 392 })
      const te1 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 1, target: field }] })
      Object.defineProperty(te1, 'touches', { value: [] })
      field.dispatchEvent(te1)
      expect(te1.defaultPrevented).toBe(true)

      // Advance 219ms and perform a fresh tap at the exact original point (160, 392) now hitting Facilities -> MUST BE BLOCKED!
      vi.advanceTimersByTime(219)
      let calledFacilitiesRapid = false
      const rapidHandler = (e: MouseEvent) => {
        calledFacilitiesRapid = !e.defaultPrevented
        e.preventDefault()
      }
      facilities.addEventListener('click', rapidHandler)
      try {
        dispatchPointerEvent(facilities, 'pointerdown', { pointerId: 502, pointerType: 'touch', clientX: 160, clientY: 392 })
        const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
        Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 2, target: facilities, clientX: 160, clientY: 392 }] })
        facilities.dispatchEvent(ts2)
        dispatchPointerEvent(facilities, 'pointerup', { pointerId: 502, pointerType: 'touch', clientX: 160, clientY: 392 })
        const te2 = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 2, target: facilities }] })
        Object.defineProperty(te2, 'touches', { value: [] })
        facilities.dispatchEvent(te2)
        const rapidClick = dispatchClick(facilities, { detail: 1, clientX: 160, clientY: 392, pointerType: '' })
        expect(te2.defaultPrevented).toBe(true)
        expect(rapidClick.defaultPrevented).toBe(true)
        expect(calledFacilitiesRapid).toBe(false)
      } finally {
        facilities.removeEventListener('click', rapidHandler)
      }

      // Deliberate subsequent fresh tap on Facilities succeeds cleanly (zero deadlock)!
      let calledFacilitiesSecond = false
      facilities.addEventListener(
        'click',
        (e) => {
          calledFacilitiesSecond = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchPointerEvent(facilities, 'pointerdown', { pointerId: 503, pointerType: 'touch', clientX: 160, clientY: 392 })
      dispatchPointerEvent(facilities, 'pointerup', { pointerId: 503, pointerType: 'touch', clientX: 160, clientY: 392 })
      dispatchClick(facilities, { detail: 1, clientX: 160, clientY: 392, pointerType: '' })
      expect(calledFacilitiesSecond).toBe(true)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R8 UI-2b-200] fresh tap +222ms at prior disabled Send button point after 200 receipt blocks duplicate POST while standing 911 remains immediate', async () => {
    const held: ReturnType<typeof deferred>[] = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)
    expect(sendBtn.disabled).toBe(true)

    vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
      top: 440,
      left: 20,
      width: 120,
      height: 46,
      right: 140,
      bottom: 486,
      x: 20,
      y: 440,
      toJSON: () => ({}),
    })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      // Hold disabled Send button while waiting for response.
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 511, pointerType: 'touch', clientX: 78, clientY: 463 })
      const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 1, target: sendBtn, clientX: 78, clientY: 463 }] })
      sendBtn.dispatchEvent(ts1)

      // Return 200 receipt -> Send button re-enables!
      await act(async () => {
        held[0].resolve(response(receiptPayload(A)))
      })
      expect(sendBtn.disabled).toBe(false)

      // Lift first touch -> prevented.
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 511, pointerType: 'touch', clientX: 78, clientY: 463 })
      const te1 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 1, target: sendBtn }] })
      Object.defineProperty(te1, 'touches', { value: [] })
      sendBtn.dispatchEvent(te1)
      expect(te1.defaultPrevented).toBe(true)

      // Advance 222ms -> fresh tap at (78, 463) on re-enabled Send button MUST NOT trigger a duplicate POST!
      vi.advanceTimersByTime(222)
      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 512, pointerType: 'touch', clientX: 78, clientY: 463 })
      const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 2, target: sendBtn, clientX: 78, clientY: 463 }] })
      sendBtn.dispatchEvent(ts2)
      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 512, pointerType: 'touch', clientX: 78, clientY: 463 })
      const te2 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 2, target: sendBtn }] })
      Object.defineProperty(te2, 'touches', { value: [] })
      sendBtn.dispatchEvent(te2)
      const dupClick = dispatchClick(sendBtn, { detail: 1, clientX: 78, clientY: 463, pointerType: '' })
      expect(te2.defaultPrevented).toBe(true)
      expect(dupClick.defaultPrevented).toBe(true)
      expect(postCount).toBe(1)

      // Meanwhile standing 911 works immediately with zero delay even during a freshly armed guard!
      const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
      let dialed911 = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed911 = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 513, pointerType: 'touch', clientX: 80, clientY: 20 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 513, pointerType: 'touch', clientX: 80, clientY: 20 })
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed911).toBe(true)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R8 Side-Kick P0-1] stylus/pen synchronous compat mousedown/mouseup never creates phantom activeMouse/settledMouse or poisons tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

    // (1A) Pen pointerdown -> synchronous compat mousedown -> pointercancel(pen): MUST NOT leave phantom activeMouse!
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 601, pointerType: 'pen', clientX: 40, clientY: 90 })
    h1.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 40, clientY: 90 }))
    dispatchPointerEvent(h1, 'pointercancel', { pointerId: 601, pointerType: 'pen', clientX: 40, clientY: 90 })
    expect(isPointerPressHeld()).toBe(false)
    expect(hasArmedPointerPress()).toBe(false)

    standing911.focus()
    let dialed1A = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed1A = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed1A).toBe(true)

    // (1B/1C) With an existing stale settled touch AND shifted resting finger, a valid pen tap on standing911 MUST NOT prevent mousedown or poison VO+Space!
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 602, pointerType: 'touch', clientX: 160, clientY: 20 })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 603, pointerType: 'touch', clientX: 40, clientY: 90 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 330 })
    window.dispatchEvent(new Event('resize'))
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 602, pointerType: 'touch', clientX: 80, clientY: 20 })

    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 604, pointerType: 'pen', clientX: 80, clientY: 20 })
    const penMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(penMd)
    expect(penMd.defaultPrevented).toBe(false)
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 604, pointerType: 'pen', clientX: 80, clientY: 20 })
    const penMu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(penMu)
    expect(penMu.defaultPrevented).toBe(false)
    let dialedPen = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedPen = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 604 })
    expect(dialedPen).toBe(true)

    // Follow-up VO+Space on standing911 while finger 603 still rests -> MUST dial (not poisoned)!
    standing911.focus()
    let dialed1B = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed1B = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed1B).toBe(true)

    // (1D) Normal pen tap leaves ZERO phantom settledMouse behind after click!
    resetInputSafetyForTests()
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 605, pointerType: 'pen', clientX: 80, clientY: 20 })
    standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 605, pointerType: 'pen', clientX: 80, clientY: 20 })
    standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
    let dialed1D = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed1D = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 605 })
    expect(dialed1D).toBe(true)
    expect(isPointerPressHeld()).toBe(false)
  })

  it('[R8 Side-Kick P0-2] persistent pen pointerId and Gecko pointerId===0 reuse never evict unsettled tel:911 taps or disarmed Send report records', async () => {
    let postCount = 0
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // (2A) Gecko touch pid=0 tap on standing911 followed immediately by <p> graze with same pid=0 before 911 click -> MUST still dial 911!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    let dialed2A = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2A = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed2A).toBe(true)
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })

    // (2B) Persistent pen pid=1 double-tap on tel:911 before Tap 1's click -> BOTH taps dial 911!
    let dialed2BCount = 0
    const count911 = (e: MouseEvent) => {
      if (!e.defaultPrevented) dialed2BCount += 1
      e.preventDefault()
    }
    standing911.addEventListener('click', count911)
    try {
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 1 })
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 1 })
      expect(dialed2BCount).toBe(2)
    } finally {
      standing911.removeEventListener('click', count911)
    }

    // (2C) Case 3 disarmed Send report (pid=0) followed by textarea tap (pid=0) -> Send report compat click MUST STILL BE CANCELLED!
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)
    await act(async () => {
      held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    fireEvent.change(field, { target: { value: 'Fictional service door.B' } })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })

    // Tap textarea with reused pid=0 before Send report's trailing compat click arrives.
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 100, clientY: 200 })
    dispatchPointerEvent(field, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 100, clientY: 200 })

    const trailingSendClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 0 })
    expect(trailingSendClick.defaultPrevented).toBe(true)
    expect(postCount).toBe(1)
  })

  it('[R8 Side-Kick P0-3] orphanTouchUp never kills VoiceOver VO+Space on focused standing tel:911 across same-key fallback orphan, pen orphan, or non-cancelable touchend', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      const rootEl = document.getElementById('root')!
      const fallbackH1 = rootEl.querySelector('main h1')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

      // (3A) Prevented fallback orphan whose upAction.key === 'tel:911' (detached touchend target) -> VO+Space on focused standing911 MUST dial!
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
      const teA = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(teA, 'changedTouches', { value: [{ identifier: 0, target: fallbackH1 }] })
      standing911.dispatchEvent(teA)
      expect(teA.defaultPrevented).toBe(true)

      standing911.focus()
      let dialed3A = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed3A = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed3A).toBe(true)

      // (3B-pen) Orphan pen pointerup over <p> -> VO+Space on focused standing911 MUST dial!
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      dispatchPointerEvent(p, 'pointerup', { pointerId: 3, pointerType: 'pen', clientX: 60, clientY: 160 })
      standing911.focus()
      let dialed3BPen = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed3BPen = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed3BPen).toBe(true)

      // (3B-nonCancelable) Orphan non-cancelable touchend over <p> -> VO+Space on focused standing911 MUST dial!
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      const teNC = new Event('touchend', { bubbles: true, cancelable: false })
      Object.defineProperty(teNC, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      p.dispatchEvent(teNC)
      standing911.focus()
      let dialed3BNC = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed3BNC = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed3BNC).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R8 Side-Kick P0-4] VoiceOver VO+Space on focused standing tel:911 succeeds even when settledMouse or activeMouse was held over textarea or paragraph', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // (4A) activeMouse held on <textarea>, user Shift+Tabs to standing 911 and invokes VO+Space -> MUST dial 911!
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    let dialed4A = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed4A = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed4A).toBe(true)

    // (4B) settledMouse released over <p>, VoiceOver swipes to standing 911 and invokes VO+Space -> MUST dial 911!
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 60, clientY: 160 })
    dispatchPointerEvent(p, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 60, clientY: 160 })
    standing911.focus()
    let dialed4B = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed4B = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed4B).toBe(true)
  })

  it('[R8 Side-Kick P2-5] VoiceOver swipe without keydown from urgentHeading to Your report status link is never yanked back on delayed compat release over <p>', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional gas leak.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          ...receiptPayload(A),
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const statusLink = within(main).getByRole('link', { name: /Your report.s status/i })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    // Stale touch lifts over <p> while urgentHeading has focus (arming restoreFocusOnCompatBlur=urgentHeading).
    dispatchPointerEvent(paragraph, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 90, clientY: 280 })
    // VoiceOver moves focus directly onto "Your report's status" (NO keydown!) BEFORE delayed compat mousedown/click arrives!
    statusLink.focus()
    expect(document.activeElement).toBe(statusLink)
    paragraph.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
    await act(async () => {
      await Promise.resolve()
    })
    paragraph.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 }))
    dispatchClick(paragraph, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(document.activeElement).toBe(statusLink)
  })

  it('[R8 Side-Kick P2-6] a second deferred urgent appeal arriving while the first is pending commit still marks preAnnounced=true after commit (no double assertive announcement)', async () => {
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

    await at('/')
    // Submit A, admit, appeal A; submit B, admit, appeal B; edit draft.
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional ramp A.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Urgent A.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    fireEvent.change(field, { target: { value: 'Fictional ramp B.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Urgent B.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    fireEvent.change(field, { target: { value: 'Fictional draft C.' } })
    field.focus()

    // Hold mouse on h1 so urgent appeals defer.
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    dispatchPointerEvent(h1, 'pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 30, clientY: 30 })

    // Pre-resolve Appeal B's fetch so sendAppeal(B) is suspended at `await r.json()`,
    // then resolve Appeal B's json() when Appeal A commits [data-urgent-announcement] so
    // Appeal B's setAppealGuidance batches with Appeal A's preAnnounced mark update!
    let resolveJsonB!: (value: unknown) => void
    const jsonBPromise = new Promise<unknown>((resolve) => {
      resolveJsonB = resolve
    })
    held[3].resolve({
      ok: true,
      status: 200,
      statusText: 'OK',
      json: () => jsonBPromise,
    } as unknown as Response)
    await act(async () => {
      await Promise.resolve()
    })

    const liveNode = document.querySelector('[data-urgent-announcement]')!
    const observer = new MutationObserver(() => {
      observer.disconnect()
      resolveJsonB({
        disposition: 'appealed',
        report_id: REPORT_ID[B],
        words: null,
        emergency_redirect: true,
      })
    })
    observer.observe(liveNode, { childList: true, subtree: true })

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
    observer.disconnect()

    // Now release the held mouse -> both warnings mount as preAnnounced=true (no duplicate aria-live="assertive"!).
    await act(async () => {
      dispatchPointerEvent(h1, 'pointerup', { pointerId: 1, pointerType: 'mouse', clientX: 30, clientY: 30 })
      dispatchClick(h1, { detail: 1, clientX: 30, clientY: 30, pointerType: 'mouse', pointerId: 1 })
    })

    const warnings = screen.getAllByRole('region', { name: warningHeading })
    expect(warnings).toHaveLength(2)
    for (const warning of warnings) {
      const h2 = within(warning).getByRole('heading', { level: 2, name: warningHeading })
      expect(h2.getAttribute('aria-live')).toBeNull()
    }
  })
})

describe('R9 Attacker regressions (5 P0, 1 P1): all 6 R8 audit findings', () => {
  it('[R9 P0-1] shifted settledMouse released on focused standing tel:911 cancels empty-pointerType click while unrelated VO+Space still succeeds', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Standing 911 already has focus; mouse presses <p>, scrolls 200px, then releases on standing 911 with empty pointerType click!
    standing911.focus()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    try {
      dispatchPointerEvent(p, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 60, clientY: 160 })
      p.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 60, clientY: 160 }))
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 200 })
      window.dispatchEvent(new Event('scroll'))
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))

      let dialedShifted = false
      const listener = (e: MouseEvent) => {
        dialedShifted = !e.defaultPrevented
        e.preventDefault()
      }
      standing911.addEventListener('click', listener)
      try {
        const shiftedClick = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
        expect(shiftedClick.defaultPrevented).toBe(true)
        expect(dialedShifted).toBe(false)
      } finally {
        standing911.removeEventListener('click', listener)
      }
    } finally {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    }
  })

  it('[R9 P0-2] pre-mount scroll or viewport resize while servedFallbackMain is still mounted never overwrites startup baseline for touch/mouse/pen', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      // Scroll 200px while servedFallbackMain() is STILL mounted BEFORE React replaces #root!
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 200 })
      window.dispatchEvent(new Event('scroll'))

      const rootEl = document.getElementById('root')!
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })

      // Orphan mouse release on standing 911 after pre-mount 200px scroll MUST BE CANCELLED!
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
      const orphanMouseClick = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'mouse', pointerId: 1 })
      expect(orphanMouseClick.defaultPrevented).toBe(true)

      view.unmount()
    } finally {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      restore()
    }
  })

  it('[R9 P0-3] invalid pen compat mousedown/mouseup stamps compatMouseTarget so empty-pointerType compat click on focused standing tel:911 is cancelled', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    standing911.focus()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    try {
      dispatchPointerEvent(p, 'pointerdown', { pointerId: 2, pointerType: 'pen', clientX: 60, clientY: 160 })
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 200 })
      window.dispatchEvent(new Event('scroll'))
      const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(md)
      expect(md.defaultPrevented).toBe(true)
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'pen', clientX: 80, clientY: 20 })
      const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(mu)
      expect(mu.defaultPrevented).toBe(true)

      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      expect(compatClick.defaultPrevented).toBe(true)
    } finally {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    }
  })

  it('[R9 P0-4] older abandoned valid Send press with same pointerId never masks a newer shifted/mismatched pen press landing on Send', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional lab alarm.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const helpLink = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', {
      name: 'Is this an emergency?',
    })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 (pid=2): valid Send press, abandoned without emitting click.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 2, pointerType: 'pen', clientX: 90, clientY: 280 })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 2, pointerType: 'pen', clientX: 90, clientY: 280 })

    // Tap 2 (same pid=2): starts on Help link, layout shifts, lifts over <p> (upTargetMismatch=true!), compat click lands on Send!
    dispatchPointerEvent(helpLink, 'pointerdown', { pointerId: 2, pointerType: 'pen', clientX: 180, clientY: 20 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 320 })
    window.dispatchEvent(new Event('resize'))
    dispatchPointerEvent(p, 'pointerup', { pointerId: 2, pointerType: 'pen', clientX: 90, clientY: 280 })

    const accidentalClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'pen', pointerId: 2 })
    expect(accidentalClick.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })

  it('[R9 P0-5] non-shifted keyboard-superseded active pen on textarea never blocks non-pointerdown mouse activation on standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Hold pen on textarea, Shift+Tab to standing 911 (pen stays in activeTouches, non-shifted).
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 7, pointerType: 'pen', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()

    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(false)
    let dialed911 = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed911).toBe(true)
  })

  it('[R9 P1-1] disarmed active pen compat mousedown under protectUrgentFocus arms staleFocusGuard and restores urgentHeading focus', async () => {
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

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: 'Fictional smoke alarm.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 9, pointerType: 'pen', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(
        response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: true,
        }),
      )
    })

    const main = screen.getByRole('main')
    const urgentHeading = within(main).getByRole('heading', { level: 1, name: warningHeading })
    const paragraph = main.querySelector<HTMLParagraphElement>('p')!
    expect(document.activeElement).toBe(urgentHeading)

    // Disarmed active pen emits compat mousedown over <p> and browser tries to blur urgentHeading!
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 })
    paragraph.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(true)
    urgentHeading.blur()
    await act(async () => {
      await Promise.resolve()
    })
    expect(document.activeElement).toBe(urgentHeading)
  })
})

describe('R10 UI #563 + Side-Kick R4 regressions: all 6 final findings', () => {
  it('[R10 UI-563] DisplacedDisabledGuard uses tight press-point radius so deliberate 183px move to Facilities and 82px move to Retry succeed on FIRST tap while 0px repeat stays blocked', async () => {
    const held: ReturnType<typeof deferred>[] = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)

    // Wide disabled textarea (top: 300, left: 16, width: 288, height: 110 -> covers both (277, 345) and (101, 398)!).
    vi.spyOn(field, 'getBoundingClientRect').mockReturnValue({
      top: 300,
      left: 16,
      width: 288,
      height: 110,
      right: 304,
      bottom: 410,
      x: 16,
      y: 300,
      toJSON: () => ({}),
    })
    // Wide disabled Send button (top: 475, left: 16, width: 140, height: 48 -> covers both (29, 498) and (110, 511)!).
    vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
      top: 475,
      left: 16,
      width: 140,
      height: 48,
      right: 156,
      bottom: 523,
      x: 16,
      y: 475,
      toJSON: () => ({}),
    })

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    try {
      // Case A: Hold disabled textarea at (277, 345) -> 503 arrives -> lift -> deliberately move 183px to Facilities (102, 398) at +379ms -> MUST SUCCEED ON 1ST TAP!
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 701, pointerType: 'touch', clientX: 277, clientY: 345 })
      const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 1, target: field, clientX: 277, clientY: 345 }] })
      field.dispatchEvent(ts1)

      await act(async () => {
        held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
      })
      const facilities = within(document.getElementById('report-status')!).getByRole('link', { name: '555-0100 (demo)' })

      dispatchPointerEvent(field, 'pointerup', { pointerId: 701, pointerType: 'touch', clientX: 277, clientY: 345 })
      const te1 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 1, target: field, clientX: 277, clientY: 345 }] })
      Object.defineProperty(te1, 'touches', { value: [] })
      field.dispatchEvent(te1)
      expect(te1.defaultPrevented).toBe(true)

      vi.advanceTimersByTime(379)
      let dialedFacilitiesFirstTap = false
      facilities.addEventListener(
        'click',
        (e) => {
          dialedFacilitiesFirstTap = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchPointerEvent(facilities, 'pointerdown', { pointerId: 702, pointerType: 'touch', clientX: 102, clientY: 398 })
      dispatchPointerEvent(facilities, 'pointerup', { pointerId: 702, pointerType: 'touch', clientX: 102, clientY: 398 })
      dispatchClick(facilities, { detail: 1, clientX: 102, clientY: 398, pointerType: '' })
      expect(dialedFacilitiesFirstTap).toBe(true)

      // Case B: Retry -> hold disabled Send at (29, 498) -> 503 arrives -> lift -> deliberately move 82px to Retry button (110, 511) at +389ms -> MUST SUCCEED ON 1ST TAP!
      const retryBtn = within(document.getElementById('report-status')!).getByRole('button', { name: 'Send report again' })
      await act(async () => {
        dispatchClick(retryBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      })
      expect(postCount).toBe(2)

      dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 703, pointerType: 'touch', clientX: 29, clientY: 498 })
      const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 2, target: sendBtn, clientX: 29, clientY: 498 }] })
      sendBtn.dispatchEvent(ts2)

      await act(async () => {
        held[1].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
      })
      const retryBtn2 = within(document.getElementById('report-status')!).getByRole('button', { name: 'Send report again' })

      dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 703, pointerType: 'touch', clientX: 29, clientY: 498 })
      const te2 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 2, target: sendBtn, clientX: 29, clientY: 498 }] })
      Object.defineProperty(te2, 'touches', { value: [] })
      sendBtn.dispatchEvent(te2)
      expect(te2.defaultPrevented).toBe(true)

      vi.advanceTimersByTime(389)
      dispatchPointerEvent(retryBtn2, 'pointerdown', { pointerId: 704, pointerType: 'touch', clientX: 110, clientY: 511 })
      dispatchPointerEvent(retryBtn2, 'pointerup', { pointerId: 704, pointerType: 'touch', clientX: 110, clientY: 511 })
      await act(async () => {
        dispatchClick(retryBtn2, { detail: 1, clientX: 110, clientY: 511, pointerType: '' })
      })
      expect(postCount).toBe(3)
    } finally {
      vi.useRealTimers()
    }
  })

  it('[R10 Side-Kick P0-1] VoiceOver VO+Space on tel:911 succeeds after fallback 911 focus restoration (1A-i), pre-focused standing 911 (1A-ii), and post-typing orphanMouseUp on <p> (1B)', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      // (1A-i) Fallback #root 911 had focus -> notifyMountedAppSurface restores focus to standing 911 -> VO+Space MUST dial 911!
      const rootEl = document.getElementById('root')!
      const fallback911 = rootEl.querySelector<HTMLAnchorElement>('main a[href="tel:911"]')!
      fallback911.focus()
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const restored911 = document.activeElement as HTMLAnchorElement
      expect(restored911?.tagName).toBe('A')
      expect(restored911.getAttribute('href')).toBe('tel:911')
      let dialed1Ai = false
      restored911.addEventListener(
        'click',
        (e) => {
          dialed1Ai = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(restored911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed1Ai).toBe(true)

      // (1A-ii) Standing 911 pre-focused BEFORE module load (no post-mount focusin!) -> VO+Space MUST dial 911!
      standing911.focus()
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      // Simulate fallback replaced while standing911 remained pre-focused.
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 40 })
      window.dispatchEvent(new Event('scroll'))
      let dialed1Aii = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed1Aii = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed1Aii).toBe(true)

      // (1B) Post-typing orphanMouseUp on <p> -> VO+Space on focused standing 911 MUST dial 911!
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      resetInputSafetyForTests()
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
      field.focus()
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'x', bubbles: true, cancelable: true }))
      dispatchPointerEvent(p, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 60, clientY: 160 })
      standing911.focus()
      let dialed1B = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed1B = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed1B).toBe(true)

      view.unmount()
    } finally {
      Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
      restore()
    }
  })

  it('[R10 Side-Kick P0-2] persistent pointerId reuse protects settledTouches across onPointerCancel (2A), onPointerUp newest-match (2B), and unrelated disarmed textarea (2C)', async () => {
    let postCount = 0
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // (2A-911) Tap 1 valid tel:911 (pid=0) settles -> Tap 2 active graze on <p> (pid=0) cancels -> Tap 1 tel:911 click MUST still dial!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    let dialed2A = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2A = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed2A).toBe(true)

    // (2A-bypass) Case 3 disarmed Send (pid=0) settles -> Tap 2 active graze on <p> (pid=0) cancels -> Send compat click MUST STILL BE CANCELLED!
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)
    await act(async () => {
      held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    fireEvent.change(field, { target: { value: 'Fictional service door.B' } })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    const bypassClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 0 })
    expect(bypassClick.defaultPrevented).toBe(true)
    expect(postCount).toBe(1)

    // (2B) Tap 1 valid tel:911 (pid=0) settles -> Tap 2 touchstart+touchend on <p> settles -> trailing pointerup(pid=0, <p>) MUST NOT mutate Tap 1 tel:911!
    resetInputSafetyForTests()
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 1, target: p }] })
    p.dispatchEvent(ts2)
    const te2 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 1, target: p }] })
    p.dispatchEvent(te2)
    dispatchPointerEvent(p, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    let dialed2B = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2B = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed2B).toBe(true)

    // (2C) Tap 1 valid tel:911 (pid=1) settles -> Tap 2 unrelated disarmed <textarea> (pid=1) settles -> Tap 1 tel:911 click MUST STILL DIAL!
    resetInputSafetyForTests()
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 1, pointerType: 'pen', clientX: 120, clientY: 300 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 120, clientY: 300 })
    let dialed2C = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2C = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 1 })
    expect(dialed2C).toBe(true)
  })

  it('[R10 Side-Kick P0-4] resting invalid pen on Send or textarea never prevents mousedown or poisons VO+Space when a finger taps standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Pen rests on Send report, then draft edit disarms it.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 10, pointerType: 'pen', clientX: 90, clientY: 280 })
    fireEvent.change(field, { target: { value: 'Fictional smoke B.' } })

    // Finger taps standing tel:911 -> compat mousedown MUST NOT be prevented or poison tel:911!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 11, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 11, pointerType: 'touch', clientX: 80, clientY: 20 })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    let dialedTouch = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedTouch = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedTouch).toBe(true)

    // Subsequent VoiceOver VO+Space on focused standing 911 while pen still rests MUST dial (not poisoned)!
    standing911.focus()
    let dialedVO = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedVO = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedVO).toBe(true)
  })

  it('[R10 Side-Kick P0-3] narrows VO emergency exemption away from non-emergency Facilities (3A) and blocks shifted/orphan/activeMouse pointer clicks onto already-focused tel:911 (3B-i/ii/iii)', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })

    // (3A) Focused non-emergency Facilities tel:555-0100 MUST NOT bypass DisplacedDisabledGuard!
    vi.spyOn(field, 'getBoundingClientRect').mockReturnValue({
      top: 340,
      left: 20,
      width: 280,
      height: 104,
      right: 300,
      bottom: 444,
      x: 20,
      y: 340,
      toJSON: () => ({}),
    })
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 801, pointerType: 'touch', clientX: 160, clientY: 392 })
    await act(async () => {
      held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    const facilities = within(document.getElementById('report-status')!).getByRole('link', { name: '555-0100 (demo)' })
    dispatchPointerEvent(field, 'pointerup', { pointerId: 801, pointerType: 'touch', clientX: 160, clientY: 392 })
    facilities.focus()
    dispatchPointerEvent(facilities, 'pointerdown', { pointerId: 802, pointerType: 'touch', clientX: 160, clientY: 392 })
    dispatchPointerEvent(facilities, 'pointerup', { pointerId: 802, pointerType: 'touch', clientX: 160, clientY: 392 })
    const click3A = dispatchClick(facilities, { detail: 1, clientX: 160, clientY: 392, pointerType: '' })
    expect(click3A.defaultPrevented).toBe(true)

    // (3B-i) Shifted touch click (no mousedown) onto ALREADY-focused standing 911 MUST be cancelled!
    resetInputSafetyForTests()
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
    standing911.focus()
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 803, pointerType: 'touch', clientX: 160, clientY: 20 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 330 })
    window.dispatchEvent(new Event('resize'))
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 803, pointerType: 'touch', clientX: 80, clientY: 20 })
    const click3Bi = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click3Bi.defaultPrevented).toBe(true)

    // (3B-iii) Shifted activeMouse click onto ALREADY-focused standing 911 (no new focus move) MUST be cancelled!
    resetInputSafetyForTests()
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    standing911.focus()
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 60, clientY: 160 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 350 })
    window.dispatchEvent(new Event('resize'))
    const click3Biii = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click3Biii.defaultPrevented).toBe(true)

    // (3B-ii) Pre-load orphan click (no mousedown) onto ALREADY-focused standing 911 after scroll MUST be cancelled!
    resetInputSafetyForTests()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    standing911.focus()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 80 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 80, clientY: 20 })
    const click3Bii = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click3Bii.defaultPrevented).toBe(true)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
  })

  it('[R10 Side-Kick P2-5] onMouseDown prevents default when activeMouse already exists with suppressCompatFocus=true', async () => {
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

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Mouse pointerdown on Send report -> keyboard submit -> 503 disarms activeMouse (suppressCompatFocus=true) -> follow-up mousedown MUST be prevented!
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    await act(async () => {
      held[0].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 90, clientY: 280 })
    sendBtn.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(true)
  })
})

describe('R11 local attacker parity cures: 4 P0 findings', () => {
  it('[R11 P0-1] non-shifted activeMouse resting on paragraph while tel:911 is already focused never kills VoiceOver VO+Space on tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Standing 911 is already focused, mouse button rests on <p> with ZERO shift -> VO+Space on standing 911 MUST dial!
    standing911.focus()
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 60, clientY: 160 })
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed).toBe(true)
  })

  it('[R11 P0-2] shifted activeTouch on paragraph (same focusGeneration) cancels pointerType-empty click onto already-focused tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Standing 911 is already focused -> finger rests on <p> -> viewport resizes (shifted) -> substituted click on standing 911 with no new focus move MUST be cancelled!
    standing911.focus()
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 21, pointerType: 'touch', clientX: 60, clientY: 160 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 340 })
    window.dispatchEvent(new Event('resize'))
    const shiftedClick = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(shiftedClick.defaultPrevented).toBe(true)
  })

  it('[R11 P0-3] stray pointerup with reused pen pointerId never mutates or disarms an already-pointerUpSeen settled tel:911 tap', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 valid pen tap on standing 911 settles with pointerUpSeen=true.
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 80, clientY: 20 })

    // Stray second pointerup on <p> with reused pid=1 (no pointerdown) MUST NOT mutate Tap 1's upTarget/upAction!
    dispatchPointerEvent(p, 'pointerup', { pointerId: 1, pointerType: 'pen', clientX: 60, clientY: 160 })

    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 1 })
    expect(dialed).toBe(true)
  })

  it('[R11 P0-4] onMouseUp lets a valid settled finger tap on tel:911 pass untouched when an invalid pen rests or settled on tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

    // Shifted pen starts on Campus, viewport resizes, lifts on standing911 -> invalid settled pen matching tel:911.
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 30, pointerType: 'pen', clientX: 160, clientY: 20 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 330 })
    window.dispatchEvent(new Event('resize'))
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 30, pointerType: 'pen', clientX: 80, clientY: 20 })

    // Fresh deliberate finger tap on standing911 -> compat mousedown AND mouseup MUST NOT be prevented or poison tel:911!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 31, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 31, pointerType: 'touch', clientX: 80, clientY: 20 })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(false)

    let dialedTouch = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedTouch = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedTouch).toBe(true)

    // Subsequent VO+Space on focused standing911 MUST still dial (zero compatMouseTarget poisoning from mouseup!).
    standing911.focus()
    let dialedVO = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedVO = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialedVO).toBe(true)
  })
})

describe('R12 Side-Kick R5 + UI #563 regressions: 8 findings', () => {
  it('[R12 Side-Kick P0-1] stray pointercancel and touchcancel never wipe already-settled Tap 1 on reused pointerId or touch identifier', async () => {
    const held: ReturnType<typeof deferred>[] = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // (1A) Stray pointercancel(pid=0) after settled disarmed Send (pointerUpSeen=true) MUST NOT wipe Tap 1's disarmed record!
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    fireEvent.change(field, { target: { value: 'Fictional door B.' } })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(sendBtn, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    const staleSendClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 0 })
    expect(staleSendClick.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)

    // (1B) Stray touchcancel(identifier=0) after settled disarmed Send (touchEndSeen=true) MUST NOT wipe Tap 1's disarmed record!
    resetInputSafetyForTests()
    const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 0, target: sendBtn }] })
    Object.defineProperty(ts1, 'touches', { value: [{ identifier: 0, target: sendBtn }] })
    sendBtn.dispatchEvent(ts1)
    fireEvent.change(field, { target: { value: 'Fictional door C.' } })
    const te1 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 0, target: sendBtn }] })
    Object.defineProperty(te1, 'touches', { value: [] })
    sendBtn.dispatchEvent(te1)
    const tc1 = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(tc1, 'changedTouches', { value: [{ identifier: 0, target: standing911 }] })
    Object.defineProperty(tc1, 'touches', { value: [] })
    standing911.dispatchEvent(tc1)
    const staleSendClick2 = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(staleSendClick2.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })

  it('[R12 Side-Kick P0-2] settledMouse, orphanMouseUp, and activeMouse on tel:911 never kill or blur VO+Space after deliberate Tab + focusin onto tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

    // (2A) settledMouse targeting standing911 -> deliberate Tab + focusin onto standing911 -> VO+Space MUST dial!
    field.focus()
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 160, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 80, clientY: 20 })
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    let dialed2A = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2A = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed2A).toBe(true)
    expect(document.activeElement).toBe(standing911)

    // (2B) orphanMouseUp on standing911 after scroll -> deliberate focus move onto standing911 -> VO+Space MUST dial!
    resetInputSafetyForTests()
    field.focus()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 60 })
    window.dispatchEvent(new Event('scroll'))
    standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 }))
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    let dialed2B = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2B = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed2B).toBe(true)
    expect(document.activeElement).toBe(standing911)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })

    // (2C) activeMouse on standing911 (shifted) -> deliberate focus move onto standing911 -> VO+Space MUST dial!
    resetInputSafetyForTests()
    field.focus()
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 80, clientY: 20 })
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 340 })
    window.dispatchEvent(new Event('resize'))
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    let dialed2C = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed2C = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed2C).toBe(true)
    expect(document.activeElement).toBe(standing911)
  })

  it('[R12 Side-Kick P0-3] consumeActiveTouch does not splice resting pointerId===0 touch on textarea when assistive click activates focused standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Resting finger on <textarea> with pointerId=0 -> focus standing911 -> assistive click with pointerType='' and pointerId=0 MUST dial 911!
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 120, clientY: 300 })
    standing911.focus()
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '', pointerId: 0 })
    expect(dialed).toBe(true)
    expect(isPointerPressHeld()).toBe(true)
  })

  it('[R12 Side-Kick P0-4] lifting a shifted touch superseded by keyboard focus (or touchEndPrevented) never blocks immediate VO+Space on standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Hold field touch -> viewport shifts -> Shift+Tab moves focus to standing911 (supersededByKeyboardFocus=true) -> lift original touch (touchend prevented, upFocusGen overwritten to current focusGeneration) -> immediate VO+Space on standing911 MUST dial!
    field.focus()
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 71, pointerType: 'touch', clientX: 120, clientY: 300 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 71, target: field }] })
    Object.defineProperty(ts, 'touches', { value: [{ identifier: 71, target: field }] })
    field.dispatchEvent(ts)
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 340 })
    window.dispatchEvent(new Event('resize'))
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
    standing911.focus()
    dispatchPointerEvent(field, 'pointerup', { pointerId: 71, pointerType: 'touch', clientX: 120, clientY: 300 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 71, target: field }] })
    Object.defineProperty(te, 'touches', { value: [] })
    field.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)

    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed).toBe(true)
    expect(document.activeElement).toBe(standing911)
  })

  it('[R12 Side-Kick P1-5] post-pointerup scroll/resize on orphanTouchUp and orphanMouseUp blocks substituted click onto already-focused tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // (5A) orphanTouchUp on <p> BEFORE scroll -> post-pointerup scroll -> click onto ALREADY-focused standing911 MUST be cancelled!
    resetInputSafetyForTests()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    standing911.focus()
    dispatchPointerEvent(p, 'pointerup', { pointerId: 51, pointerType: 'touch', clientX: 60, clientY: 160 })
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 80 })
    window.dispatchEvent(new Event('scroll'))
    const click5A = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click5A.defaultPrevented).toBe(true)

    // (5B) orphanMouseUp on <p> BEFORE scroll -> post-mouseup scroll -> click onto ALREADY-focused standing911 MUST be cancelled!
    resetInputSafetyForTests()
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    standing911.focus()
    p.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 60, clientY: 160 }))
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 80 })
    window.dispatchEvent(new Event('scroll'))
    const click5B = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(click5B.defaultPrevented).toBe(true)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
  })

  it('[R12 Side-Kick P1-6] disarmed activeMouse on Send report never blocks finger tap mousedown/mouseup on standing tel:911 or poisons settledMouse', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Mouse holds Send report and draft edit disarms activeMouse (suppressCompatFocus=true).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    fireEvent.change(field, { target: { value: 'Fictional smoke B.' } })

    // Finger taps standing911 -> compat mousedown AND mouseup on standing911 MUST NOT be prevented or convert activeMouse into settledMouse!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 61, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 61, pointerType: 'touch', clientX: 80, clientY: 20 })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(false)

    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed).toBe(true)
  })

  it('[R12 Side-Kick P2-7] newer touchEndPrevented touch reusing pointerId===0 never overrides an earlier valid settled tel:911 Tap 1', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1: valid settled tel:911 tap with pointerId=0.
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })

    // Tap 2: unrelated touch reusing pointerId=0 shifts from Campus onto <p> and has its touchend prevented (will never emit its own click).
    dispatchPointerEvent(campus, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 160, clientY: 20 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: campus }] })
    Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: campus }] })
    campus.dispatchEvent(ts2)
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 330 })
    window.dispatchEvent(new Event('resize'))
    dispatchPointerEvent(p, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    const te2 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 0, target: campus }] })
    Object.defineProperty(te2, 'touches', { value: [] })
    campus.dispatchEvent(te2)
    expect(te2.defaultPrevented).toBe(true)

    // Tap 1's trailing click(pointerId=0) on standing911 MUST STILL DIAL!
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed).toBe(true)
  })

  it('[R12 UI-563 small-scroll] tiny 4px wheel scroll after 200 or 503 never clears DisplacedDisabledGuard for same-point repeat tap, while >28px scroll or deliberate move succeeds', async () => {
    const held: ReturnType<typeof deferred>[] = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Case A: 200 receipt -> hold disabled Send at (78.49, 462.80) -> lift -> tiny 4px scroll (0 -> 4) -> same-point tap MUST be blocked!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)
    vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
      top: 442,
      left: 20,
      width: 120,
      height: 44,
      right: 140,
      bottom: 486,
      x: 20,
      y: 442,
      toJSON: () => ({}),
    })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 81, pointerType: 'touch', clientX: 78.49, clientY: 462.8 })
    await act(async () => {
      held[0].resolve(response(receiptPayload(A)))
    })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 81, pointerType: 'touch', clientX: 78.49, clientY: 462.8 })
    // Tiny 4px wheel scroll!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 4 })
    window.dispatchEvent(new Event('scroll'))
    // Re-populate draft so Send report is enabled at the same point.
    fireEvent.change(field, { target: { value: 'Fictional service door.' } })
    const sendBtnAfter = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtnAfter, 'pointerdown', { pointerId: 82, pointerType: 'touch', clientX: 78.49, clientY: 462.8 })
    dispatchPointerEvent(sendBtnAfter, 'pointerup', { pointerId: 82, pointerType: 'touch', clientX: 78.49, clientY: 462.8 })
    const blockedDup = dispatchClick(sendBtnAfter, { detail: 1, clientX: 78.49, clientY: 462.8, pointerType: '' })
    expect(blockedDup.defaultPrevented).toBe(true)
    expect(postCount).toBe(1)

    // Case B: 503 failure -> hold disabled field at (160, 392) -> lift -> tiny 4px scroll (353 -> 357) -> same-point Facilities tap MUST be blocked, while >28px scroll clears guard!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 353 })
    sendBtnAfter.focus()
    await act(async () => {
      dispatchClick(sendBtnAfter, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(2)
    vi.spyOn(field, 'getBoundingClientRect').mockReturnValue({
      top: 340,
      left: 20,
      width: 280,
      height: 104,
      right: 300,
      bottom: 444,
      x: 20,
      y: 340,
      toJSON: () => ({}),
    })
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 83, pointerType: 'touch', clientX: 160, clientY: 392 })
    await act(async () => {
      held[1].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    const facilities = within(document.getElementById('report-status')!).getByRole('link', { name: '555-0100 (demo)' })
    dispatchPointerEvent(field, 'pointerup', { pointerId: 83, pointerType: 'touch', clientX: 160, clientY: 392 })
    // Tiny 4px scroll (353 -> 357) -> same-point Facilities tap MUST stay blocked!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 357 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(facilities, 'pointerdown', { pointerId: 84, pointerType: 'touch', clientX: 160, clientY: 392 })
    dispatchPointerEvent(facilities, 'pointerup', { pointerId: 84, pointerType: 'touch', clientX: 160, clientY: 392 })
    const blockedFac = dispatchClick(facilities, { detail: 1, clientX: 160, clientY: 392, pointerType: '' })
    expect(blockedFac.defaultPrevented).toBe(true)

    // Re-arm and verify deliberate >28px scroll (353 -> 400) clears guard so fresh tap succeeds on 1st try!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 353 })
    const retryBtn = screen.getByRole('button', { name: 'Send report again' })
    retryBtn.focus()
    await act(async () => {
      dispatchClick(retryBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(3)
    dispatchPointerEvent(field, 'pointerdown', { pointerId: 85, pointerType: 'touch', clientX: 160, clientY: 392 })
    await act(async () => {
      held[2].resolve(new Response(null, { status: 503, statusText: 'Service Unavailable' }))
    })
    const facilities2 = within(document.getElementById('report-status')!).getByRole('link', { name: '555-0100 (demo)' })
    dispatchPointerEvent(field, 'pointerup', { pointerId: 85, pointerType: 'touch', clientX: 160, clientY: 392 })
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 400 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(facilities2, 'pointerdown', { pointerId: 86, pointerType: 'touch', clientX: 160, clientY: 392 })
    dispatchPointerEvent(facilities2, 'pointerup', { pointerId: 86, pointerType: 'touch', clientX: 160, clientY: 392 })
    let facAllowed = false
    facilities2.addEventListener(
      'click',
      (e) => {
        facAllowed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(facilities2, { detail: 1, clientX: 160, clientY: 392, pointerType: '' })
    expect(facAllowed).toBe(true)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
  })
})

describe('R13 local attacker R12-P0-1 regression: pointercancel and touchcancel never erase lifted settledTouches', () => {
  it('[R13 P0-1A] detached-button Tap 1 (pointerup only, no touchend) survives Tap 2 pointercancel + touchcancel on reused pid=0/tid=0 and still blocks substituted Send report', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 starts on a transient button (pid=0, tid=0) that unmounts after draft edit disarms it.
    const transientBtn = document.createElement('button')
    transientBtn.type = 'button'
    transientBtn.textContent = 'Transient'
    document.body.appendChild(transientBtn)
    dispatchPointerEvent(transientBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 0, target: transientBtn }] })
    Object.defineProperty(ts1, 'touches', { value: [{ identifier: 0, target: transientBtn }] })
    transientBtn.dispatchEvent(ts1)

    fireEvent.change(field, { target: { value: 'Fictional door B.' } })
    transientBtn.remove()

    // Tap 1 lifts: pointerup(pid=0) hits connected Send report (pointerUpSeen=true, touchEndSeen=false because touchend on detached node never bubbles to window).
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })

    // Tap 2 starts reusing pid=0/tid=0 and cancels via pointercancel -> touchcancel.
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
    Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: p }] })
    p.dispatchEvent(ts2)
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    const tc2 = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(tc2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
    Object.defineProperty(tc2, 'touches', { value: [] })
    p.dispatchEvent(tc2)

    // Tap 1's trailing compat click on substituted Send report MUST STILL BE BLOCKED!
    const accidental = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(accidental.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })

  it('[R13 P0-1B] symmetric Tap 1 (touchend only, no pointerup) survives Tap 2 touchcancel + pointercancel on reused pid=0/tid=0 and still blocks substituted Send report', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 starts on Send report (pid=0, tid=0), gets disarmed by draft edit, and settles via touchend ONLY (touchEndSeen=true, pointerUpSeen=false).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 0, target: sendBtn }] })
    Object.defineProperty(ts1, 'touches', { value: [{ identifier: 0, target: sendBtn }] })
    sendBtn.dispatchEvent(ts1)
    fireEvent.change(field, { target: { value: 'Fictional door B.' } })
    const te1 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te1, 'changedTouches', { value: [{ identifier: 0, target: sendBtn }] })
    Object.defineProperty(te1, 'touches', { value: [] })
    sendBtn.dispatchEvent(te1)

    // Tap 2 starts reusing pid=0/tid=0 and cancels via touchcancel -> pointercancel.
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
    Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: p }] })
    p.dispatchEvent(ts2)
    const tc2 = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(tc2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
    Object.defineProperty(tc2, 'touches', { value: [] })
    p.dispatchEvent(tc2)
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })

    // Tap 1's trailing compat click on Send report MUST STILL BE BLOCKED!
    const accidental = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 0 })
    expect(accidental.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })

  it('[R13 P0-1C] empty-changedTouches touchcancel never erases lifted settledTouches records, while genuine pre-lift active cancel still clears cleanly', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 disarmed on Send report and already lifted (settled).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 91, pointerType: 'touch', clientX: 90, clientY: 280 })
    fireEvent.change(field, { target: { value: 'Fictional door B.' } })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 91, pointerType: 'touch', clientX: 90, clientY: 280 })

    // Empty-changedTouches touchcancel arrives while Tap 1 is settled -> MUST NOT erase Tap 1!
    p.dispatchEvent(new Event('touchcancel', { bubbles: true, cancelable: true }))
    const accidental = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(accidental.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)

    // Genuine pre-lift cancel (active touch, neither pointerup nor touchend seen) clears hold cleanly and allows subsequent fresh submit!
    resetInputSafetyForTests()
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 92, pointerType: 'touch', clientX: 60, clientY: 160 })
    const tsActive = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(tsActive, 'changedTouches', { value: [{ identifier: 92, target: p }] })
    Object.defineProperty(tsActive, 'touches', { value: [{ identifier: 92, target: p }] })
    p.dispatchEvent(tsActive)
    expect(isPointerPressHeld()).toBe(true)
    dispatchPointerEvent(p, 'pointercancel', { pointerId: 92, pointerType: 'touch', clientX: 60, clientY: 160 })
    const tcActive = new Event('touchcancel', { bubbles: true, cancelable: true })
    Object.defineProperty(tcActive, 'changedTouches', { value: [{ identifier: 92, target: p }] })
    Object.defineProperty(tcActive, 'touches', { value: [] })
    p.dispatchEvent(tcActive)
    expect(isPointerPressHeld()).toBe(false)
    expect(hasArmedPointerPress()).toBe(false)

    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 93, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 93, pointerType: 'touch', clientX: 90, clientY: 280 })
    await act(async () => {
      dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    })
    expect(postCount).toBe(1)
  })
})

describe('R14 Side-Kick R6 regressions: 5 blocking + 2 P2 findings', () => {
  it('[R14 Side-Kick P0-1] onTouchEnd scans settledTouches newest-first so detached-button Tap 1 (touchId=0) never hijacks or prevents immediate Tap 2 on tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1 on a button that unmounts before lift -> pointerup settles with touchId=0, touchEndSeen=false (detached touchend never bubbled to window).
    const transientBtn = document.createElement('button')
    transientBtn.type = 'button'
    transientBtn.textContent = 'Transient'
    document.body.appendChild(transientBtn)
    dispatchPointerEvent(transientBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    const ts1 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts1, 'changedTouches', { value: [{ identifier: 0, target: transientBtn }] })
    Object.defineProperty(ts1, 'touches', { value: [{ identifier: 0, target: transientBtn }] })
    transientBtn.dispatchEvent(ts1)
    transientBtn.remove()
    dispatchPointerEvent(p, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })

    // Immediate Tap 2 on standing tel:911 reusing pid=0 / touch.identifier=0: pointerup settles Tap 2, then touchend MUST match Tap 2 (NOT detached Tap 1)!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: standing911 }] })
    Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: standing911 }] })
    standing911.dispatchEvent(ts2)
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    const te2 = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 0, target: standing911 }] })
    Object.defineProperty(te2, 'touches', { value: [] })
    standing911.dispatchEvent(te2)
    expect(te2.defaultPrevented).toBe(false)

    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed).toBe(true)
  })

  it('[R14 Side-Kick P0-2] fallback-loaded page mobile scroll (pointerdown -> touchstart -> pointercancel -> touchend) never spawns phantom orphanTouchUp killing VO+Space or mouse clicks on tel:911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
      standing911.focus()

      // Standard Chromium mobile scroll: pointerdown -> touchstart -> pointercancel -> touchend (even at 0px scroll!).
      dispatchPointerEvent(p, 'pointerdown', { pointerId: 10, pointerType: 'touch', clientX: 60, clientY: 160 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      Object.defineProperty(ts, 'touches', { value: [{ identifier: 0, target: p }] })
      p.dispatchEvent(ts)
      dispatchPointerEvent(p, 'pointercancel', { pointerId: 10, pointerType: 'touch', clientX: 60, clientY: 160 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      Object.defineProperty(te, 'touches', { value: [] })
      p.dispatchEvent(te)
      expect(te.defaultPrevented).toBe(false)

      // VO+Space on focused standing 911 MUST dial immediately (no phantom orphanTouchUp!).
      let dialedVO = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedVO = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialedVO).toBe(true)
      expect(document.activeElement).toBe(standing911)

      // Subsequent legacy mouse md/mu/cl on standing 911 (after another mobile scroll) MUST also dial immediately!
      dispatchPointerEvent(p, 'pointerdown', { pointerId: 11, pointerType: 'touch', clientX: 60, clientY: 160 })
      const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      Object.defineProperty(ts2, 'touches', { value: [{ identifier: 0, target: p }] })
      p.dispatchEvent(ts2)
      dispatchPointerEvent(p, 'pointercancel', { pointerId: 11, pointerType: 'touch', clientX: 60, clientY: 160 })
      const te2 = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te2, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      Object.defineProperty(te2, 'touches', { value: [] })
      p.dispatchEvent(te2)
      const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(md)
      expect(md.defaultPrevented).toBe(false)
      const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
      standing911.dispatchEvent(mu)
      expect(mu.defaultPrevented).toBe(false)
      let dialedMouse = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialedMouse = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialedMouse).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R14 Side-Kick P0-3] .deflection non-emergency controls (seal-retry button and /r/<receipt> link) are NOT exempted from DisplacedDisabledGuard or disarmed activeMouse', async () => {
    const held: ReturnType<typeof deferred>[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url.endsWith('/deflection-rendered')) return new Response(null, { status: 503 })
      if (url === '/api/reports' && init?.method === 'POST') {
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })

    // Hold disabled Send report at (90, 280), resolve urgent deflection (primary .deflection mounts, seal POST fails).
    vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
      top: 260,
      left: 20,
      width: 140,
      height: 44,
      right: 160,
      bottom: 304,
      x: 20,
      y: 260,
      toJSON: () => ({}),
    })
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 21, pointerType: 'touch', clientX: 90, clientY: 280 })
    await act(async () => {
      held[0].resolve(
        response({
          ...receiptPayload(A),
          emergency_redirect: true,
          render_token: 'fictional-render-token',
        }),
      )
    })
    const deflection = await waitFor(() => {
      const el = document.querySelector<HTMLElement>('.deflection')
      expect(el).not.toBeNull()
      return el!
    })
    const sealRetry = await waitFor(() => within(deflection).getByRole('button'))
    const receiptLink = deflection.querySelector<HTMLAnchorElement>('a[href^="/r/"]')!
    expect(receiptLink).not.toBeNull()

    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 21, pointerType: 'touch', clientX: 90, clientY: 280 })

    // 0px repeat tap on seal-retry inside .deflection MUST BE BLOCKED by DisplacedDisabledGuard!
    dispatchPointerEvent(sealRetry, 'pointerdown', { pointerId: 22, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(sealRetry, 'pointerup', { pointerId: 22, pointerType: 'touch', clientX: 90, clientY: 280 })
    const blockedSealRetry = dispatchClick(sealRetry, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(blockedSealRetry.defaultPrevented).toBe(true)

    // Meanwhile, emergency tel:911 INSIDE .deflection STILL works immediately!
    const deflection911 = within(deflection).getAllByRole('link', { name: '911' })[0]
    dispatchPointerEvent(deflection911, 'pointerdown', { pointerId: 23, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(deflection911, 'pointerup', { pointerId: 23, pointerType: 'touch', clientX: 90, clientY: 280 })
    let dialedDeflection911 = false
    deflection911.addEventListener(
      'click',
      (e) => {
        dialedDeflection911 = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(deflection911, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(dialedDeflection911).toBe(true)

    // And disarmed activeMouse + focusin onto /r/<receipt> inside .deflection MUST NOT exempt it as VO emergency!
    resetInputSafetyForTests()
    dispatchPointerEvent(receiptLink, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    disarmConsequentialPresses()
    deflection911.focus()
    receiptLink.focus()
    const blockedReceipt = dispatchClick(receiptLink, { detail: 1, clientX: 90, clientY: 280, pointerType: '' })
    expect(blockedReceipt.defaultPrevented).toBe(true)
  })

  it('[R14 Side-Kick P0-4] pre-load touch whose touchend was prevented (touchEndPrevented=true) never kills subsequent VO+Space on focused tel:911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
      standing911.focus()

      // Pre-load touch lifts over <p> after fallback replacement -> touchend.preventDefault() runs (orphanTouchUp.touchEndPrevented=true).
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 0, target: p }] })
      Object.defineProperty(te, 'touches', { value: [] })
      p.dispatchEvent(te)
      expect(te.defaultPrevented).toBe(true)

      // Immediate VO+Space on focused standing 911 MUST dial (never killed by already-prevented orphanTouchUp)!
      let dialed = false
      standing911.addEventListener(
        'click',
        (e) => {
          dialed = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
      expect(dialed).toBe(true)
      expect(document.activeElement).toBe(standing911)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R14 Side-Kick P1-5] scrolled touch starting and ending on non-action <p> prevents touchend so immediate VO+Space on focused standing tel:911 succeeds', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
    standing911.focus()

    // Touch starts on non-action <p>, page scrolls 60px, touch lifts on <p> -> touchend MUST be prevented so touchEndPrevented=true!
    dispatchPointerEvent(p, 'pointerdown', { pointerId: 31, pointerType: 'touch', clientX: 60, clientY: 160 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 31, target: p }] })
    Object.defineProperty(ts, 'touches', { value: [{ identifier: 31, target: p }] })
    p.dispatchEvent(ts)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 60 })
    window.dispatchEvent(new Event('scroll'))
    dispatchPointerEvent(p, 'pointerup', { pointerId: 31, pointerType: 'touch', clientX: 60, clientY: 160 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 31, target: p }] })
    Object.defineProperty(te, 'touches', { value: [] })
    p.dispatchEvent(te)
    expect(te.defaultPrevented).toBe(true)

    // Immediate VO+Space on focused standing 911 MUST dial!
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 0, clientX: 80, clientY: 20, pointerType: '' })
    expect(dialed).toBe(true)
    expect(document.activeElement).toBe(standing911)
    Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: 0 })
  })

  it('[R14 Side-Kick P2-6] disarmed activeMouse on Send report never blocks a valid pen tap compat mousedown/mouseup on standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional smoke.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })

    // Mouse holds Send report and draft edit disarms activeMouse.
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 90, clientY: 280 })
    fireEvent.change(field, { target: { value: 'Fictional smoke B.' } })

    // Stylus/pen taps standing tel:911 -> synchronous compat mousedown & mouseup MUST NOT be prevented or poison activeMouse!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 41, pointerType: 'pen', clientX: 80, clientY: 20 })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(md)
    expect(md.defaultPrevented).toBe(false)
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 41, pointerType: 'pen', clientX: 80, clientY: 20 })
    const mu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(mu)
    expect(mu.defaultPrevented).toBe(false)

    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 41 })
    expect(dialed).toBe(true)
  })

  it('[R14 Side-Kick P2-7] detached-button Tap 2 (touchEndSeen=false) reusing pointerId===0 never overrides an earlier valid settled Tap 1 on standing tel:911', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const standing911 = within(document.querySelector<HTMLElement>('header .safety-line')!).getByRole('link', { name: '911' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1: valid settled tap on standing tel:911 (pid=0).
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 80, clientY: 20 })

    // Tap 2: unrelated touch reusing pid=0 presses a transient button that detaches before lift (pointerup hits <p>, touchend never bubbles -> touchEndSeen=false).
    const transientBtn = document.createElement('button')
    transientBtn.type = 'button'
    transientBtn.textContent = 'Transient'
    document.body.appendChild(transientBtn)
    dispatchPointerEvent(transientBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 120, clientY: 300 })
    transientBtn.remove()
    dispatchPointerEvent(p, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })

    // Tap 1's trailing click(pointerId=0) on standing 911 MUST STILL DIAL!
    let dialed = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialed = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 0 })
    expect(dialed).toBe(true)
  })
})

describe('R15 local attacker R14 + UI #563 R6 regressions: 5 findings', () => {
  it('[R15 P0-1] detachedUnrelatedMissedTouchEnd only exempts true emergency links, still blocking non-emergency Send report and Facilities on reused pointerId=0', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

    // Tap 1: abandoned valid settled press on consequential Send report (pid=0, no click yet).
    dispatchPointerEvent(sendBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })
    dispatchPointerEvent(sendBtn, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 90, clientY: 280 })

    // Tap 2: detached transient button reusing pid=0 (pointerup on <p>, touchEndSeen=false).
    const transientBtn = document.createElement('button')
    transientBtn.type = 'button'
    transientBtn.textContent = 'Transient'
    document.body.appendChild(transientBtn)
    dispatchPointerEvent(transientBtn, 'pointerdown', { pointerId: 0, pointerType: 'touch', clientX: 120, clientY: 300 })
    transientBtn.remove()
    dispatchPointerEvent(p, 'pointerup', { pointerId: 0, pointerType: 'touch', clientX: 60, clientY: 160 })

    // Click landing on non-emergency Send report with pid=0 MUST BE CANCELLED (NOT exempted by detachedUnrelatedMissedTouchEnd)!
    const blockedSend = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 280, pointerType: 'touch', pointerId: 0 })
    expect(blockedSend.defaultPrevented).toBe(true)
    expect(postCount).toBe(0)
  })

  it('[R15 P1-1] mixed post-mount + pre-load multi-touch touchend still creates orphanTouchUp for the unmatched pre-load finger and blocks substituted click', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      const fallbackCampus = rootEl.querySelector<HTMLAnchorElement>('main a[href="tel:555-0199"]') ??
        rootEl.querySelector<HTMLAnchorElement>('main a[href="tel:555-0100"]')!
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const standing911 = within(document.getElementById('standing-safety')!).getByRole('link', { name: '911' })
      const p = screen.getByRole('main').querySelector<HTMLParagraphElement>('p')!

      // Post-mount finger 2 taps <p>, then lifts in the SAME touchend changedTouches alongside unmatched pre-load finger 1 (detached fallback node)!
      dispatchPointerEvent(p, 'pointerdown', { pointerId: 20, pointerType: 'touch', clientX: 60, clientY: 160 })
      const ts2 = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts2, 'changedTouches', { value: [{ identifier: 20, target: p }] })
      Object.defineProperty(ts2, 'touches', { value: [{ identifier: 20, target: p }] })
      p.dispatchEvent(ts2)

      const mixedTe = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(mixedTe, 'changedTouches', {
        value: [
          { identifier: 20, target: p },
          { identifier: 1, target: fallbackCampus },
        ],
      })
      Object.defineProperty(mixedTe, 'touches', { value: [] })
      p.dispatchEvent(mixedTe)
      expect(mixedTe.defaultPrevented).toBe(true)

      // Trailing compat click from pre-load finger 1 hitting standing 911 MUST BE BLOCKED by orphanTouchUp!
      const blocked911 = dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'touch', pointerId: 1 })
      expect(blocked911.defaultPrevented).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[R15 P1-2] valid pen or finger tap on standing tel:911 overlapping a disarmed activeMouse wrapper never wipes activeMouse or blocks compat mousedown/mouseup', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const standing911 = within(header).getByRole('link', { name: '911' })
    const h1 = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })

    // Mouse presses the wrapper containing standing911 (targetsOverlap(header, standing911) === true!), receives its own mousedown, then urgent focus protection disarms it (suppressCompatFocus=true).
    dispatchPointerEvent(header, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 0, clientX: 80, clientY: 20 })
    const mouseMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    header.dispatchEvent(mouseMd)
    protectUrgentFocus(h1)

    // While disarmed mouse rests on overlapping wrapper, stylus/pen taps standing911 -> compat mousedown/mouseup MUST NOT be prevented or convert activeMouse into a 0ms settledMouse!
    dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 42, pointerType: 'pen', clientX: 80, clientY: 20 })
    const penMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(penMd)
    expect(penMd.defaultPrevented).toBe(false)
    dispatchPointerEvent(standing911, 'pointerup', { pointerId: 42, pointerType: 'pen', clientX: 80, clientY: 20 })
    const penMu = new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 80, clientY: 20 })
    standing911.dispatchEvent(penMu)
    expect(penMu.defaultPrevented).toBe(false)

    let dialedPen = false
    standing911.addEventListener(
      'click',
      (e) => {
        dialedPen = !e.defaultPrevented
        e.preventDefault()
      },
      { once: true },
    )
    dispatchClick(standing911, { detail: 1, clientX: 80, clientY: 20, pointerType: 'pen', pointerId: 42 })
    expect(dialedPen).toBe(true)
    // Wait past 0ms mouseReleaseTimer: original held activeMouse must still be intact (not converted into settledMouse and wiped by penMu)!
    await new Promise((r) => setTimeout(r, 10))
    expect(isPointerPressHeld()).toBe(true)
  })

  it('[R15 UI-R6-1] deliberate keyboard Tab onto standing 911 during pre-load held touch keeps keyboard focus after suppressed compat click so Enter activates 911, while non-keyboard substituted focus still blurs', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()

      // Font enlarges 16px -> 20px while pre-load finger holds standing Campus, then module runs.
      document.documentElement.style.fontSize = '20px'
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // User presses Tab to deliberately choose 911 BEFORE lifting the held pre-load Campus finger.
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // Pre-load finger lifts over Campus -> browser emits compat mousedown/mouseup/click on shifted 911.
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 2, target: campus }] })
      Object.defineProperty(te, 'touches', { value: [] })
      campus.dispatchEvent(te)
      const compatMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
      standing911.dispatchEvent(compatMd)
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 }))
      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: '' })

      // Stale touch click MUST be suppressed, AND deliberate Tab focus MUST stay on standing 911!
      expect(compatClick.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(standing911)

      // Subsequent real Enter on standing 911 activates 911!
      let enterDialed = false
      standing911.addEventListener(
        'click',
        (e) => {
          enterDialed = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
      expect(enterDialed).toBe(true)

      // Contrast: when focus arrived via pointer/script (NOT Tab), suppressed compat click STILL blurs substituted target!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '20px'
      standing911.blur()
      standing911.focus()
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 3, pointerType: 'touch', clientX: 197, clientY: 60 })
      const compatClick2 = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 3 })
      expect(compatClick2.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(standing911)

      document.documentElement.style.fontSize = ''
      view.unmount()
    } finally {
      document.documentElement.style.fontSize = ''
      restore()
    }
  })

  it('[R15 UI-R6-2] touch delivered to surrounding <form> inside disabled Send button rounded-corner bounding rect arms DisplacedDisabledGuard against same-point repeat tap after 200', async () => {
    const held: ReturnType<typeof deferred>[] = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        postCount += 1
        const reply = deferred()
        held.push(reply)
        return reply.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const form = sendBtn.closest('form')!

    sendBtn.focus()
    await act(async () => {
      dispatchClick(sendBtn, { detail: 0, clientX: 0, clientY: 0, pointerType: '' })
    })
    expect(postCount).toBe(1)

    // Mock disabled Send button bounding rect (rounded corner at (135, 441) falls inside rect, hit target delivered to <form>).
    vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
      top: 440,
      left: 20,
      width: 117,
      height: 46,
      right: 137,
      bottom: 486,
      x: 20,
      y: 440,
      toJSON: () => ({}),
    })

    // Chromium delivers pointerdown + touchstart at rounded corner (135, 441) to surrounding <form>!
    dispatchPointerEvent(form, 'pointerdown', { pointerId: 95, pointerType: 'touch', clientX: 135, clientY: 441 })
    const ts = new Event('touchstart', { bubbles: true, cancelable: true })
    Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 95, target: form, clientX: 135, clientY: 441 }] })
    Object.defineProperty(ts, 'touches', { value: [{ identifier: 95, target: form, clientX: 135, clientY: 441 }] })
    form.dispatchEvent(ts)

    // 200 receipt resolves; Send re-enables and widens. User lifts finger.
    await act(async () => {
      held[0].resolve(response(receiptPayload(A)))
    })
    dispatchPointerEvent(form, 'pointerup', { pointerId: 95, pointerType: 'touch', clientX: 135, clientY: 441 })
    const te = new Event('touchend', { bubbles: true, cancelable: true })
    Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 95, target: form, clientX: 135, clientY: 441 }] })
    Object.defineProperty(te, 'touches', { value: [] })
    form.dispatchEvent(te)

    // Re-populate draft so Send report is enabled at (135, 441), then fresh same-point repeat tap MUST BE BLOCKED!
    fireEvent.change(field, { target: { value: 'Fictional door.' } })
    const sendBtnAfter = screen.getByRole('button', { name: 'Send report' })
    dispatchPointerEvent(sendBtnAfter, 'pointerdown', { pointerId: 96, pointerType: 'touch', clientX: 135, clientY: 441 })
    dispatchPointerEvent(sendBtnAfter, 'pointerup', { pointerId: 96, pointerType: 'touch', clientX: 135, clientY: 441 })
    const blockedDup = dispatchClick(sendBtnAfter, { detail: 1, clientX: 135, clientY: 441, pointerType: '' })
    expect(blockedDup.defaultPrevented).toBe(true)
    expect(postCount).toBe(1)

    // Deliberate re-aim >28px away onto Send center (80, 463) submits immediately!
    dispatchPointerEvent(sendBtnAfter, 'pointerdown', { pointerId: 97, pointerType: 'touch', clientX: 80, clientY: 463 })
    dispatchPointerEvent(sendBtnAfter, 'pointerup', { pointerId: 97, pointerType: 'touch', clientX: 80, clientY: 463 })
    await act(async () => {
      dispatchClick(sendBtnAfter, { detail: 1, clientX: 80, clientY: 463, pointerType: '' })
    })
    expect(postCount).toBe(2)
  })
})

describe('R16 local attacker R15-P1-1 and R15-P1-2 regressions', () => {
  it('[R16 P1-1] caret keys inside textarea and defaultPrevented keydowns never poison deliberateKeyboardFocusElement for same-tick programmatic focus', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      document.documentElement.style.fontSize = '20px'

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // (1A) ArrowLeft inside <textarea> followed by same-tick programmatic focus on standing911 MUST NOT mark standing911 as deliberate keyboard focus -> suppressed compat click MUST still blur it!
      field.focus()
      field.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true, cancelable: true }))
      standing911.focus()
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const click1A = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 2 })
      expect(click1A.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(standing911)

      // (1B) defaultPrevented Tab keydown followed by same-tick programmatic focus MUST NOT mark deliberateKeyboardFocusElement -> suppressed compat click MUST still blur it!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '20px'
      field.focus()
      const preventTab = (e: KeyboardEvent) => {
        if (e.key === 'Tab') e.preventDefault()
      }
      field.addEventListener('keydown', preventTab, { once: true })
      const tabEv = new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true })
      // Pre-prevent before window capture sees it, simulating a prevented Tab keydown.
      tabEv.preventDefault()
      field.dispatchEvent(tabEv)
      standing911.focus()
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 3, pointerType: 'touch', clientX: 197, clientY: 60 })
      const click1B = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 3 })
      expect(click1B.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(standing911)

      document.documentElement.style.fontSize = ''
      view.unmount()
    } finally {
      document.documentElement.style.fontSize = ''
      restore()
    }
  })

  it('[R16 P1-2] internal focus restoration in restoreStaleFocusIfLost and cancelClick preserves deliberateKeyboardFocusElement and never spuriously bumps focusGeneration', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      document.documentElement.style.fontSize = '20px'

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // Hold field touch, deliberately Tab to standing911 (sets deliberateKeyboardFocusElement = standing911).
      field.focus()
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 51, pointerType: 'touch', clientX: 120, clientY: 300 })
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // Lift field touch -> compat mousedown on field triggers browser blur, then restoreStaleFocusIfLost restores standing911.
      dispatchPointerEvent(field, 'pointerup', { pointerId: 51, pointerType: 'touch', clientX: 120, clientY: 300 })
      field.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 300 }))
      standing911.blur()
      await act(async () => {
        await Promise.resolve()
      })
      expect(document.activeElement).toBe(standing911)

      // Now a pre-load orphan release on Campus emits compat click on standing911 -> cancelClick MUST STILL keep deliberate Tab focus on standing911 (NOT wiped by restoreStaleFocusIfLost)!
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 2 })
      expect(compatClick.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(standing911)

      document.documentElement.style.fontSize = ''
      view.unmount()
    } finally {
      document.documentElement.style.fontSize = ''
      restore()
    }
  })

  it('[R17 P1-1] transient focusin(<textarea>) during inInvalidCompatMouseSequence never wipes deliberateKeyboardFocusElement before restoreStaleFocusIfLost restores standing 911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      document.documentElement.style.fontSize = '16px'
      resetInputSafetyForTests()
      captureStartupFallbackSnapshot()
      document.documentElement.style.fontSize = '20px'

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())

      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // Hold field touch, deliberately Tab to standing911 (sets deliberateKeyboardFocusElement = standing911).
      field.focus()
      dispatchPointerEvent(field, 'pointerdown', { pointerId: 61, pointerType: 'touch', clientX: 120, clientY: 300 })
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // Lift field touch -> stale compat mousedown(<textarea>) sets inInvalidCompatMouseSequence=true AND browser momentarily focuses <textarea> (firing focusin(<textarea>)!) before restoreStaleFocusIfLost restores standing911.
      dispatchPointerEvent(field, 'pointerup', { pointerId: 61, pointerType: 'touch', clientX: 120, clientY: 300 })
      field.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 120, clientY: 300 }))
      field.focus()
      await act(async () => {
        await Promise.resolve()
      })
      expect(document.activeElement).toBe(standing911)

      // Pre-load orphan release on Campus emits compat click on standing911 -> cancelClick MUST STILL preserve deliberate Tab focus on standing911!
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 2, pointerType: 'touch', clientX: 197, clientY: 60 })
      const compatClick = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 2 })
      expect(compatClick.defaultPrevented).toBe(true)
      expect(document.activeElement).toBe(standing911)

      document.documentElement.style.fontSize = ''
      view.unmount()
    } finally {
      document.documentElement.style.fontSize = ''
      restore()
    }
  })

  it.each([
    ['touch', 71, 'touch'],
    ['legacy-compat', 72, ''],
    ['mouse', 73, 'mouse'],
  ] as const)(
    '[R8 P1-1] quick rounded-corner <form> tap on disabled Send (%s) before 503 prevents touchend, preserves settled record, and arms DisplacedDisabledGuard against repeat submit',
    async (_label, pid, clickPointerType) => {
      let resolveSubmit!: (res: Response) => void
      let postCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        if (String(input) === '/api/reports') {
          postCount += 1
          return new Promise<Response>((resolve) => {
            resolveSubmit = resolve
          })
        }
        return new Response(null, { status: 404 })
      })

      resetInputSafetyForTests()
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(<RouterProvider router={router} />)
      const field = await screen.findByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'west hall elevator stuck' } })
      const sendBtn = screen.getByRole<HTMLButtonElement>('button', { name: 'Send report' })
      const form = sendBtn.closest('form')!

      // Pin button bounding box so rounded-corner coordinate (135, 441) lands inside its rect.
      vi.spyOn(sendBtn, 'getBoundingClientRect').mockReturnValue({
        x: 20, y: 420, left: 20, top: 420, right: 140, bottom: 460, width: 120, height: 40,
        toJSON: () => ({}),
      } as DOMRect)

      // Start initial submit -> Send report becomes disabled while in flight.
      fireEvent.click(sendBtn)
      await waitFor(() => expect(sendBtn.disabled).toBe(true))
      expect(postCount).toBe(1)

      // From here the settled press lives 450 ms and the guard 600 ms: they live on the test's clock.
      vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
      const isMouse = clickPointerType === 'mouse'
      const ptrType = isMouse ? 'mouse' : 'touch'
      // Quick rounded-corner tap hitting <form> (NOT disabled <button>) completing BEFORE 503 arrives.
      dispatchPointerEvent(form, 'pointerdown', { pointerId: pid, pointerType: ptrType, clientX: 135, clientY: 441 })
      if (!isMouse) {
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        form.dispatchEvent(te)
        expect(te.defaultPrevented).toBe(true)
      }
      dispatchPointerEvent(form, 'pointerup', { pointerId: pid, pointerType: ptrType, clientX: 135, clientY: 441 })
      // Even if a compat/non-cancelable click(<form>) still fires before 503, it must NOT evict the disabled record.
      const formClick = dispatchClick(form, {
        detail: 1,
        clientX: 135,
        clientY: 441,
        pointerType: clickPointerType,
        pointerId: clickPointerType === '' ? undefined : pid,
      })
      expect(formClick.defaultPrevented).toBe(true)

      // 503 lands ~80ms later -> calls disarmConsequentialPresses() -> arms DisplacedDisabledGuard!
      await act(async () => {
        resolveSubmit(new Response('busy', { status: 503 }))
        await Promise.resolve()
      })
      const retryBtn = screen.getByRole<HTMLButtonElement>('button', { name: 'Send report again' })
      vi.spyOn(retryBtn, 'getBoundingClientRect').mockReturnValue({
        x: 20, y: 420, left: 20, top: 420, right: 140, bottom: 460, width: 120, height: 40,
        toJSON: () => ({}),
      } as DOMRect)

      // Immediate repeat tap at same coordinates on Send report again MUST be blocked (no duplicate POST).
      dispatchPointerEvent(retryBtn, 'pointerdown', { pointerId: pid + 10, pointerType: ptrType, clientX: 135, clientY: 441 })
      dispatchPointerEvent(retryBtn, 'pointerup', { pointerId: pid + 10, pointerType: ptrType, clientX: 135, clientY: 441 })
      const repeatClick = dispatchClick(retryBtn, {
        detail: 1,
        clientX: 135,
        clientY: 441,
        pointerType: clickPointerType,
        pointerId: clickPointerType === '' ? undefined : pid + 10,
      })
      expect(repeatClick.defaultPrevented).toBe(true)
      expect(postCount).toBe(1)

      view.unmount()
    },
  )

  it.each(['failed', 'confirmed'] as const)(
    '[R8 P1-1C / P2-2] quick rounded-corner tap on disabled seal-retry before %s transition arms DisplacedDisabledGuard and blocks repeat/displaced tap',
    async (outcome) => {
      let resolveRetry!: (res: Response) => void
      let sealCalls = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
        if (url === '/api/reports') {
          return response({
            card_id: '00000000-0000-4000-8000-000000009001',
            report_id: '00000000-0000-4000-8000-000000009002',
            disposition: 'admitted',
            emergency_redirect: true,
            receipt: 'tok-r8-seal-test',
            render_token: 'rtok-r8-seal-test',
          })
        }
        if (url.includes('/deflection-rendered')) {
          sealCalls += 1
          if (sealCalls === 1) return new Response('err', { status: 503 })
          return new Promise<Response>((resolve) => {
            resolveRetry = resolve
          })
        }
        return new Response(null, { status: 404 })
      })

      resetInputSafetyForTests()
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(<RouterProvider router={router} />)
      const field = await screen.findByLabelText<HTMLTextAreaElement>(reportLabel)
      fireEvent.change(field, { target: { value: 'active fire in west hall stairwell' } })
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))

      const retryBtn = await screen.findByRole<HTMLButtonElement>('button', {
        name: 'Try recording this guidance again',
      })
      const statusBox = retryBtn.closest('[role="status"]')!
      vi.spyOn(retryBtn, 'getBoundingClientRect').mockReturnValue({
        x: 20, y: 220, left: 20, top: 220, right: 245, bottom: 260, width: 225, height: 40,
        toJSON: () => ({}),
      } as DOMRect)

      // Start retry -> seal-retry button becomes disabled while retrying.
      fireEvent.click(retryBtn)
      await waitFor(() => expect(retryBtn.disabled).toBe(true))
      expect(sealCalls).toBe(2)

      // Quick rounded-corner touch on <div role="status"> before retry resolves. The guard's 600 ms are on the test's clock.
      vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
      dispatchPointerEvent(statusBox, 'pointerdown', { pointerId: 81, pointerType: 'touch', clientX: 239, clientY: 241 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      statusBox.dispatchEvent(te)
      expect(te.defaultPrevented).toBe(true)
      dispatchPointerEvent(statusBox, 'pointerup', { pointerId: 81, pointerType: 'touch', clientX: 239, clientY: 241 })
      const statusClick = dispatchClick(statusBox, { detail: 1, clientX: 239, clientY: 241, pointerType: 'touch', pointerId: 81 })
      expect(statusClick.defaultPrevented).toBe(true)

      // Resolve retry as failed OR confirmed -> disarmConsequentialPresses() arms DisplacedDisabledGuard!
      await act(async () => {
        if (outcome === 'failed') {
          resolveRetry(new Response('still busy', { status: 503 }))
        } else {
          resolveRetry(response({ sealed: true, already_sealed: false }))
        }
        await Promise.resolve()
      })

      if (outcome === 'failed') {
        expect(retryBtn.disabled).toBe(false)
        dispatchPointerEvent(retryBtn, 'pointerdown', { pointerId: 82, pointerType: 'touch', clientX: 239, clientY: 241 })
        dispatchPointerEvent(retryBtn, 'pointerup', { pointerId: 82, pointerType: 'touch', clientX: 239, clientY: 241 })
        const dupClick = dispatchClick(retryBtn, { detail: 1, clientX: 239, clientY: 241, pointerType: 'touch', pointerId: 82 })
        expect(dupClick.defaultPrevented).toBe(true)
        expect(sealCalls).toBe(2)
      } else {
        screen.getByText('This guidance was recorded.')
        const receiptLink = screen.getByRole('link', { name: statusLink })
        vi.spyOn(receiptLink, 'getBoundingClientRect').mockReturnValue({
          x: 20, y: 220, left: 20, top: 220, right: 245, bottom: 260, width: 225, height: 40,
          toJSON: () => ({}),
        } as DOMRect)
        dispatchPointerEvent(receiptLink, 'pointerdown', { pointerId: 82, pointerType: 'touch', clientX: 239, clientY: 241 })
        dispatchPointerEvent(receiptLink, 'pointerup', { pointerId: 82, pointerType: 'touch', clientX: 239, clientY: 241 })
        const displacedClick = dispatchClick(receiptLink, { detail: 1, clientX: 239, clientY: 241, pointerType: 'touch', pointerId: 82 })
        expect(displacedClick.defaultPrevented).toBe(true)
      }

      view.unmount()
    },
  )
})
