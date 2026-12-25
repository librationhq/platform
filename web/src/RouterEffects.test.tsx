import { act, cleanup, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'
import './console/ConsoleShell' // before the first test: /console loads it on demand

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  document.title = ''
})

describe('#1725 — route title and focus handoff', () => {
  it('sets document.title per route and moves focus only on pathname changes', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.includes('/api/intake/safety-posture')) {
        return new Response(JSON.stringify({ elevate_safety_line: false }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      }
      return new Response('{}', { status: 401, headers: { 'Content-Type': 'application/json' } })
    })

    const initialTitle = 'Initial sentinel'
    document.title = initialTitle
    const history = createMemoryHistory({ initialEntries: ['/'] })
    router.update({ history })
    render(<RouterProvider router={router} />)

    await waitFor(() => {
      expect(document.title).toBe('Report a campus issue · Libration (dev)')
      expect(document.querySelector('main h1')?.textContent).toBe('Report a campus issue')
    })
    // Initial mount must not steal focus away from the document/starting control.
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      await router.navigate({ to: '/emergency-help' })
    })
    await waitFor(() => {
      expect(document.title).toBe('Emergency help · Libration (dev)')
      const heading = document.querySelector('main h1')
      expect(heading).toBeTruthy()
      expect(document.activeElement).toBe(heading)
      expect(heading!.getAttribute('tabindex')).toBe('-1')
    })

    await act(async () => {
      await router.navigate({ to: '/console' })
    })
    await waitFor(() => {
      expect(document.title).toBe('Operator console · Libration (dev)')
      const main = document.querySelector('main.console')
      expect(main).toBeTruthy()
      expect(document.activeElement).toBe(main)
      expect(main!.getAttribute('tabindex')).toBe('-1')
    })

    await act(async () => {
      await router.navigate({ to: '/does-not-exist' as '/' })
    })
    await waitFor(() => {
      expect(document.title).toBe('Page not found · Libration (dev)')
      const fallbackHeading = document.querySelector('main[data-standing-safety-fallback] h1')
      expect(fallbackHeading).toBeTruthy()
      expect(document.activeElement).toBe(fallbackHeading)
      expect(fallbackHeading!.getAttribute('tabindex')).toBe('-1')
    })

    // Navigating back from 404 to /console must restore title AND hand focus to main.console.
    await act(async () => {
      await router.navigate({ to: '/console' })
    })
    await waitFor(() => {
      expect(document.title).toBe('Operator console · Libration (dev)')
      const main = document.querySelector('main.console')
      expect(main).toBeTruthy()
      expect(document.activeElement).toBe(main)
      expect(main!.getAttribute('tabindex')).toBe('-1')
    })

    // Synthetic tabindex="-1" is cleaned up on blur.
    const consoleMain = document.querySelector<HTMLElement>('main.console')!
    consoleMain.blur()
    expect(consoleMain.hasAttribute('tabindex')).toBe(false)
  })

  it('never steals focus from a control inside the standing emergency banner', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.includes('/api/intake/safety-posture')) {
        return new Response(JSON.stringify({ elevate_safety_line: false }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      }
      return new Response('{}', { status: 401, headers: { 'Content-Type': 'application/json' } })
    })

    const history = createMemoryHistory({ initialEntries: ['/'] })
    router.update({ history })
    render(<RouterProvider router={router} />)

    await waitFor(() => {
      expect(document.querySelector('main h1')?.textContent).toBe('Report a campus issue')
    })

    const call911 = document.querySelector<HTMLAnchorElement>('[role="note"][aria-label="Emergency guidance"] a[href="tel:911"]')!
    call911.focus()
    expect(document.activeElement).toBe(call911)

    await act(async () => {
      await router.navigate({ to: '/emergency-help' })
    })
    await waitFor(() => {
      expect(document.title).toBe('Emergency help · Libration (dev)')
      expect(document.querySelector('main[data-emergency-help]')).toBeTruthy()
    })
    expect(document.activeElement).toBe(call911)
  })

  it('keeps error title and focuses fallback heading when a child route throws during render', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.includes('/api/intake/safety-posture')) {
        return new Response(JSON.stringify({ elevate_safety_line: false }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      }
      return new Response('{}', { status: 401, headers: { 'Content-Type': 'application/json' } })
    })
    const consoleRoute = router.routesById['/console']
    const saved = consoleRoute.options.component
    const errSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    try {
      const history = createMemoryHistory({ initialEntries: ['/'] })
      router.update({ history })
      render(<RouterProvider router={router} />)
      await waitFor(() => {
        expect(document.querySelector('main h1')?.textContent).toBe('Report a campus issue')
      })

      consoleRoute.update({
        component: () => { throw new Error('fictional child route render error') },
      })
      await act(async () => {
        await router.navigate({ to: '/console' })
      })
      await waitFor(() => {
        const heading = document.querySelector('main[data-standing-safety-fallback] h1')
        expect(heading?.textContent).toBe('Something went wrong here')
        expect(document.title).toBe('Something went wrong · Libration (dev)')
        expect(document.activeElement).toBe(heading)
      })
    } finally {
      consoleRoute.update({ component: saved })
      errSpy.mockRestore()
    }
  })
})
