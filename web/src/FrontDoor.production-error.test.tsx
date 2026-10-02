// Separate process: one actual main import through the real route error boundary.
import { act, fireEvent, waitFor } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { banners, closedFetch, errorLedger, lineContract, observeRoot, staticDocument } from './FrontDoor.fixture'

it('FD-PE: actual root render failure retains permanent static protection', async () => {
  const restoreDocument = staticDocument()
  const fixture = closedFetch()
  const errors = errorLedger(['FD1 root-render witness'])
  const mount = observeRoot()
  const header = document.querySelector('#standing-safety')
  const { router } = await import('./router')
  const saved = router.routeTree.options.component
  const removed: string[] = []
  const observer = new MutationObserver(() => { if (header && !header.isConnected) removed.push('static protection detached') })
  observer.observe(document.body, { childList: true, subtree: true })
  try {
    expect.soft(header, 'missing static protection is a product failure').not.toBeNull()
    lineContract(header?.querySelector('.safety-line') ?? null, true)
    router.routeTree.update({ component: () => { throw new Error('FD1 root-render witness') } })
    await act(async () => { await import('./main') })
    await waitFor(() => expect(document.querySelector('#root h1')?.textContent).toBe('Something went wrong here'), { timeout: 2000 })
    expect.soft(mount.roots).toHaveLength(1)
    expect.soft(document.querySelector('#standing-safety')).toBe(header)
    expect.soft(banners()).toHaveLength(1)
    expect.soft(removed).toEqual([])
    expect.soft(errors.expected.length, 'the controlled route error was actually observed').toBeGreaterThan(0)
    expect.soft(document.querySelector('#root h1')?.textContent).not.toBe('That page does not exist')
    // A render boundary failure need not turn a successful route match into
    // match.status='error'. The actual heading and controlled error prove it.
    const help = header?.querySelector<HTMLAnchorElement>('a[href="/emergency-help"]')
    expect.soft(help, 'error match still offers native help').not.toBeNull()
    if (help) {
      const navigation = vi.spyOn(router, 'navigate') // No fake success or error state.
      let native: boolean | undefined
      // Observe the product's decision, then suppress jsdom document navigation.
      document.addEventListener('click', (event) => { native = !event.defaultPrevented; event.preventDefault() }, { once: true })
      try {
        fireEvent.click(help)
        expect.soft(native).toBe(true)
        expect.soft(navigation).not.toHaveBeenCalled()
        expect.soft(help.getAttribute('href')).toBe('/emergency-help')
        expect.soft(document.querySelector('#root h1')?.textContent).toBe('Something went wrong here')
      } finally { navigation.mockRestore() }
    }
  } finally {
    await mount.unmount()
    router.routeTree.update({ component: saved })
    observer.disconnect()
    try { await fixture.finish(); errors.finish() }
    finally { restoreDocument() }
  }
}, 10000)
