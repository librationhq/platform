// Red-first regressions for Wave H (#3671 / #3672 / #563) member report
// touch, focus, urgent-appeal, and pre-load standing-header geometry safety.
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response, staticDocument } from './FrontDoor.fixture'
import {
  captureStartupFallbackSnapshot,
  hasArmedPointerPress,
  isPointerPressHeld,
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
