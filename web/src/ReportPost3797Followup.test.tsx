// Red-first regressions for Wave AJ (post-#3797 slow safety-posture lowering
// and keyboard-selected 911 focus preservation across blocked shifted touches).
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { admitted, at, deferred, response, staticDocument } from './FrontDoor.fixture'
import {
  captureStartupFallbackSnapshot,
  resetInputSafetyForTests,
} from './inputSafety'
import { router } from './router'
import { StandingHelpEnhancement } from './SafetyLine'

const RECEIPT_A = 'fictional-wave-aj-receipt-a'
const REPORT_ID_A = '10000000-0000-4000-8000-000000000801'
const reportLabel = 'What is happening, and where?'
const guidanceRegionName = 'If someone may be in danger'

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

function makeRect(top: number, left: number, width: number, height: number): DOMRect {
  return {
    top,
    left,
    width,
    height,
    right: left + width,
    bottom: top + height,
    x: left,
    y: top,
    toJSON: () => ({}),
  }
}

type LayoutMetrics = {
  viewportWidth: number
  viewportHeight: number
  headerHeight: number
  h1Height: number
  h1MarginBottom: number
  guidanceHeight: number
  guidanceMarginTop: number
  guidanceMarginBottom: number
  labelHeight: number
  labelMarginTop: number
  textareaHeight: number
  sendHeight: number
  sendMarginTop: number
  askHeight: number
  askMarginTop: number
  bottomPadding: number
  initialScrollY?: number
  mainWidthAtViewport?: (w: number) => number
}

// Simulates real browser vertical block layout (including CSS margin collapsing
// between <h1>, .intake-emergency-guidance, [data-posture-layout-hold], and
// <form>'s <label>, plus browser scrollY clamping when document height shrinks).
function installLayoutSimulation(metrics: LayoutMetrics) {
  let scrollY = metrics.initialScrollY ?? 0
  let scrollX = 0

  let viewportWidth = metrics.viewportWidth
  let viewportHeight = metrics.viewportHeight

  Object.defineProperty(window, 'innerWidth', {
    configurable: true,
    get: () => viewportWidth,
    set: (v: number) => {
      viewportWidth = v
    },
  })
  Object.defineProperty(window, 'innerHeight', {
    configurable: true,
    get: () => viewportHeight,
    set: (v: number) => {
      viewportHeight = v
    },
  })
  Object.defineProperty(window, 'scrollY', {
    configurable: true,
    get: () => scrollY,
    set: (v: number) => {
      scrollY = Math.max(0, v)
    },
  })
  Object.defineProperty(window, 'scrollX', {
    configurable: true,
    get: () => scrollX,
    set: (v: number) => {
      scrollX = Math.max(0, v)
    },
  })

  const scrollToMock = vi.fn((arg1?: number | ScrollToOptions, arg2?: number) => {
    const targetX = typeof arg1 === 'object' && arg1 !== null ? (arg1.left ?? scrollX) : (arg1 ?? scrollX)
    const targetY = typeof arg1 === 'object' && arg1 !== null ? (arg1.top ?? scrollY) : (arg2 ?? scrollY)
    const maxY = Math.max(0, computeLayout().docHeight - viewportHeight)
    scrollX = Math.max(0, targetX)
    scrollY = Math.max(0, Math.min(maxY, targetY))
  })
  Object.defineProperty(window, 'scrollTo', {
    configurable: true,
    writable: true,
    value: scrollToMock,
  })

  function computeLayout() {
    const h1Top = metrics.headerHeight + 16
    const h1Bottom = h1Top + metrics.h1Height
    const formGuidance = document.querySelector<HTMLElement>('main > .intake-emergency-guidance')
    const formSpacer = document.querySelector<HTMLElement>('main > [data-posture-layout-hold]')
    const formSpacerHeight = formSpacer ? parseFloat(formSpacer.style.height) || 0 : 0

    const guidanceTop = h1Bottom + Math.max(metrics.h1MarginBottom, metrics.guidanceMarginTop)
    let formDocTop: number
    if (formGuidance) {
      const guidanceBottom = guidanceTop + metrics.guidanceHeight
      formDocTop = guidanceBottom + Math.max(metrics.guidanceMarginBottom, metrics.labelMarginTop)
    } else if (formSpacer && formSpacerHeight > 0) {
      // Non-zero-height spacer separates <h1> margin-bottom from <label> margin-top.
      formDocTop = h1Bottom + metrics.h1MarginBottom + formSpacerHeight + metrics.labelMarginTop
    } else {
      // Collapsed directly between <h1> margin-bottom and <label> margin-top.
      formDocTop = h1Bottom + Math.max(metrics.h1MarginBottom, metrics.labelMarginTop)
    }

    const labelDocTop = formDocTop
    const textareaDocTop = labelDocTop + metrics.labelHeight + 4
    const sendDocTop = textareaDocTop + metrics.textareaHeight + metrics.sendMarginTop
    const formBottom = sendDocTop + metrics.sendHeight

    const statusGuidance = document.querySelector<HTMLElement>('#report-status .intake-emergency-guidance')
    const statusSpacer = document.querySelector<HTMLElement>('#report-status [data-posture-layout-hold]')
    const statusSpacerHeight = statusSpacer ? parseFloat(statusSpacer.style.height) || 0 : 0
    const statusBanner = document.querySelector<HTMLElement>('#report-status .banner')
    const appealForm = document.querySelector<HTMLElement>('#contest-why')?.closest('form') ?? null

    let statusGuidanceTop = formBottom + metrics.guidanceMarginTop
    let cursorY = formBottom
    if (statusGuidance) {
      cursorY = statusGuidanceTop + metrics.guidanceHeight + Math.max(metrics.guidanceMarginBottom, 16)
    } else if (statusSpacer && statusSpacerHeight > 0) {
      cursorY = formBottom + statusSpacerHeight + 16
    } else if (statusBanner) {
      cursorY = formBottom + 16
    }

    const statusBannerTop = cursorY
    if (statusBanner) {
      cursorY += 80
    }
    const appealLabelTop = cursorY + 16
    const appealTextareaTop = appealLabelTop + metrics.labelHeight + 4
    const appealButtonTop = appealTextareaTop + 96 + 16
    if (appealForm) {
      cursorY = appealButtonTop + metrics.sendHeight + 24
    }
    const askDocTop = cursorY + metrics.askMarginTop
    const docHeight = askDocTop + metrics.askHeight + metrics.bottomPadding
    return {
      h1Top,
      guidanceTop,
      statusGuidanceTop,
      formDocTop,
      labelDocTop,
      textareaDocTop,
      sendDocTop,
      formBottom,
      statusBannerTop,
      appealLabelTop,
      appealTextareaTop,
      appealButtonTop,
      askDocTop,
      docHeight,
    }
  }

  function clampScrollToDocument() {
    const maxY = Math.max(0, computeLayout().docHeight - viewportHeight)
    if (scrollY > maxY) scrollY = maxY
  }

  const origGetComputedStyle = window.getComputedStyle.bind(window)
  vi.spyOn(window, 'getComputedStyle').mockImplementation((el: Element, pseudo?: string | null) => {
    const base = origGetComputedStyle(el, pseudo)
    if (el.tagName === 'H1') {
      return new Proxy(base, {
        get(target, prop) {
          if (prop === 'marginBottom') return `${metrics.h1MarginBottom}px`
          const val = Reflect.get(target, prop)
          return typeof val === 'function' ? val.bind(target) : val
        },
      })
    }
    if (el.classList.contains('intake-emergency-guidance')) {
      return new Proxy(base, {
        get(target, prop) {
          if (prop === 'marginTop') return `${metrics.guidanceMarginTop}px`
          if (prop === 'marginBottom') return `${metrics.guidanceMarginBottom}px`
          const val = Reflect.get(target, prop)
          return typeof val === 'function' ? val.bind(target) : val
        },
      })
    }
    if (el.tagName === 'LABEL' && (el.getAttribute('for') === 'content' || el.getAttribute('for') === 'contest-why')) {
      return new Proxy(base, {
        get(target, prop) {
          if (prop === 'marginTop') return `${metrics.labelMarginTop}px`
          const val = Reflect.get(target, prop)
          return typeof val === 'function' ? val.bind(target) : val
        },
      })
    }
    if (el.classList.contains('banner')) {
      return new Proxy(base, {
        get(target, prop) {
          if (prop === 'marginTop') return '16px'
          if (prop === 'paddingTop') return '12px'
          if (prop === 'borderTopWidth') return '1px'
          const val = Reflect.get(target, prop)
          return typeof val === 'function' ? val.bind(target) : val
        },
      })
    }
    return base
  })

  const origRect = Element.prototype.getBoundingClientRect
  vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function (this: Element) {
    clampScrollToDocument()
    const l = computeLayout()
    const mainWidth = metrics.mainWidthAtViewport
      ? metrics.mainWidthAtViewport(viewportWidth)
      : Math.min(viewportWidth, 640)
    const contentWidth = Math.max(200, mainWidth - 40)
    if (this.tagName === 'MAIN') {
      return makeRect(metrics.headerHeight - scrollY, 0, mainWidth, l.docHeight - metrics.headerHeight)
    }
    if (this.tagName === 'H1' && this.closest('main')) {
      return makeRect(l.h1Top - scrollY, 20, contentWidth, metrics.h1Height)
    }
    if (this.classList.contains('intake-emergency-guidance')) {
      const top = this.closest('#report-status') ? l.statusGuidanceTop : l.guidanceTop
      return makeRect(top - scrollY, 20, contentWidth, metrics.guidanceHeight)
    }
    if (this.hasAttribute('data-posture-layout-hold')) {
      const h = parseFloat((this as HTMLElement).style.height) || 0
      const top = this.closest('#report-status')
        ? l.formBottom
        : l.h1Top + metrics.h1Height + metrics.h1MarginBottom
      return makeRect(top - scrollY, 20, contentWidth, h)
    }
    if (this.tagName === 'FORM' && this.classList.contains('report-form')) {
      return makeRect(
        l.formDocTop - scrollY,
        20,
        contentWidth,
        l.sendDocTop + metrics.sendHeight - l.formDocTop,
      )
    }
    if (this.tagName === 'TEXTAREA' && this.id === 'content') {
      return makeRect(l.textareaDocTop - scrollY, 20, contentWidth, metrics.textareaHeight)
    }
    if (this.tagName === 'BUTTON' && this.getAttribute('data-action-key') === 'report-submit') {
      return makeRect(l.sendDocTop - scrollY, 20, 140, metrics.sendHeight)
    }
    if (this.classList.contains('banner') && this.closest('#report-status')) {
      return makeRect(l.statusBannerTop - scrollY, 20, contentWidth, 80)
    }
    if (this.tagName === 'LABEL' && this.getAttribute('for') === 'contest-why') {
      return makeRect(l.appealLabelTop - scrollY, 20, contentWidth, metrics.labelHeight)
    }
    if (this.tagName === 'TEXTAREA' && this.id === 'contest-why') {
      return makeRect(l.appealTextareaTop - scrollY, 20, contentWidth, 96)
    }
    if (this.tagName === 'BUTTON' && this.getAttribute('data-action-key')?.startsWith('appeal-submit:')) {
      return makeRect(l.appealButtonTop - scrollY, 20, 160, metrics.sendHeight)
    }
    if (this.tagName === 'A' && this.getAttribute('href') === '/ask') {
      return makeRect(l.askDocTop - scrollY, 20, 220, metrics.askHeight)
    }
    return origRect.call(this)
  })

  function hitTestAtY(y: number): 'content' | 'send' | 'ask' | 'other' {
    clampScrollToDocument()
    const content = document.getElementById('content')?.getBoundingClientRect()
    const send = document.querySelector<HTMLElement>('button[data-action-key="report-submit"]')?.getBoundingClientRect()
    const ask = document.querySelector<HTMLElement>('a[href="/ask"]')?.getBoundingClientRect()
    if (content && y >= content.top && y <= content.bottom) return 'content'
    if (send && y >= send.top && y <= send.bottom) return 'send'
    if (ask && y >= ask.top && y <= ask.bottom) return 'ask'
    return 'other'
  }

  return {
    getScrollY: () => {
      clampScrollToDocument()
      return scrollY
    },
    setScrollY: (y: number) => {
      scrollY = y
      window.dispatchEvent(new Event('scroll'))
    },
    setViewport: (w: number, h: number) => {
      viewportWidth = w
      viewportHeight = h
      window.dispatchEvent(new Event('resize'))
    },
    hitTestAtY,
    scrollToMock,
  }
}

afterEach(() => {
  vi.useRealTimers()
  window.getSelection()?.removeAllRanges()
  document.documentElement.style.fontSize = ''
  cleanup()
  vi.restoreAllMocks()
  resetInputSafetyForTests()
})

// The page counts how long the guidance was visible from the first frame after it. Here the test draws the frames and
// moves the clock. Call this before the mount, and start() after it: the mount itself needs real timers.
function exposureClock() {
  const frames = new Map<number, FrameRequestCallback>()
  let last = 0
  vi.spyOn(window, 'requestAnimationFrame').mockImplementation((draw) => {
    frames.set(++last, draw)
    return last
  })
  vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => { frames.delete(id) })
  return {
    start: () => { vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] }) },
    pass(ms: number) {
      act(() => {
        const due = [...frames.values()]
        frames.clear()
        for (const draw of due) draw(performance.now())
        vi.advanceTimersByTime(ms)
      })
    },
  }
}

describe('Issue 1: slow initial safety-posture (elevate_safety_line: false) layout stability', () => {
  it('Failure 1A (320x568 large spacing, scrolled editor): withdrawing slow posture keeps focused editor first line in view at exact viewport Y', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    const layout = installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 568,
      headerHeight: 160,
      h1Height: 72,
      h1MarginBottom: 24,
      guidanceHeight: 580,
      guidanceMarginTop: 32,
      guidanceMarginBottom: 32,
      labelHeight: 28,
      labelMarginTop: 20,
      textareaHeight: 180,
      sendHeight: 48,
      sendMarginTop: 16,
      askHeight: 32,
      askMarginTop: 20,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Lamp' } })

    // Scroll so the first line of #content sits clearly inside the 320x568 viewport (~y=272).
    const beforeDocTop = field.getBoundingClientRect().top + layout.getScrollY()
    layout.setScrollY(beforeDocTop - 272)
    const beforeFieldTop = field.getBoundingClientRect().top
    const beforeSendTop = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top
    const beforeScrollY = layout.getScrollY()
    expect(beforeFieldTop).toBeCloseTo(272, 0)

    // Deliver ordinary elevate_safety_line: false with NO pointer press pending.
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })

    // Guidance region withdraws from a11y tree, AND focused editor stays at exact viewport Y (never flying above viewport!).
    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(document.activeElement).toBe(field)
    expect(field.value).toBe('Lamp')
    expect(layout.getScrollY()).toBeCloseTo(beforeScrollY, 1)
    expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldTop, 1)
    expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 1)
    const hold = document.querySelector<HTMLElement>('[data-posture-layout-hold]')
    expect(hold).not.toBeNull()
    expect(hold?.getAttribute('aria-hidden')).toBe('true')
  })

  it('Failure 1A (320x640, 10 short lines with backwards-selected Lamp, scrollY=208): preserves scrollY, wrapped last line, backwards selection, and prevents Send from entering Lamp area', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    const layout = installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 640,
      headerHeight: 140,
      h1Height: 64,
      h1MarginBottom: 22,
      guidanceHeight: 248,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 190,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const tenLines = 'One\nTwo\nThree\nFour\nFive\nSix\nSeven\nEight\nNine\nLamp'
    field.focus()
    fireEvent.change(field, { target: { value: tenLines } })
    const lampStart = tenLines.lastIndexOf('Lamp')
    field.setSelectionRange(lampStart, lampStart + 4, 'backward')

    layout.setScrollY(208)
    const beforeFieldRect = field.getBoundingClientRect()
    const beforeSendRect = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect()
    const lampTargetY = beforeFieldRect.bottom - 20 // last line ("Lamp") inside #content
    expect(layout.hitTestAtY(lampTargetY)).toBe('content')

    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })

    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(layout.getScrollY()).toBeCloseTo(208, 1)
    expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldRect.top, 1)
    expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeCloseTo(beforeSendRect.top, 1)
    expect(layout.hitTestAtY(lampTargetY)).toBe('content')
    expect(document.activeElement).toBe(field)
    expect(field.value).toBe(tenLines)
    expect(field.selectionStart).toBe(lampStart)
    expect(field.selectionEnd).toBe(lampStart + 4)
    expect(field.selectionDirection).toBe('backward')
  })

  it.each([
    ['768x1024 single-line Lamp vs Send', 768, 1024, 'Lamp', 14],
    ['1280x800 single-line Lamp vs Send', 1280, 800, 'Lamp', 14],
    ['1280x750 3-line Hall/West/Lamp vs Ask', 1280, 750, 'Hall\nWest\nLamp', 66],
  ] as const)(
    'Failure 1B (%s, scrollY=0): withdrawing slow posture after typing never pulls Send or Ask into Lamp coordinates',
    async (_label, width, height, draft, lineOffsetFromTop) => {
      const posture = deferred()
      const posts: unknown[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return posture.promise
        if (url === '/api/reports' && init?.method === 'POST') {
          posts.push(JSON.parse(String(init.body)))
          return response(admitted({ card_id: REPORT_ID_A, report_id: REPORT_ID_A, receipt: RECEIPT_A }))
        }
        return new Response(null, { status: 404 })
      })

      const layout = installLayoutSimulation({
        viewportWidth: width,
        viewportHeight: height,
        headerHeight: 88,
        h1Height: 40,
        h1MarginBottom: 21.44,
        guidanceHeight: 144,
        guidanceMarginTop: 24,
        guidanceMarginBottom: 24,
        labelHeight: 24,
        labelMarginTop: 16,
        textareaHeight: 146,
        sendHeight: 46,
        sendMarginTop: 16,
        askHeight: 24,
        askMarginTop: 16,
        bottomPadding: 64,
        initialScrollY: 0,
      })

      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      field.focus()
      fireEvent.change(field, { target: { value: draft } })
      const lampStart = draft.lastIndexOf('Lamp')
      field.setSelectionRange(lampStart, lampStart + 4, 'backward')

      const beforeFieldTop = field.getBoundingClientRect().top
      const beforeSendTop = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top
      const beforeAskTop = screen.getByRole('link', { name: 'Ask a person at the campus' }).getBoundingClientRect().top
      const aimedLampY = beforeFieldTop + lineOffsetFromTop
      expect(layout.hitTestAtY(aimedLampY)).toBe('content')

      // Slow initial posture resolves with elevate_safety_line: false before any pointerdown.
      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })

      expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      expect(layout.getScrollY()).toBe(0)
      expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldTop, 1)
      expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 1)
      expect(screen.getByRole('link', { name: 'Ask a person at the campus' }).getBoundingClientRect().top).toBeCloseTo(beforeAskTop, 1)
      // Clicking at the exact pre-aimed Lamp Y STILL hits #content, NEVER Send or Ask!
      expect(layout.hitTestAtY(aimedLampY)).toBe('content')
      expect(posts).toEqual([])
      expect(document.activeElement).toBe(field)
      expect(field.selectionStart).toBe(lampStart)
      expect(field.selectionEnd).toBe(lampStart + 4)
    },
  )

  it('Initial ordinary layout: elevate_safety_line: false before any engagement lowers immediately with ZERO reserved height', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    installLayoutSimulation({
      viewportWidth: 1280,
      viewportHeight: 800,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 144,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const elevatedFieldTop = field.getBoundingClientRect().top
    expect(document.activeElement).toBe(document.body)

    // No focus, no typing, no selection, no scroll, no pointer interaction -> lowers immediately with zero hold.
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })

    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(document.querySelector('[data-posture-layout-hold]')).toBeNull()
    expect(field.getBoundingClientRect().top).toBeLessThan(elevatedFieldTop - 100)
  })

  it('Emergency elevation (false -> true via response safety_line_elevated) is never delayed and clears any layout hold', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        return response(
          admitted({
            card_id: REPORT_ID_A,
            report_id: REPORT_ID_A,
            receipt: RECEIPT_A,
            safety_line_elevated: true,
          }),
        )
      }
      return new Response(null, { status: 404 })
    })

    installLayoutSimulation({
      viewportWidth: 1280,
      viewportHeight: 800,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 144,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional stairwell door.' } })

    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    expect(document.querySelector('[data-posture-layout-hold]')).not.toBeNull()

    // Submit report whose reply elevates safety line -> immediate elevation, zero hold spacer left behind!
    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    })
    const region = await screen.findByRole('region', { name: guidanceRegionName })
    expect(region.textContent).toContain('911')
    expect(document.querySelector('[data-posture-layout-hold]')).toBeNull()
  })

  it('Guidance-link deliberate focus survives elevate_safety_line: false until focus moves to #content, then holds form placement with zero jump', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    installLayoutSimulation({
      viewportWidth: 768,
      viewportHeight: 1024,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 144,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const guidance = screen.getByRole('region', { name: guidanceRegionName })
    const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    const beforeFieldTop = field.getBoundingClientRect().top
    const beforeSendTop = sendBtn.getBoundingClientRect().top

    await act(async () => {
      helpLink.focus()
    })
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    // While focused inside guidance, guidance stays mounted and link keeps focus.
    expect(document.activeElement).toBe(helpLink)
    expect(screen.queryByRole('region', { name: guidanceRegionName })).not.toBeNull()

    // Moving focus from guidance link into #content withdraws guidance AND preserves exact form placement.
    await act(async () => {
      field.focus()
    })
    expect(document.activeElement).toBe(field)
    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldTop, 1)
    expect(sendBtn.getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 1)
  })
})

describe('Issue 2: keyboard-selected 911 survives blocked shifted-touch clicks in BOTH orderings', () => {
  it('Ordering 2A (after startup): Tab->Campus, touch Campus, font 16->20px, Shift+Tab to 911 across microtask checkpoint, lift touch -> blocks touch click AND keeps 911 focus so Enter activates 911', async () => {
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

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => {
        expect(rootEl.querySelector('#content')).not.toBeNull()
        expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      })

      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // 1. User Tabs to Campus.
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      await Promise.resolve()
      standing911.focus()
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      await Promise.resolve()
      campus.focus()
      expect(document.activeElement).toBe(campus)

      // 2. Starts touch on Campus.
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 11, pointerType: 'touch', clientX: 197, clientY: 60 })
      const ts = new Event('touchstart', { bubbles: true, cancelable: true })
      Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 11, target: campus, clientX: 197, clientY: 60 }] })
      Object.defineProperty(ts, 'touches', { value: [{ identifier: 11, target: campus, clientX: 197, clientY: 60 }] })
      campus.dispatchEvent(ts)

      // 3. Font-size resizes 16px -> 20px so 911 now occupies (197, 60).
      document.documentElement.style.fontSize = '20px'

      // 4. Presses Shift+Tab while touch is held!
      // Real Chromium drains the microtask checkpoint AFTER keydown listeners and BEFORE
      // running the default action of Tab (focusout(Campus) -> focusin(911)).
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Shift', shiftKey: true, bubbles: true, cancelable: true }))
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
      await Promise.resolve()
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // 5. Lifts touch -> implicit touch pointer capture targets Campus on pointerup/touchend,
      // then Chromium synthesizes compat mousedown/mouseup/click at (197, 60) hitting shifted 911.
      let transferredTouchActivated = false
      const observe911 = (e: MouseEvent) => {
        if (!e.defaultPrevented) transferredTouchActivated = true
        e.preventDefault()
      }
      standing911.addEventListener('click', observe911)

      dispatchPointerEvent(campus, 'pointerup', { pointerId: 11, pointerType: 'touch', clientX: 197, clientY: 60 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 11, target: campus, clientX: 197, clientY: 60 }] })
      Object.defineProperty(te, 'touches', { value: [] })
      campus.dispatchEvent(te)
      const compatMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 })
      standing911.dispatchEvent(compatMd)
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 }))
      const blockedClick = dispatchClick(standing911, {
        detail: 1,
        clientX: 197,
        clientY: 60,
        pointerType: 'touch',
        pointerId: 11,
      })

      // Transferred touch click MUST be blocked, AND deliberate Shift+Tab focus MUST STAY on 911!
      expect(blockedClick.defaultPrevented).toBe(true)
      expect(transferredTouchActivated).toBe(false)
      expect(document.activeElement).toBe(standing911)

      // 6. Separate Enter keypress activates 911 immediately!
      standing911.removeEventListener('click', observe911)
      let enterActivated = false
      standing911.addEventListener(
        'click',
        (e) => {
          enterActivated = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
      dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, screenX: 0, screenY: 0, pointerType: '' })
      expect(enterActivated).toBe(true)

      // 7. Fresh deliberate touch tap on 911 also activates 911 immediately!
      let freshTapActivated = false
      standing911.addEventListener(
        'click',
        (e) => {
          freshTapActivated = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      dispatchPointerEvent(standing911, 'pointerdown', { pointerId: 12, pointerType: 'touch', clientX: 197, clientY: 60 })
      dispatchPointerEvent(standing911, 'pointerup', { pointerId: 12, pointerType: 'touch', clientX: 197, clientY: 60 })
      dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 12 })
      expect(freshTapActivated).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('Ordering 2B (before startup completes): pre-startup touch + font-resize + Tab from body -> 911 focused before inputSafety initializes -> blocked touch click keeps 911 focus so Enter activates 911', async () => {
    const restore = staticDocument()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
      return new Response(null, { status: 404 })
    })

    try {
      const rootEl = document.getElementById('root')!
      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // 1. Simulate pre-startup state: touch down on Campus (unobserved by JS) + font resize 16px->20px
      // + Tab from body moving keyboard focus onto 911 BEFORE inputSafety initializes!
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '20px'
      standing911.focus()
      expect(document.activeElement).toBe(standing911)

      // 2. Script initializes (inputSafety snapshots startup state while 911 is already keyboard-focused!).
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
      await waitFor(() => {
        expect(rootEl.querySelector('#content')).not.toBeNull()
        expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      })
      expect(document.activeElement).toBe(standing911)

      // 3. Pre-startup touch lifts over Campus -> compat click lands on shifted 911.
      let transferredTouchActivated = false
      const observe911 = (e: MouseEvent) => {
        if (!e.defaultPrevented) transferredTouchActivated = true
        e.preventDefault()
      }
      standing911.addEventListener('click', observe911)

      dispatchPointerEvent(campus, 'pointerup', { pointerId: 21, pointerType: 'touch', clientX: 197, clientY: 60 })
      const te = new Event('touchend', { bubbles: true, cancelable: true })
      Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 21, target: campus, clientX: 197, clientY: 60 }] })
      Object.defineProperty(te, 'touches', { value: [] })
      campus.dispatchEvent(te)
      standing911.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 }))
      standing911.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 197, clientY: 60 }))
      const blockedClick = dispatchClick(standing911, {
        detail: 1,
        clientX: 197,
        clientY: 60,
        pointerType: 'touch',
        pointerId: 21,
      })

      // Changed-target touch click MUST be blocked, AND pre-startup Tab focus MUST STAY on 911!
      expect(blockedClick.defaultPrevented).toBe(true)
      expect(transferredTouchActivated).toBe(false)
      expect(document.activeElement).toBe(standing911)

      // 4. Separate Enter activates 911!
      standing911.removeEventListener('click', observe911)
      let enterActivated = false
      standing911.addEventListener(
        'click',
        (e) => {
          enterActivated = !e.defaultPrevented
          e.preventDefault()
        },
        { once: true },
      )
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
      dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, screenX: 0, screenY: 0, pointerType: '' })
      expect(enterActivated).toBe(true)

      view.unmount()
    } finally {
      restore()
    }
  })

  it('Negative controls: without deliberate keyboard selection, blocked shifted touch still blurs 911 and never steals focus onto an unselected link', async () => {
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

      router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
      await router.load()
      const view = render(
        <>
          <StandingHelpEnhancement router={router} />
          <RouterProvider router={router} />
        </>,
        { container: rootEl },
      )
      await waitFor(() => {
        expect(rootEl.querySelector('#content')).not.toBeNull()
        expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      })

      const header = document.getElementById('standing-safety')!
      const standing911 = within(header).getByRole('link', { name: '911' })
      const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

      // Negative control A: after startup, touch on Campus, font-resize 16->20px, NO Shift+Tab.
      // Simulated non-keyboard focus arrives on 911 during release -> MUST blur 911 and refuse click.
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 31, pointerType: 'touch', clientX: 197, clientY: 60 })
      document.documentElement.style.fontSize = '20px'
      dispatchPointerEvent(campus, 'pointerup', { pointerId: 31, pointerType: 'touch', clientX: 197, clientY: 60 })
      standing911.focus()
      const blockedA = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 31 })
      expect(blockedA.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(standing911)

      // Negative control B: pre-startup touch + font-resize with document.activeElement === body (NO Tab before init).
      document.documentElement.style.fontSize = '16px'
      ;(document.activeElement as HTMLElement | null)?.blur?.()
      expect(document.activeElement).toBe(document.body)
      resetInputSafetyForTests()
      document.documentElement.style.fontSize = '20px'
      captureStartupFallbackSnapshot()
      expect(document.activeElement).toBe(document.body)

      dispatchPointerEvent(campus, 'pointerup', { pointerId: 32, pointerType: 'touch', clientX: 197, clientY: 60 })
      standing911.focus()
      const blockedB = dispatchClick(standing911, { detail: 1, clientX: 197, clientY: 60, pointerType: 'touch', pointerId: 32 })
      expect(blockedB.defaultPrevented).toBe(true)
      expect(document.activeElement).not.toBe(standing911)

      // Touch cancel while 911 has deliberate keyboard focus leaves 911 focused.
      window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
      await Promise.resolve()
      standing911.focus()
      dispatchPointerEvent(campus, 'pointerdown', { pointerId: 33, pointerType: 'touch', clientX: 197, clientY: 60 })
      dispatchPointerEvent(campus, 'pointercancel', { pointerId: 33, pointerType: 'touch', clientX: 197, clientY: 60 })
      expect(document.activeElement).toBe(standing911)

      view.unmount()
    } finally {
      restore()
    }
  })
})

describe('Round 2 attacker + UI #3671 regressions ([P0], [P1-1], [P1-2], Case 4A/4B)', () => {
  it.each([
    ['Shift+Tab to 911 while touch held on Campus', 'shift-tab-during-touch'],
    ['Tab to 911 first, then touch Campus', 'tab-before-touch'],
  ] as const)(
    '[P0] %s: font resize 16->20px shifting non-interactive .safety-line text under held finger prevents compat mousedown and keeps 911 focused so Enter activates 911',
    async (_label, mode) => {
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

        router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        await router.load()
        const view = render(
          <>
            <StandingHelpEnhancement router={router} />
            <RouterProvider router={router} />
          </>,
          { container: rootEl },
        )
        await waitFor(() => {
          expect(rootEl.querySelector('#content')).not.toBeNull()
          expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
        })

        const header = document.getElementById('standing-safety')!
        const safetyLine = header.querySelector<HTMLElement>('.safety-line')!
        const standing911 = within(header).getByRole('link', { name: '911' })
        const campus = within(header).getByRole('link', { name: '555-0199 (demo)' })

        if (mode === 'shift-tab-during-touch') {
          window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
          await Promise.resolve()
          standing911.focus()
          window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
          await Promise.resolve()
          campus.focus()
          expect(document.activeElement).toBe(campus)
        } else {
          window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true }))
          await Promise.resolve()
          standing911.focus()
          expect(document.activeElement).toBe(standing911)
        }

        // Touch down on Campus.
        dispatchPointerEvent(campus, 'pointerdown', { pointerId: 41, pointerType: 'touch', clientX: 250, clientY: 42 })
        const ts = new Event('touchstart', { bubbles: true, cancelable: true })
        Object.defineProperty(ts, 'changedTouches', { value: [{ identifier: 41, target: campus, clientX: 250, clientY: 42 }] })
        Object.defineProperty(ts, 'touches', { value: [{ identifier: 41, target: campus, clientX: 250, clientY: 42 }] })
        campus.dispatchEvent(ts)

        // Font-size resize 16px -> 20px shifts plain non-interactive .safety-line text under (250, 42).
        document.documentElement.style.fontSize = '20px'

        if (mode === 'shift-tab-during-touch') {
          window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Shift', shiftKey: true, bubbles: true, cancelable: true }))
          window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', shiftKey: true, bubbles: true, cancelable: true }))
          await Promise.resolve()
          standing911.focus()
          expect(document.activeElement).toBe(standing911)
        }

        // Lift touch: implicit capture targets Campus, then Chromium emits compat mousedown/mouseup/click on .safety-line!
        dispatchPointerEvent(campus, 'pointerup', { pointerId: 41, pointerType: 'touch', clientX: 250, clientY: 42 })
        const te = new Event('touchend', { bubbles: true, cancelable: true })
        Object.defineProperty(te, 'changedTouches', { value: [{ identifier: 41, target: campus, clientX: 250, clientY: 42 }] })
        Object.defineProperty(te, 'touches', { value: [] })
        campus.dispatchEvent(te)

        const compatMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 250, clientY: 42 })
        safetyLine.dispatchEvent(compatMd)
        // Simulate real Chromium default action of uncanceled mousedown on non-focusable .safety-line: blurs activeElement to body!
        if (!compatMd.defaultPrevented && document.activeElement instanceof HTMLElement) {
          document.activeElement.blur()
        }
        safetyLine.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true, button: 0, clientX: 250, clientY: 42 }))
        dispatchClick(safetyLine, { detail: 1, clientX: 250, clientY: 42, pointerType: 'touch', pointerId: 41 })
        await Promise.resolve()

        // Compat mousedown on .safety-line MUST be prevented and 911 MUST keep deliberate keyboard focus!
        expect(compatMd.defaultPrevented).toBe(true)
        expect(document.activeElement).toBe(standing911)

        // Separate Enter activates 911!
        let enterActivated = false
        standing911.addEventListener(
          'click',
          (e) => {
            enterActivated = !e.defaultPrevented
            e.preventDefault()
          },
          { once: true },
        )
        window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
        dispatchClick(standing911, { detail: 0, clientX: 0, clientY: 0, screenX: 0, screenY: 0, pointerType: '' })
        expect(enterActivated).toBe(true)

        // Control: genuine tap directly on .safety-line plain text (downAction === null) is NOT prevented!
        dispatchPointerEvent(safetyLine, 'pointerdown', { pointerId: 42, pointerType: 'touch', clientX: 40, clientY: 20 })
        dispatchPointerEvent(safetyLine, 'pointerup', { pointerId: 42, pointerType: 'touch', clientX: 40, clientY: 20 })
        const plainMd = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 40, clientY: 20 })
        safetyLine.dispatchEvent(plainMd)
        expect(plainMd.defaultPrevented).toBe(false)

        view.unmount()
      } finally {
        restore()
      }
    },
  )

  it('[P1-1] Post-submit slow safety-posture lowering (completedGuidance === true) holds #report-status placement so label[for=contest-why], #contest-why, Say this is wrong, and /ask move 0px', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        return response(admitted({ card_id: REPORT_ID_A, report_id: REPORT_ID_A, receipt: RECEIPT_A }))
      }
      return new Response(null, { status: 404 })
    })

    installLayoutSimulation({
      viewportWidth: 1280,
      viewportHeight: 1100,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 144,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    fireEvent.change(field, { target: { value: 'Fictional east doorway.' } })
    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    })
    await waitFor(() => expect(screen.getByLabelText('What is wrong with how this was handled?')).toBeTruthy())

    // Guidance is now inside #report-status above the Received banner & appeal form.
    expect(document.querySelector('#report-status .intake-emergency-guidance')).not.toBeNull()
    const appealLabel = document.querySelector<HTMLElement>('label[for="contest-why"]')!
    const appealField = document.getElementById('contest-why') as HTMLTextAreaElement
    const appealBtn = screen.getByRole('button', { name: 'Say this is wrong' })
    const askLink = screen.getByRole('link', { name: 'Ask a person at the campus' })
    fireEvent.change(appealField, { target: { value: 'Hall\nWest\nLamp' } })

    const beforeLabelTop = appealLabel.getBoundingClientRect().top
    const beforeAppealTop = appealField.getBoundingClientRect().top
    const beforeAppealBtnTop = appealBtn.getBoundingClientRect().top
    const beforeAskTop = askLink.getBoundingClientRect().top

    // Slow initial posture resolves with elevate_safety_line: false AFTER submission completed.
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })

    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    const statusHold = document.querySelector<HTMLElement>('#report-status [data-posture-layout-hold]')
    expect(statusHold).not.toBeNull()
    expect(statusHold?.getAttribute('aria-hidden')).toBe('true')
    expect(appealLabel.getBoundingClientRect().top).toBeCloseTo(beforeLabelTop, 1)
    expect(appealField.getBoundingClientRect().top).toBeCloseTo(beforeAppealTop, 1)
    expect(appealBtn.getBoundingClientRect().top).toBeCloseTo(beforeAppealBtnTop, 1)
    expect(askLink.getBoundingClientRect().top).toBeCloseTo(beforeAskTop, 1)
  })

  it('[P1-2a] Failed submission (503) clears postureLayoutHold so Send report again is not pushed off-screen by a stale void', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/intake/safety-posture') return posture.promise
      if (url === '/api/reports' && init?.method === 'POST') {
        return new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } })
      }
      return new Response(null, { status: 404 })
    })

    installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 568,
      headerHeight: 140,
      h1Height: 64,
      h1MarginBottom: 22,
      guidanceHeight: 248,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Fictional library steps.' } })
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    expect(document.querySelector('[data-posture-layout-hold]')).not.toBeNull()

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    })
    await waitFor(() => expect(screen.getByRole('button', { name: 'Send report again' })).toBeTruthy())
    expect(document.querySelector('[data-posture-layout-hold]')).toBeNull()
  })

  it('[P1-2b] Continuous geometry preservation: height shrink keeps exact hold; orientation/font flip rescales smoothly with no cliff drop or stale 400px void', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    const layout = installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 568,
      headerHeight: 140,
      h1Height: 64,
      h1MarginBottom: 22,
      guidanceHeight: 380,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    document.documentElement.style.fontSize = '20px'
    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field.focus()
    fireEvent.change(field, { target: { value: 'Lamp' } })
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    const initialHold = parseFloat(
      document.querySelector<HTMLElement>('[data-posture-layout-hold]')?.style.height ?? '0',
    )
    expect(initialHold).toBeGreaterThan(350)

    // Pure virtual-keyboard height shrink (width & font-size unchanged) keeps exact holdPx!
    await act(async () => {
      layout.setViewport(320, 320)
    })
    const afterKbHold = parseFloat(
      document.querySelector<HTMLElement>('[data-posture-layout-hold]')?.style.height ?? '0',
    )
    expect(afterKbHold).toBeCloseTo(initialHold, 2)

    // Orientation + font flip (320x568 20px -> 1280x750 16px) rescales smoothly down (<= 200px, NEVER cliff-drops to 0 and NEVER stays at ~400px void)!
    await act(async () => {
      document.documentElement.style.fontSize = '16px'
      layout.setViewport(1280, 750)
      await Promise.resolve()
    })
    const afterFlipEl = document.querySelector<HTMLElement>('[data-posture-layout-hold]')
    expect(afterFlipEl).not.toBeNull()
    const afterFlipHold = parseFloat(afterFlipEl?.style.height ?? '0')
    expect(afterFlipHold).toBeGreaterThan(80)
    expect(afterFlipHold).toBeLessThanOrEqual(200)

    // Font-size shrink alone (20px -> 16px at constant desktop width) rescales smoothly down proportionally!
    cleanup()
    const posture2 = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture2.promise
      return new Response(null, { status: 404 })
    })
    installLayoutSimulation({
      viewportWidth: 1280,
      viewportHeight: 750,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 190,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })
    document.documentElement.style.fontSize = '20px'
    await at('/')
    const field2 = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    field2.focus()
    fireEvent.change(field2, { target: { value: 'Lamp' } })
    await act(async () => {
      posture2.resolve(response({ elevate_safety_line: false }))
    })
    const holdAt20 = parseFloat(
      document.querySelector<HTMLElement>('[data-posture-layout-hold]')?.style.height ?? '0',
    )
    expect(holdAt20).toBeGreaterThan(180)

    await act(async () => {
      document.documentElement.style.fontSize = '16px'
      await Promise.resolve()
    })
    await waitFor(() => {
      const el = document.querySelector<HTMLElement>('[data-posture-layout-hold]')
      expect(el).not.toBeNull()
      const h = parseFloat(el?.style.height ?? '0')
      expect(h).toBeGreaterThan(100)
      expect(h).toBeLessThan(holdAt20 - 20)
    })
  })

  it.each([
    ['stepped 928 -> 929 -> 930 with Lamp selected', [929, 930], true],
    ['direct 928 -> 930 caret-only', [930], false],
  ] as const)(
    'Round 3 (#3671): incidental desktop width resize (%s) keeps active form at 0.00px drift so Send never rises into #content',
    async (_label, steps, selectLamp) => {
      const posture = deferred()
      let submits = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (url === '/api/intake/safety-posture') return posture.promise
        if (url === '/api/reports' && init?.method === 'POST') {
          submits += 1
          return response(admitted({ card_id: REPORT_ID_A, report_id: REPORT_ID_A, receipt: RECEIPT_A }))
        }
        return new Response(null, { status: 404 })
      })

      const layout = installLayoutSimulation({
        viewportWidth: 928,
        viewportHeight: 720,
        headerHeight: 88,
        h1Height: 40,
        h1MarginBottom: 21.44,
        guidanceHeight: 144,
        guidanceMarginTop: 24,
        guidanceMarginBottom: 24,
        labelHeight: 24,
        labelMarginTop: 16,
        textareaHeight: 146,
        sendHeight: 46,
        sendMarginTop: 16,
        askHeight: 24,
        askMarginTop: 16,
        bottomPadding: 64,
        initialScrollY: 0,
      })

      document.documentElement.style.fontSize = '16px'
      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const sendBtn = screen.getByRole('button', { name: 'Send report' })
      field.focus()
      fireEvent.change(field, { target: { value: 'Hall\nWest\nLamp' } })
      if (selectLamp) {
        const start = field.value.indexOf('Lamp')
        field.setSelectionRange(start, start + 4, 'backward')
      } else {
        field.setSelectionRange(field.value.length, field.value.length)
      }

      const beforeFieldTop = field.getBoundingClientRect().top
      const beforeSendTop = sendBtn.getBoundingClientRect().top
      const clickY = beforeFieldTop + 24

      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })
      expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      const holdBefore = parseFloat(
        document.querySelector<HTMLElement>('[data-posture-layout-hold]')?.style.height ?? '0',
      )
      expect(holdBefore).toBeGreaterThan(100)

      for (const nextW of steps) {
        await act(async () => {
          layout.setViewport(nextW, 720)
        })
      }

      expect(document.querySelector('[data-posture-layout-hold]')).not.toBeNull()
      expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldTop, 2)
      expect(sendBtn.getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 2)
      expect(layout.hitTestAtY(clickY)).toBe('content')
      expect(submits).toBe(0)
    },
  )

  it('Round 3 (#3671): 639 -> 640 CSS media-query reflow adjusts spacer continuously without dropping to 0 or pulling Send into #content', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    const layout = installLayoutSimulation({
      viewportWidth: 639,
      viewportHeight: 720,
      headerHeight: 88,
      h1Height: 40,
      h1MarginBottom: 21.44,
      guidanceHeight: 152,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
      // Simulate a stylesheet @media (min-width: 640px) changing main container width
      mainWidthAtViewport: (w) => (w >= 640 ? 620 : 580),
    })

    document.documentElement.style.fontSize = '16px'
    await at('/')
    const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
    const sendBtn = screen.getByRole('button', { name: 'Send report' })
    field.focus()
    fireEvent.change(field, { target: { value: 'Hall\nWest\nLamp' } })

    const beforeFieldTop = field.getBoundingClientRect().top
    const clickY = beforeFieldTop + 24

    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    const hold639 = parseFloat(
      document.querySelector<HTMLElement>('[data-posture-layout-hold]')?.style.height ?? '0',
    )
    expect(hold639).toBeGreaterThan(100)

    await act(async () => {
      layout.setViewport(640, 720)
    })

    const holdEl640 = document.querySelector<HTMLElement>('[data-posture-layout-hold]')
    expect(holdEl640).not.toBeNull()
    const hold640 = parseFloat(holdEl640?.style.height ?? '0')
    // Smoothly scaled (~580/620), NEVER cliff-dropped to 0!
    expect(hold640).toBeGreaterThan(hold639 * 0.85)
    expect(hold640).toBeLessThanOrEqual(hold639)
    expect(layout.hitTestAtY(clickY)).toBe('content')
    expect(sendBtn.getBoundingClientRect().top).toBeGreaterThan(clickY + 80)
  })

  it('[P1-2c] Transient scroll down and return to scrollY=0 with no focus/text/selection/hover does not latch a spacer', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })

    const layout = installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 568,
      headerHeight: 140,
      h1Height: 64,
      h1MarginBottom: 22,
      guidanceHeight: 248,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })

    await at('/')
    layout.setScrollY(180)
    layout.setScrollY(0)
    expect(layout.getScrollY()).toBe(0)
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(document.querySelector('[data-posture-layout-hold]')).toBeNull()
  })

  it.each([
    ['320x800', 320, 800, 248],
    ['390x844', 390, 844, 212],
  ] as const)(
    'Case 4A (%s, 10 lines + backwards Lamp + hover on temporary Help link): slow posture withdrawal holds Send stationary so clicking Help coordinate never hits Send',
    async (_label, width, height, guidanceHeight) => {
      const posture = deferred()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return posture.promise
        return new Response(null, { status: 404 })
      })

      const layout = installLayoutSimulation({
        viewportWidth: width,
        viewportHeight: height,
        headerHeight: 120,
        h1Height: 56,
        h1MarginBottom: 21.44,
        guidanceHeight,
        guidanceMarginTop: 24,
        guidanceMarginBottom: 24,
        labelHeight: 24,
        labelMarginTop: 16,
        textareaHeight: 146,
        sendHeight: 46,
        sendMarginTop: 16,
        askHeight: 24,
        askMarginTop: 16,
        bottomPadding: 64,
        initialScrollY: 0,
      })

      await at('/')
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const draft = 'Art\nRoom\nWest\nHall\nDoor\nDim\nSteps\nWall\nLamp\nEntry'
      field.focus()
      fireEvent.change(field, { target: { value: draft } })
      const lampStart = draft.lastIndexOf('Lamp')
      field.setSelectionRange(lampStart, lampStart + 4, 'backward')

      const guidance = screen.getByRole('region', { name: guidanceRegionName })
      const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
      const helpLine2Y = guidance.getBoundingClientRect().bottom - 20
      const beforeSendTop = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top

      // Hover pointer over temporary Help link (NO pointerdown yet).
      fireEvent.pointerMove(helpLink, { clientX: 90, clientY: helpLine2Y })

      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })

      expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 1)
      // Clicking at Help's old coordinate hits empty space ('other'), NEVER 'send' or 'content'!
      expect(layout.hitTestAtY(helpLine2Y)).toBe('other')
    },
  )

  it('guidance exposed for 149 ms, one short of the limit, takes no layout hold', async () => {
    const posture = deferred()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/intake/safety-posture') return posture.promise
      return new Response(null, { status: 404 })
    })
    installLayoutSimulation({
      viewportWidth: 320,
      viewportHeight: 800,
      headerHeight: 120,
      h1Height: 56,
      h1MarginBottom: 21.44,
      guidanceHeight: 248,
      guidanceMarginTop: 24,
      guidanceMarginBottom: 24,
      labelHeight: 24,
      labelMarginTop: 16,
      textareaHeight: 146,
      sendHeight: 46,
      sendMarginTop: 16,
      askHeight: 24,
      askMarginTop: 16,
      bottomPadding: 64,
      initialScrollY: 0,
    })
    const exposure = exposureClock()
    await at('/')
    exposure.start()
    const beforeSendTop = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top
    exposure.pass(149)
    await act(async () => {
      posture.resolve(response({ elevate_safety_line: false }))
    })
    expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
    expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeLessThan(beforeSendTop)
    expect(document.querySelector('[data-posture-layout-hold]')).toBeNull()
  })

  it.each([
    ['pointer hovered over temporary Help link before posture resolves', 'hover'],
    ['no pointer move at all after temporary guidance has been exposed for >=150ms', 'exposed'],
  ] as const)(
    'Case 4B (unengaged person — zero Tab/focus/typing/scroll; %s): Send never jumps onto temporary Help link coordinate',
    async (_label, trigger) => {
      const posture = deferred()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return posture.promise
        return new Response(null, { status: 404 })
      })

      const layout = installLayoutSimulation({
        viewportWidth: 320,
        viewportHeight: 800,
        headerHeight: 120,
        h1Height: 56,
        h1MarginBottom: 21.44,
        guidanceHeight: 248,
        guidanceMarginTop: 24,
        guidanceMarginBottom: 24,
        labelHeight: 24,
        labelMarginTop: 16,
        textareaHeight: 146,
        sendHeight: 46,
        sendMarginTop: 16,
        askHeight: 24,
        askMarginTop: 16,
        bottomPadding: 64,
        initialScrollY: 0,
      })

      const exposure = exposureClock()
      await at('/')
      exposure.start()
      expect(document.activeElement).toBe(document.body)
      const guidance = screen.getByRole('region', { name: guidanceRegionName })
      const helpLink = within(guidance).getByRole('link', { name: 'Is this an emergency?' })
      const helpLine2Y = guidance.getBoundingClientRect().bottom - 20
      const beforeSendTop = screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top

      if (trigger === 'hover') {
        fireEvent.pointerMove(helpLink, { clientX: 90, clientY: helpLine2Y })
      } else {
        exposure.pass(150)
      }

      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })

      expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      expect(screen.getByRole('button', { name: 'Send report' }).getBoundingClientRect().top).toBeCloseTo(beforeSendTop, 1)
      expect(layout.hitTestAtY(helpLine2Y)).toBe('other')
    },
  )

  it.each([
    ['1280x750', 1280, 750, 88, 40, 144],
    ['390x844', 390, 844, 120, 56, 212],
    ['320x640', 320, 640, 120, 56, 248],
  ] as const)(
    'Round 3 [P1] (%s): 2px scroll bounce (0 -> 2 -> 0) AFTER >=150ms guidance exposure does not wipe earned exposure or pull /ask into #content',
    async (_label, width, height, headerHeight, h1Height, guidanceHeight) => {
      const posture = deferred()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
        if (String(input) === '/api/intake/safety-posture') return posture.promise
        return new Response(null, { status: 404 })
      })

      const layout = installLayoutSimulation({
        viewportWidth: width,
        viewportHeight: height,
        headerHeight,
        h1Height,
        h1MarginBottom: 21.44,
        guidanceHeight,
        guidanceMarginTop: 24,
        guidanceMarginBottom: 24,
        labelHeight: 24,
        labelMarginTop: 16,
        textareaHeight: 146,
        sendHeight: 46,
        sendMarginTop: 16,
        askHeight: 24,
        askMarginTop: 16,
        bottomPadding: 64,
        initialScrollY: 0,
      })

      const exposure = exposureClock()
      await at('/')
      exposure.start()
      expect(document.activeElement).toBe(document.body)
      const field = screen.getByLabelText<HTMLTextAreaElement>(reportLabel)
      const askLink = screen.getByRole('link', { name: 'Ask a person at the campus' })
      const beforeFieldTop = field.getBoundingClientRect().top
      const beforeAskTop = askLink.getBoundingClientRect().top
      const targetY = beforeFieldTop + 20

      // Guidance stays visibly exposed past POSTURE_EXPOSURE_MS (150ms).
      exposure.pass(150)

      // 2px wheel bounce (0 -> 2 -> 0) must NOT wipe the already-earned exposure!
      layout.setScrollY(2)
      layout.setScrollY(0)
      expect(layout.getScrollY()).toBe(0)

      // Slow posture resolves 51ms after returning to scrollY === 0.
      // A product that wrongly started again would not have earned the exposure by now.
      exposure.pass(51)
      await act(async () => {
        posture.resolve(response({ elevate_safety_line: false }))
      })

      expect(screen.queryByRole('region', { name: guidanceRegionName })).toBeNull()
      expect(document.querySelector('[data-posture-layout-hold]')).not.toBeNull()
      expect(field.getBoundingClientRect().top).toBeCloseTo(beforeFieldTop, 1)
      expect(askLink.getBoundingClientRect().top).toBeCloseTo(beforeAskTop, 1)
      expect(layout.hitTestAtY(targetY)).toBe('content')
    },
  )
})
