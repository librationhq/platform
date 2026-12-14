import { cleanup, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { admitted, at, closedFetch, dispose, errorLedger, norm, submit } from './FrontDoor.fixture'
import { router } from './router'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

it('a queued confirmation makes no promise about a future reference number', async () => {
  const receipt = 'fictional-admitted-receipt-445'
  const fixture = closedFetch({ posts: [
    { disposition: 'queued', report_id: null, card_id: null, receipt: null,
      render_token: null, emergency_redirect: false },
    admitted({ receipt }),
  ] })
  try {
    const view = await at('/')
    const status = view.container.querySelector('#report-status')!
    await submit(view.container)
    await waitFor(() => expect(norm(status.textContent)).toContain('Received, and waiting in line.'))
    expect.soft(norm(status.textContent)).not.toContain('reference number')
    expect(screen.queryByRole('link', { name: "Your report's status" })).toBeNull()

    await submit(view.container)
    const link = await screen.findByRole('link', { name: "Your report's status" })
    expect(link.getAttribute('href')).toBe(`/r/${receipt}`)
    expect(norm(status.textContent)).toContain('Received. Your report is on the record.')
    expect(norm(status.textContent)).not.toContain('reference number')
  } finally {
    await dispose(fixture)
  }
})

it('the unmatched page identifies itself as missing', async () => {
  const fixture = closedFetch()
  try {
    const view = await at('/no-such-member-page-445')
    const main = view.getByRole('main')
    expect(norm(main.querySelector('h1')?.textContent)).toBe('That page does not exist')
    expect(norm(main.textContent)).toContain('The page you asked for is not here')
    expect(screen.getByRole('link', { name: 'Go to the report form' }).getAttribute('href')).toBe('/')
  } finally {
    await dispose(fixture)
  }
})

it('a matched page that fails to render keeps help without calling itself missing', async () => {
  const fixture = closedFetch()
  const errors = errorLedger(['Fictional matched-route render failed'])
  const rootComponent = router.routeTree.options.component
  try {
    router.routeTree.update({ component: () => { throw new Error('Fictional matched-route render failed') } })
    const view = await at('/')
    const main = view.getByRole('main')
    expect(norm(main.querySelector('h1')?.textContent)).toBe('Something went wrong here')
    expect.soft(norm(main.textContent)).not.toContain('The page you asked for is not here')
    expect(screen.getByRole('link', { name: 'Go to the report form' }).getAttribute('href')).toBe('/')
    expect(screen.getByRole('link', { name: '911' }).getAttribute('href')).toBe('tel:911')
    expect(errors.expected.length).toBeGreaterThan(0)
  } finally {
    router.routeTree.update({ component: rootComponent })
    try { await dispose(fixture) } finally { errors.finish() }
  }
})
