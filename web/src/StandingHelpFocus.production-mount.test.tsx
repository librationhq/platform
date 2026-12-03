// Separate process: one actual main import exercising StandingHelpEnhancement
// focus handoff and document.title updates on committed, same-route, and failed clicks.
import { act, waitFor } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { closedFetch, errorLedger, norm, observeRoot, PENDING, staticDocument, UNCONFIRMED } from './FrontDoor.fixture'

it('StandingHelpEnhancement moves focus and title on commit, including same-route re-clicks, but keeps focus on anchor on failure', async () => {
  const restoreDocument = staticDocument()
  const fixture = closedFetch()
  const errors = errorLedger()
  const mount = observeRoot()
  const header = document.querySelector<HTMLElement>('#standing-safety')!
  const anchor = header.querySelector<HTMLAnchorElement>('a[href="/emergency-help"]')!
  let navigationSpy: { mockRestore(): void } | undefined
  try {
    // Startup with focus on the static link must NOT steal focus.
    anchor.focus()
    expect(document.activeElement).toBe(anchor)
    await act(async () => { await import('./main') })
    await waitFor(() => expect(document.querySelector('#root main')).not.toBeNull(), { timeout: 2000 })
    expect(document.activeElement, 'startup stole focus from standing help link').toBe(anchor)
    expect(document.title).toBe('Report a campus issue · Libration (dev)')

    const { router } = await import('./router')
    await waitFor(() => {
      expect(router.state.status).toBe('idle')
      expect(router.state.isLoading).toBe(false)
    }, { timeout: 2000 })

    // 1. Click standing header help link from `/` -> moves focus to emergency help heading & updates title.
    const click = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
    await act(async () => { anchor.dispatchEvent(click) })
    expect(click.defaultPrevented).toBe(true)
    await waitFor(() => {
      expect(document.querySelector('#root main[data-emergency-help]')).not.toBeNull()
      expect(header.querySelector('[role="status"]')?.textContent ?? '').toBe('')
    }, { timeout: 2000 })
    const helpHeading = document.querySelector<HTMLElement>('#root main[data-emergency-help] h1')!
    expect(document.activeElement, 'StandingHelpEnhancement stranded focus on standing link').toBe(helpHeading)
    expect(helpHeading.tabIndex).toBe(-1)
    expect(document.title).toBe('If someone may be in danger · Libration (dev)')

    // 2. Re-click standing header help link while ALREADY on `/emergency-help` -> moves focus back to help heading.
    anchor.focus()
    expect(document.activeElement).toBe(anchor)
    const sameRouteClick = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
    await act(async () => { anchor.dispatchEvent(sameRouteClick) })
    expect(sameRouteClick.defaultPrevented).toBe(true)
    await waitFor(() => {
      expect(document.activeElement).toBe(helpHeading)
      expect(header.querySelector('[role="status"]')?.textContent ?? '').toBe('')
    }, { timeout: 2000 })

    // 3. Failed navigation from `/` must keep focus on anchor so the user can activate native fallback.
    await act(async () => { await router.navigate({ to: '/' }) })
    await waitFor(() => expect(document.querySelector('#root main[data-emergency-help]')).toBeNull(), { timeout: 2000 })
    expect(document.title).toBe('Report a campus issue · Libration (dev)')
    anchor.focus()
    let rejectNav!: (err: Error) => void
    navigationSpy = vi.spyOn(router, 'navigate').mockImplementation(() => new Promise<void>((_, no) => { rejectNav = no }))
    const failedClick = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
    await act(async () => { anchor.dispatchEvent(failedClick) })
    expect(norm(header.querySelector('[role="status"]')?.textContent)).toBe(PENDING)
    expect(document.activeElement).toBe(anchor)
    await act(async () => { rejectNav(new Error('fictional navigation failure')) })
    expect(norm(header.querySelector('[role="status"]')?.textContent)).toBe(UNCONFIRMED)
    expect(document.activeElement, 'failed navigation moved focus away from fallback link').toBe(anchor)
    expect(document.title).toBe('Report a campus issue · Libration (dev)')
    navigationSpy.mockRestore()
    navigationSpy = undefined
  } finally {
    navigationSpy?.mockRestore()
    await mount.unmount()
    try { await fixture.finish(); errors.finish() }
    finally { restoreDocument() }
  }
}, 15000)
