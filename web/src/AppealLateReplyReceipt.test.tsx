import { act, cleanup, fireEvent, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'

import { admitted, at, deferred } from './FrontDoor.fixture'

it('a late acknowledgment for the previous report leaves the new receipt open to its own appeal', async () => {
  const first = 'fictional-first-report'
  const second = 'fictional-second-report'
  const pending = deferred()
  const accepted = 'You said this was wrong. A named human holds that.'
  let reports = 0
  let appeals = 0
  const fetch = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    expect(url).toBe('/api/reports')
    const body = JSON.parse(String(init?.body))
    if (body.appeal) {
      expect(body.appeal.receipt).toBe(first)
      appeals += 1
      return pending.promise
    }
    reports += 1
    return Response.json(admitted({ receipt: reports === 1 ? first : second }))
  })
  const typeAndClick = (label: string, text: string, button: string) => {
    fireEvent.change(screen.getByLabelText(label), { target: { value: text } })
    fireEvent.click(screen.getByRole('button', { name: button }))
  }
  const reportLabel = 'What is happening, and where?'
  const appealLabel = 'What is wrong with how this was handled?'
  try {
    await at('/')
    typeAndClick(reportLabel, 'The fictional east ramp is blocked.', 'Send report')
    await screen.findByLabelText(appealLabel)
    typeAndClick(appealLabel, 'The fictional ramp is still blocked.', 'Say this is wrong')
    expect(appeals).toBe(1)
    typeAndClick(reportLabel, 'The fictional library lights are out.', 'Send report')
    const link = await screen.findByRole('link', { name: "Your report's status" })
    expect(link.getAttribute('href')).toBe(`/r/${second}`)
    await act(async () => pending.resolve(Response.json({
      words: accepted, mark: 'DRAFT, not locked', emergency_redirect: false,
    })))
    expect(screen.queryByRole('button', { name: 'Say this is wrong' }),
      'the new report is still open to its own appeal').not.toBeNull()
  } finally {
    cleanup()
    fetch.mockRestore()
  }
})
