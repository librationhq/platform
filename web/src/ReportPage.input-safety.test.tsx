// Input safety, visually distinct failure retry, appeal-warning focus priority,
// and edited-draft receipt distinction on the member report surface.
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, norm, response, staticDocument } from './FrontDoor.fixture'
import {
  captureStartupFallbackSnapshot,
  isPointerPressHeld,
  notifyMountedAppSurface,
  resetInputSafetyForTests,
} from './inputSafety'
import { router } from './router'
import { StandingHelpEnhancement } from './SafetyLine'

const A = 'fictional-ramp-receipt-563'
const B = 'fictional-sink-receipt-563'
const REPORT_ID: Record<string, string> = {
  [A]: '10000000-0000-4000-8000-000000000561',
  [B]: '10000000-0000-4000-8000-000000000562',
}
const reportLabel = 'What is happening, and where?'
const appealLabel = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const warningHeading = 'If someone may be in danger, call 911 now'

function receiptPayload(receipt: string, extra: Record<string, unknown> = {}) {
  return admitted({
    card_id: REPORT_ID[receipt].replace(/56(\d)$/, '57$1'),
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

function dispatchClick(target: EventTarget, init: MouseEventInit = {}) {
  const event = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0, ...init })
  target.dispatchEvent(event)
  return event
}

function setViewport(width: number, height = 800) {
  Object.defineProperty(window, 'innerWidth', { configurable: true, writable: true, value: width })
  Object.defineProperty(window, 'innerHeight', { configurable: true, writable: true, value: height })
  window.dispatchEvent(new Event('resize'))
}

function setScrollY(y: number) {
  Object.defineProperty(window, 'scrollY', { configurable: true, writable: true, value: y })
  window.dispatchEvent(new Event('scroll'))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  setViewport(1024, 768)
  setScrollY(0)
})

describe('Requirement 1: stationary touch and layout-shift input safety', () => {
  it('holds elevated guidance during a stationary touch on Help when posture false arrives, preserving Help and never submitting', async () => {
    const posture = deferred()
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional north ramp is blocked.' },
    })
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })

    // Touch press starts on Help without focusing it (as on mobile touch browsers).
    fireEvent.pointerDown(helpLink, { pointerType: 'touch', clientX: 120, clientY: 160 })
    fireEvent.touchStart(helpLink)

    // Explicit false posture reply arrives while the finger is still down.
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })

    // Guidance MUST stay mounted while pressed so Send report cannot jump under the finger.
    expect(helpLink.isConnected).toBe(true)
    expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).not.toBeNull()

    // Releasing the stationary touch activates Help, never submitting the report.
    fireEvent.pointerUp(helpLink, { pointerType: 'touch', clientX: 120, clientY: 160 })
    fireEvent.touchEnd(helpLink)
    await act(async () => {
      dispatchClick(helpLink, { detail: 1, clientX: 120, clientY: 160 })
    })

    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).not.toBeNull())
    expect(posts).toEqual([])
  })

  it.each([
    ['911', 'tel:911'],
    ['555-0199 (demo)', 'tel:555-0199'],
  ] as const)(
    'holds elevated guidance during a stationary touch on %s when posture false arrives, then collapses cleanly afterward',
    async (linkName, href) => {
      const posture = deferred()
      const posts: unknown[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return posture.promise
        if (url === '/api/reports' && init?.method === 'POST') {
          posts.push(JSON.parse(String(init.body)))
          return response(receiptPayload(A))
        }
        return new Response(null, { status: 404 })
      })

      await at('/')
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional hall light is flickering.' },
      })
      const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
      const telLink = within(guidance).getByRole('link', { name: linkName })
      expect(telLink.getAttribute('href')).toBe(href)

      fireEvent.pointerDown(telLink, { pointerType: 'touch', clientX: 80, clientY: 140 })
      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })
      expect(telLink.isConnected).toBe(true)

      let reachedLink = false
      const observeLink = (e: MouseEvent) => {
        reachedLink = !e.defaultPrevented
        e.preventDefault() // prevent jsdom navigation error after observing product decision
      }
      telLink.addEventListener('click', observeLink, { once: true })

      fireEvent.pointerUp(telLink, { pointerType: 'touch', clientX: 80, clientY: 140 })
      await act(async () => {
        dispatchClick(telLink, { detail: 1, clientX: 80, clientY: 140 })
      })

      expect(reachedLink).toBe(true)
      expect(posts).toEqual([])

      // Once the press has completed (and focus is not inside guidance), guidance may collapse.
      await waitFor(() =>
        expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(),
      )

      // Subsequent deliberate click on Send report succeeds immediately on first press.
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      fireEvent.pointerDown(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 300 })
      fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 300 })
      await act(async () => {
        dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 300 })
      })
      await waitFor(() => expect(posts).toHaveLength(1))
    },
  )

  it('cancels touch-compatibility click on Send report when touchstart targeted Help before a layout shift, and allows immediate deliberate retry', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional west gate is stuck.' },
    })
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    // Mobile touch sequence where layout shifts under the finger before compatibility mouse events hit Send report.
    fireEvent.pointerDown(helpLink, { pointerType: 'touch', clientX: 100, clientY: 160 })
    fireEvent.touchStart(helpLink)
    setViewport(360, 640)
    fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 100, clientY: 160 })
    fireEvent.touchEnd(sendBtn)
    // Compatibility mouse events emitted at release coordinates (now over Send report).
    fireEvent.mouseDown(sendBtn, { clientX: 100, clientY: 160 })
    fireEvent.mouseUp(sendBtn, { clientX: 100, clientY: 160 })
    const compatClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 160 })

    expect(compatClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])

    // Immediate deliberate tap on Send report afterward submits right away (no timer/second confirmation).
    fireEvent.pointerDown(sendBtn, { pointerType: 'touch', clientX: 100, clientY: 260 })
    fireEvent.touchStart(sendBtn)
    fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 100, clientY: 260 })
    fireEvent.touchEnd(sendBtn)
    fireEvent.mouseDown(sendBtn, { clientX: 100, clientY: 260 })
    fireEvent.mouseUp(sendBtn, { clientX: 100, clientY: 260 })
    await act(async () => {
      dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 260 })
    })
    await waitFor(() => expect(posts).toHaveLength(1))
  })

  it('cancels mismatched telephone activation during viewport shrink (911 -> Campus Safety, 911 -> plain text, Facilities -> 911)', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } })
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const header = document.querySelector<HTMLElement>('header .safety-line')!
    const link911 = within(header).getByRole('link', { name: '911' })
    const linkSafety = within(header).getByRole('link', { name: '555-0199 (demo)' })

    // 911 -> Campus Safety across viewport shrink
    fireEvent.pointerDown(link911, { pointerType: 'touch', clientX: 90, clientY: 24 })
    setViewport(320, 640)
    fireEvent.pointerUp(linkSafety, { pointerType: 'touch', clientX: 90, clientY: 24 })
    const wrongSafetyClick = dispatchClick(linkSafety, { detail: 1, clientX: 90, clientY: 24 })
    expect(wrongSafetyClick.defaultPrevented).toBe(true)

    // 911 -> plain text across viewport shrink: nothing activates
    fireEvent.pointerDown(link911, { pointerType: 'touch', clientX: 90, clientY: 24 })
    setViewport(280, 640)
    const plainText = header.querySelector('strong')!
    fireEvent.pointerUp(plainText, { pointerType: 'touch', clientX: 90, clientY: 24 })
    const plainClick = dispatchClick(plainText, { detail: 1, clientX: 90, clientY: 24 })
    expect(plainClick.target).toBe(plainText)

    // Deliberate repeat tap on 911 immediately works
    let dialed911 = false
    link911.addEventListener('click', (e) => { dialed911 = !e.defaultPrevented; e.preventDefault() }, { once: true })
    fireEvent.pointerDown(link911, { pointerType: 'touch', clientX: 90, clientY: 24 })
    fireEvent.pointerUp(link911, { pointerType: 'touch', clientX: 90, clientY: 24 })
    dispatchClick(link911, { detail: 1, clientX: 90, clientY: 24 })
    expect(dialed911).toBe(true)

    // Campus Facilities (555-0100) -> 911 across viewport shrink on failure banner
    sendReport('The fictional hallway heater is off.')
    await waitFor(() => expect(document.getElementById('report-status')?.textContent).toContain('We could not confirm'))
    const status = document.getElementById('report-status')!
    const facilities = within(status).getByRole('link', { name: '555-0100 (demo)' })
    const status911 = within(status).getByRole('link', { name: '911' })
    fireEvent.pointerDown(facilities, { pointerType: 'touch', clientX: 110, clientY: 320 })
    setViewport(320, 640)
    fireEvent.pointerUp(status911, { pointerType: 'touch', clientX: 110, clientY: 320 })
    const wrong911Click = dispatchClick(status911, { detail: 1, clientX: 110, clientY: 320 })
    expect(wrong911Click.defaultPrevented).toBe(true)
  })

  it('guards fallback replacement on mount, scrolled startup, and direct /emergency-help entry, and preserves fallback keyboard focus', async () => {
    const restore = staticDocument()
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

    try {
      // 1) Keyboard focus on fallback tel:911 in #root before mount -> preserved on tel:911 after mount
      const rootEl = document.getElementById('root')!
      const fallback911 = rootEl.querySelector<HTMLAnchorElement>('a[href="tel:911"]')!
      fallback911.focus()
      expect(document.activeElement).toBe(fallback911)

      // Simulate scrolled startup before mount
      setScrollY(180)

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

      // Keyboard focus MUST NOT be dropped on document.body; it must land on a connected tel:911 link.
      expect(document.activeElement).not.toBe(document.body)
      expect(document.activeElement?.isConnected).toBe(true)
      expect(document.activeElement?.getAttribute('href')).toBe('tel:911')

      // Scroll resets from scrolled startup (180 -> 0), and an orphan pre-load pointerup + click lands on Send report
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional ramp rail is loose.' },
      })
      setScrollY(0)
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 100, clientY: 160 })
      const orphanClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 160 })
      expect(orphanClick.defaultPrevented).toBe(true)
      expect(posts).toEqual([])

      view.unmount()

      // 1b) Orphan pre-load release on standing header after scroll reset on a fresh scrolled startup is also cancelled
      restore()
      const restoreHeader = staticDocument()
      try {
        resetInputSafetyForTests()
        captureStartupFallbackSnapshot()
        setScrollY(180)
        const rootElH = document.getElementById('root')!
        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const viewH = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootElH },
        )
        await waitFor(() => expect(rootElH.querySelector('textarea')).not.toBeNull())
        setScrollY(0)
        const headerHelp = document.querySelector<HTMLAnchorElement>('#standing-safety a[href="/emergency-help"]')!
        fireEvent.pointerUp(headerHelp, { pointerType: 'touch', clientX: 100, clientY: 20 })
        const orphanHeaderClick = dispatchClick(headerHelp, { detail: 1, clientX: 100, clientY: 20 })
        expect(orphanHeaderClick.defaultPrevented).toBe(true)
        expect(router.state.location.pathname).toBe('/')
        viewH.unmount()
      } finally {
        restoreHeader()
      }

      // 2) Direct /emergency-help entry: fallback tel:555-0100 press replaced by EmergencyHelp's "Back to reporting" link
      restore()
      const restore2 = staticDocument()
      try {
        const rootEl2 = document.getElementById('root')!
        const fallbackFacilities = rootEl2.querySelector<HTMLAnchorElement>('a[href="tel:555-0100"]')!
        const fallbackSafety = rootEl2.querySelector<HTMLAnchorElement>('a[href="tel:555-0199"]')!
        fallbackSafety.focus()
        expect(document.activeElement).toBe(fallbackSafety)

        fireEvent.pointerDown(fallbackFacilities, { pointerType: 'touch', clientX: 120, clientY: 220 })
        router.update({ history: createMemoryHistory({ initialEntries: ['/emergency-help'] }) })
        await router.load()
        const view2 = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl2 },
        )
        await waitFor(() => expect(rootEl2.querySelector('main[data-emergency-help]')).not.toBeNull())

        // Keyboard focus preserved on tel:555-0199 inside EmergencyHelp
        expect(document.activeElement?.isConnected).toBe(true)
        expect(document.activeElement?.getAttribute('href')).toBe('tel:555-0199')

        // Releasing the stationary touch on "Back to reporting" MUST NOT navigate away from emergency help
        const backLink = screen.getByRole('link', { name: 'Back to reporting a non-emergency campus issue' })
        fireEvent.pointerUp(backLink, { pointerType: 'touch', clientX: 120, clientY: 220 })
        const strayBackClick = dispatchClick(backLink, { detail: 1, clientX: 120, clientY: 220 })
        expect(strayBackClick.defaultPrevented).toBe(true)
        expect(router.state.location.pathname).toBe('/emergency-help')

        view2.unmount()
      } finally {
        restore2()
      }
    } finally {
      restore()
    }
  })

  it('preserves immediate deliberate first and repeat taps across posture true, failed, and late-false after elevated response', async () => {
    for (const mode of ['true', 'failed', 'late-false'] as const) {
      cleanup()
      vi.restoreAllMocks()
      const posture = deferred()
      const posts: unknown[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return posture.promise
        if (url === '/api/reports' && init?.method === 'POST') {
          posts.push(JSON.parse(String(init.body)))
          return response(receiptPayload(posts.length === 1 ? A : B,
            mode === 'late-false' ? { safety_line_elevated: true } : {}))
        }
        return new Response(null, { status: 404 })
      })

      await at('/')
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional ramp light is out.' },
      })
      const sendBtn = screen.getByRole('button', { name: 'Send report' })

      // First deliberate tap while posture is resolving/settled
      fireEvent.pointerDown(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 280 })
      if (mode === 'true') {
        await act(async () => { posture.resolve(response({ elevate_safety_line: true })) })
      } else if (mode === 'failed') {
        await act(async () => { posture.reject(new TypeError('Fictional posture failed')) })
      }
      fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 280 })
      await act(async () => {
        dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 280 })
      })
      await waitFor(() => expect(posts).toHaveLength(1))

      if (mode === 'late-false') {
        // Late false arrives AFTER safety_line_elevated: true response -> guidance MUST stay up
        await act(async () => { posture.resolve(response({ elevate_safety_line: false })) })
      }
      expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy()

      // Repeat deliberate tap submits immediately without timer or second confirmation
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional second stairwell light is out.' },
      })
      fireEvent.pointerDown(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 280 })
      fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 280 })
      await act(async () => {
        dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 280 })
      })
      await waitFor(() => expect(posts).toHaveLength(2))
    }
  })

  it('preserves keyboard focus inside mounted main when fallback focus was on tel:555-0100 (absent on idle report page)', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })
    try {
      const rootEl = document.getElementById('root')!
      const fallbackFacilities = rootEl.querySelector<HTMLAnchorElement>('a[href="tel:555-0100"]')!
      fallbackFacilities.focus()
      expect(document.activeElement).toBe(fallbackFacilities)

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
      expect(document.activeElement).not.toBe(document.body)
      expect(rootEl.contains(document.activeElement)).toBe(true)
      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('Requirement 2: visually distinct retry beside failure, preserved prior receipt/appeal, appeal retargeting, and disabled Send press-release', () => {
  it('renders a visually distinct retry button beside the failure banner with exact ratified words, single keyboard activation, and immediate emergency links', async () => {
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
    sendReport('The fictional library elevator is stuck.')
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })

    const status = document.getElementById('report-status')!
    const banner = status.querySelector<HTMLElement>('.banner--pending')!
    // Exact ratified failure wording inside .banner--pending is untouched
    const bannerWithoutSmall = banner.cloneNode(true) as HTMLElement
    bannerWithoutSmall.querySelectorAll('small').forEach((n) => n.remove())
    expect(norm(bannerWithoutSmall.textContent)).toBe(
      'We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now.',
    )

    // Visually distinct retry control sits beside the failure banner
    const retryBtn = within(status).getByRole('button', { name: 'Send report again' }) as HTMLButtonElement
    expect(retryBtn.classList.contains('button--retry')).toBe(true)
    expect(retryBtn.disabled).toBe(false)
    expect(retryBtn.getAttribute('aria-describedby')).toBeTruthy()
    expect(banner.id).toBe(retryBtn.getAttribute('aria-describedby'))

    // Emergency links remain immediately clickable
    expect(within(banner).getByRole('link', { name: '555-0100 (demo)' }).getAttribute('href')).toBe('tel:555-0100')
    expect(within(banner).getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')

    // Single keyboard activation retries immediately without timer or second confirmation, without dropping focus to body
    retryBtn.focus()
    expect(document.activeElement).toBe(retryBtn)
    fireEvent.click(retryBtn)
    expect(held).toHaveLength(2)
    expect(document.activeElement).not.toBe(document.body)
    expect(document.activeElement).toBe(status)

    await act(async () => { held[1].resolve(response(receiptPayload(A))) })
    expect(status.textContent).toContain('Received. Your report is on the record.')
    expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
  })

  it('keeps the previous confirmed receipt and its appeal form accessible when a repeated request fails with 503', async () => {
    const appeals: { receipt: string; words: string }[] = []
    let reports = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) {
          appeals.push({ receipt: body.appeal.receipt, words: body.content_text })
          return response({ disposition: 'appealed', words: 'Fictional review of A recorded.', emergency_redirect: false })
        }
        reports += 1
        if (reports === 1) return response(receiptPayload(A))
        if (reports === 2) return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } })
        return response(receiptPayload(B))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional ramp needs repair.')
    await waitFor(() => expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`))

    // Second submission fails with 503
    sendReport('The fictional sink needs repair.')
    await waitFor(() => expect(document.getElementById('report-status')?.textContent).toContain('We could not confirm'))

    // Previous confirmed receipt A and its appeal form MUST stay accessible
    expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    const appealField = screen.getByLabelText<HTMLTextAreaElement>(appealLabel)
    fireEvent.change(appealField, { target: { value: 'The fictional ramp was still blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

    await waitFor(() => expect(appeals).toEqual([
      { receipt: A, words: 'The fictional ramp was still blocked.' },
    ]))
    expect(document.body.textContent).toContain('Fictional review of A recorded.')
    expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)

    // Deliberate retry of B via the visually distinct retry button succeeds with receipt B
    fireEvent.click(within(document.getElementById('report-status')!).getByRole('button', { name: 'Send report again' }))
    await waitFor(() => expect(document.getElementById('report-status')?.textContent).toContain('Received.'))
    const links = screen.getAllByRole('link', { name: statusLink }).map((a) => a.getAttribute('href'))
    expect(links).toContain(`/r/${B}`)
    expect(links).toContain(`/r/${A}`)
  })

  it('blocks accidental duplicate submit on press-release of disabled Send button after fast failure', async () => {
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
    sendReport('The fictional south door latch is broken.')
    expect(held).toHaveLength(1)

    const sendingBtn = screen.getByRole('button', { name: 'Sending…' }) as HTMLButtonElement
    expect(sendingBtn.disabled).toBe(true)

    // Case A: pointerdown lands directly on the disabled button while sending, then fast 503 failure keeps Send report disabled for the unchanged draft
    fireEvent.pointerDown(sendingBtn, { pointerType: 'touch', clientX: 80, clientY: 220 })
    await act(async () => {
      held[0].resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' }) as HTMLButtonElement
    expect(sendBtn.disabled).toBe(true)
    const retryBtn = within(document.getElementById('report-status')!).getByRole('button', {
      name: 'Send report again',
    }) as HTMLButtonElement
    expect(retryBtn.disabled).toBe(false)
    fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 80, clientY: 220 })
    dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 220 })
    expect(held).toHaveLength(1)

    // Deliberate retry via the distinct retry button submits request 2
    fireEvent.pointerDown(retryBtn, { pointerType: 'touch', clientX: 80, clientY: 220 })
    fireEvent.pointerUp(retryBtn, { pointerType: 'touch', clientX: 80, clientY: 220 })
    await act(async () => {
      dispatchClick(retryBtn, { detail: 1, clientX: 80, clientY: 220 })
    })
    expect(held).toHaveLength(2)

    // Case B: browser retargets pointerdown on disabled button to parent <form>, then fast failure keeps Send report disabled for the unchanged draft
    const form = sendBtn.closest('form')!
    fireEvent.pointerDown(form, { pointerType: 'mouse', clientX: 80, clientY: 220 })
    await act(async () => {
      held[1].reject(new TypeError('Fictional fast network failure'))
    })
    expect(sendBtn.disabled).toBe(true)
    fireEvent.pointerUp(sendBtn, { pointerType: 'mouse', clientX: 80, clientY: 220 })
    dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 220 })
    expect(held).toHaveLength(2)

    // Editing the draft re-enables Send report, and the prior press on form still cannot submit on stray release
    fireEvent.pointerDown(form, { pointerType: 'mouse', clientX: 80, clientY: 220 })
    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional south door latch is still broken.' },
    })
    expect(sendBtn.disabled).toBe(false)
    fireEvent.pointerUp(sendBtn, { pointerType: 'mouse', clientX: 80, clientY: 220 })
    const strayClickC = dispatchClick(sendBtn, { detail: 1, clientX: 80, clientY: 220 })
    expect(strayClickC.defaultPrevented).toBe(true)
    expect(held).toHaveLength(2)
  })

  it('prevents appeal retargeting if a press starts on receipt A appeal button and receipt changes before release', async () => {
    const appeals: { receipt: string; words: string }[] = []
    const nextReport = deferred()
    let reports = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) {
          appeals.push({ receipt: body.appeal.receipt, words: body.content_text })
          return response({ disposition: 'appealed', words: 'Recorded.', emergency_redirect: false })
        }
        reports += 1
        if (reports === 1) return response(receiptPayload(A))
        return nextReport.promise
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional ramp needs repair.')
    await waitFor(() => expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`))
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Appeal meant for A.' } })
    const appealBtn = screen.getByRole('button', { name: 'Say this is wrong' })

    // Press starts on A's appeal button
    fireEvent.pointerDown(appealBtn, { pointerType: 'touch', clientX: 90, clientY: 420 })

    // Report B is submitted and completes, replacing receipt/form with B before the press releases
    const reportField = screen.getByLabelText(reportLabel)
    fireEvent.change(reportField, { target: { value: 'The fictional sink needs repair.' } })
    fireEvent.submit(reportField.closest('form')!)
    await act(async () => { nextReport.resolve(response(receiptPayload(B))) })
    await waitFor(() => expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${B}`))

    // Even if text were populated and release hit B's appeal button, it MUST NOT retarget A's press to B
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Draft on B.' } })
    const appealBtnB = screen.getByRole('button', { name: 'Say this is wrong' })
    fireEvent.pointerUp(appealBtnB, { pointerType: 'touch', clientX: 90, clientY: 420 })
    const strayAppeal = dispatchClick(appealBtnB, { detail: 1, clientX: 90, clientY: 420 })
    expect(strayAppeal.defaultPrevented).toBe(true)
    expect(appeals).toEqual([])
  })
})

describe('Requirement 3: focus lands on current appeal emergency warning, never on an earlier appeal old warning', () => {
  it.each(['old warning skipped while typing', 'old warning previously focused'] as const)(
    'focuses the NEW current appeal emergency heading (B), not the earlier mounted warning (A): %s',
    async (mode) => {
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
      // Report A -> appeal A (held)
      sendReport('The fictional ramp needs repair.')
      await act(async () => { held[0].resolve(response(receiptPayload(A))) })
      fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
      fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))

      // Report B -> admitted B
      sendReport('The fictional sink needs repair.')
      await act(async () => { held[2].resolve(response(receiptPayload(B))) })

      const appealFieldB = screen.getByLabelText<HTMLTextAreaElement>(appealLabel)
      if (mode === 'old warning skipped while typing') {
        appealFieldB.focus()
      }

      // Earlier appeal A becomes an emergency warning while B is on screen
      await act(async () => {
        held[1].resolve(response({
          disposition: 'appealed',
          report_id: REPORT_ID[A],
          words: null,
          emergency_redirect: true,
        }))
      })
      const oldWarning = screen.getByRole('region', { name: warningHeading })
      expect(within(oldWarning).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)

      // Member now submits B's appeal, which ALSO becomes an emergency deflection
      appealFieldB.focus()
      fireEvent.change(appealFieldB, { target: { value: 'There is fire at the fictional sink.' } })
      const submitAppealB = screen.getByRole('button', { name: 'Say this is wrong' })
      submitAppealB.focus()
      fireEvent.click(submitAppealB)

      await act(async () => {
        held[3].resolve(response({
          disposition: 'appealed',
          report_id: REPORT_ID[B],
          words: null,
          emergency_redirect: true,
        }))
      })

      const primaryMain = screen.getByRole('main')
      expect(within(primaryMain).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${B}`)
      const primaryHeading = within(primaryMain).getByRole('heading', { level: 1, name: warningHeading })

      const olderSection = screen.getByRole('region', { name: warningHeading })
      expect(within(olderSection).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)

      // Focus MUST land on the NEW/CURRENT appeal's warning heading (B), NOT on the earlier warning (A)!
      expect(document.activeElement).toBe(primaryHeading)
    },
  )

  it('still protects a person actively using an earlier warning control when current appeal becomes emergency', async () => {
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
    sendReport('The fictional ramp needs repair.')
    await act(async () => { held[0].resolve(response(receiptPayload(A))) })
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Someone is hurt at the fictional ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    sendReport('The fictional sink needs repair.')
    await act(async () => { held[2].resolve(response(receiptPayload(B))) })
    await act(async () => {
      held[1].resolve(response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null, emergency_redirect: true }))
    })

    // Member submits B's appeal, then moves focus onto A's warning status link while B's appeal is in flight
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Smoke at the fictional sink.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    const warningA = screen.getByRole('region', { name: warningHeading })
    const statusLinkA = within(warningA).getByRole('link', { name: statusLink })
    statusLinkA.focus()
    expect(document.activeElement).toBe(statusLinkA)

    await act(async () => {
      held[3].resolve(response({ disposition: 'appealed', report_id: REPORT_ID[B], words: null, emergency_redirect: true }))
    })

    // Person already using A's warning stays on A's warning status link (never pulled away)
    expect(document.activeElement?.isConnected).toBe(true)
    expect(document.activeElement?.getAttribute('href')).toBe(`/r/${A}`)
    expect(document.activeElement?.closest('.deflection')).not.toBeNull()
  })
})

describe('Requirement 4: edited drafts visually and accessibly distinguished from prior receipt', () => {
  it('distinguishes an edited draft from prior admitted receipt without changing ratified words or duplicating report text', async () => {
    const appeals: { receipt: string; words: string }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      if (url === '/api/reports' && init?.method === 'POST') {
        const body = JSON.parse(String(init.body))
        if (body.appeal) {
          appeals.push({ receipt: body.appeal.receipt, words: body.content_text })
          return response({ disposition: 'appealed', words: 'Fictional appeal recorded.', emergency_redirect: false })
        }
        return response(receiptPayload(A))
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    const draftA = 'The fictional north ramp is blocked.'
    const draftB = 'The fictional south stairwell door is jammed.'
    sendReport(draftA)
    await waitFor(() => expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`))

    const reportForm = screen.getByLabelText(reportLabel).closest('form')!
    const status = document.getElementById('report-status')!
    expect(reportForm.getAttribute('aria-describedby')).toBe('report-status')
    expect(reportForm.getAttribute('data-draft-state')).toBeNull()
    expect(status.querySelector('.banner--ok')).not.toBeNull()

    // Member edits the report text without submitting yet
    fireEvent.change(screen.getByLabelText(reportLabel), { target: { value: draftB } })

    // Form is visually & accessibly distinguished as an edited unsent draft
    expect(reportForm.getAttribute('data-draft-state')).toBe('edited')
    expect(reportForm.classList.contains('report-form--edited')).toBe(true)
    expect(reportForm.getAttribute('aria-describedby')).toBeNull()

    // Live #report-status no longer claims the edited draft is Received
    expect(status.querySelector('.banner--ok')).toBeNull()
    expect(status.textContent).not.toContain('Received. Your report is on the record.')

    // Prior receipt is retained in a visually distinct prior-receipt region with exact ratified words
    const prior = document.querySelector<HTMLElement>('[data-prior-receipt="true"]')!
    expect(prior).not.toBeNull()
    const priorBanner = prior.querySelector<HTMLElement>('.banner--ok.banner--prior')!
    expect(priorBanner).not.toBeNull()
    const bannerOnly = priorBanner.cloneNode(true) as HTMLElement
    bannerOnly.querySelectorAll(':scope > p').forEach((n) => n.remove())
    expect(norm(bannerOnly.textContent)).toBe('Received. Your report is on the record.')

    // Original receipt link, its appeal form, all safety guidance, and the draft are retained
    expect(within(prior).getByRole('link', { name: statusLink }).getAttribute('href')).toBe(`/r/${A}`)
    expect(screen.getByRole('region', { name: 'If someone may be in danger' })).toBeTruthy()
    expect(screen.getByLabelText<HTMLTextAreaElement>(reportLabel).value).toBe(draftB)

    // Report text is NEVER duplicated outside the editor
    const bodyWithoutEditor = document.body.cloneNode(true) as HTMLElement
    bodyWithoutEditor.querySelectorAll('textarea').forEach((n) => n.remove())
    expect(bodyWithoutEditor.textContent).not.toContain(draftA)
    expect(bodyWithoutEditor.textContent).not.toContain(draftB)

    // Appeal form still targets receipt A and keeps draft B untouched
    fireEvent.change(screen.getByLabelText(appealLabel), { target: { value: 'Ramp still blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    await waitFor(() => expect(appeals).toEqual([{ receipt: A, words: 'Ramp still blocked.' }]))
    expect(prior.textContent).toContain('Fictional appeal recorded.')
    expect(screen.getByLabelText<HTMLTextAreaElement>(reportLabel).value).toBe(draftB)
  })

  it('distinguishes an edited draft from a prior queued receipt while keeping emergency phone links intact', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      if (url === '/api/reports' && init?.method === 'POST') {
        return response({
          disposition: 'queued',
          card_id: null,
          report_id: null,
          receipt: null,
          render_token: null,
          emergency_redirect: false,
        })
      }
      return new Response(null, { status: 404 })
    })

    await at('/')
    sendReport('The fictional east door is propped open.')
    const status = document.getElementById('report-status')!
    await waitFor(() => expect(status.textContent).toContain('Received, and waiting in line.'))

    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional west window is cracked.' },
    })

    const reportForm = screen.getByLabelText(reportLabel).closest('form')!
    expect(reportForm.getAttribute('data-draft-state')).toBe('edited')
    expect(reportForm.getAttribute('aria-describedby')).toBeNull()
    expect(status.textContent).not.toContain('Received, and waiting in line.')

    const prior = document.querySelector<HTMLElement>('[data-prior-receipt="true"]')!
    expect(prior).not.toBeNull()
    expect(prior.querySelector('.banner.banner--prior')).not.toBeNull()
    expect(within(prior).getByRole('link', { name: '555-0100 (demo)' }).getAttribute('href')).toBe('tel:555-0100')
    expect(within(prior).getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')
  })
})

describe('Attacker R1 regressions: inputSafety edge cases (P0-1..P2-6)', () => {
  it('[P0-1] orphan pre-load mobile touch release cannot bypass guard via compat mousedown/mouseup/click', async () => {
    const restore = staticDocument()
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

    try {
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
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional hall bench is broken.' },
      })

      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      // Pre-load touch ends after mount, then mobile browser synthesizes compat mouse events on Send report.
      fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 90, clientY: 200 })
      fireEvent.touchEnd(sendBtn)
      fireEvent.mouseDown(sendBtn, { clientX: 90, clientY: 200 })
      fireEvent.mouseUp(sendBtn, { clientX: 90, clientY: 200 })
      const compatClick = dispatchClick(sendBtn, { detail: 1, clientX: 90, clientY: 200 })

      expect(compatClick.defaultPrevented).toBe(true)
      expect(posts).toEqual([])
      view.unmount()
    } finally {
      restore()
    }
  })

  it('[P0-2] async 20ms mobile touch compat click after layout shift is still cancelled (never races setTimeout 0)', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional elevator door sticks.' },
    })
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })

    fireEvent.pointerDown(helpLink, { pointerType: 'touch', clientX: 100, clientY: 160 })
    fireEvent.touchStart(helpLink)
    setViewport(360, 640)
    fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 100, clientY: 160 })
    fireEvent.touchEnd(sendBtn)

    // Real mobile browsers often synthesize compat mouse/click 15-300ms after touchend.
    await new Promise((resolve) => setTimeout(resolve, 20))
    fireEvent.mouseDown(sendBtn, { clientX: 100, clientY: 160 })
    fireEvent.mouseUp(sendBtn, { clientX: 100, clientY: 160 })
    const delayedCompatClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 160 })

    expect(delayedCompatClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
  })

  it('[P0-3] post-mount deliberate tel:911 click after 10ms gap (or assistive detail:1 click) is NEVER cancelled by startup fallback flag', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
      return new Response(null, { status: 404 })
    })

    try {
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

      const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
      const tel911 = within(guidance).getByRole('link', { name: '911' })

      // 1) Deliberate post-mount touch with 10ms gap between pointerup and click(detail: 1)
      let dialedAfterGap = false
      tel911.addEventListener('click', (e) => { dialedAfterGap = !e.defaultPrevented; e.preventDefault() }, { once: true })
      fireEvent.pointerDown(tel911, { pointerType: 'touch', clientX: 80, clientY: 140 })
      fireEvent.pointerUp(tel911, { pointerType: 'touch', clientX: 80, clientY: 140 })
      await new Promise((resolve) => setTimeout(resolve, 10))
      dispatchClick(tel911, { detail: 1, clientX: 80, clientY: 140 })
      expect(dialedAfterGap).toBe(true)

      // 2) Subsequent post-mount assistive pointer click (detail: 1, no prior down) on tel:911
      let dialedAssistive = false
      tel911.addEventListener('click', (e) => { dialedAssistive = !e.defaultPrevented; e.preventDefault() }, { once: true })
      dispatchClick(tel911, { detail: 1, clientX: 80, clientY: 140 })
      expect(dialedAssistive).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('[P1-4] cancels click when DOM-only layout shift moves target 160px away without scroll or resize', async () => {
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
    fireEvent.change(screen.getByLabelText(reportLabel), {
      target: { value: 'The fictional courtyard lamp is dark.' },
    })
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    let top = 200
    vi.spyOn(sendBtn, 'getBoundingClientRect').mockImplementation(() => ({
      top,
      left: 20,
      width: 140,
      height: 40,
      right: 160,
      bottom: top + 40,
      x: 20,
      y: top,
      toJSON: () => ({}),
    }))

    fireEvent.pointerDown(sendBtn, { pointerType: 'touch', clientX: 60, clientY: 220 })
    // Pure DOM insertion pushes button down 160px with NO window scroll and NO window resize
    top = 360
    fireEvent.pointerUp(sendBtn, { pointerType: 'touch', clientX: 60, clientY: 220 })
    const shiftedClick = dispatchClick(sendBtn, { detail: 1, clientX: 60, clientY: 220 })

    expect(shiftedClick.defaultPrevented).toBe(true)
    expect(posts).toEqual([])
  })

  it('[P1-5] window blur, dragstart, contextmenu, and hidden visibilitychange clear activePress and release hold', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    await at('/')
    const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })

    fireEvent.pointerDown(helpLink, { pointerType: 'mouse', button: 0, clientX: 80, clientY: 140 })
    expect(isPointerPressHeld()).toBe(true)
    await act(async () => { posture.resolve(response({ elevate_safety_line: false })) })
    expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).not.toBeNull()

    // Window blur clears activePress and lets deferred posture collapse complete
    await act(async () => { window.dispatchEvent(new Event('blur')) })
    expect(isPointerPressHeld()).toBe(false)
    await waitFor(() =>
      expect(screen.queryByRole('region', { name: 'If someone may be in danger' })).toBeNull(),
    )

    // Verify dragstart, contextmenu, and visibilitychange(hidden) also clear activePress
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    for (const trigger of [
      () => window.dispatchEvent(new Event('dragstart')),
      () => window.dispatchEvent(new Event('contextmenu')),
      () => {
        Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'hidden' })
        document.dispatchEvent(new Event('visibilitychange'))
        Object.defineProperty(document, 'visibilityState', { configurable: true, value: 'visible' })
      },
    ]) {
      fireEvent.pointerDown(sendBtn, { pointerType: 'mouse', button: 0 })
      expect(isPointerPressHeld()).toBe(true)
      trigger()
      expect(isPointerPressHeld()).toBe(false)
    }
  })

  it('[P2-6] keeps original activePress when fallback element disconnects mid-press before touchstart/mousedown', async () => {
    const restore = staticDocument()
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

    try {
      captureStartupFallbackSnapshot()
      const rootEl = document.getElementById('root')!
      const fallbackFacilities = rootEl.querySelector<HTMLAnchorElement>('a[href="tel:555-0100"]')!
      fireEvent.pointerDown(fallbackFacilities, { pointerType: 'mouse', button: 0, clientX: 100, clientY: 200 })

      // Fallback disconnects as React mounts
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
      expect(fallbackFacilities.isConnected).toBe(false)

      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional bike rack is damaged.' },
      })
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      // Same physical gesture's mousedown/touchstart arriving after fallback disconnected MUST NOT overwrite activePress
      fireEvent.mouseDown(sendBtn, { button: 0, clientX: 100, clientY: 200 })
      fireEvent.pointerUp(sendBtn, { pointerType: 'mouse', clientX: 100, clientY: 200 })
      fireEvent.mouseUp(sendBtn, { clientX: 100, clientY: 200 })
      const strayClick = dispatchClick(sendBtn, { detail: 1, clientX: 100, clientY: 200 })

      expect(strayClick.defaultPrevented).toBe(true)
      expect(posts).toEqual([])
      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('PR #3711 R1 Side-Kick [P1]: bare assistive clicks & preLoadPressPossible lifecycle', () => {
  it('allows 5/5 bare assistive clicks on tel:911 and 5/5 on Send report after clean mount with no static fallback served', async () => {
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

    // Simulate clean mount inside a #root with NO served static fallback HTML
    const rootEl = document.createElement('div')
    rootEl.id = 'root'
    document.body.appendChild(rootEl)
    try {
      resetInputSafetyForTests()
      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(<RouterProvider router={router} />, { container: rootEl })
      await waitFor(() => expect(rootEl.querySelector('textarea')).not.toBeNull())
      notifyMountedAppSurface()

      const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
      const tel911 = within(guidance).getByRole('link', { name: '911' })

      // 5 consecutive bare assistive clicks (no prior pointerdown/keydown) on tel:911 -> ALL 5 succeed
      let telAllowed = 0
      for (let i = 0; i < 5; i++) {
        tel911.addEventListener(
          'click',
          (e) => {
            if (!e.defaultPrevented) telAllowed += 1
            e.preventDefault()
          },
          { once: true },
        )
        dispatchClick(tel911, { clientX: 80, clientY: 120 })
      }
      expect(telAllowed).toBe(5)

      // 5 consecutive bare assistive clicks (no prior pointerdown/keydown) on Send report -> ALL 5 submit
      fireEvent.change(screen.getByLabelText(reportLabel), {
        target: { value: 'The fictional ramp sensor needs calibration.' },
      })
      for (let i = 0; i < 5; i++) {
        const sendBtn = screen.getByRole('button', { name: 'Send report' })
        await act(async () => {
          dispatchClick(sendBtn, { clientX: 80, clientY: 120 })
        })
        await waitFor(() => expect(posts).toHaveLength(i + 1))
      }
      expect(posts).toHaveLength(5)
      view.unmount()
    } finally {
      rootEl.remove()
    }
  })

  it('cancels only the first bare pre-load click after real served fallback replacement, then allows 2nd and 3rd bare assistive clicks', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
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

      const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
      const tel911 = within(guidance).getByRole('link', { name: '911' })

      // 1st bare click right after served fallback replacement -> cancelled safely
      const firstClick = dispatchClick(tel911, { clientX: 80, clientY: 120 })
      expect(firstClick.defaultPrevented).toBe(true)

      // 2nd and 3rd bare assistive clicks -> preLoadPressPossible is now cleared, so BOTH succeed!
      let subsequentAllowed = 0
      for (let i = 0; i < 2; i++) {
        tel911.addEventListener(
          'click',
          (e) => {
            if (!e.defaultPrevented) subsequentAllowed += 1
            e.preventDefault()
          },
          { once: true },
        )
        dispatchClick(tel911, { clientX: 80, clientY: 120 })
      }
      expect(subsequentAllowed).toBe(2)
      view.unmount()
    } finally {
      restore()
    }
  })

  it('clears preLoadPressPossible once orphanUp is consumed so a subsequent bare assistive click on tel:911 succeeds', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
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

      const guidance = screen.getByRole('region', { name: 'If someone may be in danger' })
      const tel911 = within(guidance).getByRole('link', { name: '911' })

      // Stray pre-load orphan release is cancelled
      fireEvent.pointerUp(tel911, { pointerType: 'touch', clientX: 80, clientY: 120 })
      const orphanClick = dispatchClick(tel911, { clientX: 80, clientY: 120 })
      expect(orphanClick.defaultPrevented).toBe(true)

      // Subsequent bare assistive click on tel:911 MUST succeed immediately
      let assistiveAllowed = false
      tel911.addEventListener(
        'click',
        (e) => {
          assistiveAllowed = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchClick(tel911, { clientX: 80, clientY: 120 })
      expect(assistiveAllowed).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })
})
