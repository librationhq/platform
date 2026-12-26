import { StrictMode } from 'react'
import ReactDOM from 'react-dom/client'
import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, expect, it, vi } from 'vitest'

import { at, deferred, response } from '../FrontDoor.fixture'
import './ConsoleShell' // before the first test: /console loads it on demand
import { CARD, CARD_NOTICE, CARD_REPORT, CONSOLE_READS, SELECTED_CONSOLE_READS } from '../a11y.fixtures'
import { router } from '../router'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

function mockSignedOutConsole(loginReply: () => Promise<Response>) {
  const requests: string[] = []
  const unexpected: string[] = []
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const path = String(input)
    requests.push(`${init?.method ?? 'GET'} ${path}`)
    switch (path) {
      case '/api/console/session/whoami':
        return Response.json({}, { status: 401 })
      case '/api/console/session/login':
        return loginReply()
      case '/api/console/send-posture':
        return response({ sends_open: true, frozen_for_campus: false, reason: null })
      case '/api/console/queue':
        return response({ rows: [], total: 0, assist_banner: null, backlog: {
          waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0,
        } })
      case '/api/console/escalations':
      case '/api/console/quarantine':
      case '/api/console/dispatch':
        return Response.json({}, { status: 401 })
      default:
        unexpected.push(path)
        return Response.json({}, { status: 503 })
    }
  })
  return { requests, unexpected, restore: () => spy.mockRestore() }
}

it.each([false, true])(
  'keeps useful focus when a retired form disappears (operator moved focus: %s)', async (moved) => {
    const reply = deferred()
    const messages = [
      'The fictional campus uses its identity provider.',
      'Sign in with your campus account',
    ]
    const world = mockSignedOutConsole(() => reply.promise)
    try {
      await at('/console')
      const panel = within(await screen.findByRole('region', { name: 'Operator sign-in' }))
      const submit = panel.getByRole('button', { name: 'Sign in' })
      fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
      fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
      submit.focus()
      expect(document.activeElement).toBe(submit)
      fireEvent.click(submit)
      const standingHelp = screen.getByRole('link', { name: 'Is this an emergency?' })
      if (moved) standingHelp.focus()
      await act(async () => { reply.resolve(Response.json({ detail: messages[0] }, { status: 410 })) })

      const campus = await panel.findByRole('link', { name: messages[1] })
      expect(panel.getByRole('status').textContent).toBe(messages[0])
      expect(submit.isConnected).toBe(false)
      expect(campus.getAttribute('href')).toBe('/api/console/session/oidc/start')
      expect(document.activeElement,
        `After the 410 handoff focus is on ${document.activeElement?.tagName}`)
        .toBe(moved ? standingHelp : campus)
      expect(campus.tabIndex).toBe(0)

      expect(standingHelp.compareDocumentPosition(campus) & Node.DOCUMENT_POSITION_FOLLOWING)
        .toBe(Node.DOCUMENT_POSITION_FOLLOWING)
      // jsdom cannot perform native Tab traversal. Verify the page allows it.
      campus.focus()
      for (const shiftKey of [false, true]) {
        expect(fireEvent.keyDown(campus, { key: 'Tab', shiftKey })).toBe(true)
      }
      expect(world.requests.filter((request) => request.includes('/session/login')))
        .toEqual(['POST /api/console/session/login'])
      expect(world.unexpected).toEqual([])
    } finally {
      world.restore()
    }
  },
)

it.each([false, true])(
  'moves focus synchronously at DOM commit before passive effects flush on 410 handoff (operator moved focus: %s)',
  async (moved) => {
    const reply = deferred()
    const world = mockSignedOutConsole(() => reply.promise)
    const host = document.createElement('div')
    document.body.append(host)
    const prevActEnv = (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT
    ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = false
    let root: ReactDOM.Root | null = null
    let observer: MutationObserver | null = null
    try {
      router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
      await router.load()
      root = ReactDOM.createRoot(host)
      root.render(<StrictMode><RouterProvider router={router} /></StrictMode>)
      const panelEl = await waitFor(() => {
        const found = host.querySelector<HTMLElement>('.signin')
        if (!found?.querySelector('form')) throw new Error('waiting for sign-in form')
        return found
      })
      const panel = within(panelEl)
      const submit = panel.getByRole('button', { name: 'Sign in' })
      fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
      fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
      submit.focus()
      expect(document.activeElement).toBe(submit)
      fireEvent.click(submit)
      const standingHelp = within(host).getByRole('link', { name: 'Is this an emergency?' })
      if (moved) standingHelp.focus()

      // Observe the exact DOM commit where `<form>` unmounts and the OIDC link
      // mounts, BEFORE React's passive `useEffect` macrotask runs. This is the
      // exact window where `a11y.browser.fixture.ts`'s poll could observe
      // `document.activeElement === document.body`.
      let activeAtCommit: Element | null | undefined
      let campusAtCommit: HTMLAnchorElement | null = null
      observer = new MutationObserver(() => {
        if (activeAtCommit !== undefined) return
        const campus = panelEl.querySelector<HTMLAnchorElement>('a[href="/api/console/session/oidc/start"]')
        if (campus && !panelEl.querySelector('form')) {
          campusAtCommit = campus
          activeAtCommit = document.activeElement
        }
      })
      observer.observe(panelEl, { childList: true, subtree: true })

      reply.resolve(Response.json(
        { detail: 'The fictional campus uses its identity provider.' },
        { status: 410 },
      ))

      await waitFor(() => expect(activeAtCommit).not.toBeUndefined())
      expect(campusAtCommit).not.toBeNull()
      expect(
        activeAtCommit,
        `At DOM commit (before passive effects) focus was on ${activeAtCommit?.tagName ?? 'null'}`,
      ).toBe(moved ? standingHelp : campusAtCommit)
      expect(world.unexpected).toEqual([])
    } finally {
      observer?.disconnect()
      root?.unmount()
      host.remove()
      ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = prevActEnv
      world.restore()
    }
  },
)

it('still hands focus to the campus link when activeElement is null during pending 410 submit', async () => {
  const reply = deferred()
  const world = mockSignedOutConsole(() => reply.promise)
  const activeDescriptor = Object.getOwnPropertyDescriptor(Document.prototype, 'activeElement')
  let returnNullActive = false
  try {
    await at('/console')
    const panel = within(await screen.findByRole('region', { name: 'Operator sign-in' }))
    const submit = panel.getByRole('button', { name: 'Sign in' })
    fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
    fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
    submit.focus()
    fireEvent.click(submit)
    // Simulate a browser where disabling the submit control leaves activeElement === null
    // while the form is still mounted and the 410 response settles.
    Object.defineProperty(document, 'activeElement', {
      configurable: true,
      get() {
        if (returnNullActive && document.querySelector('.signin form')) return null
        return activeDescriptor?.get?.call(this) ?? null
      },
    })
    returnNullActive = true
    expect(document.activeElement).toBeNull()
    await act(async () => {
      reply.resolve(Response.json(
        { detail: 'The fictional campus uses its identity provider.' },
        { status: 410 },
      ))
    })
    returnNullActive = false
    const campus = await panel.findByRole('link', { name: 'Sign in with your campus account' })
    expect(document.activeElement).toBe(campus)
    expect(world.unexpected).toEqual([])
  } finally {
    if (activeDescriptor) {
      Object.defineProperty(document, 'activeElement', activeDescriptor)
    } else {
      delete (document as unknown as Record<string, unknown>).activeElement
    }
    world.restore()
  }
})

it('moves focus synchronously at DOM commit on 503 closed refusal and tab-return reopen', async () => {
  const reply = deferred()
  const world = mockSignedOutConsole(() => reply.promise)
  const host = document.createElement('div')
  document.body.append(host)
  const prevActEnv = (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT
  ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = false
  let root: ReactDOM.Root | null = null
  let observer: MutationObserver | null = null
  try {
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    await router.load()
    root = ReactDOM.createRoot(host)
    root.render(<StrictMode><RouterProvider router={router} /></StrictMode>)
    const panelEl = await waitFor(() => {
      const found = host.querySelector<HTMLElement>('.signin')
      if (!found?.querySelector('form')) throw new Error('waiting for sign-in form')
      return found
    })
    const panel = within(panelEl)
    const submit = panel.getByRole('button', { name: 'Sign in' })
    fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
    fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
    submit.focus()
    fireEvent.click(submit)

    let activeAtClose: Element | null | undefined
    let refusalAtClose: HTMLElement | null = null
    let activeAtReopen: Element | null | undefined
    let handleAtReopen: HTMLInputElement | null = null
    observer = new MutationObserver(() => {
      if (activeAtClose === undefined) {
        const refusal = panelEl.querySelector<HTMLElement>('p[role="status"]')
        if (refusal && !panelEl.querySelector('form')) {
          refusalAtClose = refusal
          activeAtClose = document.activeElement
        }
      } else if (activeAtReopen === undefined) {
        const handle = panelEl.querySelector<HTMLInputElement>('#op-handle')
        if (handle) {
          handleAtReopen = handle
          activeAtReopen = document.activeElement
        }
      }
    })
    observer.observe(panelEl, { childList: true, subtree: true })

    let focusListenerRegistered = false
    const origAdd = window.addEventListener.bind(window)
    const addSpy = vi.spyOn(window, 'addEventListener').mockImplementation(
      (type: string, listener: EventListenerOrEventListenerObject, options?: boolean | AddEventListenerOptions) => {
        if (type === 'focus') focusListenerRegistered = true
        return origAdd(type, listener, options)
      },
    )

    reply.resolve(Response.json(
      { detail: 'Sign-in is temporarily unavailable until single sign-on is configured.' },
      { status: 503 },
    ))
    await waitFor(() => expect(activeAtClose).not.toBeUndefined())
    expect(refusalAtClose).not.toBeNull()
    expect(
      activeAtClose,
      `At 503 close commit focus was on ${activeAtClose?.tagName ?? 'null'}`,
    ).toBe(refusalAtClose)

    // Wait deterministically for the closed-state passive listener effect to register, then focus the window to reopen.
    await waitFor(() => expect(focusListenerRegistered).toBe(true))
    addSpy.mockRestore()
    window.dispatchEvent(new Event('focus'))
    await waitFor(() => expect(activeAtReopen).not.toBeUndefined())
    expect(handleAtReopen).not.toBeNull()
    expect(
      activeAtReopen,
      `At reopen commit focus was on ${activeAtReopen?.tagName ?? 'null'}`,
    ).toBe(handleAtReopen)
    expect(world.unexpected).toEqual([])
  } finally {
    observer?.disconnect()
    root?.unmount()
    host.remove()
    ;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = prevActEnv
    world.restore()
  }
})

it('renders every calm, selected-card, and degraded console surface readiness witness with zero readErrors', async () => {
  const readErrors: string[] = []
  let selectedCard = false
  let consoleState: 'in' | 'degraded' = 'in'
  const fetchSpy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    if (selectedCard && Object.hasOwn(SELECTED_CONSOLE_READS, url)) {
      return Response.json(SELECTED_CONSOLE_READS[url])
    }
    if (Object.hasOwn(CONSOLE_READS, url)) {
      if (consoleState === 'degraded' && url !== '/api/console/session/whoami') {
        return Response.json({}, { status: 503 })
      }
      return Response.json(CONSOLE_READS[url])
    }
    readErrors.push(url)
    return Response.json({}, { status: 404 })
  })
  const origHref = window.location.href
  try {
    // 1. Calm signed-in console
    await at('/console', true)
    await waitFor(() => {
      const text = document.querySelector('.console')?.textContent ?? ''
      for (const expected of [
        'No one is unreached',
        'The machine has destroyed nothing',
        'no cards waiting',
        'Nothing waits on this lane',
        'No record requests.',
        'No open appeals.',
        'Serious-event mode',
        'no heartbeat recorded',
      ]) {
        expect(text).toContain(expected)
      }
    })

    // 2. Populated console + selected card, torn down before clearing selectedCard
    cleanup()
    selectedCard = true
    window.history.replaceState(null, '', `/console?card=${CARD}`)
    try {
      await at(`/console?card=${CARD}`, true)
      await waitFor(() => {
        const main = document.querySelector('.console')
        const text = main?.textContent ?? ''
        expect(text).toContain(CARD_REPORT)
        expect(main?.querySelector('.caseroom .draftwell')?.textContent).toContain(CARD_NOTICE)
        expect(main?.querySelector('section[aria-label="What holds this card open"]')).not.toBeNull()
        expect(main?.querySelector('.lentry')).not.toBeNull()
        expect(text).toContain('Late completion is not available.')
        expect(text).toContain('no heartbeat recorded')
      })
      await act(async () => { await router.navigate({ href: '/emergency-help' }) })
      await waitFor(() => expect(document.querySelector('[data-emergency-help]')).not.toBeNull())
    } finally {
      selectedCard = false
      window.history.replaceState(null, '', origHref)
    }

    // 3. Degraded console (503 on every read after whoami)
    cleanup()
    consoleState = 'degraded'
    await at('/console', true)
    await waitFor(() => {
      const text = document.querySelector('.console')?.textContent ?? ''
      for (const expected of [
        'the last inch could not be read from this seat',
        'what the machine destroyed could not be read from this seat',
        'the queue could not be read',
        'the dispatch lane could not be read',
        'Record requests could not be read.',
        'Open appeals could not be read from this seat.',
        'Beat alarm',
        'Serious-event mode',
      ]) {
        expect(text).toContain(expected)
      }
    })

    expect(readErrors).toEqual([])
  } finally {
    window.history.replaceState(null, '', origHref)
    fetchSpy.mockRestore()
  }
})
