// The member's own contest, from the receipt the page holds (ruling 252;
// door 5049's A9). ~~The web door returns an opaque receipt token ONCE, in
// the admitted reply; the page keeps it in its own state — never a URL,
// never storage — and sends it, with the report id, when the member says
// the handling was wrong.~~ Round 5b: the contest is proved by MB-1's
// receipt (ruling 144), the one capability her report has; the page keeps
// it in its own state — never storage, never a cookie, never the address
// the page is at — and sends it, alone, when the member says the handling
// was wrong. Fictional data only.
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

// ~~const TOKEN = 'fictional-receipt-token-for-the-test-only-x'~~
const RECEIPT = 'fictional-receipt-for-the-test-only-xxxxxxx'
const HELD = 'You said this was wrong. A named human holds that.'

afterEach(() => vi.restoreAllMocks())

describe('the receipt offers the contest', () => {
  it('keeps the receipt in state and sends it only in the contest body', async () => {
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
              receipt: RECEIPT, emergency_redirect: false }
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
    // round 5b (MB-1's W1, ruling 147): the page carries its mark ONCE —
    // her receipt link's — and the contest's words their ruling-69 mark
    expect((document.body.textContent ?? '').split('DRAFT, not locked')
      .length - 1).toBe(1)
    expect(screen.getByRole('status').textContent)
      .toContain(`${HELD} DRAFT — not seated`)

    const contest = calls.find((c) => (c.body as { appeal?: unknown })?.appeal)
    expect(contest).toEqual({
      url: '/api/reports',
      body: { content_text: 'Nobody came to clear the ramp.',
              appeal: { receipt: RECEIPT } },
    })
    // the receipt rides no request URL, and the page stores it nowhere
    // durable (its status link is MB-1's, by design)
    expect(calls.every((c) => !c.url.includes(RECEIPT))).toBe(true)
    expect(window.location.href).not.toContain(RECEIPT)
    expect(JSON.stringify({ ...window.localStorage })).not.toContain(RECEIPT)
    expect(JSON.stringify({ ...window.sessionStorage })).not.toContain(RECEIPT)
    // door 5064's M7d: a cookie is storage too, and a year-long one passed
    expect(document.cookie).toBe('')
  })

  it('renders the 911 deflection when the contest names an emergency', async () => {
    // doors 5063 and 5064, B2: the contest's own `emergency_redirect` was
    // dropped — no §5.8 deflection, no render seal, a hold no sweep takes
    const calls: { url: string; body: unknown }[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const body = init?.body ? JSON.parse(String(init.body)) : null
      calls.push({ url, body })
      const reply = url === '/api/intake/safety-posture'
        ? { elevate_safety_line: false }
        : url.endsWith('/deflection-rendered')
          ? { sealed: true, already_sealed: false }
          : body?.appeal
            ? { disposition: 'appealed', card_id: 'c-1', report_id: 'r-1',
                appeal_id: 'a-1', words: HELD, mark: 'DRAFT, not locked',
                emergency_redirect: true }
            : { disposition: 'admitted', card_id: 'c-1', report_id: 'r-1',
                receipt: RECEIPT, emergency_redirect: false }
      return new Response(JSON.stringify(reply), {
        status: 200, headers: { 'Content-Type': 'application/json' } })
    })
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    render(<RouterProvider router={router} />)
    fireEvent.change(await screen.findByRole('textbox'),
      { target: { value: 'The fictional lounge lights are out.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await waitFor(() =>
      expect(screen.getByRole('status').textContent).toContain('Received'))
    fireEvent.change(screen.getByLabelText(/what is wrong/i),
      { target: { value: 'There is smoke in the lounge now.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
    expect(await screen.findByRole('heading', {
      name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
    await waitFor(() => expect(calls.map((c) => c.url))
      .toContain('/api/reports/r-1/deflection-rendered'))
  })
})
