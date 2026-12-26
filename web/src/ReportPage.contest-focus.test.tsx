import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { admitted, at, deferred, norm, response, submit } from './FrontDoor.fixture'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

it('moves focus to the status when the submitted contest form disappears', async () => {
  const receipt = 'fictional-contest-focus-receipt'
  const words = 'The fictional ramp light is still out.'
  const pending = deferred()
  const submitContest = vi.fn((_body: unknown) => pending.promise)
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (input === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (input === '/api/reports' && init?.method === 'POST') {
      const body = JSON.parse(String(init.body))
      return body.appeal ? submitContest(body) : response(admitted({ receipt }))
    }
    throw new Error(`Unexpected fictional request: ${String(input)}`)
  })
  const { container } = await at()
  await submit(container)
  const reason = await screen.findByLabelText('What is wrong with how this was handled?')
  fireEvent.input(reason, { target: { value: words } })
  const contest = screen.getByRole('button', { name: 'Say this is wrong' })
  const status = screen.getByRole('status')
  contest.focus()
  expect(document.activeElement).toBe(contest)
  const snapshot = () => ({
    focus: document.activeElement?.tagName,
    id: document.activeElement?.id,
    status: norm(status.textContent),
    live: status.getAttribute('aria-live'),
  })
  const before = snapshot()
  fireEvent.click(contest)
  await waitFor(() => expect(contest.isConnected).toBe(false))
  expect(submitContest).toHaveBeenCalledExactlyOnceWith({ content_text: words, appeal: { receipt } })
  expect(document.activeElement?.id, JSON.stringify({ before, after: snapshot() })).toBe(status.id)
})
