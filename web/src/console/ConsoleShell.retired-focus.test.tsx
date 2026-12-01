import { act, fireEvent, screen, within } from '@testing-library/react'
import { expect, it, vi } from 'vitest'

import { at, deferred, response } from '../FrontDoor.fixture'

it.each([false, true])(
  'keeps useful focus when a retired form disappears (operator moved focus: %s)', async (moved) => {
    const requests: string[] = []
    const unexpected: string[] = []
    const reply = deferred()
    const messages = [
      'The fictional campus uses its identity provider.',
      'Sign in with your campus account',
    ]
    const fetch = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const path = String(input)
      requests.push(`${init?.method ?? 'GET'} ${path}`)
      switch (path) {
        case '/api/console/session/whoami':
          return Response.json({}, { status: 401 })
        case '/api/console/session/login':
          return reply.promise
        case '/api/console/send-posture':
          return response({ sends_open: true, frozen_for_campus: false, reason: null })
        case '/api/console/queue':
          return response({ rows: [], total: 0, assist_banner: null, backlog: {
            waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0,
          } })
        case '/api/console/escalations':
        case '/api/console/quarantine':
        case '/api/console/dispatch':
          return Response.json({}, { status: 401 })
        default:
          unexpected.push(path)
          return Response.json({}, { status: 503 })
      }
    })
    try {
      await at('/console')
      const panel = within(await screen.findByRole('region', { name: 'Operator sign-in' }))
      const submit = panel.getByRole('button', { name: 'Sign in' })
      fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
      fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
      submit.focus()
      expect(document.activeElement).toBe(submit)
      fireEvent.click(submit)
      const standingHelp = screen.getByRole('link', { name: 'Is this an emergency?' })
      if (moved) standingHelp.focus()
      await act(async () => { reply.resolve(Response.json({ detail: messages[0] }, { status: 410 })) })

      const campus = await panel.findByRole('link', { name: messages[1] })
      expect(panel.getByRole('status').textContent).toBe(messages[0])
      expect(submit.isConnected).toBe(false)
      expect(campus.getAttribute('href')).toBe('/api/console/session/oidc/start')
      expect(document.activeElement,
        `After the 410 handoff focus is on ${document.activeElement?.tagName}`)
        .toBe(moved ? standingHelp : campus)
      expect(campus.tabIndex).toBe(0)

      expect(standingHelp.compareDocumentPosition(campus) & Node.DOCUMENT_POSITION_FOLLOWING)
        .toBe(Node.DOCUMENT_POSITION_FOLLOWING)
      // jsdom cannot perform native Tab traversal. Verify the page allows it.
      campus.focus()
      for (const shiftKey of [false, true]) {
        expect(fireEvent.keyDown(campus, { key: 'Tab', shiftKey })).toBe(true)
      }
      expect(requests.filter((request) => request.includes('/session/login')))
        .toEqual(['POST /api/console/session/login'])
      expect(unexpected).toEqual([])
    } finally {
      fetch.mockRestore()
    }
  },
)
