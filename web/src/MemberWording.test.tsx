import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { admitted, at, closedFetch, dispose, errorLedger, norm, submit } from './FrontDoor.fixture'
import { router } from './router'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

it('a lost contest response keeps the original report receipt and the contest available', async () => {
  const receipt = 'fictional-report-receipt-445'
  const contest = 'The fictional ramp is still blocked.'
  const received: unknown[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    expect(url).toBe('/api/reports')
    const body = JSON.parse(String(init?.body))
    if (!body.appeal) return Response.json(admitted({ receipt }))
    received.push(body)
    throw new TypeError('Fictional connection closed before the contest reply')
  })

  const view = await at('/')
  await submit(view.container)
  const link = await screen.findByRole('link', { name: "Your report's status" })
  expect(link.getAttribute('href')).toBe(`/r/${receipt}`)
  fireEvent.change(screen.getByLabelText('What is wrong with how this was handled?'),
    { target: { value: contest } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Please try again.'))

  const status = norm(screen.getByRole('status').textContent)
  expect(status).toContain('Received. Your report is on the record.')
  expect(status).not.toContain('A named human holds that.')
  expect(screen.getByRole('link', { name: "Your report's status" })).toBe(link)
  expect((screen.getByLabelText('What is wrong with how this was handled?') as HTMLTextAreaElement)
    .value).toBe(contest)
  expect(received).toEqual([{ content_text: contest, appeal: { receipt } }])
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
