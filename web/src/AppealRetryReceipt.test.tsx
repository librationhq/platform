import { cleanup, fireEvent, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'

import { admitted, at } from './FrontDoor.fixture'

it('an appeal retry still concerns the original report after a second report is filed', async () => {
  const first = 'fictional-first-report'
  const second = 'fictional-second-report'
  const firstAppeal = 'The fictional ramp is still blocked.'
  let numberOfReports = 0
  const appeals: { content_text: string; appeal: { receipt: string } }[] = []
  const fetch = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    expect(url).toBe('/api/reports')
    const request = JSON.parse(String(init?.body))
    if (request.appeal) {
      appeals.push(request)
      if (appeals.length === 1) throw new TypeError('Fictional reply lost after receipt')
      return Response.json({ words: 'A person holds your appeal.', mark: 'DRAFT, not locked',
        emergency_redirect: false })
    }
    numberOfReports += 1
    return Response.json(admitted({ receipt: numberOfReports === 1 ? first : second }))
  })
  const typeAndClick = (label: string, value: string, button: string) => {
    fireEvent.change(screen.getByLabelText(label), { target: { value } })
    fireEvent.click(screen.getByRole('button', { name: button }))
  }
  const reportLabel = 'What is happening, and where?'
  const appealLabel = 'What is wrong with how this was handled?'
  const appealButton = 'Say this is wrong'
  try {
    await at('/')
    typeAndClick(reportLabel, 'The fictional ramp is blocked.', 'Send report')
    await screen.findByLabelText(appealLabel)
    typeAndClick(appealLabel, firstAppeal, appealButton)
    await screen.findByText('We could not confirm that we received your request for review.')
    typeAndClick(reportLabel, 'The fictional library lights are out.', 'Send report')
    await screen.findByRole('link', { name: "Your report's status" })
    expect(screen.getByRole('link', { name: "Your report's status" }).getAttribute('href'))
      .toBe(`/r/${second}`)

    // A new report may clear the old appeal or keep a retry bound to its original receipt.
    if ((screen.queryByLabelText(appealLabel) as HTMLTextAreaElement | null)?.value === firstAppeal) {
      fireEvent.click(screen.getByRole('button', { name: appealButton }))
      await screen.findByText('A person holds your appeal.')
    }
    expect(appeals.length).toBeGreaterThan(0)
    expect(appeals.every((request) =>
      request.content_text !== firstAppeal || request.appeal.receipt === first)).toBe(true)
  } finally {
    cleanup()
    fetch.mockRestore()
  }
})
