// One actual main import; this file runs in its own fresh normal process.
import { act, fireEvent, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { expect, it, vi } from 'vitest'
import { banners, closedFetch, errorLedger, lineContract, norm, observeRoot, PENDING, staticDocument, UNCONFIRMED } from './FrontDoor.fixture'

it('FD-PM: actual main retains static nodes and confirms only committed help navigation', async () => {
  const restoreDocument = staticDocument()
  const fixture = closedFetch({ console: true })
  const errors = errorLedger()
  const mount = observeRoot()
  const initial = document.querySelector<HTMLElement>('#standing-safety')
  const anchor = initial?.querySelector<HTMLAnchorElement>('a[href="/emergency-help"]') ?? null
  const links = initial ? [...initial.querySelectorAll<HTMLAnchorElement>('a')] : []
  const violations: string[] = []
  let startup = true
  const observe = () => {
    if (initial && (!initial.isConnected || document.querySelector('#standing-safety') !== initial || initial.hidden || initial.getAttribute('aria-hidden') === 'true' || getComputedStyle(initial).display === 'none' || getComputedStyle(initial).visibility === 'hidden')) violations.push('standing header removed/replaced/hidden')
    if (anchor && (!anchor.isConnected || initial?.querySelector('a[href="/emergency-help"]') !== anchor)) violations.push('native help anchor removed/replaced')
    if (startup && anchor && document.activeElement !== anchor) violations.push('startup lost focused native link')
  }
  const observer = new MutationObserver(observe)
  observer.observe(document.body, { subtree: true, childList: true, attributes: true })
  let navigationSpy: { mockRestore(): void } | undefined
  try {
    expect.soft(initial, 'F01 missing actual static banner is behavioral red').not.toBeNull()
    expect.soft(initial?.parentElement).toBe(document.body)
    expect.soft(initial?.closest('#root')).toBeNull()
    lineContract(initial?.querySelector('.safety-line') ?? null, true)
    expect.soft(norm(initial?.querySelector('small')?.textContent)).toBe('DRAFT, not locked')
    expect.soft(links).toHaveLength(3)
    for (const link of links) { link.focus(); expect.soft(document.activeElement).toBe(link); expect.soft(link.tabIndex).toBe(0) }
    anchor?.focus()
    const scan = await axe.run(document.body, { resultTypes: ['violations', 'incomplete'] })
    expect.soft(scan.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    console.log('FD-PM axe incomplete (not passes):', scan.incomplete.map((v) => v.id))
    await act(async () => { await import('./main') })
    await waitFor(() => expect(document.querySelector('#root main')).not.toBeNull(), { timeout: 2000 })
    // The served help is replaced by the app, never shown beside it.
    expect.soft(document.querySelectorAll('main')).toHaveLength(1)
    observe(); startup = false
    expect.soft(mount.roots).toHaveLength(1)
    expect.soft(mount.roots[0]?.container).toBe(document.getElementById('root'))
    expect.soft(banners()).toHaveLength(1)
    expect.soft(document.querySelector('#standing-safety')).toBe(initial)
    expect.soft(violations).toEqual([])
    for (const link of links) {
      expect.soft(link.isConnected).toBe(true)
      expect.soft(initial?.querySelector(`a[href="${link.getAttribute('href')}"]`)).toBe(link)
      link.focus(); expect.soft(document.activeElement).toBe(link)
    }
    const { router } = await import('./router')
    await waitFor(() => {
      expect(router.state.status).toBe('idle')
      expect(router.state.isLoading).toBe(false)
      expect(router.state.matches.length).toBeGreaterThan(0)
      expect(router.state.matches.every((m) => m.status === 'success')).toBe(true)
    }, { timeout: 2000 })
    // Positive path uses the actual router. Never mock it to supply help.
    if (anchor) {
      const alreadyPrevented = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      alreadyPrevented.preventDefault() // Independent negative input before product handling.
      const observedNavigation = vi.spyOn(router, 'navigate') // Delegates to actual navigation.
      try {
        fireEvent(anchor, alreadyPrevented)
        expect.soft(observedNavigation).not.toHaveBeenCalled()
        expect.soft(anchor.getAttribute('href')).toBe('/emergency-help')
      } finally { observedNavigation.mockRestore() }
      const click = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      await act(async () => { anchor.dispatchEvent(click) })
      expect.soft(click.defaultPrevented).toBe(true)
      await waitFor(() => {
        expect(router.state.location.pathname).toBe('/emergency-help')
        expect(router.state.resolvedLocation?.pathname).toBe('/emergency-help')
        expect(router.state.status).toBe('idle')
        expect(router.state.isLoading).toBe(false)
        expect(router.state.matches.some((m) => m.routeId === '/emergency-help' && m.status === 'success')).toBe(true)
        expect(document.querySelector('#root main[data-emergency-help]')).not.toBeNull()
      }, { timeout: 2000 })
      expect.soft(document.querySelector('#root h1')?.textContent).toBe('If someone may be in danger')
      expect.soft(document.activeElement).toBe(document.querySelector('#root main[data-emergency-help] h1'))
      expect.soft(anchor.isConnected).toBe(true)
      expect.soft(document.title).toBe('If someone may be in danger · Libration (dev)')
      expect.soft(initial?.querySelector('[role="status"]')?.textContent ?? '').toBe('')
      expect.soft(document.querySelector('#standing-safety')).toBe(initial)
      expect.soft(banners()).toHaveLength(1)
    } else {
      // Still exercise actual route selection after collecting static failure.
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      expect.soft(document.querySelector('#root h1')?.textContent).toBe('If someone may be in danger')
    }
    for (const path of ['/console', '/no-such-fd1-page', '/'] as const) {
      await act(async () => { await router.navigate({ to: path as '/' }) })
      await waitFor(() => expect(document.querySelector('#root main')).not.toBeNull(), { timeout: 2000 })
      expect.soft(banners()).toHaveLength(1)
      expect.soft(document.querySelector('#standing-safety')).toBe(initial)
      if (path === '/console') {
        await waitFor(() => expect(document.querySelector('#root .mast .meta')?.textContent).toBe('dean'), { timeout: 2000 })
        expect.soft(document.querySelectorAll('#root main button, #root main input').length).toBeGreaterThan(0)
        expect.soft(document.querySelector('#root main')?.textContent).not.toMatch(/could not be read|the read failed/i)
        expect.soft(fixture.entries.filter((e) => e.path.startsWith('/api/console/')).every((e) => e.signal === null)).toBe(true)
      }
      if (path === '/no-such-fd1-page') expect.soft(document.querySelector('#root h1')?.textContent).toBe('That page does not exist')
    }
    if (anchor) {
      // Discriminate these inputs while enhancement is genuinely ready,
      // before any pending/unconfirmed attempt can make all clicks native.
      await waitFor(() => {
        expect(router.state.status).toBe('idle')
        expect(router.state.isLoading).toBe(false)
        expect(router.state.resolvedLocation?.pathname).toBe('/')
        expect(document.querySelector('#root textarea')).not.toBeNull()
      }, { timeout: 2000 })
      const observeNativeNavigation = vi.spyOn(router, 'navigate') // Real delegation.
      try {
        for (const init of [{ ctrlKey: true }, { metaKey: true }, { shiftKey: true }, { altKey: true }, { button: 1 }]) {
          let native: boolean | undefined
          document.addEventListener('click', (e) => { native = !e.defaultPrevented; e.preventDefault() }, { once: true })
          fireEvent(anchor, new MouseEvent('click', { bubbles: true, cancelable: true, ...init }))
          expect.soft(native).toBe(true)
          expect.soft(observeNativeNavigation).not.toHaveBeenCalled()
          expect.soft(anchor.getAttribute('href')).toBe('/emergency-help')
        }
        for (const [attribute, value] of [['target', '_blank'], ['download', 'fictional-guidance']] as const) {
          anchor.setAttribute(attribute, value)
          let native: boolean | undefined
          document.addEventListener('click', (e) => { native = !e.defaultPrevented; e.preventDefault() }, { once: true })
          fireEvent.click(anchor)
          expect.soft(native).toBe(true)
          expect.soft(observeNativeNavigation).not.toHaveBeenCalled()
          expect.soft(anchor.getAttribute('href')).toBe('/emergency-help')
          anchor.removeAttribute(attribute)
        }
      } finally { observeNativeNavigation.mockRestore() }
      // Negative-only interceptions of the actual router. No simulated success.
      // A fulfilled promise without a committed help main is not success.
      navigationSpy = vi.spyOn(router, 'navigate').mockResolvedValue(undefined)
      await act(async () => { fireEvent.click(anchor) })
      expect.soft(norm(initial?.querySelector('[role="status"]')?.textContent)).toBe(PENDING)
      navigationSpy.mockRestore(); navigationSpy = undefined
      await act(async () => { await router.navigate({ to: '/no-such-fd1-page' as '/' }) })
      await waitFor(() => expect(document.querySelector('#root h1')?.textContent).toBe('That page does not exist'), { timeout: 2000 })
      expect.soft(norm(initial?.querySelector('[role="status"]')?.textContent)).toBe(UNCONFIRMED)
      // Only real successful help rendering clears this attempt for the next leg.
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      await waitFor(() => expect(initial?.querySelector('[role="status"]')?.textContent ?? '').toBe(''), { timeout: 2000 })
      await act(async () => { await router.navigate({ to: '/' }) })
      let reject!: (e: Error) => void
      navigationSpy = vi.spyOn(router, 'navigate').mockImplementation(() => new Promise<void>((_, no) => { reject = no }))
      const first = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      await act(async () => { anchor.dispatchEvent(first) })
      expect.soft(first.defaultPrevented).toBe(true)
      expect.soft(norm(initial?.querySelector('[role="status"]')?.textContent)).toBe(PENDING)
      // Witness capture prevents jsdom's native navigation only AFTER observing
      // the product's decision. It supplies no help page or product fallback.
      const retry = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      let nativeRetry: boolean | undefined
      document.addEventListener('click', (e) => { nativeRetry = !e.defaultPrevented; e.preventDefault() }, { once: true })
      fireEvent(anchor, retry)
      expect.soft(nativeRetry).toBe(true)
      expect.soft(navigationSpy).toHaveBeenCalledTimes(1)
      await act(async () => { reject(new Error('FD1 deliberate navigation rejection')) })
      expect.soft(norm(initial?.querySelector('[role="status"]')?.textContent)).toBe(UNCONFIRMED)
      navigationSpy.mockRestore(); navigationSpy = undefined
      // A real successful help commit separates the late-callback control.
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      await waitFor(() => expect(initial?.querySelector('[role="status"]')?.textContent ?? '').toBe(''), { timeout: 2000 })
      await act(async () => { await router.navigate({ to: '/' }) })
      let lateReject!: (e: Error) => void
      navigationSpy = vi.spyOn(router, 'navigate').mockImplementation(() => new Promise<void>((_, no) => { lateReject = no }))
      await act(async () => { fireEvent.click(anchor) })
      expect.soft(norm(initial?.querySelector('[role="status"]')?.textContent)).toBe(PENDING)
      await mount.unmount()
      const retiredStatus = initial?.querySelector('[role="status"]')?.textContent ?? ''
      expect.soft(retiredStatus).toBe('')
      await act(async () => { lateReject(new Error('FD1 retired navigation rejection')) })
      expect.soft(initial?.querySelector('[role="status"]')?.textContent ?? '').toBe(retiredStatus)
      let afterUnmountNative: boolean | undefined
      document.addEventListener('click', (e) => { afterUnmountNative = !e.defaultPrevented; e.preventDefault() }, { once: true })
      fireEvent.click(anchor)
      expect.soft(afterUnmountNative).toBe(true)
      navigationSpy.mockRestore(); navigationSpy = undefined
    }
    expect.soft(violations).toEqual([])
  } finally {
    navigationSpy?.mockRestore()
    await mount.unmount()
    observer.disconnect()
    if (initial) expect.soft(initial.querySelector('[role="status"]')?.textContent ?? '').toBe('')
    try { await fixture.finish(); errors.finish() }
    finally { restoreDocument() }
  }
}, 15000)
