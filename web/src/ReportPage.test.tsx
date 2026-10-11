// The member's own contest, from the receipt the page holds (ruling 252;
// door 5049's A9). The web door returns an opaque receipt token ONCE, in the
// admitted reply; the page keeps it in its own state — never a URL, never
// storage — and sends it, with the report id, when the member says the
// handling was wrong. Fictional data only.
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

const TOKEN = 'fictional-receipt-token-for-the-test-only-x'
const HELD = 'You said this was wrong. A named human holds that.'

afterEach(() => vi.restoreAllMocks())

describe('the receipt offers the contest', () => {
  it('keeps the token in state and sends it only in the contest body', async () => {
    const calls: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const body = init?.body ? JSON.parse(String(init.body)) : null
      calls.push({ url, body })
      const reply = url === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : body?.appeal
          ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
              appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
              emergency_redirect: false }
          : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
              receipt_token: TOKEN, emergency_redirect: false }
      return new Response(JSON.stringify(reply), {
        status: 200, headers: { 'Content-Type': 'application/json' } })
    })
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    render(<RouterProvider router={router} />)
    fireEvent.change(await screen.findByRole('textbox'),
      { target: { value: 'The fictional north ramp is blocked.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain('Received'))

    fireEvent.change(screen.getByLabelText(/what is wrong/i),
      { target: { value: 'Nobody came to clear the ramp.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain(HELD))
    expect(screen.getByRole('status').textContent).toContain('DRAFT, not locked')

    const contest = calls.find((c) => (c.body as { appeal?: unknown })?.appeal)
    expect(contest).toEqual({
      url: '/api/reports',
      body: { content_text: 'Nobody came to clear the ramp.',
              appeal: { report_id: 'r-1', token: TOKEN } },
    })
    // the token never rides a URL, and the page stores it nowhere durable
    expect(calls.every((c) => !c.url.includes(TOKEN))).toBe(true)
    expect(window.location.href).not.toContain(TOKEN)
    expect(JSON.stringify({ ...window.localStorage })).not.toContain(TOKEN)
    expect(JSON.stringify({ ...window.sessionStorage })).not.toContain(TOKEN)
  })
})
