// Route-transition focus management and document.title witnesses.
// Drives the real production router (`./router`), never a rebuilt copy.
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, closedFetch, dispose } from './FrontDoor.fixture'
import { router } from './router'

afterEach(() => {
  document.title = ''
})

it('moves focus to the destination heading and updates document.title across <Link> transitions', async () => {
  const f = closedFetch({ posture: { elevate_safety_line: true } })
  try {
    await at('/')
    expect(document.title).toBe('Report a campus issue · Libration (dev)')

    const helpLink = within(screen.getByRole('region', { name: 'If someone may be in danger' }))
      .getByRole('link', { name: 'Is this an emergency?' })
    helpLink.focus()
    expect(document.activeElement).toBe(helpLink)

    await act(async () => { fireEvent.click(helpLink) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).not.toBeNull(), { timeout: 2000 })

    const helpHeading = screen.getByRole('heading', { level: 1, name: 'If someone may be in danger' })
    expect(document.activeElement, 'focus dropped to document.body on / -> /emergency-help').toBe(helpHeading)
    expect(helpHeading.tabIndex).toBe(-1)
    expect(document.title).toBe('If someone may be in danger · Libration (dev)')

    const backLink = screen.getByRole('link', { name: 'Back to reporting a non-emergency campus issue' })
    backLink.focus()
    await act(async () => { fireEvent.click(backLink) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).toBeNull(), { timeout: 2000 })

    const reportHeading = screen.getByRole('heading', { level: 1, name: 'Report a campus issue' })
    expect(document.activeElement, 'focus dropped to document.body on /emergency-help -> /').toBe(reportHeading)
    expect(reportHeading.tabIndex).toBe(-1)
    expect(document.title).toBe('Report a campus issue · Libration (dev)')
  } finally { await dispose(f) }
})

it('moves focus and restores document.title on browser history back and forward transitions', async () => {
  const f = closedFetch()
  try {
    await at('/')
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).not.toBeNull(), { timeout: 2000 })
    expect(document.activeElement).toBe(screen.getByRole('heading', { level: 1, name: 'If someone may be in danger' }))
    expect(document.title).toBe('If someone may be in danger · Libration (dev)')

    await act(async () => { router.history.back() })
    await waitFor(() => expect(router.state.location.pathname).toBe('/'), { timeout: 2000 })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).toBeNull(), { timeout: 2000 })
    expect(document.activeElement).toBe(screen.getByRole('heading', { level: 1, name: 'Report a campus issue' }))
    expect(document.title).toBe('Report a campus issue · Libration (dev)')

    await act(async () => { router.history.forward() })
    await waitFor(() => expect(router.state.location.pathname).toBe('/emergency-help'), { timeout: 2000 })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).not.toBeNull(), { timeout: 2000 })
    expect(document.activeElement).toBe(screen.getByRole('heading', { level: 1, name: 'If someone may be in danger' }))
    expect(document.title).toBe('If someone may be in danger · Libration (dev)')
  } finally { await dispose(f) }
})

it('focuses main landmark on /console (no h1) and fallback h1 on unknown routes', async () => {
  const f = closedFetch({ console: true })
  try {
    await at('/')
    await act(async () => { await router.navigate({ to: '/console' }) })
    await waitFor(() => expect(document.querySelector('main.console')).not.toBeNull(), { timeout: 2000 })
    const consoleMain = document.querySelector<HTMLElement>('main.console')!
    expect(document.activeElement).toBe(consoleMain)
    expect(consoleMain.tabIndex).toBe(-1)
    expect(document.title).toBe('Operator console · Libration (dev)')

    await act(async () => { await router.navigate({ to: '/no-such-route' as '/' }) })
    await waitFor(() => expect(document.querySelector('main[data-standing-safety-fallback]')).not.toBeNull(), { timeout: 2000 })
    const strandedHeading = screen.getByRole('heading', { level: 1, name: 'That page does not exist' })
    expect(document.activeElement).toBe(strandedHeading)
    expect(strandedHeading.tabIndex).toBe(-1)
    expect(document.title).toBe('That page does not exist · Libration (dev)')
  } finally { await dispose(f) }
})

it('does not pull focus off a tel:911 link if she is already on it when a route resolves', async () => {
  const f = closedFetch()
  try {
    await at('/')
    const call911 = within(screen.getByRole('banner')).getByRole('link', { name: '911' })
    call911.focus()
    expect(document.activeElement).toBe(call911)

    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).not.toBeNull(), { timeout: 2000 })
    expect(document.activeElement, 'route transition yanked focus off tel:911').toBe(call911)
    expect(document.title).toBe('If someone may be in danger · Libration (dev)')
  } finally { await dispose(f) }
})

it('preserves Stranded fallback title over ROUTE_TITLES when a known route renders an error fallback', async () => {
  const f = closedFetch()
  const indexRoute = router.routesById['/']
  const saved = indexRoute.options.component
  const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {})
  try {
    await at('/emergency-help')
    indexRoute.update({ component: () => { throw new Error('fictional index render witness') } })
    await act(async () => { await router.navigate({ to: '/' }) })
    await waitFor(() => expect(document.querySelector('main[data-standing-safety-fallback]')).not.toBeNull(), { timeout: 2000 })
    const heading = screen.getByRole('heading', { level: 1, name: 'Something went wrong here' })
    expect(document.activeElement).toBe(heading)
    expect(document.title).toBe('Something went wrong here · Libration (dev)')
  } finally {
    indexRoute.update({ component: saved })
    consoleError.mockRestore()
    await dispose(f)
  }
})
